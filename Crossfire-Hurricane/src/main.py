"""Build both figures and print every number the paper cites."""

from collections import Counter

import model
import settings
from figures import BLUE, ORANGE, apply_style, plot_persistence, plot_reliability
from records import load_applications, load_errors, load_reviewers


def print_counts(title: str, counts: Counter) -> None:
	print(f"\n{title}")
	for key, value in counts.most_common():
		print(f"  {key:<30}{value}")


def main() -> None:
	applications = load_applications(settings.DATA_DIR)
	reviewers = load_reviewers(settings.DATA_DIR)
	errors = load_errors(settings.DATA_DIR)

	beta_ch, interval_ch, common_ch, n_ch = model.estimate_common_cause_share(errors)
	sw = settings.STELLAR_WIND
	beta_sw = sw["common_cause"] / sw["errors"]
	interval_sw = model.get_wilson_interval(sw["common_cause"], sw["errors"])
	cases = [
		{"label": "Crossfire Hurricane", "beta": beta_ch, "interval": interval_ch, "reviewers": len(reviewers), "color": ORANGE},
		{"label": sw["label"], "beta": beta_sw, "interval": interval_sw, "reviewers": sw["reviewers"], "color": BLUE},
	]

	settings.FIGURE_DIR.mkdir(exist_ok = True)
	apply_style()
	print(plot_persistence(errors, applications, settings.FIGURE_DIR / "fig1_persistence.png"))
	print(plot_reliability(errors, applications, cases, settings.FIGURE_DIR / "fig2_reliability.png"))

	print(f"\nApplications: {len(applications)}, from {applications[0].date} to {applications[-1].date}")
	print(f"Reviewers in the chain for the first application: {len(reviewers)}")
	print_counts("Reviewers by fact source", Counter(r.facts for r in reviewers))
	print_counts("Errors by kind", Counter(e.kind for e in errors))
	print_counts("Errors by where the contradicting fact lived", Counter(e.fact_locus for e in errors))
	print_counts("Errors by who could have caught them", Counter(e.catchable_by for e in errors))
	print(f"\nbeta-hat, Crossfire Hurricane: {common_ch}/{n_ch} = {beta_ch:.2f}  (95% Wilson {interval_ch[0]:.2f}-{interval_ch[1]:.2f})")
	print(f"beta-hat, Stellar Wind:        {sw['common_cause']}/{sw['errors']} = {beta_sw:.2f}  (95% Wilson {interval_sw[0]:.2f}-{interval_sw[1]:.2f})")
	for app, (entering, persisted, present) in enumerate(model.get_persistence(errors, len(applications)), start = 1):
		print(f"  application {app}: {entering} errors enter, {persisted} of them persist to the last, {present} present")
	print(f"Share of first-application errors repeated in every renewal: {model.estimate_rho(errors, len(applications)):.0%}")
	print(f"Unverified rows in errors.csv: {sum(e.verified != 'yes' for e in errors)} of {len(errors)}")

	low, high = settings.DETECT_RANGE
	print(f"\nP(error survives), p = {settings.DETECT_P} [range p = {low}-{high}]")
	for case in cases:
		for k in (1, 3, len(reviewers)):
			miss = model.get_miss_probability(k, settings.DETECT_P, case["beta"])
			band = sorted((model.get_miss_probability(k, p, case["beta"]) for p in (low, high)))
			print(f"  {case['label']:<22} k = {k:<3} {miss:.0%}  [{band[0]:.0%}-{band[1]:.0%}]")
		print(f"  {case['label']:<22} floor   {model.get_miss_floor(settings.DETECT_P, case['beta']):.0%}")


if __name__ == "__main__":
	main()
