"""Generate token cards and facit for the Mästarjakten final.

Each card has a symbol on the front and a piece of five continuous sine
waves on the back. Placed in the right order (as given by the facit, read
row-wise) and flipped sideways, the waves line up across all cards.

Output per version (one version per team): build/tokens_<set>_<cols>x<rows>_<paper>_v<NNN>.pdf
Each team has its own color: a frame around every symbol, and on the facit.
  page 1: wave side (with cut lines and version number)
  page 2: symbol side, mirrored for long-edge duplex printing
  page 3: facit

Examples:
  python tokens.py                                  # 5x5 newyear on A4, teams 1-5
  python tokens.py --paper a3 --version 2           # only team 2, A3 for laminating
  python tokens.py --list                           # show available symbol sets
"""
import argparse
import math
import random
import subprocess
from pathlib import Path

# Twemoji code points (rendered with the twemojis package)
SMILEYS = """1f600 1f602 1f60d 1f60e 1f621 1f62d 1f631 1f634 1f637 1f60b 1f61c 1f914
1f92f 1f973 1f976 1f975 1f92a 1f644 1f62c 1f633 1f922 1f927 1f920 1f913 1f607 1f608
1f480 1f47d 1f916 1f921 1f4a9 1f47b""".split()
ANIMALS = """1f436 1f431 1f42d 1f430 1f98a 1f43b 1f43c 1f428 1f42f 1f981 1f42e 1f437
1f438 1f435 1f414 1f427 1f989 1f984 1f41d 1f40c 1f419 1f422 1f40d 1f988 1f433 1f42c
1f98b 1f985 1f418 1f992""".split()
NEWYEAR = """1f386 1f387 1f389 1f38a 1f37e 1f942 1f381 1f388 2b50 2744 26c4 1f384
1f514 23f0 1f319 1f680 1f3a9 1f451 1f382 1f36d 1f36c 1f370 1f3b5 1f3ba 1f941 1f52e
1f3b2 1f3af""".split()
LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
# Colored shapes (fontawesome5 icons): easy to say out loud, e.g. "röd stjärna"
SHAPES = ["faCircle", "faSquare", "faStar", "faHeart", "faMoon", "faPlay"]
COLORS = ["red!85!black", "blue!80!black", "green!55!black", "orange", "violet", "black"]

SYMBOL_SETS = {
    "smileys": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in SMILEYS],
    "animals": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in ANIMALS],
    "newyear": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in NEWYEAR],
    "letters": [rf"\symfont {c}" for c in LETTERS],
    "shapes": [rf"\symfont\color{{{c}}}\{s}" for s in SHAPES for c in COLORS],
}

# Waves: one card is 2*pi wide in wave coordinates
WAVE_COLORS = ["1F77B4", "FF7F0E", "2CA02C", "D62728", "9467BD"]
WAVELENGTHS = [2 * wl for wl in [1.7, 2.3, 2.9, 3.7, 4.1]]
POINTS_PER_CARD = 60

# Team colors, version 1, 2, ... (name shown on the facit)
TEAM_COLORS = [("röd", "red!80!black"), ("blå", "blue!75!black"), ("grön", "green!50!black"),
               ("orange", "orange!90!black"), ("lila", "violet!80!black")]

PAPERS = {"a4": (21.0, 29.7), "a3": (29.7, 42.0)}  # [cm]
MARGIN = 1.5  # [cm], keeps printers and duplex offset happy
FACIT_TITLE = 2.5  # [cm] room for the facit heading


def wave_paths(k, w, h):
    """TikZ draw commands for the waves on card k (card size w x h cm)."""
    cmds = []
    for color, wl in zip(WAVE_COLORS, WAVELENGTHS):
        omega = 2 * math.pi / wl
        coords = []
        for p in range(POINTS_PER_CARD + 1):
            t = p / POINTS_PER_CARD
            x = (k + t) * 2 * math.pi
            y = 0.5 + 0.38 * math.sin(omega * x)
            coords.append(f"({t * w:.3f},{y * h:.3f})")
        cmds.append(rf"\draw[wave, color={{rgb,255:red,{int(color[:2], 16)};"
                    rf"green,{int(color[2:4], 16)};blue,{int(color[4:], 16)}}}] "
                    f"plot coordinates {{{' '.join(coords)}}};")
    return cmds


def cell_origin(row, col, rows, cols, w, h):
    """South-west corner of a cell, grid centered on the page."""
    x = (col - cols / 2) * w
    y = (rows / 2 - row - 1) * h
    return f"({x:.3f}cm,{y:.3f}cm)"


def build_tex(symbols, rows, cols, w, h, version, paper):
    color_name, color = TEAM_COLORS[(version - 1) % len(TEAM_COLORS)]
    inset = 0.07 * w
    frame = (rf"\draw[team, line width=0.05\cellw, rounded corners=0.1\cellw] "
             f"({inset:.3f},{inset:.3f}) rectangle ({w - inset:.3f},{h - inset:.3f});")
    n = rows * cols
    out = [r"""\documentclass[PAPER]{article}
\usepackage[T1]{fontenc}
\usepackage[margin=0pt]{geometry}
\usepackage{tikz}
\usepackage{twemojis}
\usepackage{fontawesome5}
\usepackage[sfdefault]{roboto}
\pagestyle{empty}
\newlength{\cellw}""".replace("PAPER", f"{paper}paper"),
           rf"\setlength{{\cellw}}{{{w}cm}}",
           r"""\newcommand{\symfont}{\fontsize{0.55\cellw}{0.55\cellw}\selectfont\bfseries}
\tikzset{wave/.style={line width=0.04\cellw, line cap=round}}""",
           rf"\colorlet{{team}}{{{color}}}",
           r"\begin{document}"]

    # Page 1: wave side. Card k sits at reading position k.
    out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}]")
    for k in range(n):
        r, c = divmod(k, cols)
        out.append(rf"\begin{{scope}}[shift={{{cell_origin(r, c, rows, cols, w, h)}}}]")
        out.extend(wave_paths(k, w, h))
        out.append(rf"\draw[gray, thin] (0,0) rectangle ({w},{h});")
        out.append(rf"\node[anchor=south west, font=\tiny, team] at (0,0) {{{version}}};")
        out.append(r"\end{scope}")
    out.append(r"\end{tikzpicture}\newpage")

    # Page 2: symbol side, column-mirrored so it lands behind the right wave
    out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}]")
    for k in range(n):
        r, c = divmod(k, cols)
        out.append(rf"\begin{{scope}}[shift={{{cell_origin(r, cols - 1 - c, rows, cols, w, h)}}}]")
        out.append(frame)
        out.append(rf"\node at ({w / 2},{h / 2}) {{{symbols[k]}}};")
        out.append(rf"\node[anchor=south east, font=\tiny, team] at ({w},0) {{{version}}};")
        out.append(r"\end{scope}")
    out.append(r"\end{tikzpicture}\newpage")

    # Page 3: facit, symbols in reading order
    out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}]")
    top = rows / 2 * h
    out.append(rf"\node[font=\Huge\bfseries, above] at (0,{top + 1.5}cm) {{Facit}};")
    out.append(rf"\node[font=\large, above] at (0,{top + 0.4}cm) "
               rf"{{\textcolor{{team}}{{\bfseries Lag {color_name}}} (version {version}) -- läs radvis från vänster till höger}};")
    for k in range(n):
        r, c = divmod(k, cols)
        out.append(rf"\begin{{scope}}[shift={{{cell_origin(r, c, rows, cols, w, h)}}}]")
        out.append(rf"\draw[thick] (0,0) rectangle ({w},{h});")
        out.append(frame)
        out.append(rf"\node at ({w / 2},{h / 2}) {{{symbols[k]}}};")
        out.append(rf"\node[anchor=north west, font=\scriptsize, gray] at (0,{h}) {{{k + 1}}};")
        out.append(r"\end{scope}")
    out.append(r"\end{tikzpicture}")
    out.append(r"\end{document}")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", default="newyear", choices=SYMBOL_SETS)
    parser.add_argument("--rows", type=int, default=5)
    parser.add_argument("--cols", type=int, default=5)
    parser.add_argument("--paper", default="a4", choices=PAPERS)
    parser.add_argument("--width", type=float, help="card width [cm] (default: fill the page)")
    parser.add_argument("--aspect", type=float, default=1.3, help="card height / width")
    parser.add_argument("--version", type=int, nargs="+", default=[1, 2, 3, 4, 5],
                        help="one version per team; also the random seed")
    parser.add_argument("--list", action="store_true", help="list symbol sets and exit")
    args = parser.parse_args()

    if args.list:
        for name, syms in SYMBOL_SETS.items():
            print(f"{name:8s} {len(syms)} symbols")
        return

    n = args.rows * args.cols
    pool = SYMBOL_SETS[args.set]
    if n > len(pool):
        parser.error(f"{args.cols}x{args.rows} needs {n} symbols, '{args.set}' has {len(pool)}")
    page_w, page_h = PAPERS[args.paper]
    max_w, max_h = page_w - 2 * MARGIN, page_h - 2 * MARGIN - FACIT_TITLE
    w = args.width or round(min(max_w / args.cols, max_h / (args.rows * args.aspect)), 1)
    h = round(w * args.aspect, 2)
    if args.cols * w > max_w or args.rows * h > max_h:
        parser.error(f"{args.cols}x{args.rows} cards of {w}x{h} cm do not fit on {args.paper}")

    build = Path("build")
    build.mkdir(exist_ok=True)
    for version in args.version:
        symbols = random.Random(version).sample(pool, n)
        name = f"tokens_{args.set}_{args.cols}x{args.rows}_{args.paper}_v{version:03d}"
        tex = build / f"{name}.tex"
        tex.write_text(build_tex(symbols, args.rows, args.cols, w, h, version, args.paper),
                       encoding="utf-8")
        for _ in range(2):  # twice for remember picture
            subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name],
                           cwd=build, check=True, stdout=subprocess.DEVNULL)
        print(f"{build / name}.pdf")


if __name__ == "__main__":
    main()
