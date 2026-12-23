# Carousel kit

Turns one `deck.json` file into Instagram carousel slides (1080x1350 PNG), with a preview sheet, a caption file and a zip.

![Example](example/preview.png)

## Use it

You need Python 3.8+ and Google Chrome. There is nothing else to install.

```
python3 carousel.py example/deck.json
```

The slides appear in `example/out/`. For a new post, make a folder with a `logo.png` and a `deck.json`, and run the script on that file.

[PROMPTS.md](PROMPTS.md) has the prompts for finding topics, writing a deck with any AI tool, and reviewing it before posting.

## Use it as a Claude Code skill

```
git clone https://github.com/harsh6768/carousel-kit ~/.claude/skills/instagram-carousel
```

Then ask Claude Code for a carousel on any topic.

## Fonts

Plus Jakarta Sans and JetBrains Mono, both under the SIL Open Font License.
