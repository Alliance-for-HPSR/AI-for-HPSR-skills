#!/usr/bin/env python3
"""Render a static AIIM matrix PNG from the same JSON used by the HTML template.

Usage: python render_matrix.py data.json out.png [--pathways]

The JSON is the object embedded in the HTML template's #aiim-data tag:
{ "title": ..., "objective": ..., "types": [...], "actors": [ {name, short, type,
  interest 0-100, alignment 0-100, influential, accessible, parked, pathway...} ] }
"""
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

PALETTE = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100",
           "#e87ba4", "#008300", "#4a3aa7", "#e34948"]
INFLUENCE = "#d03b3b"   # red circle = most influential (AIIM convention)
ACCESS = "#0ca30c"      # green circle = direct relationship
INK, INK2, MUTED, GRID, AXIS = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_paths = "--pathways" in sys.argv
    src, out = args[0], args[1] if len(args) > 1 else "aiim-matrix.png"
    data = json.load(open(src))
    types = data.get("types") or sorted({a.get("type", "Other") for a in data["actors"]})
    color = {t: PALETTE[i % len(PALETTE)] for i, t in enumerate(types)}
    plotted = [a for a in data["actors"] if not a.get("parked")]

    fig, ax = plt.subplots(figsize=(11, 8), dpi=200)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#fcfcfb")
    ax.set_xlim(0, 100); ax.set_ylim(0, 100)
    ax.axvline(50, color=GRID, lw=1, zorder=1)
    ax.axhline(50, color=GRID, lw=1, zorder=1)
    for side in ax.spines.values():
        side.set_color(AXIS)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlabel("Interest (engagement — for or against)  →", color=INK2, fontsize=12, labelpad=14)
    ax.set_ylabel("Alignment  →", color=INK2, fontsize=12, labelpad=14)
    for x, ha, t in [(1, "left", "Low"), (99, "right", "High")]:
        ax.text(x, -4.5, t, color=MUTED, fontsize=9, ha=ha, va="top", clip_on=False)
        ax.text(-2.5, x, t, color=MUTED, fontsize=9, ha="right",
                va="bottom" if x < 50 else "top", clip_on=False)
    hints = [(2, 97, "left", "Aligned but disengaged — raise the issue’s importance"),
             (98, 97, "right", "Allies — build alliances & communities of practice"),
             (2, 3, "left", "Unaware / indifferent — communicate & inform"),
             (98, 3, "right", "Opponents — challenge, lobby, negotiate, neutralise")]
    for x, y, ha, txt in hints:
        ax.text(x, y, txt, color=MUTED, fontsize=8, style="italic", ha=ha,
                va="top" if y > 50 else "bottom", zorder=1)

    if show_paths:
        for a in plotted:
            pw = a.get("pathway")
            if not pw:
                continue
            if pw.get("hold"):
                ax.add_patch(plt.Circle((a["interest"], a["alignment"]), 5.5,
                             fill=False, ec=INK2, ls=(0, (3, 3)), lw=1.2, zorder=2))
            elif pw.get("to"):
                ax.add_patch(FancyArrowPatch(
                    (a["interest"], a["alignment"]),
                    (pw["to"]["interest"], pw["to"]["alignment"]),
                    arrowstyle="-|>", mutation_scale=14, color=INK2,
                    ls=(0, (4, 3)), lw=1.4, zorder=2, shrinkA=10, shrinkB=2))

    for a in plotted:
        x, y = a["interest"], a["alignment"]
        if a.get("influential"):
            ax.scatter([x], [y], s=620, facecolors="none",
                       edgecolors=INFLUENCE, linewidths=2.0, zorder=3)
        if a.get("accessible"):
            ax.scatter([x], [y], s=1050 if a.get("influential") else 620,
                       facecolors="none", edgecolors=ACCESS, linewidths=2.0, zorder=3)
        ax.scatter([x], [y], s=130, color=color.get(a.get("type", "Other"), PALETTE[0]),
                   edgecolors="white", linewidths=1.4, zorder=4)
        ax.annotate(a.get("short") or a["name"], (x, y),
                    xytext=(0, -13 if not (a.get("influential") or a.get("accessible")) else -17),
                    textcoords="offset points", ha="center", va="top",
                    fontsize=8.5, color=INK, zorder=5,
                    path_effects=None)

    handles = [plt.Line2D([], [], marker="o", ls="", color=color[t],
                          markeredgecolor="white", markersize=9, label=t) for t in types]
    handles += [
        plt.Line2D([], [], marker="o", ls="", markerfacecolor="none",
                   markeredgecolor=INFLUENCE, markeredgewidth=2, markersize=12,
                   label="Most influential"),
        plt.Line2D([], [], marker="o", ls="", markerfacecolor="none",
                   markeredgecolor=ACCESS, markeredgewidth=2, markersize=12,
                   label="Direct relationship"),
    ]
    if show_paths:
        handles.append(plt.Line2D([], [], ls=(0, (4, 3)), color=INK2,
                                  label="Desired pathway"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.10),
              ncol=min(4, len(handles)), frameon=False, fontsize=9,
              labelcolor=INK2)

    ax.set_title(data.get("title", "AIIM stakeholder matrix"),
                 color=INK, fontsize=13, pad=14)
    fig.tight_layout()
    fig.savefig(out, bbox_inches="tight", facecolor="white")
    print(f"wrote {out}")
    parked = [a["name"] for a in data["actors"] if a.get("parked")]
    if parked:
        print("parked (needs evidence, list them in the doc):", ", ".join(parked))


if __name__ == "__main__":
    main()
