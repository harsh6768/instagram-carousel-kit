# Add your own template

A template is one HTML file in `templates/`. The file name is the template name.

1. Copy the closest one: `cp templates/panel.html templates/mybrand.html`
2. Change the colours, fonts and layout.
3. Test it: `python3 carousel.py make example --template mybrand`
4. Open `example/out/preview.png`.

It now shows up in `python3 carousel.py templates`. To use a file from somewhere else, pass its path: `--template ~/designs/mybrand.html`.

## The parts

The first line is a comment that says what the template looks like and what it is best for. After it come eight parts, each starting with a marker such as `<!-- == cover == -->`.

| Part | What it is | Names you can use |
|---|---|---|
| `css` | All styles | `$fonts` |
| `page` | The frame around every slide | `$css $body $pill $bar $next $number $kind` |
| `cover` | First slide | `$kicker $title $sub $tiles $cols` |
| `tile` | One item on the cover | item names, below |
| `item` | One slide per item | item names, below |
| `end` | Last slide | `$title $sub $rows $note` |
| `row` | One group on the end slide | `$label $note $chips` |
| `chip` | One item in a group | item names, below |

**Item names:** `$i $unit $name $color $color2 $sticker $what $how $best $label_how $label_best $art $length $parity`

**Optional fields in `deck.json`:** `rivet` shows all except `catch`. `shot` works in every template that shows a drawing.

| Field on an item | What it does | If you leave it out |
|---|---|---|
| `shot` | A screenshot in the post folder, used instead of `art`. Use a wide one, about 2:1; the bottom is cropped | `art` is used |
| `points` | Up to 3 ticks of 30 characters | `how` and `best` are the ticks |
| `catch` | Up to 72 characters for the red card in `mvp`. `mvp` shows no drawing, so set `art` to an empty string | `best` is shown |
| `link` | Web address, up to 28 characters | `sticker` is shown |
| `source` | Small note under the frame, up to 36 characters | nothing |
| `scene` | A full `<svg viewBox="0 0 580 520">` drawing beside the text | the deck's mascot, or no drawing |

`cover` and `end` can also have a `scene`, with viewBox `0 0 960 640` and `0 0 560 430`. Templates get these as `$points $ticks $catch $link $source $scene`. `$ticks` is `points`, or just `how`.

**Mascot:** a deck can set `mascot`, `mascot_color` and `mascot_look`. A template that uses `$scene` shows it there. In any other template it is added on top of the slide as `<div class="mascot on-cover">`, or `on-item` and `on-end`. Place it with those classes in your `css`. With no rules it stands at the bottom right of the cover only. Use `body:has(.on-item)` to keep text clear of it.

**In every part:** `$accent $brand $logo $tag $count $total $fonts`

- `$length` is `short` or `long`, so a long name can use a smaller font.
- `$parity` is `odd` or `even`, so layouts can alternate.
- `$bar` is one `<i>` per slide, with the class `on` up to the current one.
- `$kind` is `cover`, `item` or `end`.
- Write `${color}55` when text follows a name directly. Write `$$` for a real dollar sign.

## Templates that use the text in their own way

| Template | How to write for it |
|---|---|
| `redpen` | `kicker` is the wrong belief and is crossed out. `title` is the truth. Each `name` is a wrong idea and is crossed out too |
| `roadsign` | `title` is one short order. `kicker` is a word such as Warning |
| `search` | `title` is the question as people type it. `sticker` is the search on each slide. `kicker` is not shown |
| `receipt` | `sticker` is the price, shown as "you pay with ...". `sub` is the total |
| `roadtrip`, `stack`, `receipt` | No drawings. Set `art` to an empty string |

`examples/` has a finished deck for each of these, and for `headline` and `cutout`.

To continue a picture across slides, or build one up, put `style="--n:$number;--t:$total"` on the body in `page` and use those numbers in your `css`. `roadtrip` and `stack` show how. A template can also have a small script, for example to shrink a long title.

## Before you share it

- Slides are 1080x1350. Test with 3 items and with 8.
- Text must fit at the limits: name 18 characters, sticker 16, what 80, how 72, best 32.
- Drawings are 952x470 and made for a light background. On a dark design, put them on a white card.
- Put new fonts in `fonts/`, with their licence in `fonts/licenses/`. Only add fonts that allow sharing.
