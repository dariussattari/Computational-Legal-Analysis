# Which Smith survived? - full pipeline.
#
# Run every target from this directory. Every step needs the opinions and outside
# texts listed in data/cases.csv and data/texts.csv under settings.NATSEC_DIR, and
# the encoder fetched by ../Trump-Youngstown/scripts/get_model.sh.
#
#   make all        paragraphs -> embeddings -> deltas and positions -> uncertainty -> check
#   make result     deltas, positions and both figures, if data/proc is already built
#   make positions  bootstrap intervals and the random-split null for each text's position
#   make check      the one runnable check
#   make clean      delete derived artefacts

PY := python3

.PHONY: all segment embed result positions check clean

all: segment embed result positions check

segment: data/proc/paragraphs.jsonl
data/proc/paragraphs.jsonl: src/segment.py src/settings.py data/cases.csv data/texts.csv
	$(PY) src/segment.py

embed: data/proc/embeddings.npy
data/proc/embeddings.npy: data/proc/paragraphs.jsonl src/embed.py
	$(PY) src/embed.py

result: data/proc/embeddings.npy
	$(PY) src/main.py

positions: data/proc/embeddings.npy
	$(PY) src/positions.py

check: data/proc/embeddings.npy
	$(PY) src/check.py

clean:
	rm -rf data/proc src/__pycache__
