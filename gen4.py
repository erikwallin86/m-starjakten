import random
from pathlib import Path
import subprocess

version = 1


# LaTeX-grekiska bokstäver (utan \omicron)
letters = [
    r'\alpha', r'\beta', r'\gamma', r'\delta', r'\epsilon',
    r'\zeta', r'\eta', r'\theta', r'\iota', r'\kappa',
    r'\lambda', r'\mu', r'\nu', r'\xi', r'\varrho',
    r'\pi', r'\rho', r'\sigma', r'\tau', r'\upsilon',
    r'\phi', r'\chi', r'\psi', r'\omega', r'\Omega'
]

random.shuffle(letters)

# Sökväg till ursprungsfil (måste laddas upp först)
base_path = Path("tikz2.tex")
output_path = Path(f"tikz2_{version:03d}.tex")
pdf_output = output_path.with_suffix(".pdf")

# Kontrollera om källfilen finns
if not base_path.exists():
    raise FileNotFoundError("Filen 'tikz2.tex' finns inte. Ladda upp den först.")

# Läs in källrader
lines = base_path.read_text(encoding="utf-8").splitlines()
start = lines[:3]
end = lines[36:]

# Sätt ihop ny LaTeX-kod
output = []
output.extend(start)

# Add version
output.append(f'\\pgfmathtruncatemacro{{\\v}}{{{version}}}')

# % output.append(r'\pgfmathtruncatemacro{\v}{')
# % output.append(f'{version}')
# % output.append(r'}')

output.append(r'\def\greekletterlist{')
for idx, letter in enumerate(letters):
    output.append(f'  {idx}/{letter},')
output.append(r'}')
output.extend(end)

# Spara till ny fil
output_path.write_text("\n".join(output), encoding="utf-8")

# Kör pdflatex
subprocess.run(["pdflatex", "-interaction=nonstopmode", str(output_path)])

pdf_output if pdf_output.exists() else "PDF-generationen misslyckades."
