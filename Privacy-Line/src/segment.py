"""Split each opinion page into its separate opinions and paragraphs, and the outside texts into paragraphs.

Cornell LII modern pages mark each opinion with an <h2> (Opinion, Concurrence, Dissent)
and each Part with an <h3> Roman numeral, which every paragraph carries so facts Parts can
be dropped later (data/facts.csv); the 1979 Smith page is one run of paragraphs, split on
the "Mr. Justice X ... delivered the opinion / dissenting" lines. Long paragraphs are cut
into near-equal windows at sentence breaks. Footnotes are dropped. Writes
data/proc/paragraphs.jsonl.
"""

import html
import math
import re
from pathlib import Path

import pymupdf

import settings
from records import Case, Paragraph, Text, load_cases, load_texts, write_paragraphs

ROLE_PATTERNS = (
	(r"delivered the opinion of the Court|announced the judgment of the Court", "majority"),
	(r"concurring in part and concurring in the judgment|concurring in part", "concurrence_in_part"),
	(r"concurring in the judgment", "concurrence_in_judgment"),
	(r"concurring", "concurrence"),
	(r"dissenting", "dissent"),
)
AUTHOR_LINE = r"^(?:Mr\. )?(?:Chief )?Justice ([A-Z][A-Za-z]+)[,\s]"
PART_HEADING = r"^[IVX]+$"
# A sentence ends at . ! or ? (optionally closed by a quote or paren) before a capital.
SENTENCE_BREAK = re.compile(r"(?:(?<=[.!?])|(?<=[.!?][\"”’)]))\s+(?=[\"“(]?[A-Z])")


def strip_tags(fragment: str) -> str:
	text = re.sub(r"<[^>]+>", " ", fragment)
	result = re.sub(r"\s+", " ", html.unescape(text)).strip()
	return result


def main_content(page: str) -> str:
	match = re.search(r'<div[^>]+id="content"[^>]*>(.*)', page, re.S)
	content = match.group(1) if match else page
	# Older LII pages append every opinion's footnotes in one block at the end.
	result = content.split('<div class="footnotes"')[0]
	return result


def classify(line: str) -> tuple[str, str] | None:
	"""(role, author) when a line opens a separate opinion."""
	author = re.match(AUTHOR_LINE, line)
	if not author:
		return None
	for pattern, role in ROLE_PATTERNS:
		if re.search(pattern, line[:400]):
			return role, author.group(1)
	return None


def read_lii_paragraphs(page: str) -> list[tuple[str, str]]:
	"""(kind, text) for every <h2>, <h3> and body <p> in document order, footnotes dropped."""
	result = []
	for tag, attrs, inner in re.findall(r"<(h2|h3|p)([^>]*)>(.*?)</\1>", main_content(page), re.S):
		if tag == "p" and re.search(r'class="[^"]*(footnote|fnheader|notice|nameplate|rule|casenumber|sylct|vide|^v |\bv jy)', attrs):
			continue
		text = strip_tags(inner)
		if text:
			result.append((tag, text))
	return result


def split_opinions(case: Case, page: str) -> list[tuple[str, str, list[tuple[str, str]]]]:
	"""[(role, author, [(part, paragraph)])] for one case; part is the Roman-numeral Part or ""."""
	opinions, current, in_notes, part = [], None, False, ""
	for kind, text in read_lii_paragraphs(page):
		if kind == "h2":
			current = None
			in_notes = False
			part = ""
			if text in ("Opinion", "Concurrence", "Dissent"):
				current = [text.lower(), "", []]
				opinions.append(current)
			continue
		if kind == "h3":
			part = text if re.match(PART_HEADING, text) else part
			continue
		if current is None:
			continue
		if re.match(r"^Notes?$", text):
			in_notes = True
		if in_notes:
			continue
		opened = classify(text)
		if opened and not current[2]:
			current[0], current[1] = opened
			continue
		current[2].append((part, text))
	if case.format == "lii_classic":
		opinions = split_classic([t for k, t in read_lii_paragraphs(page) if k == "p"])
	result = [(role, author, paragraphs) for role, author, paragraphs in opinions if paragraphs]
	return result


def split_classic(paragraphs: list[str]) -> list[list]:
	"""Older LII pages: one stream; a new opinion begins at each 'Mr. Justice X ... dissenting' line."""
	opinions = []
	for text in paragraphs:
		opened = classify(text)
		if opened:
			opinions.append([opened[0], opened[1], []])
			continue
		if opinions:
			opinions[-1][2].append(("", text))
	return opinions


def read_pdf_paragraphs(path: Path) -> list[str]:
	result = []
	for page in pymupdf.open(path):
		for block in sorted(page.get_text("blocks"), key = lambda b: (round(b[1] / 8), b[0])):
			text = re.sub(r"\s+", " ", block[4]).strip()
			if result and not re.search(r"[.!?:;\"”’)]\s*\d*$", result[-1]) and not text[:1].isdigit():
				result[-1] = result[-1] + " " + text
			elif text:
				result.append(text)
	return result


def read_html_paragraphs(path: Path) -> list[str]:
	page = path.read_text(encoding = "utf-8", errors = "replace")
	result = [strip_tags(inner) for inner in re.findall(r"<p[^>]*>(.*?)</p>", page, re.S)]
	return result


def window(text: str) -> list[str]:
	"""Cut a paragraph into ceil(len / MAX) near-equal windows at sentence breaks.

	Each sentence goes to the window its midpoint falls in, so no window is a short
	citation tail of the one before (fixed 1,000-character wrapping left those).
	"""
	count = math.ceil(len(text) / settings.MAX_PARAGRAPH_CHARS)
	target = len(text) / count
	chunks, offset = [[] for _ in range(count)], 0
	for sentence in SENTENCE_BREAK.split(text):
		chunks[min(int((offset + len(sentence) / 2) // target), count - 1)].append(sentence)
		offset += len(sentence) + 1
	result = [" ".join(c) for c in chunks if c]
	return result


def window_all(items: list[tuple[str, str]]) -> list[tuple[str, str]]:
	"""(part, window) for every window of at least MIN_PARAGRAPH_CHARS."""
	result = [(part, chunk) for part, text in items if text for chunk in window(text) if len(chunk) >= settings.MIN_PARAGRAPH_CHARS]
	return result


def main() -> None:
	paragraphs = []
	for case in load_cases(settings.DATA_DIR):
		page = (settings.NATSEC_DIR / case.path).read_text(encoding = "utf-8", errors = "replace")
		for opinion, (role, author, texts) in enumerate(split_opinions(case, page)):
			chunks = window_all(texts)
			paragraphs.extend(Paragraph(case.id, opinion, role, author, i, part, chunk) for i, (part, chunk) in enumerate(chunks))
			print(f"{case.id:<10} opinion {opinion}: {role:<24} {author:<10} {len(chunks):4d} paragraphs")
	for text in load_texts(settings.DATA_DIR):
		path = settings.NATSEC_DIR / text.path
		raw = read_pdf_paragraphs(path) if text.format == "pdf" else read_html_paragraphs(path)
		chunks = window_all([("", t) for t in raw])
		paragraphs.extend(Paragraph(text.id, 0, "text", text.author, i, part, chunk) for i, (part, chunk) in enumerate(chunks))
		print(f"{text.id:<10} text: {len(chunks)} paragraphs")
	settings.PROC_DIR.mkdir(exist_ok = True)
	write_paragraphs(settings.PROC_DIR / "paragraphs.jsonl", paragraphs)
	print(f"{len(paragraphs)} paragraphs -> {settings.PROC_DIR / 'paragraphs.jsonl'}")


if __name__ == "__main__":
	main()
