#!/usr/bin/env python3
"""Serve the local scene reviewer and its explicitly selected image pair."""

import argparse
import fcntl
import hashlib
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import secrets
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parent
MEDIA = {".webp": "image/webp", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
LIMIT = 4 * 1024 * 1024
DAY = 24 * 60 * 60


def pick_image(path):
    source = path.resolve(strict=True)
    if source.suffix.lower() not in MEDIA or not source.is_file():
        raise ValueError("Choose a regular WebP, PNG or JPEG file.")
    with source.open("rb") as handle:
        image = handle.read(24 * 1024 * 1024 + 1)
    if not image or len(image) > 24 * 1024 * 1024:
        raise ValueError("Choose a nonempty image under 24 MiB.")
    return image, MEDIA[source.suffix.lower()], source.name


def empty():
    return {"schema": 1, "revision": 0, "nextId": 1, "pins": []}


def validate(record):
    if not isinstance(record, dict) or set(record) != set(empty()) or record["schema"] != 1:
        raise ValueError("Unknown review format.")
    revision, next_id, pins = record["revision"], record["nextId"], record["pins"]
    if type(revision) is not int or revision < 0 or type(next_id) is not int or next_id < 1:
        raise ValueError("Invalid revision or pin sequence.")
    if not isinstance(pins, list) or len(pins) > 500:
        raise ValueError("A review can contain up to 500 pins.")
    ids = set()
    for pin in pins:
        if not isinstance(pin, dict) or set(pin) != {"id", "x", "y", "note"}:
            raise ValueError("Invalid pin.")
        number = pin["id"]
        if type(number) is not int or not 1 <= number < next_id or number in ids:
            raise ValueError("Invalid or duplicate pin number.")
        ids.add(number)
        for coordinate in (pin["x"], pin["y"]):
            if type(coordinate) not in (int, float) or not 0 <= coordinate <= 1 or not math.isfinite(coordinate):
                raise ValueError("Pin coordinates must be between 0 and 1.")
        if not isinstance(pin["note"], str) or len(pin["note"]) > 1200:
            raise ValueError("Pin notes must be 1,200 characters or fewer.")
    return record


def read(path):
    try:
        with path.open(encoding="utf-8") as handle:
            return validate(json.load(handle))
    except FileNotFoundError:
        return empty()


def replace(path, record):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(record, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


class ReviewServer(ThreadingHTTPServer):
    def __init__(self, port, workspace, images):
        super().__init__(("127.0.0.1", port), Handler)
        self.image_paths = {"/reference": images[0], "/candidate": images[1]}
        digests = [hashlib.sha256(image[0]).hexdigest() for image in images]
        self.pair = hashlib.sha256("".join(digests).encode()).hexdigest()
        self.current = workspace / f"{self.pair}.json"
        self.backup = workspace / f"{self.pair}.previous.json"
        self.token = secrets.token_urlsafe(32)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = f"http://{self.host}"
        self.lock = threading.Lock()
        self.expires = time.time() + DAY

    def result(self):
        return {"pair": self.pair, "record": read(self.current),
                "backup": self.backup.exists(), "expires": self.expires}


class Handler(BaseHTTPRequestHandler):
    static = {"/": ("index.html", "text/html; charset=utf-8"),
              "/review.css": ("review.css", "text/css; charset=utf-8"),
              "/review.js": ("review.js", "text/javascript; charset=utf-8")}

    def log_message(self, *_):
        pass

    def reply(self, status, content, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; style-src 'self' 'unsafe-inline'; sandbox allow-scripts allow-same-origin allow-downloads allow-modals; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(content)

    def json(self, status, obj):
        self.reply(status, json.dumps(obj).encode(), "application/json; charset=utf-8")

    def valid_host(self):
        if self.headers.get("Host") == self.server.host:
            return True
        self.json(HTTPStatus.FORBIDDEN, {"error": "Open the reviewer at its printed loopback address."})
        return False

    def do_GET(self):
        if not self.valid_host():
            return
        if self.path in self.static:
            file, mime = self.static[self.path]
            self.reply(HTTPStatus.OK, (ROOT / "review" / file).read_bytes(), mime)
        elif self.path in self.server.image_paths:
            image, mime, _ = self.server.image_paths[self.path]
            self.reply(HTTPStatus.OK, image, mime)
        elif self.path == "/api/review":
            with self.server.lock:
                try:
                    result = self.server.result()
                except (ValueError, OSError):
                    self.json(HTTPStatus.CONFLICT, {"error": "Saved notes could not be read. Check the workspace file and its previous version before editing."})
                    return
                result["token"] = self.server.token
                result["images"] = [image[2] for image in self.server.image_paths.values()]
            self.json(HTTPStatus.OK, result)
        else:
            self.json(HTTPStatus.NOT_FOUND, {"error": "Unknown path."})

    def do_POST(self):
        if not self.valid_host():
            return
        if (self.headers.get("Origin") != self.server.origin
                or not secrets.compare_digest(self.headers.get("X-Review-Token", ""), self.server.token)):
            self.json(HTTPStatus.FORBIDDEN, {"error": "Reload the reviewer from its printed address."})
            return
        if self.headers.get_content_type() != "application/json":
            self.json(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, {"error": "Expected JSON."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= LIMIT:
                raise ValueError("Review save is empty or too large.")
            self.connection.settimeout(5)
            payload = json.loads(self.rfile.read(size))
            if not isinstance(payload, dict):
                raise ValueError("Expected a review object.")
            with self.server.lock:
                status, result = self.change(payload)
        except (ValueError, TypeError, TimeoutError) as error:
            status, result = HTTPStatus.BAD_REQUEST, {"error": str(error)}
        except OSError:
            status, result = HTTPStatus.INTERNAL_SERVER_ERROR, {"error": "Could not write the review file. Your draft is still in the browser."}
        self.json(status, result)

    def change(self, payload):
        server = self.server
        if self.path == "/api/extend":
            server.expires = max(server.expires, time.time()) + DAY
            return HTTPStatus.OK, {"expires": server.expires}
        if time.time() > server.expires:
            return HTTPStatus.FORBIDDEN, {"error": "Session expired. Extend it to save."}
        if self.path not in ("/api/save", "/api/restore"):
            return HTTPStatus.NOT_FOUND, {"error": "Unknown path."}
        current = read(server.current)
        if payload.get("revision") != current["revision"]:
            return HTTPStatus.CONFLICT, {"error": "This review changed in another tab. Download your draft before reloading."}
        if self.path == "/api/restore":
            if not server.backup.is_file():
                return HTTPStatus.NOT_FOUND, {"error": "There is no previous save yet."}
            updated = read(server.backup)
        else:
            updated = validate(payload)
        updated["revision"] = current["revision"] + 1
        replace(server.backup, current)
        replace(server.current, updated)
        return HTTPStatus.OK, server.result()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path, default=ROOT / "review/samples/reference.webp")
    parser.add_argument("--candidate", type=Path, default=ROOT / "public/art/map.webp")
    parser.add_argument("--workspace", type=Path, default=ROOT / "private-review")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    try:
        workspace = args.workspace.resolve()
        public = (ROOT / "public").resolve()
        if workspace == public or public in workspace.parents or workspace in public.parents:
            raise ValueError("Choose a review workspace outside the public tree and its ancestors.")
        images = [pick_image(args.reference), pick_image(args.candidate)]
        workspace.mkdir(mode=0o700, parents=True, exist_ok=True)
        with (workspace / ".review.lock").open("a") as lockfile:
            try:
                fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("A reviewer is already using this workspace.") from None
            with ReviewServer(args.port, workspace, images) as server:
                print(f"Review images at {server.origin}/  (Ctrl+C to stop)", flush=True)
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    pass
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
