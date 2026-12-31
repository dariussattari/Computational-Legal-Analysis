"""Paper figures: static, print-size, light mode."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import PercentFormatter

from align import Alignment, retention_by_section
from records import Paragraph, Section

SURFACE = "#ffffff"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
HEAT = LinearSegmentedColormap.from_list("heat", [SURFACE, "#9dc3ea", BLUE, "#0b2f5c"])


def apply_style() -> None:
	plt.rcParams.update({
		"font.family": ["Helvetica Neue", "DejaVu Sans"],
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


def section_bounds(paragraphs: list[Paragraph]) -> list[tuple[str, int, int]]:
	"""(section, first index, last index) in order of appearance."""
	result = []
	for i, p in enumerate(paragraphs):
		if result and result[-1][0] == p.section:
			result[-1] = (p.section, result[-1][1], i)
		else:
			result.append((p.section, i, i))
	return result


def short_label(doc: str, section: str, sections: dict[tuple[str, str], Section]) -> str:
	result = sections[(doc, section)].short_label if (doc, section) in sections else section
	return result


def draw_heatmap(ax: plt.Axes, alignment: Alignment, source: list[Paragraph], target: list[Paragraph], sections: dict[tuple[str, str], Section], title: str) -> plt.Axes:
	ax.imshow(alignment.scores, cmap = HEAT, vmin = 0.5, vmax = 1.0, aspect = "auto", interpolation = "nearest")
	for section, first, last in section_bounds(source):
		if first:
			ax.axhline(first - 0.5, color = SURFACE, lw = 1.2)
		ax.text(-1.5, (first + last) / 2, short_label(alignment.source, section, sections), ha = "right", va = "center", fontsize = 6, color = INK_2)
	for section, first, last in section_bounds(target):
		if first:
			ax.axvline(first - 0.5, color = SURFACE, lw = 1.2)
		ax.text((first + last) / 2, -1.5, short_label(alignment.target, section, sections), ha = "left", va = "bottom", fontsize = 6, color = INK_2, rotation = 58)
	ax.set_xticks([])
	ax.set_yticks([])
	for side in ("left", "bottom"):
		ax.spines[side].set_visible(False)
	ax.set_title(title, loc = "left", fontsize = 8.5, fontweight = "semibold", pad = 40)
	ax.set_xlabel("Paragraphs of the replacing memo →", fontsize = 7)
	return ax


def plot_alignment(panels: list[tuple[Alignment, list[Paragraph], list[Paragraph], str]], sections: dict[tuple[str, str], Section], path: Path) -> Path:
	"""Figure 1: similarity heatmaps for the two replacement pairs, with section boundaries."""
	fig, axes = plt.subplots(1, len(panels), figsize = (7.2, 4.2), gridspec_kw = {"wspace": 0.5})
	for ax, (alignment, source, target, title) in zip(np.atleast_1d(axes), panels):
		draw_heatmap(ax, alignment, source, target, sections, title)
	mappable = plt.cm.ScalarMappable(cmap = HEAT, norm = plt.Normalize(0.5, 1.0))
	bar = fig.colorbar(mappable, ax = axes, fraction = 0.02, pad = 0.08)
	bar.set_label("Cosine similarity", fontsize = 7)
	bar.ax.tick_params(labelsize = 6.5)
	fig.subplots_adjust(left = 0.11, right = 0.86, top = 0.8, bottom = 0.09)
	fig.savefig(path)
	plt.close(fig)
	return path


def plot_retention(panels: list[tuple[Alignment, list[Paragraph], str, Alignment | None]], sections: dict[tuple[str, str], Section], path: Path) -> Path:
	"""Figure 2: share of each source section retained in the replacing memo.

	A panel's optional overlay is a second alignment of the same source (for Bybee I,
	against the 2009 Status memo), drawn as a second bar under each section's first.
	"""
	fig, axes = plt.subplots(1, len(panels), figsize = (7.2, 3.3), gridspec_kw = {"wspace": 0.75})
	for ax, (alignment, source, title, overlay) in zip(np.atleast_1d(axes), panels):
		rows = retention_by_section(alignment, source)
		y = np.arange(len(rows))[::-1].astype(float)
		height = 0.36 if overlay else 0.62
		series = [(alignment, rows, BLUE, y + (height / 2 if overlay else 0))]
		if overlay:
			series.append((overlay, retention_by_section(overlay, source), ORANGE, y - height / 2))
		for shown, shown_rows, color, positions in series:
			shares = [retained / count if count else 0 for _, count, retained, _ in shown_rows]
			ax.barh(positions, shares, color = color, height = height, zorder = 2, label = f"matched in {shown.target_label}" if overlay else None)
			for yi, (_, count, retained, _), share in zip(positions, shown_rows, shares):
				ax.text(share + 0.02, yi, f"{retained}/{count}", va = "center", fontsize = 5.5 if overlay else 6.5, color = INK_2)
		ax.set_yticks(y, [short_label(alignment.source, section, sections) for section, *_ in rows], fontsize = 6.5)
		ax.tick_params(axis = "y", length = 0, labelcolor = INK)
		ax.set_xlim(0, 1.15)
		ax.xaxis.set_major_formatter(PercentFormatter(1.0, decimals = 0))
		ax.set_xlabel(f"Paragraphs matched above the control threshold ({alignment.threshold:.2f})", fontsize = 7)
		ax.set_title(title, loc = "left", fontsize = 8.5, fontweight = "semibold")
		ax.grid(axis = "x", color = GRID, lw = 0.8)
		ax.set_axisbelow(True)
		ax.spines["left"].set_visible(False)
		if overlay:
			# Below the axis label: inside the axes it covers the Appendix bar.
			ax.legend(loc = "upper left", bbox_to_anchor = (-0.02, -0.2), ncol = 2, columnspacing = 1.2, borderaxespad = 0, fontsize = 6, frameon = False, handlelength = 1.2)
	fig.subplots_adjust(left = 0.13, right = 0.98, top = 0.92, bottom = 0.21)
	fig.savefig(path)
	plt.close(fig)
	return path
