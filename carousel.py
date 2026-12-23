#!/usr/bin/env python3
"""Make Instagram carousel slides (1080x1350 PNG) from a deck.json file.

    python3 carousel.py templates                       list the designs
    python3 carousel.py new my-post --template notebook start a post
    python3 carousel.py make my-post                    make the slides
    python3 carousel.py make my-post --template night   try another design

Slides, preview.png, caption.txt and carousel.zip go to my-post/out/.
Needs Python 3.8+ and Google Chrome. No packages to install.
If Chrome is not found, set CHROME=/path/to/chrome.
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
W, H = 1080, 1350
DEFAULT = "panel"

# Character limits that keep text inside its box. Every template must fit them.
LIMITS = {"name": 18, "sticker": 16, "what": 80, "how": 72, "best": 32}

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
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "slide.html"
        page.write_text(markup, encoding="utf-8")
        cmd = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
               "--force-device-scale-factor=1", "--allow-file-access-from-files",
               f"--user-data-dir={tmp}/profile", f"--window-size={w},{h}",
               "--virtual-time-budget=3000", f"--screenshot={png}", page.as_uri()]
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            cmd.insert(1, "--no-sandbox")  # Chrome refuses to run as root otherwise
        subprocess.run(cmd, capture_output=True, timeout=120)
    if not Path(png).exists():
        raise RuntimeError(f"Chrome did not write {png}")


def check(deck):
    problems = []
    if not 3 <= len(deck["items"]) <= 8:
        problems.append("use 3 to 8 items (the cover and the end slide are added for you)")
    names = [i["name"] for i in deck["items"]]
    if len(set(names)) != len(names):
        problems.append("two items have the same name")
    for item in deck["items"]:
        for field, limit in LIMITS.items():
            if len(item[field]) > limit:
                problems.append(f'{item["name"]}: "{field}" is {len(item[field])} characters, limit {limit}')
        if "<svg" in item["art"]:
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
    common = {
        "accent": brand["accent"],
        "brand": esc(brand["name"]),
        "logo": f'<img src="{(folder / logo).resolve().as_uri()}">' if logo else "",
        "fonts": (HERE / "fonts").as_uri(),
        "tag": esc(deck["tag"]),
        "count": len(items),
        "total": total,
    }

    def fill(part, **values):
        try:
            return template[part].substitute(common, **values)
        except (KeyError, ValueError) as e:
            sys.exit(f'Template part "{part}": problem with {e}. TEMPLATES.md lists the names you can use.')

    def slide(number, kind, body, pill):
        bar = "".join(f'<i class="{"on" if j <= number else ""}"></i>' for j in range(1, total + 1))
        last = "Follow <b>%s</b>" % common["brand"] if number == total else "Swipe <b>&rarr;</b>"
        return fill("page", css=fill("css"), body=body, kind=kind, pill=pill, bar=bar, next=last, number=number)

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
        "art": f'<svg viewBox="0 0 952 470">{it["art"]}</svg>',
        "length": "short" if len(it["name"]) < 15 else "long",
        "parity": "odd" if i % 2 else "even",
    } for i, it in enumerate(items, 1)]

    cover = {k: esc(deck["cover"][k]) for k in ("kicker", "title", "sub")}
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
    slides.append(("end", slide(total, "end", fill("end", rows=rows, **end), common["tag"])))
    return slides


def cmd_templates(args):
    for name in template_names():
        print(f"{name:12}{load_template(name)['about']}")


def cmd_new(args):
    folder = Path(args.folder)
    if (folder / "deck.json").exists():
        sys.exit(f"{folder / 'deck.json'} already exists")
    load_template(args.template)
    folder.mkdir(parents=True, exist_ok=True)
    deck = json.loads((HERE / "starter" / "deck.json").read_text(encoding="utf-8"))
    deck["template"] = args.template
    (folder / "deck.json").write_text(json.dumps(deck, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Edit {folder / 'deck.json'}, then run: python3 {sys.argv[0]} make {folder}")


def cmd_make(args):
    folder = Path(args.folder).resolve()
    path = folder / "deck.json"
    if not path.is_file():
        sys.exit(f"No deck.json in {folder}")
    deck = json.loads(path.read_text(encoding="utf-8"))
    problems = check(deck)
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
    new = commands.add_parser("new", help="start a post from the starter deck")
    new.add_argument("folder")
    new.add_argument("--template", default=DEFAULT)
    new.set_defaults(run=cmd_new)
    make = commands.add_parser("make", help="make the slides")
    make.add_argument("folder")
    make.add_argument("--template", help="a template name, or a path to your own .html file")
    make.set_defaults(run=cmd_make)
    args = parser.parse_args()
    args.run(args)


if __name__ == "__main__":
    main()
