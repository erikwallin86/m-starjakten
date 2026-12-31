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
  python tokens.py --poker --paper a3               # poker-size cards (as knasregler), 2 A3 sheets/team
  python tokens.py --list                           # show available symbol sets
  python tokens.py --calibrate                      # duplex test page -> build/duplex_test_a4.pdf
  python tokens.py --offset-x 1.5 --offset-y -1     # shift the symbol side [mm], from the test page
  python tokens.py --calibrate --offset-x 1.5 --offset-y -1   # corrected test page: crosses on 0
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
# Extra symbols for 6x6; a separate set so that 'newyear' (and its shuffle) stays unchanged
NEWYEAR36 = NEWYEAR + "1f3c6 1f308 2728 1f9e8 1f37f 1f3a4 1f3b8 1f369".split()
LETTERS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ")
# Colored shapes (fontawesome5 icons): easy to say out loud, e.g. "röd stjärna"
SHAPES = ["faCircle", "faSquare", "faStar", "faHeart", "faMoon", "faPlay"]
COLORS = ["red!85!black", "blue!80!black", "green!55!black", "orange", "violet", "black"]

SYMBOL_SETS = {
    "smileys": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in SMILEYS],
    "animals": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in ANIMALS],
    "newyear": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in NEWYEAR],
    "newyear36": [rf"\twemoji[height=0.6\cellw]{{{c}}}" for c in NEWYEAR36],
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
POKER = (6.3, 8.8)  # [cm] same size as the knasregel cards
POKER_MARGIN = 1.0  # [cm] so that 3x3 fit on A4 and 4x4 on A3
FACIT_HEADER = 5.0  # [cm] title + line schematic above the facit grid
FACIT_ROW_GAP = 0.9  # [cm] room for the return arrows
ROW_TINTS = ["yellow!35", "cyan!22", "magenta!15", "green!22", "orange!28", "blue!12", "red!12"]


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


def build_tex(symbols, rows, cols, w, h, version, paper, offset=(0, 0), sheet=None):
    """rows x cols cards (facit grid); printed on sheets of sheet=(rows, cols) cards each
    (default: all cards on one sheet), each sheet = wave page + mirrored symbol page."""
    srows, scols = sheet or (rows, cols)
    per_sheet = srows * scols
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

    for first in range(0, n, per_sheet):
        cards = list(range(first, min(first + per_sheet, n)))
        # Wave side: card k at position (k - first) on this sheet
        out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}]")
        for k in cards:
            r, c = divmod(k - first, scols)
            out.append(rf"\begin{{scope}}[shift={{{cell_origin(r, c, srows, scols, w, h)}}}]")
            out.extend(wave_paths(k, w, h))
            out.append(rf"\draw[gray, thin] (0,0) rectangle ({w},{h});")
            out.append(rf"\node[anchor=south west, font=\tiny, team] at (0,0) {{{version}}};")
            out.append(r"\end{scope}")
        out.append(r"\end{tikzpicture}\newpage")
        # Symbol side: column-mirrored so it lands behind the right wave,
        # shifted by the measured duplex offset
        out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}, "
                   rf"xshift={offset[0]}mm, yshift={offset[1]}mm]")
        for k in cards:
            r, c = divmod(k - first, scols)
            out.append(rf"\begin{{scope}}[shift={{{cell_origin(r, scols - 1 - c, srows, scols, w, h)}}}]")
            out.append(frame)
            out.append(rf"\node at ({w / 2},{h / 2}) {{{symbols[k]}}};")
            out.append(rf"\node[anchor=south east, font=\tiny, team] at ({w},0) {{{version}}};")
            out.append(r"\end{scope}")
        out.append(r"\end{tikzpicture}\newpage")

    # Page 3: facit, symbols in reading order
    out.extend(facit_tex(symbols, rows, cols, version, color_name, frame_inset=0.07, paper=paper))
    out.append(r"\end{document}")
    return "\n".join(out)

def facit_tex(symbols, rows, cols, version, color_name, frame_inset, paper):
    """Facit page: square cells (not cut out), rows separated by return arrows,
    and a schematic showing that the rows are laid out after each other in one line."""
    page_w, page_h = PAPERS[paper]
    n = rows * cols
    top = page_h / 2 - MARGIN
    g = FACIT_ROW_GAP
    sc = page_w / PAPERS["a4"][0]  # scale header and schematic with the paper
    fw = min((page_w - 2 * MARGIN - 1.2) / cols,
             (page_h - 2 * MARGIN - FACIT_HEADER * sc - (rows - 1) * g) / rows)
    fw = round(fw, 2)
    tint = lambda r: ROW_TINTS[r % len(ROW_TINTS)]
    out = [rf"\setlength{{\cellw}}{{{fw}cm}}",
           r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)},"
           r" ret/.style={-latex, black!60, line width=1.5pt, dash pattern=on 4pt off 3pt, rounded corners=3mm}]",
           rf"\node[font=\Huge\bfseries, anchor=north] at (0,{top}) {{Facit}};",
           rf"\node[font=\large, anchor=north] at (0,{top - 1.1 * sc:.3f}) "
           rf"{{\textcolor{{team}}{{\bfseries Lag {color_name}}} (version {version})}};"]

    # Schematic: grid -> one long line, same row tints
    mw, lw = 0.32 * sc, min(0.32 * sc, 11.5 * sc / n)
    total = cols * mw + 1.6 * sc + n * lw
    x0, yc = -total / 2, top - 3.3 * sc
    grid_h = rows * (mw + 0.06)
    for r in range(rows):
        for c in range(cols):
            y = yc + grid_h / 2 - (r + 1) * (mw + 0.06)
            out.append(rf"\draw[fill={tint(r)}, draw=gray] ({x0 + c * mw:.3f},{y:.3f}) rectangle ++({mw:.3f},{mw:.3f});")
    xa = x0 + cols * mw
    out.append(rf"\draw[-latex, very thick] ({xa + 0.25 * sc:.3f},{yc:.3f}) -- ({xa + 1.35 * sc:.3f},{yc:.3f});")
    xl = xa + 1.6 * sc
    bh = 0.4 * sc
    for k in range(n):
        out.append(rf"\draw[fill={tint(k // cols)}, draw=gray] ({xl + k * lw:.3f},{yc - bh / 2:.3f}) rectangle ++({lw:.3f},{bh:.3f});")
    out.append(rf"\node[font=\scriptsize, below] at ({xl + lw / 2:.3f},{yc - bh / 2:.3f}) {{1}};")
    out.append(rf"\node[font=\scriptsize, below] at ({xl + (n - 0.5) * lw:.3f},{yc - bh / 2:.3f}) {{{n}}};")
    out.append(rf"\node[font=\small, below, align=center] at ({xl + n * lw / 2:.3f},{yc - bh / 2 - 0.35:.3f}) "
               r"{Lägg korten i en lång rad: rad 1, sedan rad 2, \ldots\\ Rätta: vänd korten kring långsidan, som en boksida};")

    # Grid with row gaps and return arrows
    grid_top = top - FACIT_HEADER * sc
    xL, xR = -cols * fw / 2, cols * fw / 2
    row_y = lambda r: grid_top - r * (fw + g) - fw  # south edge of row r
    inset = frame_inset * fw
    for k in range(n):
        r, c = divmod(k, cols)
        out.append(rf"\begin{{scope}}[shift={{({xL + c * fw:.3f},{row_y(r):.3f})}}]")
        out.append(rf"\draw[thick, fill={tint(r)}] (0,0) rectangle ({fw},{fw});")
        out.append(rf"\draw[team, line width=0.05\cellw, rounded corners=0.1\cellw, fill=white] "
                   f"({inset:.3f},{inset:.3f}) rectangle ({fw - inset:.3f},{fw - inset:.3f});")
        out.append(rf"\node at ({fw / 2},{fw / 2}) {{{symbols[k]}}};")
        out.append(rf"\node[anchor=north west, font=\scriptsize, gray] at (0,{fw}) {{{k + 1}}};")
        out.append(r"\end{scope}")
    ym = lambda r: row_y(r) + fw / 2
    out.append(rf"\draw[-latex, line width=1.5pt, black!60] ({xL - 0.6:.3f},{ym(0):.3f}) -- ({xL - 0.05:.3f},{ym(0):.3f});")
    for r in range(rows - 1):
        yg = row_y(r) - g / 2
        out.append(rf"\draw[ret] ({xR + 0.05:.3f},{ym(r):.3f}) -- ({xR + 0.45:.3f},{ym(r):.3f}) -- "
                   rf"({xR + 0.45:.3f},{yg:.3f}) -- ({xL - 0.45:.3f},{yg:.3f}) -- "
                   rf"({xL - 0.45:.3f},{ym(r + 1):.3f}) -- ({xL - 0.05:.3f},{ym(r + 1):.3f});")
    out.append(r"\end{tikzpicture}")
    return out


def compile_tex(tex):
    """Compile to pdf; keep only the pdf (aux, log and the generated tex are removed)."""
    for _ in range(2):  # twice for remember picture
        subprocess.run(["pdflatex", "-interaction=nonstopmode", tex.name],
                       cwd=tex.parent, check=True, stdout=subprocess.DEVNULL)
    for ext in (".aux", ".log", ".tex"):
        tex.with_suffix(ext).unlink(missing_ok=True)


def calibration_tex(paper, offset=(0, 0)):
    """Duplex test page: crosses on page 1, mm rulers behind them on page 2.

    Held against the light with page 2 facing you, the crosses shine through;
    the ruler readings [mm] are the --offset-x / --offset-y to use.
    With an offset, page 2 is shifted like the symbol side: the crosses should then land on 0.
    """
    page_w, page_h = PAPERS[paper]
    dx, dy = page_w / 2 - MARGIN - 1.5, page_h / 2 - MARGIN - 1.5
    points = [(0, 0), (-dx, dy), (dx, dy), (-dx, -dy), (dx, -dy)]
    out = [rf"\documentclass[{paper}paper]{{article}}",
           r"\usepackage[T1]{fontenc}\usepackage[margin=0pt]{geometry}\usepackage{tikz}"
           r"\usepackage[sfdefault]{roboto}\pagestyle{empty}\begin{document}",
           r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}]",
           r"\node[align=center, font=\large] at (0,4) {\bfseries Sida 1: testsida för dubbelsidig utskrift\\[2mm]"
           r"Skriv ut dubbelsidigt (vänd längs långsidan) i 100\,\% skala.\\"
           r"Håll arket mot ljuset med sida 2 mot dig och läs av var kryssen hamnar på linjalerna.};"]
    for x, y in points:
        out.append(rf"\draw[red, line width=0.3mm] ({x - 1},{y}) -- ({x + 1},{y}) ({x},{y - 1}) -- ({x},{y + 1});")
    out.append(r"\end{tikzpicture}\newpage")
    out.append(r"\begin{tikzpicture}[remember picture, overlay, shift={(current page.center)}, "
               rf"xshift={offset[0]}mm, yshift={offset[1]}mm]")
    if offset != (0, 0):
        out.append(rf"\node[font=\large\bfseries, red] at (0,6) {{Korrigerad med x = {offset[0]} mm, y = {offset[1]} mm: kryssen ska hamna på 0}};")
    out.append(r"\node[align=center, font=\large] at (0,4) {\bfseries Sida 2\\[2mm]"
               r"Läs av var det röda krysset syns (mm).\\"
               r"Vågrätt värde = \texttt{--offset-x}, lodrätt värde = \texttt{--offset-y}.\\"
               r"Samma värde vid alla kryss = ren förskjutning. Använd mittkrysset.};")
    for x, y in points:
        x = -x  # long-edge flip mirrors left/right
        out.append(rf"\draw[thin] ({x - 1.5},{y}) -- ({x + 1.5},{y}) ({x},{y - 1.5}) -- ({x},{y + 1.5});")
        for mm in range(-15, 16):
            t = 0.25 if mm % 5 == 0 else 0.12
            out.append(rf"\draw[thin] ({x + mm / 10},{y - t / 2}) -- ++(0,{t}) ({x - t / 2},{y + mm / 10}) -- ++({t},0);")
            if mm % 5 == 0 and mm != 0:
                out.append(rf"\node[font=\tiny, below=1pt] at ({x + mm / 10},{y - 0.12}) {{{mm}}};")
                out.append(rf"\node[font=\tiny, left=1pt] at ({x - 0.12},{y + mm / 10}) {{{mm}}};")
    out.append(r"\end{tikzpicture}\end{document}")
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", default="newyear36", choices=SYMBOL_SETS)
    parser.add_argument("--rows", type=int, default=5)
    parser.add_argument("--cols", type=int, default=6)
    parser.add_argument("--paper", default="a4", choices=PAPERS)
    parser.add_argument("--width", type=float, help="card width [cm] (default: fill the page)")
    parser.add_argument("--aspect", type=float, default=1.3, help="card height / width")
    parser.add_argument("--poker", action="store_true",
                        help="poker-size cards (6.3x8.8 cm, as the knasregler), several sheets per team")
    parser.add_argument("--version", type=int, nargs="+", default=[1, 2, 3, 4, 5],
                        help="one version per team; also the random seed")
    parser.add_argument("--offset-x", type=float, default=0, help="shift symbol side right [mm]")
    parser.add_argument("--offset-y", type=float, default=0, help="shift symbol side up [mm]")
    parser.add_argument("--outdir", default="build", help="output directory (default: build)")
    parser.add_argument("--calibrate", action="store_true", help="make a duplex test page and exit")
    parser.add_argument("--list", action="store_true", help="list symbol sets and exit")
    args = parser.parse_args()

    if args.list:
        for name, syms in SYMBOL_SETS.items():
            print(f"{name:8s} {len(syms)} symbols")
        return

    build = Path(args.outdir)
    build.mkdir(parents=True, exist_ok=True)
    if args.calibrate:
        offset = (args.offset_x, args.offset_y)
        suffix = "" if offset == (0, 0) else f"_x{args.offset_x:g}_y{args.offset_y:g}"
        tex = build / f"duplex_test_{args.paper}{suffix}.tex"
        tex.write_text(calibration_tex(args.paper, offset), encoding="utf-8")
        compile_tex(tex)
        print(tex.with_suffix(".pdf"))
        return

    n = args.rows * args.cols
    pool = SYMBOL_SETS[args.set]
    if n > len(pool):
        parser.error(f"{args.cols}x{args.rows} needs {n} symbols, '{args.set}' has {len(pool)}")
    page_w, page_h = PAPERS[args.paper]
    sheet = None
    if args.poker:
        w, h = POKER
        sheet = (int((page_h - 2 * POKER_MARGIN) // h), int((page_w - 2 * POKER_MARGIN) // w))
    else:
        max_w, max_h = page_w - 2 * MARGIN, page_h - 2 * MARGIN
        w = args.width or math.floor(10 * min(max_w / args.cols, max_h / (args.rows * args.aspect))) / 10
        h = round(w * args.aspect, 2)
        if args.cols * w > max_w or args.rows * h > max_h:
            parser.error(f"{args.cols}x{args.rows} cards of {w}x{h} cm do not fit on {args.paper}")

    for version in args.version:
        symbols = random.Random(version).sample(pool, n)
        size = "_poker" if args.poker else ""
        name = f"tokens_{args.set}_{args.cols}x{args.rows}_{args.paper}{size}_v{version:03d}"
        tex = build / f"{name}.tex"
        tex.write_text(build_tex(symbols, args.rows, args.cols, w, h, version, args.paper,
                                 (args.offset_x, args.offset_y), sheet), encoding="utf-8")
        compile_tex(tex)
        print(f"{build / name}.pdf")


if __name__ == "__main__":
    main()
