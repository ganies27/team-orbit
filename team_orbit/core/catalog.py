"""The lists the app offers in its dropdowns.

To add a model, pattern, section, tool or stage, add one line here.
Nothing else in the app needs to change: every screen reads from these lists.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Option:
    key: str  # stored in the database; never rename once used
    label: str  # shown in the UI; safe to change
    help: str = ""


# Model keys are LiteLLM model names: the gateway (next feature) uses them as-is.
MODELS = [
    Option("gpt-5", "GPT-5 (OpenAI)"),
    Option("gemini/gemini-2.5-pro", "Gemini 2.5 Pro (Google)"),
    Option("anthropic/claude-opus-5-5", "Claude Opus 5.5 (Anthropic)"),
    Option("anthropic/claude-sonnet-5-5", "Claude Sonnet 5.5 (Anthropic)"),
]

PATTERNS = [
    Option("solo", "Solo", "One agent does the task."),
    Option("parallel_merge", "Parallel + merge",
           "Several agents do the same task; the Lead merges and lists differences."),
    Option("split_scope", "Split by scope",
           "Each contributor owns a named part; the Lead assembles."),
    Option("independent_check", "Independent check",
           "One agent produces, another recalculates; mismatches become issues."),
    Option("review_loop", "Review loop",
           "Author produces, Reviewer raises issues, author fixes (max 3 rounds)."),
]

SECTIONS = [
    Option("brief", "Brief", "What the client wants, extracted from their documents."),
    Option("structural_basis", "Structural basis", "Loads, materials, exposure, seismic zone."),
    Option("structural_design", "Structural design", "Member sizes and reinforcement."),
    Option("arch_mep_design", "Arch / MEP design"),
    Option("issues", "Issues", "Review comments and their status."),
    Option("decisions", "Decisions", "Your approvals and the orchestrator's records."),
    Option("model_status", "Model status", "What has been built in Revit."),
]

TOOLS = [
    Option("file_reader", "File reader", "Read uploaded client documents."),
    Option("is_code_library", "IS code library", "Arrives in Phase 2."),
    Option("calculators", "Calculators", "Beam, column, slab checks. Arrives in Phase 2."),
    Option("revit", "Revit (BIM Orbit)", "Arrives in Phase 5."),
]

STAGES = ["Brief", "Structural", "Arch / MEP", "Modeling"]


def keys(options: list[Option]) -> list[str]:
    return [o.key for o in options]


def label(options: list[Option], key: str) -> str:
    """Label for a key; falls back to the key itself (e.g. a custom model name)."""
    return next((o.label for o in options if o.key == key), key)


def provider(model_key: str) -> str:
    """Model family, used to keep author and reviewer on different families."""
    k = model_key.lower()
    for family in ("gpt", "gemini", "claude"):
        if family in k:
            return family
    return k.split("/")[0]
