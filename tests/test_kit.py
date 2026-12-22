import json
from pathlib import Path

import pytest

from opus_prompt_kit import compose, find_scheduled_updates, find_style_rules, load_snippets, relay_message
from opus_prompt_kit.kit import INTRO_APP, INTRO_USER

ROOT = Path(__file__).resolve().parent.parent
FACTS = {f["id"]: f for f in json.loads((ROOT / "facts.json").read_text(encoding="utf-8"))}


def test_ten_snippets_load():
    assert len(load_snippets()) == 10


@pytest.mark.parametrize("snippet", list(load_snippets().values()), ids=lambda s: s.id)
def test_snippet_text_is_the_documented_text(snippet):
    assert snippet.text == FACTS[snippet.text_fact]["quote"]
    assert snippet.source == FACTS[snippet.text_fact]["url"]
    assert all(fid in FACTS for fid in snippet.facts)


def test_compose_orders_start_base_middle_end():
    s = load_snippets()
    result = compose(["check-ins", "calculations", "research-focus"], base="You are a helpful analyst.")
    text = result.system
    assert text.index(s["research-focus"].text) < text.index("You are a helpful analyst.")
    assert text.index("You are a helpful analyst.") < text.index(s["calculations"].text)
    assert text.index(s["calculations"].text) < text.index(s["check-ins"].text)


def test_compose_keeps_user_and_later_messages_out_of_the_system_prompt():
    s = load_snippets()
    result = compose(["visual-polish", "slow-commands", "refusal-note"])
    assert result.system == ""
    assert [x.id for x in result.elsewhere] == ["visual-polish", "slow-commands", "refusal-note"]
    assert s["visual-polish"].text not in result.system


def test_compose_warns_about_research_focus_for_coding():
    result = compose(["research-focus"], coding=True)
    assert any("recommend this text for coding" in w for w in result.warnings)
    assert any("new conversations only" in w for w in result.warnings)


def test_compose_rejects_unknown_ids():
    with pytest.raises(KeyError):
        compose(["nope"])


def test_relay_message_opens_with_documented_intro():
    assert relay_message("Ship it.", "app") == {"role": "system", "content": f"{INTRO_APP}\n\nShip it."}
    assert relay_message(" Also fix docs. ", "user")["content"].startswith(INTRO_USER)
    assert INTRO_APP in FACTS["F81"]["quote"] and INTRO_USER in FACTS["F81"]["quote"]
    with pytest.raises(ValueError):
        relay_message("x", "bot")


def test_find_style_rules():
    prompt = "Be concise.\nSacrifice grammar for concision.\nOmit articles where possible.\nUse lists."
    assert [n for n, _ in find_style_rules(prompt)] == [2, 3]
    assert find_style_rules("Write clearly and briefly.") == []


def test_find_scheduled_updates():
    prompt = (
        "You are a coding agent.\n"
        "After every three tool calls, send the user a status update.\n"
        "Give a progress update every 3 steps.\n"
        "Run the tests after each step.\n"
        "Retry up to 3 times every 5 minutes."
    )
    assert [n for n, _ in find_scheduled_updates(prompt)] == [2, 3]
