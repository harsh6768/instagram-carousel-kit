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

**In every part:** `$accent $brand $logo $tag $count $total $fonts`

- `$length` is `short` or `long`, so a long name can use a smaller font.
- `$parity` is `odd` or `even`, so layouts can alternate.
- `$bar` is one `<i>` per slide, with the class `on` up to the current one.
- `$kind` is `cover`, `item` or `end`.
- Write `${color}55` when text follows a name directly. Write `$$` for a real dollar sign.

## Before you share it

- Slides are 1080x1350. Test with 3 items and with 8.
- Text must fit at the limits: name 18 characters, sticker 16, what 80, how 72, best 32.
- Drawings are 952x470 and made for a light background. On a dark design, put them on a white card.
- Put new fonts in `fonts/`, with their licence in `fonts/licenses/`. Only add fonts that allow sharing.
