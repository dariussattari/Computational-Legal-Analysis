"""Reliability math for legal review, with beta now estimated from coded errors.

The beta-factor model is the one from the Stellar Wind paper. What this case adds
is a second architecture (many reviewers, one fact source) and enough coded
errors to put an interval on beta, the share of errors that no reviewer working
from the case team's account of the facts could catch.
"""

from math import sqrt

from records import Error


def get_miss_probability(reviewers: int, detect: float, beta: float) -> float:
	"""Chance an error survives `reviewers` reviews (beta-factor common-cause model)."""
	miss = 1 - detect
	result = beta * miss + (1 - beta) * miss ** reviewers
	return result


def get_miss_floor(detect: float, beta: float) -> float:
	"""Limit of get_miss_probability as reviewers -> infinity."""
	result = beta * (1 - detect)
	return result


def get_effective_reviews(reviews: int, rho: float) -> float:
	"""Kish effective sample size of `reviews` equicorrelated reviews."""
	result = reviews / (1 + (reviews - 1) * rho)
	return result


def get_wilson_interval(successes: int, trials: int, z: float = 1.96) -> tuple[float, float]:
	"""Wilson score interval for a binomial share; adequate at n = 8 and n = 17."""
	if trials == 0:
		return (0.0, 1.0)
	share = successes / trials
	center = (share + z * z / (2 * trials)) / (1 + z * z / trials)
	half = z * sqrt(share * (1 - share) / trials + z * z / (4 * trials * trials)) / (1 + z * z / trials)
	result = (max(center - half, 0.0), min(center + half, 1.0))
	return result


def estimate_common_cause_share(errors: list[Error]) -> tuple[float, tuple[float, float], int, int]:
	"""beta-hat: share of errors catchable only with the case team's own knowledge."""
	common = sum(e.catchable_by == "case_team_knowledge" for e in errors)
	result = (common / len(errors), get_wilson_interval(common, len(errors)), common, len(errors))
	return result


def get_persistence(errors: list[Error], applications: int) -> list[tuple[int, int, int]]:
	"""For each application, (errors first entering there, of those still present in the last, total present)."""
	result = []
	for app in range(1, applications + 1):
		entering = [e for e in errors if e.first_app == app]
		persisted = sum(e.last_app == applications for e in entering)
		present = sum(e.present_in(app) for e in errors)
		result.append((len(entering), persisted, present))
	return result


def estimate_rho(errors: list[Error], applications: int) -> float:
	"""Share of first-application errors repeated in every renewal (1.0 = renewals added nothing)."""
	first = [e for e in errors if e.first_app == 1]
	result = sum(e.last_app == applications for e in first) / len(first) if first else float("nan")
	return result
