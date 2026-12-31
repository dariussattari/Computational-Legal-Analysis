"""Central settings: paths, study window, and model parameters."""

from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FIGURE_DIR = ROOT / "out"

# DOJ OIG, Report on the President's Surveillance Program, Vol. III, ch. 1-3.
# Source documents are not in the repository. They are read from a NatSec-Law folder:
# the first one found under a synced-drive mount, else ~/NatSec-Law (put your copies there).
NATSEC_DIR = next(
	(d for d in (*sorted(Path.home().glob("Library/CloudStorage/*/NatSec-Law")), Path.home() / "mnt/NatSec-Law") if d.exists()),
	Path.home() / "NatSec-Law",
)
REPORT_PDF = NATSEC_DIR / "Session5" / "DOJ OIG PSP Report Vol III Ch 1-3 (pp 1-97) ANNOTATED.pdf"
# Report page X is PDF page X + 6 (cover, title page, table of contents).
PDF_PAGE_OFFSET = 6
REPORT_PAGES = range(1, 98)

# Reuses the bge-small-en ONNX encoder from the Youngstown project.
ENCODER_DIR = ROOT.parent / "Trump-Youngstown" / "models"

# First Authorization through Yoo's departure from DOJ (p. 23).
WINDOW_START = date(2001, 10, 4)
WINDOW_END = date(2003, 5, 31)

# Reliability model. p and beta cannot be estimated from the report; these are
# illustrative, and check.py verifies the ordering holds for every p and beta.
DETECT_P = 0.5
DETECT_RANGE = (0.3, 0.7)
BETA_SHARED = 0.6
BETA_DIVERSE = 0.1
# (label, reviewers, beta)
ARCHITECTURES = (
	("Actual: Yoo alone", 1, BETA_SHARED),
	("3 OLC lawyers, same facts", 3, BETA_SHARED),
	("Mixed group, independent facts", 3, BETA_DIVERSE),
)
RENEWALS = 16
RHO_MARKS = (0.0, 0.5, 0.9)

# Retrieval: candidates kept per query.
TOP_K_PER_QUERY = 15
