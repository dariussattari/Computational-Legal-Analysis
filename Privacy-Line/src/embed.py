"""Embed every paragraph in data/proc/paragraphs.jsonl -> data/proc/embeddings.npy."""

import numpy as np

import settings
from encoder import embed_texts, load_encoder
from records import load_paragraphs


def main() -> None:
	paragraphs = load_paragraphs(settings.PROC_DIR / "paragraphs.jsonl")
	tokenizer, session = load_encoder(settings.ENCODER_DIR)
	vectors = embed_texts([p.text for p in paragraphs], tokenizer, session)
	np.save(settings.PROC_DIR / "embeddings.npy", vectors)
	print(f"{len(paragraphs)} paragraphs embedded -> {settings.PROC_DIR / 'embeddings.npy'}")


if __name__ == "__main__":
	main()
