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
TESTS = [("PHP Mini Apps", 30), ("Site Guard", 24), ("Pahara", 14), ("Bhandar", 13), ("Khoji", 11), ("Yantra", 11),
         ("Dwar", 10), ("Link X-ray", 10), ("Mail Trail", 10), ("Sajha Chabi", 9), ("Git Durbar", 8), ("Kavach", 8),
         ("Hash Mandala", 7), ("Akash", 6), ("Cipher Himal", 6), ("Dhwani", 5)]

# Bytes of hand-written code in the projects above, without libraries.
CODE = [("JavaScript", 182256), ("PHP", 117466), ("Python", 102272), ("CSS", 38492), ("HTML", 23481)]
CODE_FILL = [6, 4, 2, "ink", "soft"]

PROJECTS = [
    ("git-durbar", "Git Durbar", "JavaScript, three.js, GitHub API",
     "Any GitHub profile as a 3D Nepali temple square below the real Himalaya."),
    ("dwar", "Dwar", "PHP, WebAuthn, security",
     "Signs people in with passkeys instead of passwords. Every check written by hand."),
    ("yantra", "Yantra", "JavaScript, compiler",
     "A small programming language with its own compiler. Watch the machine run it."),
    ("bhandar", "Bhandar", "Python, database",
     "A small database that keeps its promise, even when the power goes out."),
    ("khoji", "Khoji", "Python, security",
     "Finds leaked passwords and keys, even deep in the history of a project."),
    ("kavach", "Kavach", "PHP 8.1, security",
     "Armour for PHP websites. Spots changed files and hidden backdoors."),
    ("pahara", "Pahara", "Python, security",
     "A night watch for server logs. Shows who attacked and whether they got in."),
    ("site-guard", "Site Guard", "Python, Django, security",
     "Grades how well a website is protected and shows the line that fixes each gap."),
    ("mail-trail", "Mail Trail", "JavaScript, security",
     "Follows an email back to its sender and shows if the name is fake."),
    ("link-xray", "Link X-ray", "JavaScript, security",
     "Takes a suspicious link apart to show where it really goes."),
    ("sajha-chabi", "Sajha Chabi", "JavaScript, cryptography",
     "Splits a secret into keys that only open it when people work together."),
    ("cipher-himal", "Cipher Himal", "JavaScript, Web Crypto, WebGL2",
     "Encrypts a message in your browser and turns it into a link you can share."),
    ("dhwani", "Dhwani", "JavaScript, Web Audio, Canvas",
     "Play singing bowls and watch sand settle into the shape of the sound."),
    ("akash", "Akash", "JavaScript, Canvas, astronomy",
     "The real night sky over Nepal at any hour, with Nepali star names."),
    ("php-mini-apps", "PHP Mini Apps", "PHP 8.3, no framework",
     "QR encoder, two-factor codes, maze solver and more. PHPStan at its strictest."),
    ("hash-mandala", "Hash Mandala", "Python, no dependencies",
     "Turns any file into its own mandala. Change one letter and it all changes."),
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


def header(theme, wide):
    title = "Anuz, Software Engineer and Cyber Security"
    if wide:
        art = Art(theme, WIDE, 298, title)
        art.wave(mountain_cells((0, 0, 1440, 240), 0, 76, 6, 141, 24), 5)
        art.wave(name_cells("ANUZ", 0, 4, 18), 15, step=0.07)
        art.text(0, 256, "Software Engineer & Cyber Security", 22, bold=True)
        art.text(0, 284, "Full-stack developer in Nepal. PHP and Laravel, Python and Django.", 15, "soft")
    else:
        art = Art(theme, NARROW, 372, title)
        art.wave(name_cells("ANUZ", 0, 4, 17), 14, step=0.07)
        art.wave(mountain_cells((880, 0, 1540, 248), 0, 146, 5, 80, 30), 4)
        art.text(0, 322, "Software Engineer & Cyber Security", 18, bold=True)
        art.text(0, 345, "Full-stack developer in Nepal.", 14, "soft")
        art.text(0, 365, "PHP and Laravel, Python and Django.", 14, "soft")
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
    count = sum(n for _, n in TESTS)
    art = Art(theme, WIDE if wide else NARROW, 402 if wide else 618, f"{count} automated tests, and the languages of these projects")
    art.heading(20, "tests", f"{count} automated, all passing")
    for i, (label, passed) in enumerate(TESTS):
        # One square is one test.
        y = 56 + i * 22
        art.text(0, y, label, 13)
        pitch = 9 if wide else 8.5
        cells = [(112 + n * pitch, y - 9, 5 if (n + i) % 3 else 6, n // 2 + i) for n in range(passed)]
        art.wave(cells, pitch - 1, step=0.08)
        art.text(112 + passed * pitch + 6, y, str(passed), 13, "soft")
    ox, oy = (470, 0) if wide else (0, 412)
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


SECTIONS = {"header": header, "about": about, "stack": stack, "numbers": numbers}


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
