# Build a portfolio with this starter

Use this repository as a working example for the creator's own portfolio. The demo is an investigation board that links to three sample projects. The creator supplies the content and chooses the setting.

## 1. Agree on what visitors should find

Ask for the intended audience, sections or projects, a visual reference or scene idea, and assets the creator wants to publish. A single discipline may need one focused collection. A multidisciplinary portfolio may benefit from individual sections. Ask whether visitors should use a visual scene, a regular index, or both. Decide what one recognizable object or region opens before adding more.

## 2. Set up the workspace

Use `public/` for pages and approved distribution assets. Store original references, working renders, personal notes and licensed source material in a private directory outside `public/`. Put review state in the ignored `private-review/` workspace. Identify which files are authoritative and record the asset source and redistribution permission. Preview locally before publishing.

## 3. Make one complete interaction

The sample composes its artwork and links in `public/index.html` and `public/fieldwork.css`. The project pages live in `public/work/`. Replace the sample name, projects, art and navigation. Use real links with descriptive names, consistent destination paths, keyboard focus and sufficiently large touch targets. If a scene is rendered separately, align the HTML links or native SVG anchors to the same view and coordinate mapping as the scene. Provide an ordinary text index for keyboard, small screens, reduced motion and missing graphics.

Use lighting, a softened background, a subtle local veil or a context-appropriate surface change to indicate pointer hover. Keep visible focus for keyboard users. Preserve readable labels and hit target alignment across layout changes. Try portrait and landscape before locking the framing.

You can use the same workflow with an **ASCII portfolio**. [The upstream ascii.rest skill](https://github.com/bas3line/ascii/tree/main/skills/ascii-rest) is an optional resource for that visual direction. Review upstream usage terms before bringing in any code or art. Keep the project's name, destinations and links readable through HTML, even if the scene draws in text or canvas.

## 4. Compare, pin and revise

Open the local reviewer with the creator’s reference and a same-crop render. Ask the creator to pin the spot they want changed. Each saved pin has a stable number, normalized coordinates and a note. Inspect the render at the marked point, change the source responsible, and compare the same spot again. Preserve previous render revisions. Export and carry pins to the next image pair only when the two renders are aligned. The pin tool supports visual feedback independently from whichever renderer builds the public site.

## 5. Verify the real visitor flow

Produce clean published copies. Bake orientation into pixels before stripping private EXIF/GPS, XMP, comments and editing metadata. Retain required color data and attribution separately when appropriate. Inspect the exported file, including in the browser. Review source provenance and scan the public directory for credentials, originals, saved review data, host configuration and private network details.

Run the exact public output under a local HTTP server at the root and under a path. Use the real scene links, text index, keyboard and touch. Verify return navigation, all destinations and asset requests, narrow portrait, landscape, wider desktop and reduced motion. Exercise video and audio playback and seeking if present. Verify the private reviewer can restore and reject a stale save with disposable notes. Keep the creator’s acceptance to a quick visual check of the final preview.

## 6. Preview and deploy

Ask whether the creator has a preferred host. Cloudflare Workers Static Assets is the default here. Follow [DEPLOY.md](DEPLOY.md), upload only the public output, and verify the preview independently. Use the creator's established host if they prefer it and find the equivalent domain, TLS, preview, headers and rollback settings. Get authorization before making a shareable preview or final deployment available to others. Record the deployed revision and any behavior you could not verify.
