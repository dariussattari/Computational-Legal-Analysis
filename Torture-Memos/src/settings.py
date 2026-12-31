"""Central settings: paths, paragraph rules, and alignment parameters."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
PROC_DIR = DATA_DIR / "proc"
FIGURE_DIR = ROOT / "out"

# Source documents are not in the repository. They are read from a NatSec-Law folder:
# the first one found under a synced-drive mount, else ~/NatSec-Law (put your copies there).
NATSEC_DIR = next(
	(d for d in (*sorted(Path.home().glob("Library/CloudStorage/*/NatSec-Law")), Path.home() / "mnt/NatSec-Law") if d.exists()),
	Path.home() / "NatSec-Law",
)

# Reuses the bge-small-en ONNX encoder from the Youngstown project.
ENCODER_DIR = ROOT.parent / "Trump-Youngstown" / "models"

# Paragraphs: text blocks shorter than this are dropped (headers, page numbers,
# classification stamps); longer ones are windowed so the encoder sees all of them.
MIN_PARAGRAPH_CHARS = 120
MAX_PARAGRAPH_CHARS = 1000
# Robustness switch: cut long blocks into near-equal windows at sentence breaks (the
# Privacy-Line rule) instead of at a fixed width. Off, because the paper's numbers use
# the fixed wrap; with it on no section's retention moves by more than nine points.
WINDOW_AT_SENTENCES = False
NOISE_PATTERNS = (r"SECRET", r"FROM SITE", r"ACLU-RDI", r"DOJ OLC \d", r"^\W*\d{1,3}\W*$", r"TOP ?S")

# Alignment. A source paragraph is "retained" in the target when its best match
# beats the threshold, which is a high quantile of best matches against the
# control document (an unrelated legal opinion).
CONTROL_DOC = "control"
CONTROL_QUANTILE = 0.95
FIGURE_PAIRS = ("levin_replaces_bybee1", "techniques_redo_bybee2")
# A second set of bars in the retention figure: for Bybee I, the share of each Part
# that the 2009 Status memo addresses, next to the share Levin carried forward.
FIGURE_OVERLAYS = {"levin_replaces_bybee1": "status_targets_bybee1"}
