"""Chart colors and settings shared by the notebooks."""
import matplotlib.pyplot as plt

BLUE = "#257de0"      # Almaty, clean days, main series
ORANGE = "#f47230"    # bad air days, second series
GRAY = "#666666"      # axis text and reference lines


def set_style():
    """Simple, light chart style used in every figure."""
    plt.rcParams.update({
        "figure.figsize": (9, 4.5),
        "figure.dpi": 110,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#cccccc",
        "axes.labelcolor": GRAY,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": "#ececec",
        "xtick.color": GRAY,
        "ytick.color": GRAY,
        "legend.frameon": False,
        "savefig.bbox": "tight",
    })
