"""Paper figures: static, print-size, light mode (the CSVs are the table view)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

import model
import settings
from records import Application, Error

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
EMPTY = "#eeede8"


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


def plot_persistence(errors: list[Error], applications: list[Application], path: Path) -> Path:
	"""Figure 1: which of the 17 errors sat in which application, colored by who could have caught it."""
	fig, ax = plt.subplots(figsize = (7.0, 4.2))
	colors = {"case_team_knowledge": ORANGE, "woods_file": BLUE}
	for row, error in enumerate(errors):
		y = len(errors) - row
		for application in applications:
			present = error.present_in(application.seq)
			color = colors[error.catchable_by] if present else EMPTY
			ax.add_patch(plt.Rectangle((application.seq - 0.42, y - 0.4), 0.84, 0.8, color = color, zorder = 2))
		ax.text(0.45, y, f"{error.item}. {error.error[:72].rstrip()}…" if len(error.error) > 72 else f"{error.item}. {error.error}", ha = "right", va = "center", fontsize = 6.6, color = INK)

	ax.set_xlim(0.4, len(applications) + 0.6)
	ax.set_ylim(0.3, len(errors) + 0.7)
	ax.set_xticks([a.seq for a in applications], [f"{a.label.replace('Renewal No. ', 'Renewal ')}\n{a.date:%b %Y}\n{a.fbi_certifier} / {a.doj_approver}" for a in applications])
	ax.set_yticks([])
	ax.tick_params(axis = "x", length = 0, labelsize = 6.5)
	for side in ("left", "bottom"):
		ax.spines[side].set_visible(False)
	handles = [
		Patch(color = ORANGE, label = "Catchable only with the case team's own knowledge"),
		Patch(color = BLUE, label = "Catchable from the application's Woods File"),
		Patch(color = EMPTY, label = "Not yet present"),
	]
	fig.legend(handles = handles, loc = "upper left", bbox_to_anchor = (0.02, 0.995), ncol = 3, frameon = False, fontsize = 7, handlelength = 1.4)
	fig.subplots_adjust(left = 0.56, right = 0.98, top = 0.92, bottom = 0.1)
	fig.savefig(path)
	plt.close(fig)
	return path


def plot_redundancy(ax: plt.Axes, cases: list[dict]) -> plt.Axes:
	reviewers = np.arange(1, settings.K_AXIS_MAX + 1)
	for case in cases:
		beta, color = case["beta"], case["color"]
		ax.plot(reviewers, model.get_miss_probability(reviewers, settings.DETECT_P, beta), color = color, lw = 2, zorder = 2, label = f"{case['label']} (β̂ = {beta:.2f})")
		ax.axhline(model.get_miss_floor(settings.DETECT_P, beta), color = color, lw = 0.8, alpha = 0.45, zorder = 1)
		k = case["reviewers"]
		miss = model.get_miss_probability(k, settings.DETECT_P, beta)
		ax.plot(k, miss, "o", ms = 7, mfc = color, mec = SURFACE, mew = 1.5, zorder = 3)
		ax.annotate(f"k = {k}: {miss:.0%}", (k, miss), xytext = (-6 if k > 8 else 6, 6), textcoords = "offset points", fontsize = 7, color = INK_2, ha = "right" if k > 8 else "left")
		lo, hi = case["interval"]
		ax.fill_between(reviewers, model.get_miss_probability(reviewers, settings.DETECT_P, lo), model.get_miss_probability(reviewers, settings.DETECT_P, hi), color = color, alpha = 0.12, lw = 0, zorder = 1)
	ax.set_title("A. Redundancy with β estimated from each case", loc = "left", fontsize = 8.5, fontweight = "semibold")
	ax.set_xlabel("Legal reviewers (k)")
	ax.set_ylabel(f"Chance a given error survives review (p = {settings.DETECT_P})")
	ax.set_xticks([1, 4, 8, 12, 16])
	ax.set_ylim(0, 0.62)
	ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals = 0))
	ax.legend(loc = "upper right", frameon = False, fontsize = 6.5, handlelength = 1.4)
	return ax


def plot_persistence_bars(ax: plt.Axes, errors: list[Error], applications: list[Application]) -> plt.Axes:
	stats = model.get_persistence(errors, len(applications))
	x = np.arange(1, len(applications) + 1)
	ax.bar(x, [s[2] for s in stats], color = EMPTY, width = 0.62, zorder = 2, label = "Errors present in the application")
	ax.bar(x, [s[0] for s in stats], color = ORANGE, width = 0.62, zorder = 3, label = "Errors first entering there")
	for xi, (entering, persisted, present) in zip(x, stats):
		ax.text(xi, present + 0.3, f"{present}", ha = "center", va = "bottom", fontsize = 7, color = INK_2)
	ax.set_title("B. Repetition: errors carried forward", loc = "left", fontsize = 8.5, fontweight = "semibold")
	ax.set_xticks(x, [a.label.replace("Renewal No. ", "Renewal ") for a in applications])
	ax.set_ylabel("Significant errors and omissions")
	ax.set_ylim(0, max(s[2] for s in stats) + 3)
	ax.set_yticks(range(0, max(s[2] for s in stats) + 4, 4))
	ax.legend(loc = "upper left", frameon = False, fontsize = 6.5, handlelength = 1.4)
	return ax


def plot_reliability(errors: list[Error], applications: list[Application], cases: list[dict], path: Path) -> Path:
	"""Figure 2: the beta-factor model with estimated beta (A) and error persistence across renewals (B)."""
	fig, (left, right) = plt.subplots(1, 2, figsize = (7.0, 3.0), gridspec_kw = {"wspace": 0.32})
	for ax in (plot_redundancy(left, cases), plot_persistence_bars(right, errors, applications)):
		ax.grid(axis = "y", color = GRID, lw = 0.8)
		ax.set_axisbelow(True)
	fig.subplots_adjust(left = 0.08, right = 0.98, top = 0.9, bottom = 0.15)
	fig.savefig(path)
	plt.close(fig)
	return path
