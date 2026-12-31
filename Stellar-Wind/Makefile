# Stellar Wind: a single point of failure - full pipeline.
#
# Run every target from this directory.
#
#   make result   figures and every number the paper cites, from the committed tables
#   make check    the one runnable check (tables are well formed; the model's ordering holds)
#   make extract  re-retrieve candidate sentences (needs the OIG report PDF and the encoder)
#   make all      extract -> result -> check

PY := python3

.PHONY: all extract result check clean

all: extract result check

# Embeds the OCR'd report and writes data/candidates.csv. Needs settings.REPORT_PDF
# and the encoder fetched by ../Trump-Youngstown/scripts/get_model.sh.
extract:
	$(PY) src/extract.py

result:
	$(PY) src/main.py

check:
	$(PY) src/check.py

clean:
	rm -rf src/__pycache__
