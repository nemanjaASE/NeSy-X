"""UQM benchmark: cases with a known answer, worded as a patient might, for testing the UQM.

``cases``    build the cases from the frozen disease snapshot and the semantic-mapping
             dataset (notebook 00); they do not depend on any mapping model.
``runner``   map, rank and assess every case with a saved mapping run (notebook 01).
``summary``  how well the status separates correct from incorrect answers.
``denials``  stress cases: truthful denials misread as a symptom of the target (notebook 02).
``limits``   select the UQM thresholds on development cases (notebook 02).
``results``  the saved result document and its Markdown report.
``report``   HTML and Markdown reports for notebooks 00–02.
"""

from .cases import (
    ABSENT_VARIANTS, COMPLETENESS, WORDINGS, build_cases, case_statistics, check_mapping_run, closest_competitor,
    eligible_diseases, expression_pool, load_cases, load_mapping_dataset, save_cases, split_diseases,
)
from .denials import denial_summary, misread_denials
from .limits import (
    LIMITS, LimitSearch, build_selection, case_profile, disease_folds, is_reliable, save_selection, selection_summary,
    with_limits,
)
from .results import build_results, save_results
from .runner import ANSWERS, Evaluator, evaluate_cases, load_config, load_mapping_run
from .summary import (
    check_summary, contribution_summary, mapping_summary, scenario_summary, separation, single_leader, status_summary,
    summarise,
)

__all__ = [
    "ABSENT_VARIANTS", "ANSWERS", "COMPLETENESS", "Evaluator", "LIMITS", "LimitSearch", "WORDINGS", "build_cases",
    "build_results", "build_selection", "case_profile", "case_statistics", "check_mapping_run", "check_summary", "closest_competitor", "contribution_summary",
    "denial_summary", "disease_folds", "eligible_diseases", "is_reliable", "misread_denials", "save_selection", "selection_summary",
    "evaluate_cases", "expression_pool", "load_cases", "load_config", "load_mapping_dataset", "load_mapping_run",
    "mapping_summary", "save_cases", "save_results", "scenario_summary", "separation", "single_leader",
    "split_diseases", "status_summary", "summarise", "with_limits",
]
