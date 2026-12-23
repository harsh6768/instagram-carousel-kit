---
name: instagram-carousel
description: Make an Instagram carousel (1080x1350 slides, caption, zip) on a topic, in a chosen template such as panel, notebook or night. Use when asked for a carousel, slides for Instagram, or a tips post, or to add a carousel template.
argument-hint: "[template] <topic>"
---

# Instagram carousel

Request: $ARGUMENTS

`KIT` below means the folder this file is in.

## Make a carousel

1. Run `python3 KIT/carousel.py templates`. If the first word of the request is a template name, use it and treat the rest as the topic. If not, choose the template whose description fits the topic, and say which one you chose.
2. Ask only for what is missing and cannot be guessed: the topic, and the page name, logo and accent colour if they are not known. The logo is optional.
3. Run `python3 KIT/carousel.py new <post folder> --template <name>`, with a post folder outside KIT.
4. Read `KIT/PROMPTS.md` and follow the rules in Prompt 2 to fill in `deck.json`. `KIT/example/deck.json` is a full example. Check prices, free limits and rules on the web the same day.
5. Run `python3 KIT/carousel.py make <post folder>`. Fix anything it reports.
6. Open `out/preview.png` and review it with Prompt 3. Look at any doubtful slide at full size. Fix and run again until it is clean.
7. Give the person `out/carousel.zip` and `out/preview.png`, and say which facts you could not confirm. Do not post it without their go-ahead.

To show the same post in another design, run `make` again with `--template`. It replaces the `out` folder.

## Add a template

Follow `KIT/TEMPLATES.md`. Test the new template on `KIT/example` and on the starter deck, and look at both previews before you call it done.
