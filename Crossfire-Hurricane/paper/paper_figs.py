"""Paper versions of the two figures: short row labels on Figure 1, and a third panel on Figure 2 showing the beta estimates."""
import sys; sys.path.insert(0, "src")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
import model, settings
from figures import BLUE, ORANGE, EMPTY, GRID, INK, INK_2, SURFACE, apply_style, plot_persistence_bars
from matplotlib.ticker import PercentFormatter
from records import load_applications, load_errors, load_reviewers
from pathlib import Path

SHORT = {
 1: "Page's prior relationship with the other agency left out",
 2: "Steele's past reporting called \"corroborated\" (overstated)",
 3: "Steele's doubts about his sub-source Person 1 left out",
 4: "Steele's contact with Yahoo News misstated",
 5: "Papadopoulos's Sept. 2016 denials to an FBI source left out",
 6: "Page's denial of ever meeting Manafort left out",
 7: "Page's denials of meeting Sechin and Divyekin left out",
 8: "Primary Sub-source's statements undercutting Steele left out",
 9: "Same omission in the final renewal; liaison's email altered",
 10: "Former colleagues' doubts about Steele's judgment left out",
 11: "Ohr's information on Steele's motives and clients left out",
 12: "Steele's description not updated (client tied to the DNC)",
 13: "Yahoo News assertion never corrected",
 14: "Validation unit's \"minimally corroborated\" finding left out",
 15: "Papadopoulos's Oct. 2016 denials to an FBI source left out",
 16: "Mifsud's denials to the FBI left out",
 17: "Page's non-role in the platform change left out",
}

def fig1(errors, applications, path):
	fig, ax = plt.subplots(figsize = (7.0, 3.6))
	colors = {"case_team_knowledge": ORANGE, "woods_file": BLUE}
	for row, e in enumerate(errors):
		y = len(errors) - row
		for a in applications:
			ax.add_patch(plt.Rectangle((a.seq - 0.42, y - 0.4), 0.84, 0.8, color = colors[e.catchable_by] if e.present_in(a.seq) else EMPTY, zorder = 2))
		ax.text(0.45, y, f"{e.item}. {SHORT[e.item]}", ha = "right", va = "center", fontsize = 7, color = INK)
	ax.set_xlim(0.4, len(applications) + 0.6); ax.set_ylim(0.3, len(errors) + 0.7)
	ax.set_xticks([a.seq for a in applications], [f"{a.label.replace('Renewal No. ', 'Renewal ')}\n{a.date:%b %Y}\n{a.fbi_certifier} /\n{a.doj_approver}" for a in applications])
	ax.set_xlim(0.3, len(applications) + 0.7)
	ax.set_yticks([]); ax.tick_params(axis = "x", length = 0, labelsize = 6.8)
	for s in ("left", "bottom"): ax.spines[s].set_visible(False)
	fig.legend(handles = [Patch(color = ORANGE, label = "Catchable only with the case team's own knowledge"), Patch(color = BLUE, label = "Catchable from the application's Woods File"), Patch(color = EMPTY, label = "Not yet present")], loc = "upper left", bbox_to_anchor = (0.02, 0.995), ncol = 3, frameon = False, fontsize = 7, handlelength = 1.4)
	fig.subplots_adjust(left = 0.50, right = 0.98, top = 0.91, bottom = 0.145)
	fig.savefig(path); plt.close(fig)

def plot_redundancy(ax, cases):
	reviewers = np.arange(1, settings.K_AXIS_MAX + 1)
	for case in cases:
		beta, color = case["beta"], case["color"]
		ax.plot(reviewers, model.get_miss_probability(reviewers, settings.DETECT_P, beta), color = color, lw = 2, zorder = 2)
		floor = model.get_miss_floor(settings.DETECT_P, beta)
		ax.axhline(floor, color = color, lw = 0.8, alpha = 0.45, zorder = 1)
		k = case["reviewers"]; miss = model.get_miss_probability(k, settings.DETECT_P, beta)
		ax.plot(k, miss, "o", ms = 6.5, mfc = color, mec = SURFACE, mew = 1.5, zorder = 3)
		lo, hi = case["interval"]
		ax.fill_between(reviewers, model.get_miss_probability(reviewers, settings.DETECT_P, lo), model.get_miss_probability(reviewers, settings.DETECT_P, hi), color = color, alpha = 0.12, lw = 0, zorder = 1)
		ax.text(16.4, floor + (0.025 if beta > 0.6 else -0.025), f"{case['label']}\nβ̂ = {beta:.2f}, {k} reviewer{'s' if k > 1 else ''}: {miss:.0%}", ha = "right", va = "bottom" if beta > 0.6 else "top", fontsize = 6.3, color = color)
	ax.text(1.4, 0.515, "one reviewer: 50%", fontsize = 6.3, color = INK_2, va = "bottom")
	ax.set_title("A. Chance an error survives review", loc = "left", fontsize = 8, fontweight = "semibold")
	ax.set_xlabel("Legal reviewers (k)"); ax.set_ylabel(f"p = {settings.DETECT_P}")
	ax.set_xticks([1, 4, 8, 12, 16]); ax.set_xlim(0.5, 16.6); ax.set_ylim(0, 0.62)
	ax.yaxis.set_major_formatter(PercentFormatter(1.0, decimals = 0))
	return ax

def plot_beta(ax, cases):
	ys = {"Crossfire Hurricane": 1.0, "Stellar Wind": 0.0}
	for c in cases:
		y = ys[c["label"]]; lo, hi = c["interval"]
		ax.plot([lo, hi], [y, y], color = c["color"], lw = 2.2, solid_capstyle = "butt", zorder = 2)
		ax.plot(c["beta"], y, "o", ms = 8, mfc = c["color"], mec = SURFACE, mew = 1.5, zorder = 3)
		ax.text(c["beta"], y + 0.17, f"β̂ = {c['beta']:.2f}", ha = "center", va = "bottom", fontsize = 7, color = INK_2)
	ax.plot([13/17, 1.0], [1.0 - 0.22, 1.0 - 0.22], color = ORANGE, lw = 6, alpha = 0.25, solid_capstyle = "butt", zorder = 1)
	ax.text(13/17 - 0.02, 1.0 - 0.22, "if items 2, 4, 13, 14\nare recoded", ha = "right", va = "center", fontsize = 5.8, color = INK_2)
	ax.set_yticks([1.0, 0.0], ["Crossfire\nHurricane\n(14 of 17)", "Stellar\nWind\n(4 of 8)"])
	ax.set_ylim(-0.6, 1.6); ax.set_xlim(0, 1.04)
	ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", ".25", ".50", ".75", "1"])
	ax.set_xlabel("β, with 95% intervals")
	ax.set_title("C. How sure is β? (95% intervals)", loc = "left", fontsize = 8.5, fontweight = "semibold")
	ax.tick_params(axis = "y", length = 0)
	ax.spines["left"].set_visible(False)
	return ax

def fig2(errors, applications, cases, path):
	fig, axes = plt.subplots(1, 3, figsize = (7.2, 2.65), gridspec_kw = {"wspace": 0.5, "width_ratios": [1.2, 0.9, 1]})
	plot_redundancy(axes[0], cases); plot_persistence_bars(axes[1], errors, applications); plot_beta(axes[2], cases)
	axes[1].set_xticks([1, 2, 3, 4], ["First\napp.", "Ren. 1", "Ren. 2", "Ren. 3"]); axes[1].set_title("B. Errors carried forward", loc = "left", fontsize = 8, fontweight = "semibold")
	axes[1].legend(loc = "upper left", frameon = False, fontsize = 6, handlelength = 1.2, labels = ["Present", "First entering"])
	axes[1].set_ylabel("Significant errors")
	axes[2].set_title("C. How sure is β?", loc = "left", fontsize = 8, fontweight = "semibold")
	for ax in axes[:2]:
		ax.grid(axis = "y", color = GRID, lw = 0.8); ax.set_axisbelow(True)
	axes[2].grid(axis = "x", color = GRID, lw = 0.8); axes[2].set_axisbelow(True)
	fig.subplots_adjust(left = 0.07, right = 0.985, top = 0.89, bottom = 0.22)
	fig.savefig(path); plt.close(fig)

apps = load_applications(settings.DATA_DIR); revs = load_reviewers(settings.DATA_DIR); errs = load_errors(settings.DATA_DIR)
b, iv, _, _ = model.estimate_common_cause_share(errs); sw = settings.STELLAR_WIND
cases = [{"label": "Crossfire Hurricane", "beta": b, "interval": iv, "reviewers": len(revs), "color": ORANGE},
         {"label": sw["label"], "beta": sw["common_cause"] / sw["errors"], "interval": model.get_wilson_interval(sw["common_cause"], sw["errors"]), "reviewers": sw["reviewers"], "color": BLUE}]
apply_style()
plt.rcParams["font.sans-serif"] = ["Liberation Sans", "DejaVu Sans"]; plt.rcParams["font.size"] = 7.5
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "mnt/Crossfire-Hurricane/paper"
fig1(errs, apps, out / "fig1_paper.png"); fig2(errs, apps, cases, out / "fig2_paper.png")
print("ok")
