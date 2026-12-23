---
name: instagram-carousel
description: Make an Instagram carousel (1080x1350 slides, caption, zip) on a topic, in a chosen template such as panel, notebook, night, rivet, mvp, loud, chat, retro, or one with a hook cover: redpen, headline, roadsign, search, roadtrip, stack, cutout, receipt. Can add a robot animal mascot (frog, penguin, bunny and 10 more) in 9 colours, in 2D or 3D. Use when asked for a carousel, slides for Instagram, or a tips post, or to add a carousel template.
argument-hint: "[template] <topic>"
---

# Instagram carousel

Request: $ARGUMENTS

If the line above is empty or shows only a name with a dollar sign, take the request from the person's message.

`KIT` below means the folder this file is in. Any AI tool that can run commands and read files can follow these steps.

`make` opens Google Chrome in the background to draw the slides. If your tool blocks that or the internet, ask the person to allow the command, and do not draw the slides another way. If `python3` is not found, use `python` or `py`.

## Make a carousel

1. Run `python3 KIT/carousel.py templates`. If the first word of the request is a template name, use it and treat the rest as the topic. If not, choose the template whose description fits the topic, and say which one you chose.
2. A mascot is optional, with every template. Add one only if the person asks for a mascot or character. If they do not, make the post without one, and say in one line that they can add one. If they ask for one, use the mascot, colour and look (`2d` or `3d`) they name, in any order ("pink bunny in 3d"). The look is `2d` unless they ask for 3D. If they do not say which mascot, pick one that fits and say so. If they want to see the choices, run `python3 KIT/carousel.py pick`, which opens a page where they click a style, mascot, colour and look and copy the command. `python3 KIT/carousel.py mascots` lists the names. Avoid a mascot colour close to the page background, such as navy on `night`.
3. Ask only for what is missing and cannot be guessed: the topic, and the page name, logo and accent colour if they are not known. The logo is optional.
4. Run `python3 KIT/carousel.py new <post folder> --template <name> --mascot <animal> --mascot-color <colour> --mascot-look <2d or 3d>`, with a post folder outside KIT. Leave out the three mascot options for a post without one.
5. Read `KIT/PROMPTS.md` and follow the rules in Prompt 2 to fill in `deck.json`. `KIT/example/deck.json` is a full example, and `KIT/examples/startup-jobs/deck.json` is one for `rivet` with a mascot and screenshots. If `KIT/examples/<template>/deck.json` exists, read it first: it shows how to write the text for that design (`redpen`, `headline`, `roadsign`, `search`, `roadtrip`, `stack`, `cutout`, `receipt`). Copy how it is written, not its topic or claims. Check prices, free limits and rules on the web the same day. For the `rivet` template, also use the optional fields in `KIT/TEMPLATES.md`, with a real screenshot of each site.
6. Run `python3 KIT/carousel.py make <post folder>`. Fix anything it reports.
7. Open `out/preview.png` and review it with Prompt 3. Look at any doubtful slide at full size. Fix and run again until it is clean.
8. Give the person `out/carousel.zip` and `out/preview.png`, and say which facts you could not confirm. Do not post it without their go-ahead.

To show the same post in another design, run `make` again with `--template`. Use `--mascot`, `--mascot-color` and `--mascot-look` to change the character, or `--mascot none` to take it out. It replaces the `out` folder.

## Add a template

Follow `KIT/TEMPLATES.md`. Test the new template on `KIT/example` and on the starter deck, and look at both previews before you call it done.
