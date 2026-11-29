# Preview and deploy

The starter is a static site. `public/` is the complete site output. The editor, private images, notes, credentials and development tools belong outside this directory.

## Local preview

Run from the repository root:

```sh
python3 -m http.server 8000 --directory public --bind 127.0.0.1
```

Confirm the site, three project links and their return links load. Test touch and keyboard with your own browser or an agent's browser checks. Python's local server does not interpret Cloudflare `_headers`. Check the actual headers on the Cloudflare preview.

## Cloudflare Workers Static Assets

1. Sign in with your own Cloudflare account using Wrangler. Choose a unique name in `wrangler.jsonc`. Its `assets.directory` is `./public`. The sample has no Worker code or bindings.
2. From the repository root, use the checked-in config to dry-run and then deploy a preview. Use the same locally installed Wrangler version for both. The preview is publicly reachable if its URL is shared. The `_headers` rule excludes workers.dev preview addresses from search.

```sh
npx --yes wrangler login
npx --yes wrangler deploy --dry-run --config wrangler.jsonc
npx --yes wrangler deploy --config wrangler.jsonc
```

3. Open the returned HTTPS URL. Confirm media, index links, direct section links, missing-page status and response headers. Test cache behavior when replacing an asset. Byte-range playback needs specific verification if you add audio or video. Where the static host does not return 206 for media, use its documented range handler or media storage.
4. Use a separately named production Worker with workers.dev and version previews disabled. Add the desired hostname as a Workers **Custom Domain**, confirm its certificate, and verify that HTTP redirects to HTTPS. A single redirect matching only that hostname can preserve the original path and query. Scope rules for a shared domain carefully. Keep credentials in the standard authentication store.
5. Verify the production HTTPS hostname and all entry points again. Save the release commit and Cloudflare deployment version so you can roll back application files without changing DNS. Keep review notes, private reference assets, and key material out of uploads.

The starter’s CSP loads same-origin script, styles and images. Extend it deliberately for any added resource type, iframe or analytics feature and test the result on preview. Confirm same-origin static links and content work after each change.

- [Workers Static Assets](https://developers.cloudflare.com/workers/static-assets/get-started/)
- [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)
- [Static response headers](https://developers.cloudflare.com/workers/static-assets/headers/)
- [Single Redirects](https://developers.cloudflare.com/rules/url-forwarding/single-redirects/)
- [Static asset billing and media ranges](https://developers.cloudflare.com/workers/static-assets/billing-and-limitations/)

## Other static hosts

Publish `public/` as the site root. Preserve relative paths and the `.html` pages. Translate `_headers` into your host’s header configuration if needed. Use its staging URL and review tools to verify media, routes, caching, security headers, HTTPS and rollback. The private reviewer is a local Python process and never belongs in the public deployment.
