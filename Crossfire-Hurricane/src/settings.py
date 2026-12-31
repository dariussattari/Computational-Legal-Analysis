"""Central settings: paths, page offsets, and model parameters."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FIGURE_DIR = ROOT / "out"

# DOJ OIG, Review of Four FISA Applications and Other Aspects of the FBI's
# Crossfire Hurricane Investigation (Dec. 2019, revised).
# Source documents are not in the repository. They are read from a NatSec-Law folder:
# the first one found under a synced-drive mount, else ~/NatSec-Law (put your copies there).
NATSEC_DIR = next(
	(d for d in (*sorted(Path.home().glob("Library/CloudStorage/*/NatSec-Law")), Path.home() / "mnt/NatSec-Law") if d.exists()),
	Path.home() / "NatSec-Law",
)
REPORT_PDF = NATSEC_DIR / "Session10" / "DOJ OIG - Review of Four FISA Applications (Crossfire Hurricane) Dec 2019.pdf"
# Executive Summary page viii is PDF page 11; report page 1 is PDF page 34.
ES_PAGE_OFFSET = 3
BODY_PAGE_OFFSET = 33
ES_PAGES = tuple(range(1, 22))  # i-xxi
# Chapter Five (first application) and Chapter Eight (renewals), report pages.
CHAPTER_FIVE = range(125, 235)
CHAPTER_EIGHT = range(235, 275)
RETRIEVAL_PAGES = range(CHAPTER_FIVE.start, CHAPTER_EIGHT.stop)

# Reuses the bge-small-en ONNX encoder from the Youngstown project.
ENCODER_DIR = ROOT.parent / "Trump-Youngstown" / "models"

# Reliability model (same form as Stellar-Wind/src/model.py). p is illustrative;
# beta is now estimated from the coded errors in each case (see model.py).
DETECT_P = 0.5
DETECT_RANGE = (0.3, 0.7)
# Stellar Wind, for comparison: 8 coded errors, 4 doctrinal and 4 factual, one reviewer.
STELLAR_WIND = {"label": "Stellar Wind", "errors": 8, "common_cause": 4, "reviewers": 1, "reviews": 16}
# Crossfire Hurricane review chain length comes from data/reviewers.csv.
APPLICATIONS = 4
K_AXIS_MAX = 16

# Retrieval: candidates kept per query.
TOP_K_PER_QUERY = 15
