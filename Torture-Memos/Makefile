# Did the standard change, or only the words? - full pipeline.
#
# Run every target from this directory. Every step needs the memoranda listed in
# data/documents.csv under settings.NATSEC_DIR, and the encoder fetched by
# ../Trump-Youngstown/scripts/get_model.sh.
#
#   make all      paragraphs + embeddings -> alignments, figures, numbers -> check
#   make result   the retention tables and both figures, if data/proc is already built
#   make check    the one runnable check (inputs, sections, alignment, threshold ordering)
#   make clean    delete derived artefacts

PY := python3

.PHONY: all extract result check clean

all: extract result check

extract: data/proc/embeddings.npy
data/proc/embeddings.npy: src/extract.py src/settings.py data/documents.csv data/sections.csv
	$(PY) src/extract.py

result: data/proc/embeddings.npy
	$(PY) src/main.py

check: data/proc/embeddings.npy
	$(PY) src/check.py

clean:
	rm -rf data/proc src/__pycache__
