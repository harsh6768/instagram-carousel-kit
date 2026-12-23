#!/usr/bin/env python3
"""Make Instagram carousel slides (1080x1350 PNG) from a deck.json file.

    python3 carousel.py templates                       list the designs
    python3 carousel.py new my-post --template notebook start a post
    python3 carousel.py make my-post                    make the slides
    python3 carousel.py make my-post --template night   try another design
    python3 carousel.py mascots                         list the mascots and colours
    python3 carousel.py pick                            choose a style, mascot and colour on a page
    python3 carousel.py pick --site my-site             save that page as a website, for GitHub Pages
    python3 carousel.py make my-post --mascot frog --mascot-color pink --mascot-look 3d
    python3 carousel.py make my-post --mascot none      the same post with no character

Slides, preview.png, caption.txt and carousel.zip go to my-post/out/.
Needs Python 3.8+ and Google Chrome. No packages to install.
If Chrome is not found, set CHROME=/path/to/chrome.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile, webbrowser, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from string import Template

import mascots

HERE = Path(__file__).resolve().parent
W, H = 1080, 1350
DEFAULT = "panel"

# Character limits that keep text inside its box. Every template must fit them.
LIMITS = {"name": 18, "sticker": 16, "what": 80, "how": 72, "best": 32}

# Optional item fields. Only some templates show them. See TEMPLATES.md.
EXTRA_LIMITS = {"link": 28, "source": 36, "catch": 72}
POINT_LIMIT = 30

# The parts a template file must have. See TEMPLATES.md.
PARTS = ["css", "page", "cover", "tile", "item", "end", "row", "chip"]


def load_template(name):
    """Read a template by name, or by path if it ends in .html."""
    path = Path(name) if name.endswith(".html") else HERE / "templates" / f"{name}.html"
    if not path.is_file():
        sys.exit(f'No template "{name}". Choose from: {", ".join(template_names())}')
    chunks = re.split(r"<!-- == (\w+) == -->\n?", path.read_text(encoding="utf-8"))
    about = re.search(r"<!--\s*(.+?)\s*-->", chunks[0], re.S)
    parts = dict(zip(chunks[1::2], chunks[2::2]))
    missing = [p for p in PARTS if p not in parts]
    if missing:
        sys.exit(f"{path.name} is missing these parts: {', '.join(missing)}")
    return {"about": about.group(1) if about else "", **{p: Template(parts[p]) for p in PARTS}}


def template_names():
    return sorted(p.stem for p in (HERE / "templates").glob("*.html"))


def esc(s):
    """Escape text but keep the few tags a deck may use."""
    return re.sub(r"&lt;(/?em|br)&gt;", r"<\1>", html.escape(str(s), quote=False))


def find_chrome():
    options = [
        os.environ.get("CHROME"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome"),
    ]
    for c in options:
        if c and Path(c).exists():
            return c
    sys.exit("Google Chrome not found. Install it, or set CHROME=/path/to/chrome.")


def shoot(chrome, markup, png, w=W, h=H):
    """Draw a page as a PNG. Chrome sometimes hangs, or saves the picture before every part is drawn,
    so draw it until two pictures in a row are the same."""
    last = None
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page = Path(tmp) / "slide.html"
        page.write_text(markup, encoding="utf-8")
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
               "--force-device-scale-factor=1", "--allow-file-access-from-files",
               f"--user-data-dir={tmp}/profile", f"--window-size={w},{h}",
               "--run-all-compositor-stages-before-draw", "--virtual-time-budget=3000", f"--screenshot={png}", page.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")  # Chrome refuses to run as root otherwise
        for _ in range(8):
            Path(png).unlink(missing_ok=True)
            try:
                subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)
            except subprocess.TimeoutExpired:
                shutil.rmtree(f"{tmp}/profile", ignore_errors=True)
                continue
            drawn = Path(png).read_bytes() if Path(png).exists() else None
            if drawn and drawn == last:
                return
            last = drawn or last
    raise RuntimeError(f"Chrome could not draw {png} the same way twice. Run the command again.")


# Used when a template does not place the mascot itself.
MASCOT_CSS = (":where(.mascot){position:absolute;right:56px;bottom:110px;width:300px}"
              ":where(.on-item,.on-end){display:none}.mascot svg{display:block;width:100%;height:auto;overflow:visible}")


def chosen(deck):
    """The mascot this deck asks for, or None. A mascot is optional."""
    return None if deck.get("mascot") in (None, "", "none") else deck["mascot"]


def check(deck, folder):
    problems = []
    if chosen(deck) and chosen(deck) not in mascots.NAMES:
        problems.append(f'no mascot "{deck["mascot"]}". Choose from: {", ".join(["none", *mascots.NAMES])}')
    if deck.get("mascot_color", mascots.CLASSIC) not in [mascots.CLASSIC, *mascots.COLOURS]:
        problems.append(f'no mascot colour "{deck["mascot_color"]}". Choose from: {", ".join([mascots.CLASSIC, *mascots.COLOURS])}')
    if deck.get("mascot_look", "2d") not in mascots.LOOKS:
        problems.append(f'no mascot look "{deck["mascot_look"]}". Choose from: {", ".join(mascots.LOOKS)}')
    if not problems and chosen(deck) and deck.get("mascot_look") == "3d":
        art = mascots.picture(deck["mascot"], deck.get("mascot_color", mascots.CLASSIC))
        if not art.is_file():
            problems.append(f"the 3D picture mascots3d/{art.name} is missing")
    if not 3 <= len(deck["items"]) <= 8:
        problems.append("use 3 to 8 items (the cover and the end slide are added for you)")
    names = [i["name"] for i in deck["items"]]
    if len(set(names)) != len(names):
        problems.append("two items have the same name")
    for item in deck["items"]:
        for field, limit in LIMITS.items():
            if len(item[field]) > limit:
                problems.append(f'{item["name"]}: "{field}" is {len(item[field])} characters, limit {limit}')
        for field, limit in EXTRA_LIMITS.items():
            if len(item.get(field, "")) > limit:
                problems.append(f'{item["name"]}: "{field}" is {len(item[field])} characters, limit {limit}')
        points = item.get("points", [])
        if len(points) > 3 or any(len(p) > POINT_LIMIT for p in points):
            problems.append(f'{item["name"]}: "points" takes up to 3 lines of {POINT_LIMIT} characters')
        if item.get("shot") and not (folder / item["shot"]).is_file():
            problems.append(f'{item["name"]}: screenshot {item["shot"]} is not in the post folder')
        if "shot" not in item and "art" not in item:
            problems.append(f'{item["name"]}: needs "art" or "shot"')
        if "<svg" in item.get("art", ""):
            problems.append(f'{item["name"]}: "art" must be the shapes only, without the <svg> tag')
    for row in deck["end"]["rows"]:
        for n in row["items"]:
            if not 1 <= n <= len(names):
                problems.append(f'end row "{row["label"]}" points to item {n}, which does not exist')
    return problems


def build(deck, folder, template):
    """Return (name, html) for every slide."""
    brand, items = deck["brand"], deck["items"]
    total = len(items) + 2
    logo = brand.get("logo")
    labels = deck.get("labels", ["HOW TO DO IT", "BEST FOR"])
    who, colour = chosen(deck), deck.get("mascot_color", mascots.CLASSIC)
    look = deck.get("mascot_look", "2d")
    has_scene = "scene" in template["item"].template  # these templates have a place for a drawing already

    def scene(part, box):
        """The drawing from the deck, or the mascot, or nothing."""
        return part.get("scene") or (mascots.svg(who, colour, box=box, look=look) if who and has_scene else "")

    common = {
        "accent": brand["accent"],
        "brand": esc(brand["name"]),
        "logo": f'<img src="{(folder / logo).resolve().as_uri()}">' if logo else "",
        "fonts": (HERE / "fonts").as_uri(),
        "tag": esc(deck["tag"]),
        "count": len(items),
        "total": total,
    }

    def art(item):
        """The drawing, or the screenshot if the item has one."""
        if not item.get("shot"):
            return item["art"]
        src = (folder / item["shot"]).resolve().as_uri()
        return f'<image href="{src}" width="952" height="470" preserveAspectRatio="xMidYMin slice"/>'

    def fill(part, **values):
        try:
            return template[part].substitute(common, **values)
        except (KeyError, ValueError) as e:
            sys.exit(f'Template part "{part}": problem with {e}. TEMPLATES.md lists the names you can use.')

    def slide(number, kind, body, pill):
        bar = "".join(f'<i class="{"on" if j <= number else ""}"></i>' for j in range(1, total + 1))
        last = "Follow <b>%s</b>" % common["brand"] if number == total else "Swipe <b>&rarr;</b>"
        css = fill("css")
        if who and not has_scene:
            css += MASCOT_CSS  # after the template's own, so its @import lines stay first
            body += f'<div class="mascot on-{kind}">{mascots.svg(who, colour, ground=False, look=look)}</div>'
        return fill("page", css=css, body=body, kind=kind, pill=pill, bar=bar, next=last, number=number)

    facts = [{
        "i": i,
        "unit": esc(deck["unit"]),
        "name": esc(it["name"]),
        "color": it["color"],
        "color2": it["color2"],
        "sticker": esc(it["sticker"]),
        "what": esc(it["what"]),
        "how": esc(it["how"]),
        "best": esc(it["best"]),
        "label_how": esc(labels[0]),
        "label_best": esc(labels[1]),
        "art": f'<svg viewBox="0 0 952 470">{art(it)}</svg>',
        "points": "".join(f"<li>{esc(p)}</li>" for p in it.get("points") or [it["how"], it["best"]]),
        "ticks": "".join(f"<li>{esc(p)}</li>" for p in it.get("points") or [it["how"]]),
        "catch": esc(it.get("catch", it["best"])),
        "link": esc(it.get("link", it["sticker"])),
        "source": esc(it.get("source", "")),
        "scene": scene(it, "-40 0 720 645"),
        "length": "short" if len(it["name"]) < 15 else "long",
        "parity": "odd" if i % 2 else "even",
    } for i, it in enumerate(items, 1)]

    cover = {k: esc(deck["cover"][k]) for k in ("kicker", "title", "sub")}
    cover["scene"] = scene(deck["cover"], "-160 0 960 640")
    cols = {3: 3, 4: 2, 5: 3, 6: 3}.get(len(items), 4)
    tiles = "".join(fill("tile", **f) for f in facts)
    slides = [("cover", slide(1, "cover", fill("cover", tiles=tiles, cols=cols, **cover), common["tag"]))]

    for f in facts:
        pill = f'{esc(deck["unit"])} {f["i"]} of {len(items)}'
        slides.append((items[f["i"] - 1]["name"], slide(f["i"] + 1, "item", fill("item", **f), pill)))

    rows = "".join(
        fill("row", label=esc(r["label"]), note=esc(r["note"]), chips="".join(fill("chip", **facts[n - 1]) for n in r["items"]))
        for r in deck["end"]["rows"])
    end = {k: esc(deck["end"][k]) for k in ("title", "sub", "note")}
    end["scene"] = scene(deck["end"], "-100 0 840 645")
    slides.append(("end", slide(total, "end", fill("end", rows=rows, **end), common["tag"])))
    return slides


def cmd_templates(args):
    for name in template_names():
        print(f"{name:12}{load_template(name)['about']}")


def cmd_mascots(args):
    print("Mascots: " + ", ".join(["none", *mascots.NAMES]))
    print("Colours: " + ", ".join([mascots.CLASSIC, *mascots.COLOURS]))
    print("Looks:   " + ", ".join(mascots.LOOKS))


def cmd_pick(args):
    """Open a page to choose a style and a mascot by looking at them. It gives the command to copy."""
    colours, page = [mascots.CLASSIC, *mascots.COLOURS], HERE / "picker"
    pictures, posts = "../mascots3d", "../docs"
    examples = {p.parent.name: p.parent.name for p in (HERE / "examples").glob("*/deck.json") if p.parent.name in template_names()}
    examples["rivet"] = "startup-jobs"  # one full post per style, for the styles that have one
    if args.site:
        page = Path(args.site).resolve()
        shutil.copytree(HERE / "picker", page, dirs_exist_ok=True)
        shutil.copytree(HERE / "mascots3d", page / "mascots3d", dirs_exist_ok=True)
        (page / "posts").mkdir(exist_ok=True)
        for name in examples.values():
            shutil.copy(HERE / "docs" / f"{name}.webp", page / "posts")
        shutil.copy(HERE / "docs" / "startup-jobs.webp", page)  # the old address, for saved links
        (page / ".nojekyll").touch()  # so GitHub Pages serves the files as they are
        pictures, posts = "mascots3d", "posts"
    data = {
        "pictures": pictures,
        "posts": posts,
        "examples": examples,
        "templates": template_names(),
        "covers": [f.stem for f in (page / "covers").glob("*.webp")],
        "places": json.loads((page / "covers" / "places.json").read_text(encoding="utf-8")),  # mascot left, top and width in %
        "mascots": mascots.NAMES,
        "colours": colours,
        "flat": {f"{n}-{c}": mascots.svg(n, c, ground=False) for n in mascots.NAMES for c in colours},
    }
    if args.site:  # separate files, so a visitor downloads only the mascots on screen
        (page / "mascots2d").mkdir(exist_ok=True)
        for name, svg in data["flat"].items():
            (page / "mascots2d" / f"{name}.svg").write_text(svg, encoding="utf-8")
        data["flat"] = "mascots2d"
    (page / "data.js").write_text("window.DATA = " + json.dumps(data), encoding="utf-8")
    url = (page / "index.html").as_uri()
    if args.site:
        print(f"The website is in {page}")
        return
    if not args.no_open:
        webbrowser.open(url)
    print(f"Choose on this page, then copy the command it shows:\n{url}")


def cmd_new(args):
    folder = Path(args.folder)
    if (folder / "deck.json").exists():
        sys.exit(f"{folder / 'deck.json'} already exists")
    load_template(args.template)
    folder.mkdir(parents=True, exist_ok=True)
    deck = json.loads((HERE / "starter" / "deck.json").read_text(encoding="utf-8"))
    deck["template"] = args.template
    if args.mascot and args.mascot != "none":
        deck["mascot"], deck["mascot_color"] = args.mascot, args.mascot_color or mascots.CLASSIC
        deck["mascot_look"] = args.mascot_look or "2d"
    (folder / "deck.json").write_text(json.dumps(deck, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Edit {folder / 'deck.json'}, then run: python3 {sys.argv[0]} make {folder}")


def cmd_make(args):
    folder = Path(args.folder).resolve()
    path = folder / "deck.json"
    if not path.is_file():
        sys.exit(f"No deck.json in {folder}")
    deck = json.loads(path.read_text(encoding="utf-8"))
    if args.mascot:
        deck["mascot"] = args.mascot
        for part in [deck["cover"], deck["end"], *deck["items"]]:
            part.pop("scene", None)  # the mascot you ask for replaces the deck's own drawings, and none clears them
    if args.mascot_color:
        deck["mascot_color"] = args.mascot_color
    if args.mascot_look:
        deck["mascot_look"] = args.mascot_look
    problems = check(deck, folder)
    if problems:
        sys.exit("Fix these in the deck first:\n- " + "\n- ".join(problems))

    name = args.template or deck.get("template", DEFAULT)
    slides = build(deck, folder, load_template(name))
    chrome, out = find_chrome(), folder / "out"
    if out.exists():
        shutil.rmtree(out)  # so slides from an older version never get mixed in
    out.mkdir()

    files = [out / f"{i:02d}-{re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-')}.png" for i, (n, _) in enumerate(slides, 1)]
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda job: shoot(chrome, job[0][1], job[1]), zip(slides, files)))

    cols = (len(files) + 1) // 2
    imgs = "".join(f'<img src="{f.as_uri()}" width="540" height="675" style="display:block">' for f in files)
    shoot(chrome, f'<body style="margin:0;background:#fff"><div style="display:grid;grid-template-columns:repeat({cols},540px)">{imgs}</div></body>',
          out / "preview.png", 540 * cols, 1350)
    (out / "caption.txt").write_text(deck["caption"], encoding="utf-8")
    with zipfile.ZipFile(out / "carousel.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files + [out / "caption.txt"]:
            z.write(f, f.name)
    print(f"{len(files)} slides ({name}) in {out}\nLook at preview.png before you post.")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("templates", help="list the designs").set_defaults(run=cmd_templates)
    commands.add_parser("mascots", help="list the mascots and their colours").set_defaults(run=cmd_mascots)
    pick = commands.add_parser("pick", help="choose a style, mascot and colour on a page in your browser")
    pick.add_argument("--no-open", action="store_true", help="only print the address of the page")
    pick.add_argument("--site", metavar="FOLDER", help="save the page as a website in this folder")
    pick.set_defaults(run=cmd_pick)
    new = commands.add_parser("new", help="start a post from the starter deck")
    new.add_argument("folder")
    new.add_argument("--template", default=DEFAULT)
    new.set_defaults(run=cmd_new)
    make = commands.add_parser("make", help="make the slides")
    make.add_argument("folder")
    make.add_argument("--template", help="a template name, or a path to your own .html file")
    make.set_defaults(run=cmd_make)
    for command in (new, make):
        command.add_argument("--mascot", choices=["none", *mascots.NAMES], help="a robot animal, with any template, or none")
        command.add_argument("--mascot-color", choices=[mascots.CLASSIC, *mascots.COLOURS])
        command.add_argument("--mascot-look", choices=mascots.LOOKS, help="flat drawing or soft 3D toy")
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
