"""Paper figures: static, print-size, light mode."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
NULL = "#d6d5ce"


def apply_style() -> None:
	plt.rcParams.update({
		"font.family": "sans-serif",
		"font.sans-serif": ["Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
		"font.size": 8,
		"text.color": INK,
		"axes.facecolor": SURFACE,
		"axes.edgecolor": AXIS,
		"axes.labelcolor": INK_2,
		"axes.linewidth": 0.8,
		"axes.spines.top": False,
		"axes.spines.right": False,
		"xtick.color": AXIS,
		"ytick.color": AXIS,
		"xtick.labelcolor": INK_2,
		"ytick.labelcolor": INK_2,
		"figure.facecolor": SURFACE,
		"savefig.facecolor": SURFACE,
		"savefig.dpi": 300,
	})


def plot_deltas(rows: list[tuple[str, float, float]], null: dict[str, np.ndarray], path: Path) -> Path:
	"""Figure 1: delta per case (A) and the permutation null for each (B)."""
	fig, (left, right) = plt.subplots(1, 2, figsize = (7.0, 3.0), gridspec_kw = {"wspace": 0.45, "width_ratios": [1.1, 1]})
	y = np.arange(len(rows))[::-1]
	for yi, (label, delta, p) in zip(y, rows):
		left.barh(yi, delta, color = ORANGE if delta > 0 else BLUE, height = 0.6, zorder = 2)
		left.text(delta + (0.3 if delta >= 0 else -0.3), yi, f"{delta:+.1f}  (p = {p:.3f})", va = "center", ha = "left" if delta >= 0 else "right", fontsize = 7, color = INK_2)
	left.axvline(0, color = AXIS, lw = 0.8)
	left.set_yticks(y, [r[0] for r in rows])
	left.tick_params(axis = "y", length = 0, labelcolor = INK)
	left.set_xlabel("Δ: controlling opinion's lean toward Smith's third-party reasoning\nover Smith's dissents, relative to the separate opinions")
	left.set_title("A. Divided privacy cases, Jones to Chatrie", loc = "left", fontsize = 8.5, fontweight = "semibold")
	limit = max(abs(r[1]) for r in rows) * 1.9
	left.set_xlim(-limit, limit)
	left.spines["left"].set_visible(False)
	left.grid(axis = "x", color = GRID, lw = 0.8)
	left.set_axisbelow(True)

	for (label, delta, p), color in zip(rows, plt.cm.tab10.colors):
		right.hist(null[label], bins = 40, histtype = "step", color = NULL, lw = 0.8, zorder = 1)
		right.axvline(delta, color = ORANGE if delta > 0 else BLUE, lw = 1.5, zorder = 3)
		right.text(delta, right.get_ylim()[1] * 0.98, label.split(" ")[0], rotation = 90, va = "top", ha = "right", fontsize = 6.5, color = INK_2)
	right.set_xlabel("Δ under random splits of Smith's paragraphs")
	right.set_ylabel("Random splits")
	right.set_title("B. Permutation null", loc = "left", fontsize = 8.5, fontweight = "semibold")
	right.grid(axis = "y", color = GRID, lw = 0.8)
	right.set_axisbelow(True)
	fig.subplots_adjust(left = 0.13, right = 0.98, top = 0.88, bottom = 0.25)
	fig.savefig(path)
	plt.close(fig)
	return path


def plot_positions(rows: list[tuple[str, str, float]], path: Path) -> Path:
	"""Figure 2: every opinion and outside text on the one axis from Smith's dissents to its third-party reasoning."""
	fig, ax = plt.subplots(figsize = (7.0, 3.2))
	y = np.arange(len(rows))[::-1]
	colors = {"majority": ORANGE, "dissent": BLUE, "text": INK_2}
	for yi, (label, kind, score) in zip(y, rows):
		color = colors.get(kind, MUTED)
		ax.plot(score, yi, "o", ms = 6, mfc = color, mec = SURFACE, mew = 1.2, zorder = 3)
		ax.hlines(yi, 0, score, color = color, lw = 0.8, alpha = 0.5, zorder = 2)
	ax.axvline(0, color = AXIS, lw = 0.8)
	ax.set_yticks(y, [r[0] for r in rows], fontsize = 6.8)
	ax.tick_params(axis = "y", length = 0, labelcolor = INK)
	# Mathtext arrows: Helvetica Neue has no arrow glyphs.
	ax.set_xlabel(r"$\leftarrow$ sounds like Smith's dissents        sounds like Smith's third-party reasoning $\rightarrow$")
	ax.spines["left"].set_visible(False)
	ax.grid(axis = "x", color = GRID, lw = 0.8)
	ax.set_axisbelow(True)
	fig.subplots_adjust(left = 0.4, right = 0.98, top = 0.97, bottom = 0.16)
	fig.savefig(path)
	plt.close(fig)
	return path
