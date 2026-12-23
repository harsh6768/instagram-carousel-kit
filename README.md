# Instagram carousel

Write one `deck.json`, pick a template, and get Instagram slides (1080x1350 PNG) with a preview sheet, a caption file and a zip.

You need Python 3.8+ and Google Chrome. There is nothing else to install.

**[Try the picker in your browser](https://harsh6768.github.io/instagram-carousel-kit/)**: choose a style, a mascot and a colour, type your topic, and copy the command.

[![The picker page: a sample cover with a green frog, the command to copy, and the slide styles to choose from](docs/picker.webp)](https://harsh6768.github.io/instagram-carousel-kit/)

## Example post

![Five slides about websites to get hired by a startup](docs/startup-jobs.webp)

A prompt like this makes a post like the one above. It works in Claude Code, Cursor and GitHub Copilot, and [other AI tools](#use-it-in-your-ai-tool) use almost the same words:

```
/instagram-carousel rivet 3 websites to get hired by a startup, with the frog in 2d
```

You can say more about what you want, too:

```
/instagram-carousel rivet 3 websites to get hired by a startup, with the frog in 2d.
It is for developers looking for their first startup job. For each site, show a real
screenshot and 3 short points, and check every number on the site today.
End with 3 tips to follow before you apply.
```

The finished deck is in [`examples/startup-jobs`](examples/startup-jobs). Make it yourself with `python3 carousel.py make examples/startup-jobs`. Its facts were checked on 23 December 2026, so check them again before you use them.

## Commands

| Command | What it does |
|---|---|
| `python3 carousel.py templates` | Lists the designs |
| `python3 carousel.py new my-post --template notebook` | Starts a post in the folder `my-post` |
| `python3 carousel.py make my-post` | Makes the slides in `my-post/out/` |
| `python3 carousel.py make my-post --template night` | Makes the same post in another design |
| `python3 carousel.py pick` | Opens a page to choose the style, mascot, colour and look |
| `python3 carousel.py mascots` | Lists the mascots and their colours |
| `python3 carousel.py make my-post --mascot frog --mascot-color pink --mascot-look 3d` | Adds a mascot, in the colour and look you choose |

Every template uses the same `deck.json`, so you can switch design without rewriting anything.

## Templates

**panel**: bold colour panel on white. Best for tools, lists and comparisons.

![panel](docs/panel.png)

**notebook**: hand-drawn, with sticky notes. Best for checklists, roadmaps and advice.

![notebook](docs/notebook.png)

**night**: dark blueprint grid with glowing colour. Best for AI, code and system topics.

![night](docs/night.png)

**rivet**: white page with a serif title, handwritten points and a big framed screenshot. It has room for a large mascot. Best for "3 websites to..." lists. It loads the Newsreader font from Google Fonts, so make it while online.

![rivet](docs/rivet.png)

**mvp**: cream page with chunky cards for what you get and the catch. Best for free tools, stacks and honest comparisons. It loads its fonts from Google Fonts, so make it while online.

![mvp](docs/mvp.png)

**loud**: one bold colour per slide with huge type. Best for short, punchy lists and strong opinions.

![loud](docs/loud.png)

**chat**: a friendly message thread. Best for questions, advice and beginner topics.

![chat](docs/chat.png)

**retro**: old computer windows on a soft desktop. Best for tools, apps and builder posts.

![retro](docs/retro.png)

## Mascots

There are 13 robot animals. Each comes in its own colours (`classic`) or in lilac, white, pink, blue, mint, peach, yellow or navy. Each one also has two looks: `2d`, a flat drawing, and `3d`, a soft toy. Any mix works with any template. A mascot is optional: with none set, every template lays the slide out without one.

![The 13 mascots in 2D, in every colour](docs/mascots.png)

![The 13 mascots in 3D, in every colour](docs/mascots-3d.png)

To choose by looking, run `python3 carousel.py pick`. It opens a page on your computer where you click a style, a mascot, a colour and 2D or 3D, then copy the command. It shows a sample cover as you choose. The same page is [online](https://harsh6768.github.io/instagram-carousel-kit/).

You can also set it in `deck.json`, or with `--mascot`, `--mascot-color` and `--mascot-look`:

```json
"mascot": "frog",
"mascot_color": "pink",
"mascot_look": "3d"
```

To leave it out, remove `mascot` from the deck, set it to `"none"`, or run `make` with `--mascot none`, which also leaves out any other drawing beside the text.

## Your own template

To add your own, copy one file in `templates/` and change it. See [TEMPLATES.md](TEMPLATES.md).

## Use it in your AI tool

Install it once. For Claude Code:

```
git clone https://github.com/harsh6768/instagram-carousel-kit ~/.claude/skills/instagram-carousel
```

For Cursor, GitHub Copilot, Codex, Gemini CLI, Windsurf (now Devin Desktop) and OpenCode, which all read the same folder:

```
git clone https://github.com/harsh6768/instagram-carousel-kit ~/.agents/skills/instagram-carousel
```

Then start a new chat in agent mode and ask for a post:

| Tool | What to type |
|---|---|
| Claude Code, Cursor, GitHub Copilot, Windsurf | `/instagram-carousel rivet 3 websites to sell your app` |
| Codex | `$instagram-carousel rivet 3 websites to sell your app` |
| Gemini CLI, OpenCode | `Use the instagram-carousel skill: rivet 3 websites to sell your app` |
| Another tool that can run commands | `Read ~/.agents/skills/instagram-carousel/SKILL.md and follow it: rivet 3 websites to sell your app` |

If the tool asks to run Python or Chrome, allow it. That is how the slides are drawn. The folders and commands come from each tool's own guide, checked on 23 December 2026.

More examples:

```
/instagram-carousel notebook 7 checks before you launch
/instagram-carousel night how RAG works
/instagram-carousel rivet 3 websites to sell your app
/instagram-carousel mvp free tools to build your first app
/instagram-carousel 5 free tools for solo founders
/instagram-carousel retro 5 free tools for solo founders, with the pink bunny in 3d
/instagram-carousel rivet 3 websites to sell your app, no mascot
```

The first word picks the template. You can also name a mascot, a colour, and 2d or 3d. Posts have no mascot unless you ask for one. Leave the template out and the AI chooses one that fits.

## Use it with a chat app

A chat app that cannot run commands on your computer can write the text, and you make the slides with one command. [PROMPTS.md](PROMPTS.md) has prompts for finding topics, writing `deck.json`, and reviewing the slides.

## Licence

The code and templates are under the [MIT licence](LICENSE). The fonts are under the SIL Open Font License, in `fonts/licenses/`. The Behind the Tap name and logo in `example/` belong to their owner and are not covered: use your own. The website screenshots in `examples/` belong to the websites they show.
