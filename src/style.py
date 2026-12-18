"""Shared settings for the Almaty figures."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter

INK = "#172C43"
BLUE = "#116F79"
ORANGE = "#B64B23"
GRAY = "#475F72"
LIGHT = "#B2C7D1"

FEATURE_NAMES = {
    "season_cos": "Season (cosine)", "season_sin": "Season (sine)",
    "pm25_today": "PM2.5 today", "pm25_yesterday": "PM2.5 yesterday",
    "pm25_3day_avg": "3-day PM2.5 average", "pm25_7day_avg": "7-day PM2.5 average",
    "temp_mean": "Mean temperature", "temp_min": "Minimum temperature",
    "wind_max": "Maximum wind speed", "rain": "Precipitation",
}


def set_style():
    plt.rcParams.update({
        "figure.figsize": (10, 4.4), "figure.dpi": 100, "savefig.dpi": 190,
        "savefig.bbox": "tight", "savefig.pad_inches": 0.18,
        "font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
        "axes.titlelocation": "left", "axes.titleweight": "bold",
        "axes.titlesize": 14, "axes.titlepad": 14, "axes.labelpad": 8,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.edgecolor": LIGHT, "axes.labelcolor": GRAY, "axes.axisbelow": True,
        "axes.grid": True, "axes.grid.axis": "y", "grid.color": "#E0E8EB",
        "xtick.color": GRAY, "ytick.color": GRAY, "xtick.major.size": 0,
        "ytick.major.size": 0, "xtick.major.pad": 7, "ytick.major.pad": 6,
        "legend.frameon": False, "legend.fontsize": 10,
    })


def percent_axis(ax):
    ax.set_ylim(0, 110)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))


def finish(fig, name):
    folder = Path("../figures")
    folder.mkdir(exist_ok=True)
    fig.savefig(folder / (name + ".png"))
    plt.show()
