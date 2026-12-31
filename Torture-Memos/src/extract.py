"""Turn each memo into paragraphs, tag them with hand-coded sections, and embed them.

Writes data/proc/paragraphs.jsonl and data/proc/embeddings.npy. Sections come from
data/sections.csv (PDF pages, including any cover page); a paragraph on a section's
start page before its start_phrase belongs to the previous section.
"""

import math
import re
import textwrap
from pathlib import Path

import numpy as np
import pymupdf

import settings
from encoder import embed_texts, load_encoder
from records import Document, Paragraph, Section, load_documents, load_sections, write_paragraphs


# A sentence ends at . ! or ? (optionally closed by a quote or paren) before a capital.
SENTENCE_BREAK = re.compile(r"(?:(?<=[.!?])|(?<=[.!?][\"”’)]))\s+(?=[\"“(]?[A-Z])")


def window(text: str) -> list[str]:
	"""Cut a block into ceil(len / MAX) near-equal windows at sentence breaks (from Privacy-Line/src/segment.py)."""
	count = math.ceil(len(text) / settings.MAX_PARAGRAPH_CHARS)
	target = len(text) / count
	chunks, offset = [[] for _ in range(count)], 0
	for sentence in SENTENCE_BREAK.split(text):
		chunks[min(int((offset + len(sentence) / 2) // target), count - 1)].append(sentence)
		offset += len(sentence) + 1
	result = [" ".join(c) for c in chunks if c]
	return result


def clean(text: str) -> str:
	result = re.sub(r"\s+", " ", text.replace("\xad", "")).strip()
	return result


def is_noise(text: str) -> bool:
	result = any(re.search(pattern, text) for pattern in settings.NOISE_PATTERNS)
	return result


def read_blocks(pdf_path: Path, cover_pages: int) -> list[tuple[int, str]]:
	"""(pdf_page, text) for every text block, merging a block into its predecessor
	when the predecessor does not end a sentence (OCR splits and page breaks)."""
	result = []
	for index, page in enumerate(pymupdf.open(pdf_path)):
		if index < cover_pages:
			continue
		for block in sorted(page.get_text("blocks"), key = lambda b: (round(b[1] / 8), b[0])):
			text = clean(block[4])
			if not text or is_noise(text):
				continue
			if result and not re.search(r"[.!?:;\"”’)]\s*\d*$", result[-1][1]) and not text[0].isdigit():
				result[-1] = (result[-1][0], result[-1][1] + " " + text)
			else:
				result.append((index + 1, text))
	return result


def assign_section(page: int, text: str, position_on_page: int, sections: list[Section], seen: dict[str, bool]) -> str:
	"""The last section whose start page we have reached (and whose start phrase we have passed)."""
	current = ""
	for section in sections:
		if page > section.start_page:
			current = section.section
		elif page == section.start_page:
			if not section.start_phrase or seen.get(section.section) or text.startswith(section.start_phrase):
				seen[section.section] = True
				current = section.section
	return current


def read_document(document: Document, sections: list[Section]) -> list[Paragraph]:
	blocks = read_blocks(settings.NATSEC_DIR / document.path, document.cover_pages)
	ordered = sorted((s for s in sections if s.doc == document.id), key = lambda s: s.order)
	seen = {}
	result, position, last_page = [], 0, None
	for page, text in blocks:
		position = position + 1 if page == last_page else 0
		last_page = page
		section = assign_section(page, text, position, ordered, seen) if ordered else ""
		for chunk in window(text) if settings.WINDOW_AT_SENTENCES else textwrap.wrap(text, settings.MAX_PARAGRAPH_CHARS):
			if len(chunk) >= settings.MIN_PARAGRAPH_CHARS:
				result.append(Paragraph(document.id, len(result), page, section, chunk))
	return result


def main() -> None:
	documents = load_documents(settings.DATA_DIR)
	sections = load_sections(settings.DATA_DIR)
	paragraphs = []
	for document in documents.values():
		found = read_document(document, sections)
		print(f"{document.id:<16}{len(found):4d} paragraphs")
		paragraphs.extend(found)
	settings.PROC_DIR.mkdir(exist_ok = True)
	write_paragraphs(settings.PROC_DIR / "paragraphs.jsonl", paragraphs)
	tokenizer, session = load_encoder(settings.ENCODER_DIR)
	vectors = embed_texts([p.text for p in paragraphs], tokenizer, session)
	np.save(settings.PROC_DIR / "embeddings.npy", vectors)
	print(f"{len(paragraphs)} paragraphs embedded -> {settings.PROC_DIR}")


if __name__ == "__main__":
	main()
