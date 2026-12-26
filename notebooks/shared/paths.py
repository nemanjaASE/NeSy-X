"""Locations inside the ``notebooks`` directory used by notebooks, benchmarks and tests.

Notebooks find the ``notebooks`` directory by looking for this file, add it to
``sys.path`` and then import these constants instead of building paths themselves.
"""

from pathlib import Path

SHARED_DIR = Path(__file__).resolve().parent
NOTEBOOKS_DIR = SHARED_DIR.parent

PIPELINE_RESULTS_DIR = NOTEBOOKS_DIR / "pipeline" / "execution" / "results"
EXTRACTION_RESULTS_DIR = PIPELINE_RESULTS_DIR / "symptom-extraction"
MAPPING_RESULTS_DIR = PIPELINE_RESULTS_DIR / "semantic-mapping"
INFERENCE_RESULTS_DIR = PIPELINE_RESULTS_DIR / "inference-and-scoring"
UQM_RESULTS_DIR = PIPELINE_RESULTS_DIR / "uncertainty-quantification"
EXPLANATION_RESULTS_DIR = PIPELINE_RESULTS_DIR / "explanation"

BENCHMARKS_DIR = NOTEBOOKS_DIR / "benchmarks"
EXTRACTION_BENCHMARK_DIR = BENCHMARKS_DIR / "symptom-extraction"
MAPPING_BENCHMARK_DIR = BENCHMARKS_DIR / "semantic-mapping"
INFERENCE_BENCHMARK_DIR = BENCHMARKS_DIR / "disease-inference"
UQM_BENCHMARK_DIR = BENCHMARKS_DIR / "uqm"
EXPLANATION_BENCHMARK_DIR = BENCHMARKS_DIR / "explanation"


def relative_to_notebooks(path: Path) -> str:
    """Return ``path`` relative to the notebooks directory when it lies inside it, else as given."""
    path = Path(path)
    return path.relative_to(NOTEBOOKS_DIR).as_posix() if path.is_relative_to(NOTEBOOKS_DIR) else str(path)
