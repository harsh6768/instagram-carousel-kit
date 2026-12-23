#!/usr/bin/env python3
"""Turn a deck.json file into Instagram carousel slides (1080x1350 PNG).

    python3 carousel.py example/deck.json

Writes to <deck folder>/out/: numbered PNG slides, preview.png, caption.txt
and carousel.zip. Needs Python 3.8+ and Google Chrome. No packages to install.
If Chrome is not found, set CHROME=/path/to/chrome.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1080, 1350

# Character limits that keep text inside its box.
LIMITS = {"name": 18, "sticker": 16, "what": 80, "how": 72, "best": 32}

# Fonts load from the fonts folder. Without it they come from Google Fonts.
LOCAL_FONTS = """
@font-face{font-family:'Plus Jakarta Sans';src:url('FONTS/PlusJakartaSans-Bold.ttf');font-weight:700}
@font-face{font-family:'Plus Jakarta Sans';src:url('FONTS/PlusJakartaSans-ExtraBold.ttf');font-weight:800}
@font-face{font-family:'JetBrains Mono';src:url('FONTS/JetBrainsMono-Bold.ttf');font-weight:700}
"""
WEB_FONTS = "@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&family=Plus+Jakarta+Sans:wght@700;800&display=block');"

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;background:#fff;font-family:'Plus Jakarta Sans',sans-serif;font-weight:700;color:#0F172A;position:relative;overflow:hidden}
body:before{content:"";position:absolute;inset:0;background-image:radial-gradient(#DDE3EF 1.6px,transparent 1.7px);background-size:36px 36px;opacity:.7}
body:after{content:"";position:absolute;left:0;top:0;width:100%;height:14px;background:var(--accent)}
.wrap{position:absolute;inset:0;padding:64px;z-index:2}
.top,.foot{display:flex;align-items:center;justify-content:space-between}
.brand{display:flex;align-items:center;gap:16px;font-weight:800;font-size:28px;letter-spacing:2px;text-transform:uppercase}
.brand img{width:68px;height:68px;border-radius:16px;border:2px solid #E3E7F0}
.pill{background:color-mix(in srgb,var(--accent) 12%,#fff);color:var(--accent);font-weight:800;font-size:25px;letter-spacing:1.5px;padding:12px 24px;border-radius:40px;text-transform:uppercase}
h1{font-weight:800;line-height:1.05;letter-spacing:-2px}
h1 em{font-style:normal;color:var(--accent)}
.dim{color:#5B657A}
.lab{font-weight:800;font-size:22px;letter-spacing:2px}
.card{background:#fff;border:2px solid #E3E7F0;border-radius:26px;padding:22px 28px;box-shadow:0 14px 34px rgba(15,23,42,.07)}
.card p{font-size:35px;font-weight:800;line-height:1.2;margin-top:8px}
.foot{position:absolute;left:64px;right:64px;bottom:44px;font-size:27px;color:#5B657A}
.foot b{color:var(--accent);font-weight:800}
.bar{display:flex;gap:8px}.bar i{width:40px;height:8px;border-radius:4px;background:#E3E7F0}.bar i.on{background:var(--accent)}
.hero{margin-top:36px;height:520px;border-radius:40px;position:relative;overflow:hidden}
.hero u{position:absolute;border-radius:50%;background:#fff}
.paper{position:absolute;left:70px;top:62px;width:812px;height:400px;background:#fff;border-radius:30px;transform:rotate(-2.2deg);box-shadow:0 26px 50px rgba(0,0,0,.28);overflow:hidden}
.sticker{position:absolute;right:38px;bottom:30px;background:#FFD43B;font-weight:800;font-size:34px;padding:14px 28px;border-radius:18px;transform:rotate(5deg);box-shadow:0 10px 22px rgba(0,0,0,.25)}
.num{width:100px;height:100px;flex:0 0 100px;border-radius:26px;color:#fff;font-weight:800;font-size:56px;display:flex;align-items:center;justify-content:center}
"""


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
        sys.exit(f"Chrome did not write {png}")


def check(deck):
    problems = []
    if not 3 <= len(deck["items"]) <= 8:
        problems.append("use 3 to 8 items (Instagram also needs a cover and an end slide)")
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


def build(deck, folder):
    brand, items = deck["brand"], deck["items"]
    total = len(items) + 2
    logo = brand.get("logo")
    logo_tag = f'<img src="{(folder / logo).resolve().as_uri()}">' if logo else ""
    fonts = HERE / "fonts"
    font_css = LOCAL_FONTS.replace("FONTS", fonts.as_uri()) if fonts.is_dir() else WEB_FONTS

    def grad(i):
        return f'linear-gradient(135deg,{i["color"]},{i["color2"]})'

    def slide(k, pill, body, right="Swipe <b>&rarr;</b>"):
        bar = "".join(f'<i class="{"on" if j <= k else ""}"></i>' for j in range(total))
        return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{font_css}:root{{--accent:{brand["accent"]}}}{CSS}</style></head>'
                f'<body><div class="wrap"><div class="top"><div class="brand">{logo_tag}{esc(brand["name"])}</div>'
                f'<div class="pill">{esc(pill)}</div></div>{body}'
                f'<div class="foot"><div class="bar">{bar}</div><span>{right}</span></div></div></body></html>')

    slides = []

    # Cover: headline plus one coloured tile per item.
    cover = deck["cover"]
    cols = {3: 3, 4: 2, 5: 3, 6: 3}.get(len(items), 4)
    tilt = [-2, 1.5, -1, 2, 1.5, -2, 2, -1.5]
    tiles = "".join(
        f'<div style="background:{grad(it)};color:#fff;border-radius:26px;height:150px;display:flex;flex-direction:column;'
        f'justify-content:center;padding:0 26px;font-weight:800;font-size:34px;line-height:1.1;box-shadow:0 14px 26px {it["color"]}44;'
        f'transform:rotate({tilt[i]}deg)"><span style="font-size:24px;opacity:.75">{i + 1}</span>{esc(it["name"])}</div>'
        for i, it in enumerate(items))
    slides.append(("cover", slide(0, deck["tag"], f'''
<div class="lab" style="color:var(--accent);font-size:25px;margin-top:50px">{esc(cover["kicker"])}</div>
<h1 style="font-size:{cover.get("size", 128)}px;margin-top:14px">{esc(cover["title"])}</h1>
<div style="display:grid;grid-template-columns:repeat({cols},minmax(0,1fr));gap:20px;margin-top:54px">{tiles}</div>
<p class="dim" style="font-size:44px;margin-top:50px;line-height:1.3">{esc(cover["sub"])}</p>''')))

    # One slide per item.
    labels = deck.get("labels", ["HOW TO DO IT", "BEST FOR"])
    for i, it in enumerate(items, 1):
        size = 100 if len(it["name"]) < 15 else 70
        slides.append((it["name"], slide(i, f'{deck["unit"]} {i} of {len(items)}', f'''
<div class="hero" style="background:{grad(it)};box-shadow:0 24px 50px {it["color"]}55">
<u style="width:420px;height:420px;opacity:.13;left:-140px;top:-160px"></u><u style="width:300px;height:300px;opacity:.1;right:-90px;bottom:-110px"></u>
<div class="paper"><svg viewBox="0 0 952 470" width="812" height="400">{it["art"]}</svg></div>
<div class="sticker">{esc(it["sticker"])}</div></div>
<div style="display:flex;align-items:center;gap:26px;margin-top:40px"><div class="num" style="background:{it["color"]};box-shadow:0 12px 26px {it["color"]}55">{i}</div>
<h1 style="font-size:{size}px;white-space:nowrap">{esc(it["name"])}</h1></div>
<p class="dim" style="font-size:42px;line-height:1.25;margin-top:22px">{esc(it["what"])}</p>
<div style="display:grid;grid-template-columns:1.75fr 1fr;gap:20px;position:absolute;left:64px;right:64px;bottom:112px">
<div class="card" style="border-left:12px solid {it["color"]}"><div class="lab" style="color:{it["color"]}">{esc(labels[0])}</div><p>{esc(it["how"])}</p></div>
<div class="card" style="background:#F4F6FB"><div class="lab dim">{esc(labels[1])}</div><p>{esc(it["best"])}</p></div></div>''')))

    # End slide: the items again, grouped into a plan worth saving.
    end = deck["end"]
    rows = ""
    for row in end["rows"]:
        chips = "".join(f'<span style="background:{grad(items[n - 1])};color:#fff;font-weight:800;font-size:34px;padding:16px 26px;border-radius:18px">'
                        f'{esc(items[n - 1]["name"])}</span>' for n in row["items"])
        rows += (f'<div class="card" style="margin-top:24px;padding:26px 30px"><span style="font-weight:800;font-size:44px">{esc(row["label"])}</span>'
                 f'<span class="dim" style="font-size:30px;margin-left:18px">{esc(row["note"])}</span>'
                 f'<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:18px">{chips}</div></div>')
    slides.append(("end", slide(total - 1, deck["tag"], f'''
<h1 style="font-size:{end.get("size", 116)}px;margin-top:50px">{esc(end["title"])}</h1>
<p class="dim" style="font-size:38px;margin-top:22px">{esc(end["sub"])}</p>{rows}
<p style="font-size:36px;font-weight:800;margin-top:30px">{esc(end["note"])}</p>''', f'Follow <b>{esc(brand["name"])}</b>')))
    return slides


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 carousel.py path/to/deck.json")
    path = Path(sys.argv[1]).resolve()
    deck = json.loads(path.read_text(encoding="utf-8"))
    problems = check(deck)
    if problems:
        sys.exit("Fix these in the deck first:\n- " + "\n- ".join(problems))

    chrome, out = find_chrome(), path.parent / "out"
    if out.exists():
        shutil.rmtree(out)  # so slides from an older version never get mixed in
    out.mkdir()
    files = []
    for i, (name, markup) in enumerate(build(deck, path.parent), 1):
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        png = out / f"{i:02d}-{slug}.png"
        shoot(chrome, markup, png)
        files.append(png)
        print("made", png.name)

    cols = (len(files) + 1) // 2
    imgs = "".join(f'<img src="{f.as_uri()}" width="540" height="675" style="display:block">' for f in files)
    shoot(chrome, f'<body style="margin:0;background:#fff"><div style="display:grid;grid-template-columns:repeat({cols},540px)">{imgs}</div></body>',
          out / "preview.png", 540 * cols, 1350)
    (out / "caption.txt").write_text(deck["caption"], encoding="utf-8")
    with zipfile.ZipFile(out / "carousel.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in files + [out / "caption.txt"]:
            z.write(f, f.name)
    print(f"\n{len(files)} slides in {out}\nLook at preview.png before you post.")


if __name__ == "__main__":
    main()
