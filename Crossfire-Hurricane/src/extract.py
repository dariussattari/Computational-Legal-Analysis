"""Retrieve candidate sentences from Chapters Five and Eight of the OIG report.

The encoder only proposes sentences for hand review; use them to find the body
page cites for data/errors.csv (the Executive Summary cites are already there).
The report is set in two columns, so blocks are ordered column by column.
"""

import csv
import re
import textwrap
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
import onnxruntime
import pymupdf
from tokenizers import Tokenizer

import settings

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
QUERIES = (
	"The case agent did not share the information with the OI Attorney.",
	"The application omitted information that was inconsistent with the probable cause theory.",
	"The Woods File did not contain documentation supporting the assertion.",
	"The handling agent was not asked to approve the source characterization statement.",
	"The renewal application repeated the error from the first application.",
	"The OI Attorney asked the case agent whether Page had a relationship with the other agency.",
	"Department officials who approved the application were not given the information.",
	"The OGC Attorney altered the email so that it stated Page was not a source.",
)
SENTENCE_BREAK = r"(?<=[.!?])\s+(?=[A-Z“\"])|(?<=[.!?][”\"])\s+(?=[A-Z“\"])"


@dataclass(frozen = True)
class Sentence:
	page: int
	text: str


@dataclass(frozen = True)
class Candidate:
	rank: int
	page: int
	score: float
	query: int
	sentence: str


def read_page_text(pdf_page: pymupdf.Page) -> str:
	"""Join text blocks left column first, then right, each top to bottom."""
	blocks = pdf_page.get_text("blocks")
	middle = pdf_page.rect.width / 2
	left = sorted((b for b in blocks if b[0] < middle), key = lambda b: b[1])
	right = sorted((b for b in blocks if b[0] >= middle), key = lambda b: b[1])
	result = " ".join(re.sub(r"\s+", " ", b[4]).strip() for b in left + right)
	return result


def read_report_sentences(pdf_path: Path, offset: int, pages: range) -> list[Sentence]:
	result = []
	document = pymupdf.open(pdf_path)
	for page in pages:
		text = read_page_text(document[page + offset - 1])
		pieces = re.split(SENTENCE_BREAK, text)
		chunks = [chunk for piece in pieces for chunk in textwrap.wrap(piece, 400)]
		result.extend(Sentence(page, chunk) for chunk in chunks if len(chunk) >= 40)
	return result


def load_encoder(model_dir: Path) -> tuple[Tokenizer, onnxruntime.InferenceSession]:
	tokenizer = Tokenizer.from_file(str(model_dir / "tokenizer.json"))
	tokenizer.enable_truncation(max_length = 512)
	tokenizer.enable_padding(pad_id = 0, pad_token = "[PAD]")
	session = onnxruntime.InferenceSession(str(model_dir / "model.onnx"))
	return tokenizer, session


def embed_texts(texts: list[str], tokenizer: Tokenizer, session: onnxruntime.InferenceSession, batch_size: int = 32) -> np.ndarray:
	"""Unit-normalized CLS vectors (bge pooling)."""
	batches = []
	for start in range(0, len(texts), batch_size):
		encodings = tokenizer.encode_batch(texts[start:start + batch_size])
		feed = {
			"input_ids": np.array([e.ids for e in encodings], dtype = np.int64),
			"attention_mask": np.array([e.attention_mask for e in encodings], dtype = np.int64),
			"token_type_ids": np.array([e.type_ids for e in encodings], dtype = np.int64),
		}
		batches.append(session.run(["last_hidden_state"], feed)[0][:, 0])
	vectors = np.vstack(batches)
	result = vectors / np.linalg.norm(vectors, axis = 1, keepdims = True)
	return result


def rank_candidates(sentences: list[Sentence], sentence_vectors: np.ndarray, query_vectors: np.ndarray, top_k: int) -> list[Candidate]:
	"""Union of each query's top_k sentences, each kept under its best-matching query."""
	scores = sentence_vectors @ query_vectors.T
	best = {}
	for query, column in enumerate(scores.T):
		for index in np.argsort(-column)[:top_k]:
			if column[index] > best.get(index, (-1.0, 0))[0]:
				best[index] = (float(column[index]), query + 1)
	ordered = sorted(best.items(), key = lambda item: -item[1][0])
	result = [
		Candidate(rank, sentences[index].page, round(score, 4), query, sentences[index].text)
		for rank, (index, (score, query)) in enumerate(ordered, start = 1)
	]
	return result


def write_candidates(path: Path, candidates: list[Candidate]) -> Path:
	with path.open("w", newline = "") as handle:
		writer = csv.DictWriter(handle, fieldnames = list(asdict(candidates[0])))
		writer.writeheader()
		writer.writerows(asdict(c) for c in candidates)
	return path


def main() -> None:
	sentences = read_report_sentences(settings.REPORT_PDF, settings.BODY_PAGE_OFFSET, settings.RETRIEVAL_PAGES)
	tokenizer, session = load_encoder(settings.ENCODER_DIR)
	sentence_vectors = embed_texts([s.text for s in sentences], tokenizer, session)
	query_vectors = embed_texts([QUERY_PREFIX + q for q in QUERIES], tokenizer, session)
	candidates = rank_candidates(sentences, sentence_vectors, query_vectors, settings.TOP_K_PER_QUERY)
	path = write_candidates(settings.DATA_DIR / "candidates.csv", candidates)
	print(f"{len(sentences)} sentences -> {len(candidates)} candidates -> {path}")


if __name__ == "__main__":
	main()
