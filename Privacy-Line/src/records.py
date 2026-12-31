"""Typed records: cases, outside texts, reference sections, and segmented paragraphs."""

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen = True)
class Case:
	id: str
	case: str
	cite: str
	year: int
	docket: str
	role: str
	path: str
	format: str


@dataclass(frozen = True)
class Text:
	id: str
	label: str
	author: str
	year: int
	path: str
	format: str


@dataclass(frozen = True)
class SmithSection:
	section: str
	label: str
	opinion: int
	first: int
	last: int
	verified: str


@dataclass(frozen = True)
class Paragraph:
	source: str  # case or text id
	opinion: int  # index of the opinion within the case (0 for outside texts)
	role: str  # majority, concurrence, concurrence_in_judgment, concurrence_in_part, dissent, text
	author: str
	index: int  # paragraph index within the opinion
	part: str  # Roman-numeral Part of the opinion ("" when unmarked)
	text: str


ROLES = {"majority", "concurrence", "concurrence_in_judgment", "concurrence_in_part", "dissent", "text"}


def read_rows(path: Path) -> list[dict[str, str]]:
	with path.open(newline = "") as handle:
		rows = list(csv.DictReader(handle))
	return rows


def load_cases(data_dir: Path) -> list[Case]:
	result = [Case(**{**r, "year": int(r["year"])}) for r in read_rows(data_dir / "cases.csv")]
	return result


def load_texts(data_dir: Path) -> list[Text]:
	result = [Text(**{**r, "year": int(r["year"])}) for r in read_rows(data_dir / "texts.csv")]
	return result


def load_smith_sections(data_dir: Path) -> list[SmithSection]:
	result = [SmithSection(**{**r, "opinion": int(r["opinion"]), "first": int(r["first"]), "last": int(r["last"])}) for r in read_rows(data_dir / "smith_sections.csv")]
	return result


def load_facts(data_dir: Path) -> set[tuple[str, str, str]]:
	"""(source, author, part) for every hand-coded facts or background Part."""
	result = {(r["source"], r["author"], r["part"]) for r in read_rows(data_dir / "facts.csv")}
	return result


def write_paragraphs(path: Path, paragraphs: list[Paragraph]) -> Path:
	with path.open("w") as handle:
		for paragraph in paragraphs:
			handle.write(json.dumps(asdict(paragraph)) + "\n")
	return path


def load_paragraphs(path: Path) -> list[Paragraph]:
	with path.open() as handle:
		result = [Paragraph(**json.loads(line)) for line in handle if line.strip()]
	return result
