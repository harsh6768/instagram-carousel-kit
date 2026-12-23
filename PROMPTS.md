# Carousel prompts and setup

How the Behind the Tap carousels are made, ready to reuse for another page or in another AI tool.

The method: an AI writes the content and simple drawings as one JSON file, and a small script turns that into 1080x1350 PNG slides. No image generator is involved, so text is always sharp and spelled correctly, and changing one word takes seconds.

These prompts are a cleaned-up version of how the work was done over several rounds of feedback, not a word-for-word chat log.

## Setup

1. Install Google Chrome and Python 3.8 or newer. There is nothing else to install.
2. Run `python3 carousel.py example/deck.json`. The slides, `preview.png`, `caption.txt` and `carousel.zip` appear in `example/out/`.
3. For a new post, make a folder, put your `logo.png` in it, and save the AI's answer there as `deck.json`. Run the script on that file.

To change the brand, edit `brand` in the JSON (name, logo, accent colour). To change fonts, replace the files in `fonts/` and the names at the top of the CSS in `carousel.py`.

## Prompt 1: find topics

```
You plan Instagram carousels for [PAGE NAME]. The audience is [AUDIENCE, for example: solo founders and developers in India].
Topics allowed: [for example: growth, AI tools, marketing]. Topics not allowed: [LIST].

Give me 15 carousel ideas in a table with:
- the cover line, under 8 words, with a number or a clear promise
- what each slide shows
- whether it contains prices, limits or rules that must be checked on the day

Every idea must be something a reader would save. No vague advice.
```

## Prompt 2: make the deck (the main one)

Paste this together with `example/deck.json`, so the AI can copy the format.

```
Make an Instagram carousel for [PAGE NAME] about: [TOPIC].
Audience: [AUDIENCE].
Return one JSON file in exactly the same format as the example deck.json I attached. Return only the JSON.

CONTENT
- 3 to 8 items. The script adds a cover and an end slide.
- One idea per slide. Simple English, short sentences, no jargon without a plain explanation.
- Character limits: name 18, sticker 16, what 80, how 72, best 32.
- "what" says what it is. "how" is one action the reader can take. "best" says who it suits.
- Set "unit" (Place, Step, Tool) and "labels" (the two card headings) to fit the topic.
- The cover title is 2 or 3 short lines split with <br>, with the key word inside <em>.
- The end slide groups the items into a plan worth saving, not a repeat of the list. Use at most 3 rows.
- No item may appear twice.

FACTS
- Search the web today for every price, free limit and rule, and tell me which you could not confirm.
- Never write "I tried" or "I use" unless I told you I did.
- Do not invent user numbers, quotes or results. Numbers inside drawings are only examples.

ART (the "art" field)
- Every item needs its own drawing that explains the idea: a screen, a chart, a calendar, a before and after. Never a plain icon, and never the same layout twice in a row.
- Write SVG shapes only, without the <svg> tag. The canvas is 952 wide and 470 high.
- Keep everything between x 50 and 900, y 30 and 440. Leave the bottom right corner (x over 600, y over 370) free, because a sticker sits there.
- Flat style: white shapes, 5 or 6 px outlines, rounded corners, 3 to 6 big elements.
- Use text of 26 px or larger, with font-family "Plus Jakarta Sans" and weight 800. Use "JetBrains Mono" for code.
- Colours: ink #0F172A, blue #2F6BFF on #E8EFFF, green #12A150 on #F3FBF6, orange #F97316 on #FFF3E6, red #E5484D, grey #B8C2D6.
- Use plain labels instead of real company logos.

COLOUR
- Give each item its own "color" and a lighter "color2". Both must be dark enough for white text. Neighbouring slides must look different.

CAPTION
- First line is a hook. Then the numbered list, one line each. Then one question, a reason to save it, a follow line, and 8 to 12 hashtags.
```

## Prompt 3: review before posting

Attach `preview.png` and `caption.txt`.

```
Review this carousel as a strict editor. Check every slide for:
1. text that is cut off, overlapping or too small to read on a phone
2. the same item or the same drawing appearing twice
3. slides in the wrong order, or page numbers that do not match
4. empty space, or a slide that looks unfinished
5. claims that need a source, and prices or limits that may be out of date
6. a caption that does not match the slides
List each problem with its slide number and the exact fix. Then give me the corrected JSON.
```

## Design rules that came from feedback

| What went wrong | Rule now |
|---|---|
| Text-only slides looked the same and AI-generated | A different drawing on every slide, little text |
| Thin grey diagrams on white looked weak | A bold colour panel per slide, with the drawing on a tilted white card |
| The bottom third was empty | Two cards at the bottom: what to do, and who it suits |
| A tool seemed to appear twice | Check for duplicates, and send one zip instead of loose slides |
| One site had stopped being free | Check prices and rules on the day of posting |

## Look at a glance

- Size 1080x1350, white background with a light dot grid, 64 px margins
- Plus Jakarta Sans for everything, JetBrains Mono for code
- Accent blue #2F6BFF, ink #0F172A, grey text #5B657A, yellow sticker #FFD43B
- Order: cover with coloured tiles, one slide per item, then a plan on the end slide
- A progress bar and "Swipe" on every slide, and "Follow [page]" on the last one

## Other look: hand-drawn notebook

The script does not include this one. To get it, ask the AI to restyle the CSS in `carousel.py` with this:

```
Change the look to a hand-drawn notebook, keeping the same JSON format:
cream grid paper (#FBF7EC), fonts Kalam, Patrick Hand and Caveat, a yellow highlighter behind key words,
taped sticky notes, and slightly wobbly outlines made with an SVG feTurbulence and feDisplacementMap filter.
Alternate the drawing between the top and the bottom of the slide.
```

It suits checklists, roadmaps and advice. The colour panel look suits tools and lists.

## Fonts

Plus Jakarta Sans and JetBrains Mono are free under the SIL Open Font License, including for commercial use.
