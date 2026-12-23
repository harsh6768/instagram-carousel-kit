---
name: instagram-carousel
description: Make an Instagram carousel (1080x1350 slides, caption, zip) on a topic, in the bold colour panel style. Use when asked for a carousel, slides for Instagram, or a tips post.
---

# Instagram carousel

1. Ask only for what is missing and cannot be guessed: the topic, and the page name, logo and accent colour if they are not known.
2. Read `PROMPTS.md` in this folder. Follow the rules in Prompt 2 for content, facts, art, colour and caption.
3. Read `example/deck.json` for the format. Check prices, free limits and rules on the web the same day.
4. Make a new folder for the post outside this skill, with `deck.json` and the logo in it.
5. Run `python3 <this folder>/carousel.py <post folder>/deck.json`. Fix anything it reports.
6. Open `out/preview.png` and review it with Prompt 3. Look at any doubtful slide at full size. Fix and run again until it is clean.
7. Give the person `out/carousel.zip` and `out/preview.png`, and say which facts you could not confirm. Do not post it yourself without their go-ahead.
