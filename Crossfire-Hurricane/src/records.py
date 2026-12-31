"""Typed records for the hand-coded datasets in data/."""

import csv
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen = True)
class Application:
	seq: int
	label: str
	date: date
	fbi_certifier: str
	doj_approver: str
	page: str


@dataclass(frozen = True)
class Reviewer:
	order: int
	role: str
	office: str
	function: str
	facts: str
	page: str


@dataclass(frozen = True)
class Error:
	id: str
	item: int
	error: str
	kind: str
	fact_locus: str
	catchable_by: str
	first_app: int
	first_app_basis: str
	last_app: int
	chapter: str
	es_page: str
	body_page: str
	verified: str

	def present_in(self, application: int) -> bool:
		result = self.first_app <= application <= self.last_app
		return result


KINDS = {"omission", "inaccuracy", "unsupported_assertion", "altered_document"}
FACT_LOCI = {"other_agency_memo", "handling_agent", "chs_reporting", "woods_file", "fbi_interview", "ohr_interviews", "vmu_report"}
CATCHABLE = {"woods_file", "case_team_knowledge"}
FACT_SOURCES = {"own_operations", "case_team", "application_text"}
ROMAN = {"i": 1, "v": 5, "x": 10}


def roman_to_int(text: str) -> int:
	values = [ROMAN[c] for c in text.lower()]
	result = sum(-v if i + 1 < len(values) and v < values[i + 1] else v for i, v in enumerate(values))
	return result


def parse_es_pages(cite: str) -> set[int]:
	"""Executive Summary cites like 'viii-ix; x' -> {8, 9, 10}."""
	pages = set()
	for start, end, single in re.findall(r"([ivx]+)\s*-\s*([ivx]+)|([ivx]+)", cite.lower()):
		span = range(roman_to_int(start), roman_to_int(end) + 1) if start else [roman_to_int(single)]
		pages.update(span)
	return pages


def parse_pages(cite: str) -> set[int]:
	"""Body cites like '129 & n.12; 131-132' -> {129, 131, 132}."""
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


def load_applications(data_dir: Path) -> list[Application]:
	rows = read_rows(data_dir / "applications.csv")
	result = [Application(int(r["seq"]), r["label"], date.fromisoformat(r["date"]), r["fbi_certifier"], r["doj_approver"], r["page"]) for r in rows]
	return result


def load_reviewers(data_dir: Path) -> list[Reviewer]:
	result = [Reviewer(**{**r, "order": int(r["order"])}) for r in read_rows(data_dir / "reviewers.csv")]
	return result


def load_errors(data_dir: Path) -> list[Error]:
	result = []
	for r in read_rows(data_dir / "errors.csv"):
		fields = {**r, "item": int(r["item"]), "first_app": int(r["first_app"]), "last_app": int(r["last_app"])}
		result.append(Error(**fields))
	return result
