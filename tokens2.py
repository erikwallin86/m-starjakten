import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

# Inställningar
rows, cols = 5, 5
num_tokens = rows * cols
token_size = 1.0  # tum
token_width = 2 * np.pi  # varje token representerar 2π i x-led

# Standardfärger från matplotlib
default_colors = plt.rcParams['axes.prop_cycle'].by_key()['color']
colors = default_colors[:5]

# Ursprungliga våglängder (dubblas nedan)
original_wavelengths = [1.7, 2.3, 2.9, 3.7, 4.1]
wavelengths = [2 * wl for wl in original_wavelengths]  # dubbla våglängden
omega = [2 * np.pi / wl for wl in wavelengths]  # omräknat till vinkelhastighet

# Startfas för varje färg (så vi håller ihop kontinuitet)
phase_offsets = [0.0] * len(colors)

greek_symbols = [
    'α', 'Β', 'γ', 'Δ', 'ε',
    'Ζ', 'η', 'Θ', 'ι', 'Κ',
    'λ', 'Μ', 'ν', 'Ξ', 'ο',
    'Π', 'ρ', 'Σ', 'τ', 'Υ',
    'φ', 'Χ', 'ψ', 'Ω', 'ς'  # sista: final sigma
]

from plots import save_all_axes, new_fig

# Rita ett token där vågorna matchar föregående token
def draw_aligned_token(ax, idx):
    x = np.linspace(0, token_width, 500)
    for i, color in enumerate(colors):
        y = 0.4 * np.sin(omega[i] * x + phase_offsets[i])
        ax.plot(x / token_width * token_size, y + 0.5, color=color, lw=1)
        # Uppdatera fas så nästa token börjar där denna slutar
        phase_offsets[i] += omega[i] * token_width

        # Facit
        # ax.text(0.5, 0.5, str(idx+1), transform=ax.transAxes,
        #         ha='center', va='center', fontsize=20, alpha=0.3)
        # Greek
        # ax.text(0.5, 0.5, greek_symbols[idx], transform=ax.transAxes,
        #         ha='center', va='center', fontsize=24, fontweight='bold')

    ax.set_xlim(0, token_size)
    ax.set_ylim(0, token_size)
    ax.axis('off')
    ax.add_patch(Rectangle((0, 0), token_size, token_size, fill=False, lw=0.5))

# Skapa PDF med alla tokens
pdf_path = "sinus_tokens_aligned.pdf"
with PdfPages(pdf_path) as pdf:
    # fig, axs = plt.subplots(rows, cols, figsize=(cols * token_size, rows * token_size))
    fig, axs = new_fig(rows, cols, figsize=(cols * token_size, rows * token_size))

    axs = np.array(axs).flatten()
    for i in range(num_tokens):
        draw_aligned_token(axs[i], i)
    fig.tight_layout()
    fig.savefig(pdf_path)
    save_all_axes(fig, pdf_path, delta=0.0, dpi=200)

    # plt.close()

print(f"PDF saved as {pdf_path}")
