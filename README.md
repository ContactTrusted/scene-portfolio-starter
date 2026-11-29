# Scene Portfolio Starter

Make an interactive portfolio from a place, an object collection or an illustration of your own. The sample turns an investigation board into navigation. The map, photograph and signal sheet open real project pages.

## Start with your agent

Give your coding agent this repository and this prompt:

> Read AGENTS.md and help me make an interactive portfolio with this starter. Ask what I want to show, who should see it, and what scene or reference I want to use. Build a working local preview, help me give precise feedback on it, test it, and pause before you publish.

Bring a few pieces of work, a rough idea or reference image, and any assets you want to use. The board is an example you can replace. The agent can build a different layout or scene.

## Try the sample

Open [public/index.html](public/index.html) in a browser, or serve it locally from the repo:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

Visit [localhost:8000](http://127.0.0.1:8000). Select one of the three pinned objects or a project link below the board. There is no public build step or runtime dependency.

## Give feedback on images

The private reviewer is a separate local page for pointing at an exact place in an image. For example, you can place a pin on a blurry label, type “make this sign easier to read on phones,” and give your agent the numbered note. The sample compares two versions of the map.

On macOS or Linux, or inside WSL on Windows, run:

```sh
python3 review.py
```

Open the printed URL. Click an image or use **Add center pin** and adjust its percentages. Zoom and scroll together, type a note, then wait for **Saved to workspace**. **Download notes** gives you a portable copy. Stop the local service with Ctrl+C.

Use your own drafts with:

```sh
python3 review.py --reference path/to/reference.png --candidate path/to/render.webp
```

Use the same crop and proportions for both images. Each exact image pair gets its own workspace record in `private-review/`. Download notes before changing the pair, then use **Carry pins from a review** on an aligned revision. **Restore previous save** swaps in the last saved version and keeps the current save as the recovery copy.

## Next

- [Agent workflow](AGENTS.md) covers customization, accessibility, image hygiene and verification. It includes an optional ASCII direction.
- [Hosting guide](DEPLOY.md) covers preview, Cloudflare and other static hosts.
- [Asset credits](CREDITS.md) and [MIT license](LICENSE) cover the included code, docs and original sample art.
