#!/usr/bin/env python3
"""Record the GIF animations in images/ from a real Emacs session.

Usage: python3 tools/record-gifs.py [NAME...]

NAME is one of section-moves, refile, list-items, or sparse-tree.
Without a name, all four are recorded.

Emacs runs with `emacs -Q -nw' under a pseudo-terminal, so that every
frame shows what the package really does.  The pyte library emulates
the terminal, and Pillow draws each screen with a bar on top that
names the keys typed.

Requirements: Emacs, and `pip install pyte pillow'.  Run the script
from the root of the repository on Linux or macOS.
"""
import fcntl
import os
import pty
import select
import shutil
import struct
import sys
import tempfile
import termios
import time

import pyte
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO_DIR = os.path.join(REPO, "tools", "demo")
IMAGE_DIR = os.path.join(REPO, "images")
FONT_CANDIDATES = [
    ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
     "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"),
    ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Menlo.ttc"),
]


def load_fonts(size):
    """Return the regular and the bold monospace font."""
    for regular, bold in FONT_CANDIDATES:
        if os.path.exists(regular):
            return ImageFont.truetype(regular, size), ImageFont.truetype(bold, size)
    sys.exit("No monospace font found. Add one to FONT_CANDIDATES.")


COLS, ROWS = 78, 21
FONT, BOLD = load_fonts(15)
CW = int(round(FONT.getlength("M")))
CH = 20
PAD = 8
BAR = 30
BG, FG = "#fbfaf6", "#24292f"
NAMED = {"black": "#24292f", "red": "#b3261e", "green": "#1a7f37", "brown": "#9a6700",
         "blue": "#0550ae", "magenta": "#8250df", "cyan": "#1b7c83", "white": "#d0d7de",
         "brightblack": "#57606a", "brightred": "#cf222e", "brightgreen": "#2da44e",
         "brightbrown": "#bf8700", "brightblue": "#218bff", "brightmagenta": "#a475f9",
         "brightcyan": "#3192aa", "brightwhite": "#f6f8fa"}

def color(c, default):
    if c == "default": return default
    if c in NAMED: return NAMED[c]
    if len(c) == 6: return "#" + c
    return default

class Recorder:
    def __init__(self, argv, env):
        self.screen = pyte.Screen(COLS, ROWS)
        self.stream = pyte.ByteStream(self.screen)
        self.frames = []
        pid, fd = pty.fork()
        if pid == 0:
            os.execvpe(argv[0], argv, env)
        self.pid, self.fd = pid, fd
        fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", ROWS, COLS, 0, 0))
        self.settle(2.0)

    def settle(self, quiet=0.35, limit=6.0):
        end = time.time() + limit
        last = time.time()
        while time.time() < end:
            r, _, _ = select.select([self.fd], [], [], 0.05)
            if r:
                try: data = os.read(self.fd, 65536)
                except OSError: break
                if not data: break
                self.stream.feed(data); last = time.time()
            elif time.time() - last > quiet:
                break

    def send(self, data):
        os.write(self.fd, data if isinstance(data, bytes) else data.encode())
        self.settle()

    def snap(self, caption, seconds):
        w = COLS * CW + 2 * PAD
        h = BAR + ROWS * CH + 2 * PAD
        img = Image.new("RGB", (w, h), BG)
        d = ImageDraw.Draw(img)
        d.rectangle([0, 0, w, BAR], fill="#0b4a8f")
        d.text((PAD, 6), caption, font=BOLD, fill="#ffffff")
        for y in range(ROWS):
            line = self.screen.buffer[y]
            for x in range(COLS):
                ch = line[x]
                fg, bg = color(ch.fg, FG), color(ch.bg, BG)
                if ch.reverse: fg, bg = bg, fg
                if (x, y) == (self.screen.cursor.x, self.screen.cursor.y) and not self.screen.cursor.hidden:
                    fg, bg = BG, "#d1242f"
                x0, y0 = PAD + x * CW, BAR + PAD + y * CH
                if bg != BG: d.rectangle([x0, y0, x0 + CW - 1, y0 + CH - 1], fill=bg)
                if ch.data.strip():
                    d.text((x0, y0 + 1), ch.data, font=BOLD if ch.bold else FONT, fill=fg)
                if ch.underscore: d.line([x0, y0 + CH - 3, x0 + CW, y0 + CH - 3], fill=fg)
        self.frames.append((img, int(seconds * 1000)))

    def key(self, data, caption, seconds=1.4):
        self.send(data); self.snap(caption, seconds)

    def type(self, text, caption, seconds=0.13, hold=0.9):
        for ch in text:
            self.send(ch); self.snap(caption, seconds)
        self.frames[-1] = (self.frames[-1][0], int(hold * 1000))

    def text(self):
        return "\n".join(self.screen.display)

    def save(self, path):
        imgs = [f[0] for f in self.frames]
        pal = imgs[len(imgs)//2].quantize(colors=64, method=Image.Quantize.MEDIANCUT)
        frames = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in imgs]
        frames[0].save(path, save_all=True, append_images=frames[1:],
                       duration=[f[1] for f in self.frames], loop=0, optimize=False)
        self.send(b"\x18\x03")  # C-x C-c
        try: os.write(self.fd, b"n")  # do not save
        except OSError: pass
        try: os.write(self.fd, b"yes\r")
        except OSError: pass

M = {"up": b"\x1b[1;3A", "down": b"\x1b[1;3B", "right": b"\x1b[1;3C", "left": b"\x1b[1;3D",
     "S-left": b"\x1b[1;4D", "S-right": b"\x1b[1;4C"}

def start(demo_file, extra=""):
    """Start Emacs on a scratch copy of DEMO_FILE and return the recorder."""
    scratch = tempfile.mkdtemp(prefix="latex-structure-demo")
    file = shutil.copy(os.path.join(DEMO_DIR, demo_file), scratch)
    env = dict(os.environ, TERM="xterm-256color", COLORFGBG="0;15", HOME=scratch)
    init = ("(progn (setq inhibit-startup-screen t make-backup-files nil auto-save-default nil"
            " create-lockfiles nil visible-cursor nil ring-bell-function 'ignore)"
            " (menu-bar-mode -1) (blink-cursor-mode -1)"
            " (add-hook 'latex-mode-hook #'latex-structure-mode)" + extra + ")")
    return Recorder(["emacs", "-Q", "-nw", "-L", REPO, "-l", "latex-structure",
                     "--eval", init, file], env)


def record_section_moves(path):
    r = start("book.tex")
    r.snap("latex-structure-mode in book.tex", 1.6)
    r.send("\x13\\section{Aims}\r\x01")  # isearch to the heading, then C-a
    r.snap("Point on the heading line of the Aims section", 1.6)
    r.key(M["up"], "M-<up>   move the section up, with its subsection")
    r.key(M["down"], "M-<down>   move it back down")
    r.key(M["right"], "M-<right>   demote the heading line only")
    r.key(M["left"], "M-<left>   promote the heading line")
    r.key(M["S-right"], "M-S-<right>   demote the whole section")
    r.key(M["S-left"], "M-S-<left>   promote the whole section", 2.4)
    r.save(path)


def record_refile(path):
    r = start("book.tex", " (fido-vertical-mode 1)")
    r.send("\x13\\section{Aims}\r\x01")
    r.snap("Point in the Aims section", 1.6)
    r.key("\x03\x17", "C-c C-w   refile: every heading of the document is a target", 2.2)
    r.type("cryst", "Type part of the target heading")
    r.key("\r", "RET   Aims is now a subsection of Crystallization", 3.0)
    r.key("\x15\x03\x17", "C-u C-c C-w   only jump to a heading", 1.8)
    r.type("backg", "Type part of the heading")
    r.key("\r", "RET   point is on the Background heading", 2.4)
    r.save(path)


def record_list_items(path):
    r = start("list.tex")
    r.send("\x13Index the\r\x01")
    r.snap("Point in the third item of the list", 1.6)
    r.key(M["up"], "M-<up>   move the item up")
    r.key(M["down"], "M-<down>   move the item down")
    r.key(M["right"], "M-<right>   indent: the item joins a new nested list")
    r.key(M["left"], "M-<left>   outdent: the empty nested list is removed")
    r.key("\x03-", "C-c -   cycle the list type to enumerate")
    r.key("\x03-", "C-c -   cycle the list type to description")
    r.key("\x03-", "C-c -   and back to itemize", 2.4)
    r.save(path)


def record_sparse_tree(path):
    r = start("book.tex")
    r.snap("The whole document", 1.6)
    r.key("\x03/", "C-c /   sparse tree: type a regexp", 1.4)
    r.type("enzyme\\|drops", "C-c /   sparse tree: type a regexp")
    r.key("\r", "RET   only the matches and the headings above them stay", 3.2)
    r.send("\x1bxlatex-structure-sparse-tree-remove")
    r.snap("M-x latex-structure-sparse-tree-remove", 1.6)
    r.key("\r", "RET   the whole document is back", 2.4)
    r.save(path)


RECORDINGS = {
    "section-moves": record_section_moves,
    "refile": record_refile,
    "list-items": record_list_items,
    "sparse-tree": record_sparse_tree,
}

if __name__ == "__main__":
    names = sys.argv[1:] or list(RECORDINGS)
    for name in names:
        if name not in RECORDINGS:
            sys.exit("Unknown recording %s. Choose from: %s" % (name, ", ".join(RECORDINGS)))
        target = os.path.join(IMAGE_DIR, name + ".gif")
        RECORDINGS[name](target)
        print("Wrote", target)
