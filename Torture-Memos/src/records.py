"""Typed records for the hand-coded tables in data/ and the extracted paragraphs."""

import csv
import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen = True)
class Document:
	id: str
	label: str
	author: str
	date: date
	recipient: str
	status: str
	path: str
	cover_pages: int


@dataclass(frozen = True)
class Section:
	doc: str
	order: int
	section: str
	label: str
	short_label: str
	start_page: int
	end_page: int
	start_phrase: str
	verified: str


@dataclass(frozen = True)
class Pair:
	id: str
	source: str
	target: str
	label: str
	claim: str


@dataclass(frozen = True)
class Paragraph:
	doc: str
	index: int
	page: int
	section: str
	text: str


def read_rows(path: Path) -> list[dict[str, str]]:
	with path.open(newline = "") as handle:
		rows = list(csv.DictReader(handle))
	return rows


def load_documents(data_dir: Path) -> dict[str, Document]:
	rows = read_rows(data_dir / "documents.csv")
	result = {r["id"]: Document(**{**r, "date": date.fromisoformat(r["date"]), "cover_pages": int(r["cover_pages"])}) for r in rows}
	return result


def load_sections(data_dir: Path) -> list[Section]:
	rows = read_rows(data_dir / "sections.csv")
	result = [Section(**{**r, "order": int(r["order"]), "start_page": int(r["start_page"]), "end_page": int(r["end_page"])}) for r in rows]
	return result


def load_pairs(data_dir: Path) -> list[Pair]:
	result = [Pair(**r) for r in read_rows(data_dir / "pairs.csv")]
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
