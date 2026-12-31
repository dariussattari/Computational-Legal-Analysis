"""The one runnable check: model claims, the cite parser, and data integrity.

Run: python3 src/check.py
"""

import numpy as np

import model
import settings
from records import (
	ERROR_TYPES, FACT_SOURCES, KINDS, OUTCOMES, STATUSES,
	load_authorizations, load_errors, load_events, load_offices, parse_pages,
)


def check_model() -> None:
	# The paper's claim: for every p and beta in (0, 1), diverse-3 < shared-3 < single.
	for p in np.linspace(0.01, 0.99, 99):
		assert model.get_miss_probability(1, p, 0.0) == model.get_miss_probability(1, p, 0.9)
		for beta_low, beta_high in [(0.0, 0.5), (0.1, 0.6), (0.4, 0.99)]:
			diverse = model.get_miss_probability(3, p, beta_low)
			shared = model.get_miss_probability(3, p, beta_high)
			single = model.get_miss_probability(1, p, beta_high)
			assert diverse < shared < single, (p, beta_low, beta_high)
	assert abs(model.get_miss_probability(1000, 0.5, 0.6) - model.get_miss_floor(0.5, 0.6)) < 1e-12
	assert model.get_effective_reviews(16, 0.0) == 16
	assert model.get_effective_reviews(16, 1.0) == 1


def check_parse_pages() -> None:
	assert parse_pages("29 & n.37; 32-33") == {29, 32, 33}
	assert parse_pages("14 n.17") == {14}
	assert parse_pages("70 n.78") == {70}


def check_data() -> None:
	authorizations = load_authorizations(settings.DATA_DIR)
	assert len(authorizations) == settings.RENEWALS
	assert all(settings.WINDOW_START <= a.date <= settings.WINDOW_END for a in authorizations)

	offices = load_offices(settings.DATA_DIR)
	events = load_events(settings.DATA_DIR)
	errors = load_errors(settings.DATA_DIR)
	cites = [o.touched_page for o in offices] + [e.page for e in events] + [e.page for e in errors] + [e.flag_page for e in errors]
	pages = set().union(*(parse_pages(c) for c in cites))
	assert pages and pages <= set(settings.REPORT_PAGES), sorted(pages - set(settings.REPORT_PAGES))

	assert {e.status for e in events} <= STATUSES
	assert {e.facts for e in events} <= FACT_SOURCES
	assert {e.kind for e in events} <= KINDS
	assert {e.outcome for e in events} <= OUTCOMES
	assert {e.type for e in errors} <= ERROR_TYPES
	assert {e.office for e in events} <= {o.office for o in offices}
	assert len({e.id for e in events}) == len(events)


if __name__ == "__main__":
	check_model()
	check_parse_pages()
	check_data()
	print("all checks passed")
