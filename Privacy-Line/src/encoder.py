"""The bge-small encoder, shared with the Stellar Wind and Youngstown projects."""

from pathlib import Path

import numpy as np
import onnxruntime
from tokenizers import Tokenizer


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
