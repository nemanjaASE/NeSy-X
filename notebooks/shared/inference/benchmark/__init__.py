"""Disease inference benchmark: frozen snapshot, test scenarios and evaluation.

Only the snapshot export (notebook 00) needs Neo4j; evaluation reads the
snapshot. The scoring rules live in ``shared.inference.scoring`` and are
shared with the pipeline notebook ``03-inference-and-scoring.ipynb``.
"""

from .evaluation import OUTCOMES, build_results, evaluate_exclusion, evaluate_ranking, load_config, save_results
from .scenarios import exclusion_cases, ranking_cases, snapshot_ground_truth
from .snapshot import (
    check_parity, export_snapshot, load_snapshot, profile_statistics, profiles_from_snapshot,
    save_snapshot, validate_snapshot,
)

__all__ = [
    "OUTCOMES", "build_results", "check_parity", "evaluate_exclusion",
    "evaluate_ranking", "exclusion_cases", "export_snapshot", "load_config", "load_snapshot",
    "profile_statistics", "profiles_from_snapshot", "ranking_cases", "save_results", "save_snapshot",
    "snapshot_ground_truth", "validate_snapshot",
]
