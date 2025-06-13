import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.cm as cm
matplotlib.pyplot.switch_backend('Agg')  # To run on keb
import colorcet as cc
import matplotlib.ticker as plticker


def new_fig(nrows=1, ncols=1, **kwargs):
    """Create a new matplotlib figure containing one axis

    Return:
      (fig, ax) or (fig, list[ax])
    """
    fig = Figure(**kwargs)
    FigureCanvas(fig)
    if nrows == 1 and ncols == 1:
        # Create a single axis
        ax = fig.add_subplot(1, 1, 1)
        return fig, ax
    else:
        # Create a list of axes
        axs = [fig.add_subplot(nrows, ncols, index) for index in
               range(1, nrows*ncols+1)]
        return fig, axs


def new_3d_fig(**kwargs):
    """ Test 3D subplot """
    fig = Figure(**kwargs)
    FigureCanvas(fig)
    ax = fig.add_subplot(111, projection='3d')

    return fig, ax


def save_all_axes(fig, base_filename, ticks_in=True, delta=0.05,
                  dx=None, dy=None, clear_legend=False, axis_off=False,
                  dpi=None, **savefig_kwargs):
    '''
    Save all axes as separate images.

    Args:
      ...
      delta:
      dx: explicity delta in x
      dy: explicity delta in y
    '''
    for i, ax in enumerate(fig.get_axes()):
        if ticks_in:
            ax.tick_params(direction="in", which='both')

        if axis_off:
            ax.axis('off')

        # Print limits
        print(f"#### {base_filename} ####")
        print(f"  (ax.get_xlim(), ax.get_ylim()):{(ax.get_xlim(), ax.get_ylim())}")

        if clear_legend:
            legend = ax.get_legend()
            if legend:
                for text in legend.get_texts():
                    text.set_text(' '*int(1.5*len(text.get_text())))

        filename = base_filename.replace('.pdf', '_{:01d}.pdf'.format(i))
        save_subfig(fig, ax, filename, delta=delta, dpi=dpi, **savefig_kwargs)


def strip_axis(ax):
    '''
    Remove all labels etc. from axis
    '''
    ax.set_yticklabels([])
    ax.set_xticklabels([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.set_title("")
    try:
        ax.get_legend().remove()
    except AttributeError:
        pass


def strip_figure(fig):
    '''
    Remove all visible text from figure
    '''
    for txt in fig.texts:
        txt.set_visible(False)
        txt.set_text("")


def save_subfig(fig, ax, filename, delta=0.05, extent=None, dx=None, dy=None,
                dpi=None, **savefig_kwargs):
    '''
    Save subfigure containing axis
    '''
    if extent is None:
        extent = get_bbox(fig, ax, delta, dx, dy)
        print("extent:{}".format(extent))
        print("extent.width:{}".format(extent.width))
        print("extent.height:{}".format(extent.height))
    fig.savefig(filename, bbox_inches=extent, dpi=dpi, **savefig_kwargs)


def get_bbox(fig, ax, delta=0.05, dx=None, dy=None):
    '''
    Calculate bounding box around axis
    '''
    extent = ax.get_window_extent().transformed(
        fig.dpi_scale_trans.inverted())
    # get points
    p = extent.get_points()
    # Calculate new extent
    x0 = p[0, 0]
    y0 = p[0, 1]
    w = p[1, 0] - x0
    h = p[1, 1] - y0
    # d = delta
    dx = delta if dx is None else dx
    dy = delta if dy is None else dy
    extent = extent.from_bounds(x0 - dx, y0 - dy, w + 2 * dx, h + 2 * dy)

    return extent
