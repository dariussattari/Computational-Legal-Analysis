"""Build both figures and print every number the paper cites."""

from collections import Counter

import model
import settings
from figures import apply_style, plot_coverage, plot_reliability
from records import Event, Office, load_authorizations, load_errors, load_events, load_offices

INDEPENDENT_FACTS = {"own_operations", "own_documents"}


def get_coverage_lags(offices: list[Office]) -> list[tuple[str, int | None]]:
	"""Days from the program reaching an office to its first read-in (None = never)."""
	result = [(o.office, max((o.read_in - o.touched).days, 0) if o.read_in else None) for o in offices]
	return result


def get_retrieval_recall(events: list[Event]) -> tuple[int, int]:
	result = (sum(e.candidate_rank is not None for e in events), len(events))
	return result


def print_counts(title: str, counts: Counter) -> None:
	print(f"\n{title}")
	for key, value in counts.most_common():
		print(f"  {key:<30}{value}")


def main() -> None:
	authorizations = load_authorizations(settings.DATA_DIR)
	offices = load_offices(settings.DATA_DIR)
	events = load_events(settings.DATA_DIR)
	errors = load_errors(settings.DATA_DIR)

	settings.FIGURE_DIR.mkdir(exist_ok = True)
	apply_style()
	print(plot_coverage(offices, events, authorizations, settings.FIGURE_DIR / "fig1_coverage.png"))
	print(plot_reliability(settings.FIGURE_DIR / "fig2_reliability.png"))

	span = (authorizations[-1].date - authorizations[0].date).days
	print(f"\nAuthorizations in window: {len(authorizations)} over {span} days")
	print("\nDays from program reaching office to first read-in")
	for office, lag in get_coverage_lags(offices):
		print(f"  {office:<22}{'never' if lag is None else lag}")

	print_counts("Events by actor status", Counter(e.status for e in events))
	print(f"  {'designated_reviewer (Yoo)':<30}{sum(e.status == 'designated_reviewer' for e in events)}")
	print_counts("Events by actor's fact source", Counter(e.facts for e in events))
	print_counts("Events by kind", Counter(e.kind for e in events))
	print_counts("Read-in requests by outcome", Counter(e.outcome for e in events if e.kind == "read_in_request"))
	independent = sum(e.facts in INDEPENDENT_FACTS for e in events)
	print(f"\nEvents from actors with their own operational or documentary facts: {independent} of {len(events)}")
	print(f"Distinct actors: {len({e.actor for e in events})}")
	print_counts("Errors by type", Counter(e.type for e in errors))
	print_counts("Errors flagged by status", Counter(f"{e.type}/{e.flagger_status}" for e in errors))

	low, high = settings.DETECT_RANGE
	print(f"\nP(error survives), p = {settings.DETECT_P} [range p = {low}-{high}]")
	for label, k, beta in settings.ARCHITECTURES:
		middle = model.get_miss_probability(k, settings.DETECT_P, beta)
		lo = model.get_miss_probability(k, high, beta)
		hi = model.get_miss_probability(k, low, beta)
		print(f"  {label:<30}{middle:6.1%}   [{lo:.1%} - {hi:.1%}]")
	print(f"\nEffective reviews from {settings.RENEWALS} renewals")
	for rho in settings.RHO_MARKS:
		print(f"  rho = {rho:<5}{model.get_effective_reviews(settings.RENEWALS, rho):.2f}")

	found, total = get_retrieval_recall(events)
	print(f"\nRetrieval recall (hand-matched): {found} of {total} coded events")


if __name__ == "__main__":
	main()
