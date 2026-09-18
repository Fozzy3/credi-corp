"""One consistent look for every chart that lands in the deck. Gray everything, one accent color."""

from pathlib import Path

import matplotlib.pyplot as plt

ACCENT = "#E4002B"  # one highlight color; everything else stays gray
GRAY = "#9AA0A6"


def setup() -> None:
    plt.rcParams.update({
        "figure.figsize": (9, 5),
        "figure.dpi": 110,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.3,
        "axes.titlesize": 14,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "font.size": 11,
        "legend.frameon": False,
        "axes.prop_cycle": plt.cycler(color=[ACCENT, GRAY, "#5F6368", "#BDC1C6", "#3C4043"]),
    })


def save(fig, name: str, folder: str = "deck/img") -> Path:
    """deck/img/<name>.png at print resolution. Returns the path to drop into the Marp slide."""
    out = Path(folder) / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=200, bbox_inches="tight")
    return out
