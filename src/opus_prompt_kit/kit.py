"""Load the snippets and assemble them where Anthropic's guide says they belong."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from importlib import resources

SYSTEM_PLACEMENTS = ("system_start", "system", "system_end")
INTRO_APP = "This app received the following while you were working."
INTRO_USER = "The user sent the following message while you were working."

PLACEMENT_HELP = {
    "system_start": "start of the system prompt",
    "system": "system prompt",
    "system_end": "end of the system prompt",
    "system_message_after_tool_results": 'a {"role": "system"} message after the tool results',
    "user_message": "the user message that asks for the work",
    "user_message_after_refusal": "a user message after the stopped response",
}


@dataclass(frozen=True)
class Snippet:
    id: str
    title: str
    text: str
    placement: str
    when: str
    effect: str
    source: str
    facts: list[str] = field(default_factory=list)
    caveats: list[str] = field(default_factory=list)
    coding_ok: bool = True
    text_fact: str = ""

    @property
    def where(self) -> str:
        return PLACEMENT_HELP[self.placement]


def load_snippets() -> dict[str, Snippet]:
    raw = json.loads(resources.files("opus_prompt_kit").joinpath("snippets.json").read_text("utf-8"))
    return {item["id"]: Snippet(**item) for item in raw}


@dataclass
class Composition:
    system: str
    elsewhere: list[Snippet]
    warnings: list[str]


def compose(ids: list[str], base: str = "", coding: bool = False) -> Composition:
    """Build a system prompt: start snippets first, then the base prompt, then the rest.

    Snippets that belong in a user message or a later system message are returned in
    ``elsewhere`` instead, because putting them in the system prompt changes their effect.
    """
    snippets = load_snippets()
    unknown = [i for i in ids if i not in snippets]
    if unknown:
        raise KeyError(", ".join(unknown))
    chosen = [snippets[i] for i in dict.fromkeys(ids)]
    warnings: list[str] = []
    for snippet in chosen:
        if coding and not snippet.coding_ok:
            warnings.append(f"{snippet.id}: Anthropic doesn't recommend this text for coding.")
        warnings.extend(f"{snippet.id}: {caveat}" for caveat in snippet.caveats)
    start = [s.text for s in chosen if s.placement == "system_start"]
    middle = [s.text for s in chosen if s.placement == "system"]
    end = [s.text for s in chosen if s.placement == "system_end"]
    parts = [*start, base.strip(), *middle, *end]
    system = "\n\n".join(p for p in parts if p)
    elsewhere = [s for s in chosen if s.placement not in SYSTEM_PLACEMENTS]
    warnings.append(
        "Use the new system prompt in new conversations only; editing it mid-conversation can fail."
    )
    return Composition(system=system, elsewhere=elsewhere, warnings=warnings)


def relay_message(text: str, source: str = "app") -> dict:
    """A mid-conversation system message that opens with the line the docs recommend."""
    if source not in ("app", "user"):
        raise ValueError("source must be 'app' or 'user'")
    intro = INTRO_APP if source == "app" else INTRO_USER
    return {"role": "system", "content": f"{intro}\n\n{text.strip()}"}


STYLE_PATTERNS = [
    r"sacrific\w* (?:proper )?grammar",
    r"(?:drop|skip|ignore|omit)\w* (?:proper )?grammar",
    r"grammar (?:is|doesn't|does not) matter",
    r"(?:drop|omit|skip)\w* (?:articles|pronouns)",
    r"telegraph\w* style",
]


def find_style_rules(prompt: str) -> list[tuple[int, str]]:
    """Lines that look like rules telling the model to drop grammar for brevity.

    This is a heuristic: it only flags candidates for you to review.
    """
    found = []
    for number, line in enumerate(prompt.splitlines(), start=1):
        if any(re.search(p, line, re.IGNORECASE) for p in STYLE_PATTERNS):
            found.append((number, line.strip()))
    return found


NUMBER = r"(?:\d+|two|three|four|five|six|seven|eight|nine|ten|few)"
SCHEDULE = re.compile(
    rf"\bevery {NUMBER} (?:tool calls?|tool uses?|steps|actions|calls|turns)\b"
    r"|\bafter (?:every|each) (?:single )?(?:tool call|tool use|step|action|call)\b",
    re.IGNORECASE,
)
STATUS = re.compile(r"\b(?:status|update|updates|progress|report)\b", re.IGNORECASE)


def find_scheduled_updates(prompt: str) -> list[tuple[int, str]]:
    """Lines that look like status messages forced on a schedule.

    Anthropic suggests prompting for progress updates instead. A heuristic: it only flags
    candidates for you to review.
    """
    found = []
    for number, line in enumerate(prompt.splitlines(), start=1):
        if SCHEDULE.search(line) and STATUS.search(line):
            found.append((number, line.strip()))
    return found
