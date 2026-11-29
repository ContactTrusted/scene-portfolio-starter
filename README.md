**Point your agent to [AGENTS.md](AGENTS.md) to build your own interactive portfolio.**

If you’re new to building websites, paste this into Codex, Claude Code, or your coding agent of choice.

```text
Help me build an interactive portfolio. Follow the guide at
https://github.com/ContactTrusted/scene-portfolio-starter/blob/main/AGENTS.md
and get the project files if needed. Ask me what I want to show, who it’s for, and
what scene or reference I have in mind. Build a local preview with my
work, test it on desktop and phone layouts, and show me how to leave
feedback on specific parts of the scene. Pause before publishing.
```

# Scene Portfolio Starter

Make the entrance to your portfolio a scene visitors can explore. A jacket on a coat rack might open a fashion project. A tape on a mixing desk might open a film. Pick a setting that feels like your work, then give the objects a reason to be there.

## The starter is an investigation board

![Fieldwork, the starter demo, with a map, coastal print, and signal chart pinned to a corkboard](docs/images/fieldwork-starter.jpg)

**Fieldwork** is the example included here. Click the map, coastal print, or signal chart to open its project. The text links below the board offer the same paths on smaller screens. Use the board as a starting point for the interaction and replace the setting, art, and projects with your own.

## How I built the Tokyo alley

My portfolio started with a photograph of a street in Golden Gai. I wanted visitors to look around, pick a sign that caught their eye, and see where it led, just as they would in the alley. [Explore the live portfolio](https://portfolio.huko.me/)

| Original reference | V1 · First modeled render | Final · Interactive portfolio |
| :---: | :---: | :---: |
| [![Photograph of the neon-lit Golden Gai alley](docs/images/tokyo-reference.jpg)](docs/images/tokyo-reference.jpg) | [![V1 alley render with simplified surfaces, pavement and rack](docs/images/tokyo-v1.jpg)](docs/images/tokyo-v1.jpg) | [![Final alley render with portfolio signs, the wire rack and lit storefronts](docs/images/tokyo-final.jpg)](docs/images/tokyo-final.jpg) |

V1 had the right framing and most of the signs, but it still felt like a PS2 game. The pavement looked too smooth and the wire rack read as a solid block. I kept the camera fixed and worked those details one at a time until the street felt convincing. Then I turned the signs and rack into ways to navigate the site.

### Give your agent a point to work from

[![The photo and an intermediate render side by side, with matching pins on the rack and pavement and notes about both](docs/images/coordinate-review.jpg)](docs/images/coordinate-review.jpg)

I pinned the rack and asked for a clearer wire frame and clip lamp. Another pin marked where I wanted to compare the pavement grain and wet reflections. When a new render came back, I went straight to the same spots to check the result.

The starter includes a small **scene reviewer** for this part of the workflow. It opens two aligned images side by side, puts the same numbered pin on both, and saves the note locally. Your agent can use the coordinates and the note to find the change you meant.

## Run it yourself

| I want to… | Where to start |
| --- | --- |
| Ask an agent to customize the starter | [AGENTS.md](AGENTS.md) |
| Try the investigation board | Run the preview command below and click a paper. |
| Compare my own reference and render | Run the scene reviewer command below, then open the URL it prints. |
| Make an ASCII scene | See the optional [ascii.rest skill](https://github.com/bas3line/ascii/tree/main/skills/ascii-rest). |
| Put my portfolio online | [Deploy to Cloudflare or another static host](DEPLOY.md). |

**Preview the board** with Python 3, then visit [localhost:8000](http://127.0.0.1:8000).

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

**Open the private scene reviewer** on macOS, Linux, or Windows via WSL. Run it without arguments to compare the two sample map renders.

```sh
python3 review.py --reference path/to/reference.png --candidate path/to/render.webp
```

Use images with the same framing. Click a detail, type a note, and wait for **Saved to workspace**. Download your notes if you want to carry them to an aligned revision. The reviewer saves to `private-review/`. Ctrl+C stops either local service.

[MIT license](LICENSE) · [Asset credits and case-study image rights](CREDITS.md)
