"""Render a scientific figure for the two proposed rules. Requires Matplotlib."""
from pathlib import Path
from itertools import product
from ask import predictions
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

def draw(path):
    words = [''.join(w) for w in product("LR", repeat=4)]
    dark, ink, sub = "#0b1622", "#f1f5f9", "#a0b3c6"
    cont, cap, grid = "#70e3cb", "#ffc475", "#2c4154"
    fig = plt.figure(figsize=(8.4, 8.9), facecolor=dark)
    title = dict(ha="left", va="top", transform=fig.transFigure)
    fig.text(.063, .957, "One measurement left", color=ink, weight="bold", size=24, **title)
    fig.text(.065, .900, "Both rules fit all 15 observations. Where do their predictions split?",
             color="#c9d6e2", size=12, **title)
    keys = [Line2D([], [], marker=m, linestyle="None", color=c, markersize=9, label=l)
            for m, c, l in [("o", cont, "Keeps adding"), ("D", cap, "Stops at a ceiling"),
                            ("o", sub, "Same prediction")]]
    fig.legend(handles=keys, loc="upper left", bbox_to_anchor=(.049, .867), ncol=3,
               fontsize=11.5, labelcolor=ink, frameon=False, handlelength=1, columnspacing=1.85)
    ax = fig.add_axes([.197, .115, .749, .678], facecolor=dark)
    ax.set_xlim(-.025, .761)
    ax.set_ylim(15.75, -.75)
    ax.set_yticks(range(len(words)), labels=words, family="monospace", size=12)
    ax.tick_params(axis="both", colors=sub, length=0, pad=8)
    ax.set_xticks([k/10 for k in range(8)], labels=[f"{k/10:.1f}" for k in range(8)], size=11)
    ax.set_xlabel("Predicted downward shift (drawing units)", color=ink, fontsize=12, labelpad=13)
    ax.spines[:].set_visible(False)
    ax.grid(axis="x", color=grid, lw=.7)
    for i, word in enumerate(words):
        a, b = predictions(word)
        ax.hlines(i, 0, .737, lw=.6, color=grid)
        if a == b:
            ax.scatter(float(a), i, c=sub, s=52, zorder=3)
        else:
            ax.get_yticklabels()[i].set(color=ink, weight="bold")
            ax.axhspan(i-.46, i+.46, facecolor="#1d3340", zorder=0)
            ax.plot([float(a), float(b)], [i,i], lw=2.5, color=ink)
            ax.scatter(float(a), i, c=cont, s=112, zorder=4)
            ax.scatter(float(b), i, c=cap, marker="D", s=91, zorder=4)
            ax.text(.015, i, f"Gap of {float(a-b):.6f}", va="center", color=ink, size=11.5,
                    weight="bold", bbox=dict(facecolor="#1d3340", pad=2, edgecolor="none"))
    fig.savefig(path, dpi=170, facecolor=dark)
    plt.close(fig)

if __name__ == "__main__":
    draw(Path(__file__).parent / "media" / "one-measurement.png")
