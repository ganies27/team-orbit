"""The lists the app offers everywhere, whatever the project is about.

To add a model, pattern, tool or plugin, add one line here. Nothing else in
the app needs to change: every screen reads from these lists.

What is NOT here: sections and stages. Each project has its own (a writing
project has 'outline' and 'draft', an AEC project has 'structural_basis'), so
they live on the Project and come from a template (templates.py).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Option:
    key: str  # stored in the database; never rename once used
    label: str  # shown in the UI; safe to change
    help: str = ""
    group: str = ""  # tools: which plugin provides it ("core" = always available)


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
           "One agent produces, another redoes it on its own; mismatches become issues."),
    Option("review_loop", "Review loop",
           "Author produces, Reviewer raises issues, author fixes (max 3 rounds)."),
]

# Plugins = optional tool packs for one field of work. A project switches them on.
PLUGINS = [
    Option("aec", "AEC / BIM", "IS code library, engineering calculators, Revit via BIM Orbit."),
]

TOOLS = [
    Option("file_reader", "File reader", "Read the project's uploaded files.", "core"),
    Option("is_code_library", "IS code library", "Arrives in Phase 2.", "aec"),
    Option("calculators", "Engineering calculators", "Arrives in Phase 2.", "aec"),
    Option("revit", "Revit (BIM Orbit)", "Arrives in Phase 5.", "aec"),
]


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
