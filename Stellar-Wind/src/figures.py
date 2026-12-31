"""Paper figures: static, print-size, light mode (the CSVs are the table view)."""

from datetime import timedelta
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

import model
import settings
from records import Authorization, Event, Office

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
AXIS = "#c3c2b7"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
UNCOVERED = "#d6d5ce"
LANE_HEIGHT = 0.42
GAP = timedelta(days = 2)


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
		"lines.solid_capstyle": "round",
		"lines.solid_joinstyle": "round",
	})


def draw_span(ax: plt.Axes, y: float, start, end, color: str) -> None:
	width = mdates.date2num(end) - mdates.date2num(start)
	ax.broken_barh([(mdates.date2num(start), width)], (y - LANE_HEIGHT / 2, LANE_HEIGHT), facecolors = color, zorder = 2)


def plot_coverage(offices: list[Office], events: list[Event], authorizations: list[Authorization], path: Path) -> Path:
	"""Figure 1: which offices the program touched, when anyone there was read in, and where pushback came from."""
	fig, ax = plt.subplots(figsize = (7.0, 3.5))
	lanes = {office.office: len(offices) - i for i, office in enumerate(offices)}
	label_x = settings.WINDOW_END + timedelta(days = 10)

	for office in offices:
		y = lanes[office.office]
		covered_from = max(office.read_in, office.touched) if office.read_in else None
		uncovered_end = covered_from - GAP if covered_from and covered_from > office.touched else covered_from
		if uncovered_end is None or uncovered_end > office.touched:
			draw_span(ax, y, office.touched, uncovered_end or settings.WINDOW_END, UNCOVERED)
		if covered_from:
			draw_span(ax, y, covered_from, settings.WINDOW_END, BLUE)
		ax.text(label_x, y, office.coverage, va = "center", fontsize = 7.5, color = INK_2, clip_on = False)

	refused = [e for e in events if e.kind == "read_in_request" and e.outcome == "refused" and e.date and e.office in lanes]
	for event in refused:
		ax.plot(event.date, lanes[event.office], "o", ms = 7, mfc = ORANGE, mec = SURFACE, mew = 1.5, zorder = 3)

	# Every other dated event: a diamond on its office's lane, filled when the actor
	# had independent (operational or documentary) facts. Near-simultaneous events
	# in one lane are stepped vertically so they stay distinct.
	others = sorted((e for e in events if e not in refused and e.date and e.office in lanes), key = lambda e: (e.office, e.date))
	steps = (0.0, 0.17, -0.17, 0.34)
	previous = {}
	for event in others:
		last_date, last_step = previous.get(event.office, (None, -1))
		step = last_step + 1 if last_date and (event.date - last_date).days < 45 else 0
		previous[event.office] = (event.date, step)
		filled = event.facts in ("own_operations", "own_documents")
		ax.plot(event.date, lanes[event.office] + steps[step % len(steps)], "D", ms = 5, mfc = INK if filled else SURFACE, mec = INK, mew = 1.0, zorder = 4)

	for authorization in authorizations:
		ax.vlines(authorization.date, -LANE_HEIGHT / 2, LANE_HEIGHT / 2, color = INK_2, lw = 1.2, zorder = 2)
	ax.text(label_x, 0, "At most 1 DOJ legal reviewer", va = "center", fontsize = 7.5, color = INK_2, clip_on = False)

	ax.set_yticks([0, *lanes.values()], [f"{len(authorizations)} reauthorizations", *lanes.keys()])
	ax.tick_params(axis = "y", length = 0, labelcolor = INK, labelsize = 8)
	ax.spines["left"].set_visible(False)
	ax.set_ylim(-0.7, len(offices) + 0.7)
	ax.set_xlim(settings.WINDOW_START - timedelta(days = 12), settings.WINDOW_END)
	ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth = (1, 4, 7, 10)))
	ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
	ax.grid(axis = "x", color = GRID, lw = 0.8)
	ax.set_axisbelow(True)

	handles = [
		Patch(color = UNCOVERED, label = "Program reached office, no one read in"),
		Patch(color = BLUE, label = "Someone read in"),
		Line2D([], [], ls = "", marker = "o", ms = 7, mfc = ORANGE, mec = SURFACE, mew = 1.5, label = "Read-in request refused"),
		Line2D([], [], ls = "", marker = "D", ms = 5, mfc = INK, mec = INK, label = "Correction or objection (own facts)"),
		Line2D([], [], ls = "", marker = "D", ms = 5, mfc = SURFACE, mec = INK, label = "Correction or objection (briefed only)"),
	]
	fig.legend(handles = handles, loc = "upper left", bbox_to_anchor = (0.02, 0.995), ncol = 2, frameon = False, fontsize = 7.5, handlelength = 1.4, columnspacing = 2.5)
	fig.subplots_adjust(left = 0.2, right = 0.74, top = 0.83, bottom = 0.1)
	fig.savefig(path)
	plt.close(fig)
	return path


def plot_redundancy(ax: plt.Axes) -> plt.Axes:
	reviewers = np.arange(1, 7)
	series = (
		(settings.BETA_SHARED, ORANGE, f"Shared White House facts (β = {settings.BETA_SHARED})"),
		(settings.BETA_DIVERSE, BLUE, f"Independent fact sources (β = {settings.BETA_DIVERSE})"),
	)
	for beta, color, label in series:
		ax.plot(reviewers, model.get_miss_probability(reviewers, settings.DETECT_P, beta), color = color, lw = 2, label = label, zorder = 2)
		ax.axhline(model.get_miss_floor(settings.DETECT_P, beta), color = color, lw = 0.8, alpha = 0.45, zorder = 1)

	offsets = {1: (8, 2), 3: (8, 4)}
	for label, k, beta in settings.ARCHITECTURES:
		miss = model.get_miss_probability(k, settings.DETECT_P, beta)
		color = ORANGE if beta == settings.BETA_SHARED else BLUE
		ax.plot(k, miss, "o", ms = 7, mfc = color, mec = SURFACE, mew = 1.5, zorder = 3)
		ax.annotate(f"{label} ({miss:.0%})", (k, miss), xytext = offsets[k], textcoords = "offset points", fontsize = 7, color = INK_2, va = "bottom")

	# Floor labels hang below their lines; the curves approach from above.
	for beta in (settings.BETA_SHARED, settings.BETA_DIVERSE):
		floor = model.get_miss_floor(settings.DETECT_P, beta)
		ax.text(6, floor - 0.006, f"floor β(1−p) = {floor:.0%}", ha = "right", va = "top", fontsize = 6.5, color = MUTED)

	ax.set_title("A. Redundancy: adding reviewers", loc = "left", fontsize = 8.5, fontweight = "semibold")
	ax.set_xlabel("Legal reviewers (k)")
	ax.set_ylabel("Chance a given error survives review")
	ax.set_xticks(reviewers)
	ax.set_ylim(0, 0.62)
	ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals = 0))
	ax.legend(loc = "upper right", frameon = False, fontsize = 6.5, handlelength = 1.4)
	return ax


def plot_repetition(ax: plt.Axes) -> plt.Axes:
	rho = np.linspace(0, 1, 201)
	ax.plot(rho, model.get_effective_reviews(settings.RENEWALS, rho), color = BLUE, lw = 2, zorder = 2)
	for mark in settings.RHO_MARKS:
		effective = model.get_effective_reviews(settings.RENEWALS, mark)
		ax.plot(mark, effective, "o", ms = 7, mfc = BLUE, mec = SURFACE, mew = 1.5, zorder = 3)
		ax.annotate(f"{effective:.1f}", (mark, effective), xytext = (6, 4), textcoords = "offset points", fontsize = 7, color = INK_2)
	ax.annotate("Same lawyer, same facts,\nsame memo re-certified", (0.9, 1.1), xytext = (0.52, 6.5), fontsize = 7, color = INK_2,
		arrowprops = {"arrowstyle": "-", "color": MUTED, "lw": 0.8})

	ax.set_title(f"B. Repetition: {settings.RENEWALS} renewals, one reviewer", loc = "left", fontsize = 8.5, fontweight = "semibold")
	ax.set_xlabel("Correlation between successive reviews (ρ)")
	ax.set_ylabel("Effective number of independent reviews")
	ax.set_xlim(0, 1)
	ax.set_ylim(0, settings.RENEWALS + 1)
	ax.set_yticks([0, 4, 8, 12, 16])
	return ax


def plot_reliability(path: Path) -> Path:
	"""Figure 2: the beta-factor model (A) and Kish effective reviews (B)."""
	fig, (left, right) = plt.subplots(1, 2, figsize = (7.0, 3.0), gridspec_kw = {"wspace": 0.32})
	for ax in (plot_redundancy(left), plot_repetition(right)):
		ax.grid(axis = "y", color = GRID, lw = 0.8)
		ax.set_axisbelow(True)
	fig.subplots_adjust(left = 0.08, right = 0.98, top = 0.9, bottom = 0.15)
	fig.savefig(path)
	plt.close(fig)
	return path
