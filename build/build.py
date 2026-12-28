"""Draws the profile page as animated SVG, one contribution square at a time.

Developed by Anuz Yadav
https://www.instagram.com/anuzz_yadu

Run:  pip install fonttools brotli pillow && python build.py
"""

import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from PIL import Image

HERE = Path(__file__).parent
OUT = HERE.parent / "art"

THEMES = {
    "dark": {
        "ink": "#f0f3f6", "soft": "#9aa4af", "red": "#ff3352", "line": "#30363d",
        "ramp": ["#1d171c", "#37131f", "#5a1226", "#85132f", "#b4143a", "#dc1f45", "#ff3b5c", "#ff8296"],
    },
    "light": {
        "ink": "#1f2328", "soft": "#59636e", "red": "#c8102e", "line": "#d1d9e0",
        "ramp": ["#f3ecee", "#f8d5db", "#f5b3be", "#ee8a9a", "#e45f75", "#d63450", "#b9102f", "#7d0a20"],
    },
}
WIDE, NARROW = 846, 400

LETTERS = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
}

# The first line is where every branch meets, the last is where they start.
ABOUT = [
    ("(HEAD -> main)", "I build web apps, and I know how they get broken."),
    ("security", "Certified Ethical Hacker. I test, harden and teach."),
    ("back-end", "PHP and Laravel, Python and Django, solid databases."),
    ("front-end", "JavaScript, from clean forms to walkable 3D worlds."),
    ("root", "Made in Nepal. Worked with teams in Australia."),
]

STACK = [
    ("php", "PHP"), ("laravel", "Laravel"), ("wordpress", "WordPress"), ("python", "Python"),
    ("django", "Django"), ("javascript", "JavaScript"), ("threedotjs", "three.js"), ("html5", "HTML"),
    ("css", "CSS"), ("tailwindcss", "Tailwind"), ("bootstrap", "Bootstrap"), ("mysql", "MySQL"),
    ("sqlite", "SQLite"), ("git", "Git"), ("linux", "Linux"), ("cpanel", "cPanel"),
]
BRAND = {
    "php": "#8892bf", "laravel": "#ff2d20", "wordpress": "#4a9cc7", "python": "#4b8bbe", "django": "#2f9e6e",
    "javascript": "#e3c317", "html5": "#e34f26", "css": "#8a5cc7", "tailwindcss": "#06b6d4",
    "bootstrap": "#8c5ae0", "mysql": "#4f8fb5", "sqlite": "#4a9fd0", "git": "#f05032", "cpanel": "#ff6c2c",
}

# Automated tests in each project.
TESTS = [("PHP Mini Apps", 30), ("Site Guard", 24), ("Git Durbar", 8), ("Cipher Himal", 6)]

# Bytes of hand-written code in the four projects above, without libraries.
CODE = [("JavaScript", 73577), ("PHP", 66399), ("Python", 34503), ("CSS", 15931), ("HTML", 9301)]
CODE_FILL = [6, 4, 2, "ink", "soft"]

# (what, first month, last month)
WORK = [
    ("Remote, Australia", (2023, 2), (2026, 3)),
    ("IT officer, Nepal", (2024, 2), (2026, 4)),
    ("Web and design, media", (2024, 6), (2025, 8)),
    ("Cyber security teacher", (2026, 3), (2026, 11)),
]
WORK_START, WORK_END = (2023, 1), (2026, 12)

PROJECTS = [
    ("git-durbar", "Git Durbar", "JavaScript, three.js, GitHub API",
     "Any GitHub profile as a 3D Nepali temple square below the real Himalaya."),
    ("site-guard", "Site Guard", "Python, Django",
     "Grades how well a website is protected and shows the line that fixes each gap."),
    ("php-mini-apps", "PHP Mini Apps", "PHP 8.3, no framework",
     "QR encoder, two-factor codes, maze solver and more. PHPStan at its strictest."),
    ("cipher-himal", "Cipher Himal", "JavaScript, Web Crypto, WebGL2",
     "Encrypts a message in your browser and turns it into a link you can share."),
]


class Type:
    """JetBrains Mono as outlines, because images on GitHub cannot load fonts."""

    def __init__(self):
        self.fonts = {
            w: TTFont(HERE / "font" / f"jetbrains-mono-latin-{n}-normal.woff2")
            for w, n in (("r", 400), ("b", 700))
        }
        self.cache = {}

    def outline(self, weight, char):
        if (weight, char) not in self.cache:
            font = self.fonts[weight]
            glyphs = font.getGlyphSet()
            pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
            glyphs[font.getBestCmap()[ord(char)]].draw(pen)
            self.cache[weight, char] = pen.getCommands()
        return self.cache[weight, char]


TYPE = Type()


class Art:
    def __init__(self, theme, width, height, title):
        self.t, self.w, self.h, self.title = THEMES[theme], width, height, title
        self.body, self.glyphs = [], {}

    def text(self, x, y, words, size=14, fill="ink", bold=False, anchor="start"):
        weight = "b" if bold else "r"
        wide = len(words) * size * 0.6
        x -= {"start": 0, "middle": wide / 2, "end": wide}[anchor]
        s = size / 1000
        uses = []
        for i, char in enumerate(words):
            if char != " ":
                key = f"{weight}{ord(char):x}"
                self.glyphs[key] = TYPE.outline(weight, char)
                uses.append(f'<use href="#{key}" x="{i * 600}"/>')
        colour = self.t.get(fill, fill)
        self.body.append(
            f'<g fill="{colour}" transform="translate({x:.1f} {y:.1f}) scale({s:g} {-s:g})">{"".join(uses)}</g>')
        return x + wide

    def heading(self, y, words, note=""):
        self.squares([(0, y - 10)], 11, "red")
        end = self.text(20, y, words, 16, bold=True)
        if note:
            self.text(end + 12, y, note, 13, "soft")

    def squares(self, spots, size, fill, delay=None):
        if not spots:
            return
        colour = self.t["ramp"][fill] if isinstance(fill, int) else self.t.get(fill, fill)
        path = "".join(f"M{round(x, 1):g} {round(y, 1):g}h{size}v{size}h-{size}z" for x, y in spots)
        wave = "" if delay is None else f' class="w" style="animation-delay:{delay:.2f}s"'
        self.body.append(f'<path fill="{colour}"{wave} d="{path}"/>')

    def wave(self, cells, size, start=0.6, step=0.05):
        """Cells are (x, y, fill, band). Each band relights a moment after the last."""
        groups = {}
        for x, y, fill, band in cells:
            groups.setdefault((band, fill), []).append((x, y))
        for (band, fill), spots in sorted(groups.items(), key=lambda g: str(g[0])):
            self.squares(spots, size, fill, start + band * step)

    def save(self, name):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.glyphs.items()))
        (OUT / f"{name}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img"><title>{self.title}</title>'
            "<!-- Developed by Anuz Yadav, https://www.instagram.com/anuzz_yadu -->"
            "<style>.w{animation:w 12s ease-out infinite}@keyframes w{0%{opacity:.12}7%{opacity:1}}"
            "@media(prefers-reduced-motion:reduce){.w{animation:none}}</style>"
            f'<defs>{defs}</defs>{"".join(self.body)}</svg>\n')


def wrap(words, limit):
    lines = [""]
    for word in words.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > limit:
            lines.append(word)
        else:
            lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def name_cells(words, x, y, pitch, band0=0):
    cells = []
    for i, char in enumerate(words):
        if char == " ":
            continue
        for row, bits in enumerate(LETTERS[char].split()):
            for col, bit in enumerate(bits):
                if bit == "1":
                    c = i * 6 + col
                    cells.append((x + c * pitch, y + row * pitch, "red", band0 + c))
    return cells


def mountain_cells(box, x, y, pitch, cols, rows):
    """The photo, one square per patch of snow, rock or shade."""
    photo = Image.open(HERE / "mountain.png").crop(box).resize((cols, rows), Image.BOX)
    cells = []
    for r in range(rows):
        for c in range(cols):
            light, land = photo.getpixel((c, r))
            if land < 128:
                continue
            level = min(7, int((max(0, light - 14) / 165) ** 0.8 * 8))
            if level:
                cells.append((x + c * pitch, y + r * pitch, level, (c + (rows - r)) // 4))
    return cells


def portrait_cells(theme, x, y, pitch, cols=58, rows=62):
    photo = Image.open(HERE / "portrait.png").resize((cols, rows), Image.LANCZOS)
    cells = []
    for r in range(rows):
        for c in range(cols):
            light, person = photo.getpixel((c, r))
            if person < 128:
                continue
            level = min(7, 1 + int((max(0, light - 16) / 190) ** 0.75 * 7))
            if theme == "light":
                level = 8 - level  # dark hair stays dark on a white page
            cells.append((x + c * pitch, y + r * pitch, level, (r + c) // 6))
    return cells


def header(theme, wide):
    title = "Anuz Yadav, Software Engineer and Cyber Security"
    if wide:
        art = Art(theme, WIDE, 256, title)
        left = 256
        art.wave(portrait_cells(theme, 0, 2, 4), 3.4)
        art.wave(mountain_cells((0, 0, 1440, 240), left, 88, 5, 118, 20), 4)
        art.wave(name_cells("ANUZ YADAV", left, 8, 10), 8, step=0.035)
        art.text(left, 218, "Software Engineer & Cyber Security", 21, bold=True)
        art.text(left, 243, "Full-stack: PHP and Laravel, Python and Django. Nepal.", 15, "soft")
    else:
        art = Art(theme, NARROW, 452, title)
        art.wave(portrait_cells(theme, 0, 2, 5), 4.2)
        art.wave(name_cells("ANUZ YADAV", 0, 332, 6.7), 5.6, step=0.035)
        art.text(0, 406, "Software Engineer & Cyber Security", 18, bold=True)
        art.text(0, 426, "Full-stack: PHP and Laravel,", 14, "soft")
        art.text(0, 445, "Python and Django. Nepal.", 14, "soft")
    return art


def about(theme, wide):
    """Three branches leave the root, light up on the way and merge at the top."""
    lane, left, row, limit = (28, 122, 50, 80) if wide else (18, 78, 66, 41)
    size = 15 if wide else 13
    top, last = 46, len(ABOUT) - 1
    bottom = top + last * row
    art = Art(theme, WIDE if wide else NARROW, bottom + (40 if wide else 52), "About Anuz Yadav, as branches that merge")
    art.heading(20, "about", "git log --graph --all")

    dots, step = [], 8
    for n in range(4):
        x = n * lane
        for y in range(top + step, bottom, step):
            dots.append((x + 4, y + 4, (6, 5, 4, 3)[n], (x + bottom - y) // 14))
    for x in range(step, 3 * lane, step):
        dots.append((x + 4, bottom + 4, 4, x // 14))
        dots.append((x + 4, top + 4, 6, (x + bottom - top) // 14))
    art.wave(dots, 4, step=0.07)

    for i, (branch, words) in enumerate(ABOUT):
        y = top + i * row
        x = 0 if i in (0, last) else (last - i) * lane
        art.squares([(max(0, x - 1), y - 1)], 14, "red", 0.6 + (x + bottom - y) // 14 * 0.07)
        art.text(left, y + 11, branch, size, "red", True)
        for n, line in enumerate(wrap(words, limit)):
            art.text(left, y + 31 + n * 17, line, size)
    return art


def stack(theme, wide):
    cols, cell = (8, 105.7) if wide else (4, 100)
    rows = len(STACK) // cols
    art = Art(theme, WIDE if wide else NARROW, 44 + rows * 82, "Tools: " + ", ".join(n for _, n in STACK))
    art.heading(20, "stack", f"ls ~/stack | wc -l  {len(STACK)}")
    for i, (icon, label) in enumerate(STACK):
        x, y = (i % cols + 0.5) * cell, 48 + i // cols * 82
        path = re.search(r'<path d="([^"]+)"', (HERE / "icons" / f"{icon}.svg").read_text())[1]
        art.body.append(
            f'<g class="w" style="animation-delay:{0.6 + i * 0.09:.2f}s"><path fill="{BRAND.get(icon, art.t["ink"])}" '
            f'transform="translate({x - 16:.1f} {y}) scale(1.3333)" d="{path}"/></g>')
        art.text(x, y + 52, label, 13, anchor="middle")
    return art


def numbers(theme, wide):
    art = Art(theme, WIDE if wide else NARROW, 214 if wide else 414,
              "68 automated tests across four projects, and the languages they are written in")
    art.heading(20, "tests", f"{sum(n for _, n in TESTS)} automated, all passing")
    pitch = 12
    for i, (label, count) in enumerate(TESTS):
        # One square is one test.
        x, base = (i * 104, 172) if wide else (i * 101, 172)
        cells = [(x + 4 + (n % 5) * pitch, base - 14 - n // 5 * pitch, 5 if n % 3 else 6, n // 5 * 2 + i) for n in range(count)]
        art.wave(cells, 10, step=0.12)
        art.text(x + 4, base - 14 - ((count - 1) // 5) * pitch - 9, str(count), 14, bold=True)
        first, _, rest = label.rpartition(" ")
        art.text(x + 4, base + 14, first, 12, "soft")
        art.text(x + 4, base + 30, rest, 12, "soft")
    ox, oy = (470, 0) if wide else (0, 216)
    art.squares([(ox, oy + 10)], 11, "red")
    art.text(ox + 20, oy + 20, "languages", 16, bold=True)
    total = sum(n for _, n in CODE)
    marks, done = [], 0
    for i, (_, size) in enumerate(CODE):
        done += size
        marks += [CODE_FILL[i]] * (round(done / total * 100) - len(marks))
    art.wave([(ox + n // 10 * 14, oy + 44 + n % 10 * 14, level, n // 10) for n, level in enumerate(marks)], 12, step=0.12)
    for i, (label, _) in enumerate(CODE):
        y = oy + 60 + i * 27
        art.squares([(ox + 166, y - 10)], 11, CODE_FILL[i])
        art.text(ox + 186, y, label, 13)
        art.text(ox + (372 if wide else 388), y, f"{marks.count(CODE_FILL[i])}%", 13, "soft", anchor="end")
    return art


def month(date):
    return (date[0] - WORK_START[0]) * 12 + date[1] - 1


def work(theme, wide):
    months = month(WORK_END) + 1
    pitch, row, left = (13, 30, 222) if wide else (8.3, 48, 0)
    size = 11 if wide else 7
    art = Art(theme, WIDE if wide else NARROW, 66 + row * len(WORK), "Work since 2023, one square per month")
    art.heading(20, "experience", "one square is one month")
    for y in range(WORK_START[0], WORK_END[0] + 1):
        art.text(left + month((y, 1)) * pitch, 48, str(y), 12, "soft")
    for i, (label, first, last) in enumerate(WORK):
        y = 60 + i * row
        if wide:
            art.text(0, y + 10, label, 14)
        else:
            art.text(0, y + 13, label, 13)
            y += 20
        cells = []
        for m in range(months):
            on = month(first) <= m <= month(last)
            cells.append((round(left + m * pitch, 1), y, (5 if (m + i) % 4 else 6) if on else 0, m))
        art.squares([c[:2] for c in cells if c[2] == 0], size, 0)
        art.wave([c for c in cells if c[2]], size, step=0.05)
    return art


def project(theme, spec):
    _, name, tools, what = spec
    art = Art(theme, 410, 148, f"{name}. {what} {tools}")
    art.body.append(f'<rect x=".5" y=".5" width="409" height="147" fill="none" stroke="{art.t["line"]}"/>')
    art.text(18, 36, name, 18, "red", True)
    for i, line in enumerate(wrap(what, 45)):
        art.text(18, 64 + i * 20, line, 13.5)
    art.squares([(18, 120)], 10, 6, 0.6)
    art.text(36, 130, tools, 13, "soft")
    return art


SECTIONS = {"header": header, "about": about, "stack": stack, "numbers": numbers, "work": work}


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for name, draw in SECTIONS.items():
            draw(theme, True).save(f"{name}-{theme}")
            draw(theme, False).save(f"{name}-{theme}-phone")
        for spec in PROJECTS:
            project(theme, spec).save(f"{spec[0]}-{theme}")


if __name__ == "__main__":
    main()
