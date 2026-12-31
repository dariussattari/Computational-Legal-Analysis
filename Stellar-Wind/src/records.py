"""Typed records for the hand-coded datasets in data/."""

import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen = True)
class Authorization:
	seq: int
	date: date
	page: str


@dataclass(frozen = True)
class Office:
	office: str
	function: str
	touched: date
	touched_basis: str
	touched_page: str
	read_in: date | None
	read_in_basis: str
	read_in_page: str
	coverage: str


@dataclass(frozen = True)
class Event:
	id: str
	date: date | None
	date_basis: str
	actor: str
	role: str
	office: str
	status: str
	facts: str
	kind: str
	raised: str
	outcome: str
	result: str
	page: str
	# Rank in data/candidates.csv of the sentence that describes this event,
	# matched by hand; None when retrieval missed it.
	candidate_rank: int | None


@dataclass(frozen = True)
class Error:
	id: str
	error: str
	type: str
	reviewer: str
	page: str
	flagged_by: str
	flagger_status: str
	flag_date: date | None
	flag_page: str


STATUSES = {"designated_reviewer", "original_group", "added_later", "not_read_in", "unclear"}
FACT_SOURCES = {"own_operations", "own_documents", "briefing"}
KINDS = {"correction", "objection", "proposal", "read_in_request"}
OUTCOMES = {"adopted", "partly", "refused", "none"}
ERROR_TYPES = {"doctrinal", "factual"}


def parse_date(text: str) -> date | None:
	result = date.fromisoformat(text) if text else None
	return result


def parse_pages(cite: str) -> set[int]:
	"""Report pages in a cite like '29 & n.37; 32-33' -> {29, 32, 33}."""
	body = re.sub(r"n\.\s*\d+", "", cite)
	pages = set()
	for start, end, single in re.findall(r"(\d+)\s*-\s*(\d+)|(\d+)", body):
		span = range(int(start), int(end) + 1) if start else [int(single)]
		pages.update(span)
	return pages


def read_rows(path: Path) -> list[dict[str, str]]:
	with path.open(newline = "") as handle:
		rows = list(csv.DictReader(handle))
	return rows


def load_authorizations(data_dir: Path) -> list[Authorization]:
	rows = read_rows(data_dir / "authorizations.csv")
	result = [Authorization(int(r["seq"]), date.fromisoformat(r["date"]), r["page"]) for r in rows]
	return result


def load_offices(data_dir: Path) -> list[Office]:
	result = []
	for r in read_rows(data_dir / "offices.csv"):
		fields = {**r, "touched": date.fromisoformat(r["touched"]), "read_in": parse_date(r["read_in"])}
		result.append(Office(**fields))
	return result


def load_events(data_dir: Path) -> list[Event]:
	result = []
	for r in read_rows(data_dir / "events.csv"):
		rank = int(r["candidate_rank"]) if r["candidate_rank"] else None
		result.append(Event(**{**r, "date": parse_date(r["date"]), "candidate_rank": rank}))
	return result


def load_errors(data_dir: Path) -> list[Error]:
	result = [Error(**{**r, "flag_date": parse_date(r["flag_date"])}) for r in read_rows(data_dir / "errors.csv")]
	return result
