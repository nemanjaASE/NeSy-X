"""Stage 05 — explain one case in plain language with an LLM.

The UQM decides how far the result can be trusted; the LLM only writes the text.
The disease, the status and the follow-up questions are copied from the saved
results and never taken from the LLM.

``brief``       what the LLM is told: the UQM result plus the symptoms of the diseases it names.
``generation``  prompt, retries and the final document.
``checks``      whether the text stays within the brief.
``client``      access to a local or cloud model.
``report``      HTML reports for pipeline notebook 05.
``benchmark``   comparison of models that write the text.
"""

from .brief import build_brief, validate_inputs
from .checks import SECTIONS, build_vocabulary, find_problems
from .client import PROVIDERS, connect
from .generation import (
    PROMPT_VERSION,
    SCHEMA_VERSION,
    build_document,
    load_prompt,
    parse_answer,
    prompt_sha256,
    write_explanation,
)

__all__ = [
    "PROMPT_VERSION", "PROVIDERS", "SCHEMA_VERSION", "SECTIONS", "build_brief", "build_document", "build_vocabulary",
    "connect", "find_problems", "load_prompt", "parse_answer", "prompt_sha256", "validate_inputs", "write_explanation",
]
