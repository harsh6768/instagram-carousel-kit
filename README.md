# Instagram carousel

Write one `deck.json`, pick a template, and get Instagram slides (1080x1350 PNG) with a preview sheet, a caption file and a zip.

You need Python 3.8+ and Google Chrome. There is nothing else to install.

## Commands

| Command | What it does |
|---|---|
| `python3 carousel.py templates` | Lists the designs |
| `python3 carousel.py new my-post --template notebook` | Starts a post in the folder `my-post` |
| `python3 carousel.py make my-post` | Makes the slides in `my-post/out/` |
| `python3 carousel.py make my-post --template night` | Makes the same post in another design |

Every template uses the same `deck.json`, so you can switch design without rewriting anything.

## Templates

**panel**: bold colour panel on white. Best for tools, lists and comparisons.

![panel](docs/panel.png)

**notebook**: hand-drawn, with sticky notes. Best for checklists, roadmaps and advice.

![notebook](docs/notebook.png)

**night**: dark blueprint grid with glowing colour. Best for AI, code and system topics.

![night](docs/night.png)

To add your own, copy one file in `templates/` and change it. See [TEMPLATES.md](TEMPLATES.md).

## Use it in Claude Code

Install it once:

```
git clone https://github.com/harsh6768/instagram-carousel-kit ~/.claude/skills/instagram-carousel
```

Then type a command:

```
/instagram-carousel notebook 7 checks before you launch
/instagram-carousel night how RAG works
/instagram-carousel 5 free tools for solo founders
```

The first word picks the template. Leave it out and Claude chooses one that fits.

## Use it with another AI tool

[PROMPTS.md](PROMPTS.md) has prompts for finding topics, writing `deck.json`, and reviewing the slides.

## Licence

The code and templates are under the [MIT licence](LICENSE). The fonts are under the SIL Open Font License, in `fonts/licenses/`. The Behind the Tap name and logo in `example/` belong to their owner and are not covered: use your own.
