"""Reliability math for legal review: redundancy and repetition."""


def get_miss_probability(reviewers: int, detect: float, beta: float) -> float:
	"""Chance an error survives `reviewers` reviews (beta-factor common-cause model).

	Each reviewer catches an independent error with probability `detect`. A share
	`beta` of errors are common-cause: every reviewer shares the blind spot (here,
	the same White House account of the facts), so they behave like one review.
	"""
	miss = 1 - detect
	result = beta * miss + (1 - beta) * miss ** reviewers
	return result


def get_miss_floor(detect: float, beta: float) -> float:
	"""Limit of get_miss_probability as reviewers -> infinity."""
	result = beta * (1 - detect)
	return result


def get_effective_reviews(reviews: int, rho: float) -> float:
	"""Kish effective sample size of `reviews` equicorrelated reviews.

	Treat each renewal review as a noisy signal of legality. With pairwise
	correlation `rho`, n signals carry the information of n / (1 + (n - 1) rho)
	independent ones.
	"""
	result = reviews / (1 + (reviews - 1) * rho)
	return result
