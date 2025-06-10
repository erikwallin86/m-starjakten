import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle
import numpy as np

# Settings
rows, cols = 5, 5
num_tokens = rows * cols
token_size = 1.0  # inch
colors = ['red', 'orange', 'yellow', 'green', 'blue']

# Define fixed wavelengths per color (some odd/irrational-like numbers)
a = 1/2
wavelengths = [1.7*a, 2.3*a, 2.9*a, 3.7*a, 4.1*a]  # one per color

# Draw a single token
def draw_colored_token(ax, idx):
    x = np.linspace(0, 2 * np.pi, 500)
    for i, color in enumerate(colors):
        wl = wavelengths[i]
        phase = idx * 0.3 + i  # pseudo-random phase based on index and color
        y = 0.4 * np.sin(wl * x + phase)
        ax.plot(x / (2 * np.pi) * token_size, y + 0.5, color=color, lw=1)

    ax.set_xlim(0, token_size)
    ax.set_ylim(0, token_size)
    ax.axis('off')
    ax.add_patch(Rectangle((0, 0), token_size, token_size, fill=False, lw=0.5))

# Generate the PDF
pdf_path = "sinus_tokens_colored.pdf"
with PdfPages(pdf_path) as pdf:
    fig, axs = plt.subplots(rows, cols, figsize=(cols * token_size, rows * token_size))
    axs = axs.flatten()
    for i in range(num_tokens):
        draw_colored_token(axs[i], i)
    plt.tight_layout()
    pdf.savefig(fig)
    plt.close()

pdf_path
