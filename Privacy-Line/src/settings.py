"""Central settings: paths, segmentation rules, and the contrast design."""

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
ENCODER_DIR = ROOT.parent / "Trump-Youngstown" / "models"

MIN_PARAGRAPH_CHARS = 100
MAX_PARAGRAPH_CHARS = 1000

# The reference opinion and the two sides of the contrast, as section ids from
# data/smith_sections.csv. Side A is the Smith majority's merits reasoning (both Katz
# prongs as it applied them: no actual expectation, then Miller's assumption of risk);
# side B is both dissents, since later majorities adopt both: Stewart's "intimate
# details" (Jones, Sotomayor, J.; Chatrie) and Marshall's risk-is-not-choice (Carpenter's
# "indispensable to participation in modern society"). The Katz framework and the
# pen-register description are shared ground and sit on neither side. Positive delta:
# the controlling opinion leans on Smith's reasoning more than the separate opinions do.
REFERENCE_CASE = "smith"
SIDE_A = ("third_party", "assumption_of_risk")
SIDE_B = ("marshall_dissent", "stewart_dissent")
# Robustness: the same deltas under other defensible splits (printed, not plotted).
SIDE_VARIANTS = (
	("Marshall only", SIDE_A, ("marshall_dissent",)),
	("Miller vs. Marshall", ("assumption_of_risk",), ("marshall_dissent",)),
	("No-actual-expectation only", ("third_party",), SIDE_B),
)
# Facts and background Parts (data/facts.csv) are dropped from every opinion: subject
# matter dominates raw similarity, and facts carry no reasoning. Opinions shorter than
# MIN_OPINION_PARAGRAPHS after that (Barrett's one-paragraph Chatrie dissent) are excluded.
DROP_FACTS = True
MIN_OPINION_PARAGRAPHS = 3
CONTROLLING_ROLES = {"majority"}
SEPARATE_ROLES = {"concurrence", "concurrence_in_judgment", "concurrence_in_part", "dissent"}
PERMUTATIONS = 4000
SEED = 20261105
