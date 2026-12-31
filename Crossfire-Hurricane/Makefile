# Many reviewers, one fact source - full pipeline.
#
# Run every target from this directory.
#
#   make result   figures and every number the paper cites, from the committed tables
#   make check    the one runnable check
#   make paper    the paper's versions of the two figures (short labels, beta panel)
#   make extract  re-retrieve candidate sentences (needs the OIG report PDF and the encoder)
#   make all      extract -> result -> check

PY := python3

.PHONY: all extract result paper check clean

all: extract result check

# Embeds Chapters Five and Eight and writes data/candidates.csv. Needs settings.REPORT_PDF
# and the encoder fetched by ../Trump-Youngstown/scripts/get_model.sh.
extract:
	$(PY) src/extract.py

result:
	$(PY) src/main.py

paper:
	$(PY) paper/paper_figs.py out

check:
	$(PY) src/check.py

clean:
	rm -rf src/__pycache__
