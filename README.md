# opus-5-6-prompt-kit

![Snippets](https://img.shields.io/badge/snippets-10-blue)
![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

**The ten prompts Anthropic documents for Claude Opus 5.6, with where each one goes and what it costs.**

![opus-5-6-prompt-kit demo](docs/demo.gif)

Anthropic's [Prompting Claude Opus 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)
guide gives short texts that fix specific behaviors. Each one works only in the right place
(start or end of the system prompt, a user message, or a system message after tool results),
each one has a measured cost, and the guide says to add them **only when you see the behavior**.
This kit keeps the exact text, the place and the trade-off together, and builds the prompt for you.

## The snippets

| ID | Add it when | Where | Effect in Anthropic's testing |
| -- | ----------- | ----- | ----------------------------- |
| `research-focus` | An agent with search or document tools reads more than the task needs (not for coding). | Start of system prompt | Cut cost by 10–33% on document and research tasks; slightly lower scores on web research and workflow evaluations. |
| `progress-updates` | A coding agent starts calling tools before it tells the user its plan. | System prompt | The model reliably shared its plan first, using about 10% more output tokens. |
| `check-ins` | An agent pauses over minor side effects or treats another agent's warning as a rule. | End of system prompt | Fewer unnecessary check-ins with little change in cost, but less likely to follow some system prompt and tool instructions. |
| `slow-commands` | Tests, builds or scripts make tasks slow. | System message after tool results | Cut average time by about 15% with similar quality and slightly higher cost (about 8% if put in the system prompt instead). |
| `full-detail` | Written work such as a legal review leaves out detail you need. | System prompt | More complete legal work; answers 25–35% longer and 15–25% more expensive. |
| `word-limits` | Replies go over a strict word or character limit. | System prompt | Nearly all replies stayed within the limit, most about 20% under it. |
| `calculations` | Answers that are only a number, at low or medium effort, are sometimes wrong. | System prompt | Significantly fewer errors with a very small increase in output tokens. |
| `bullet-blocks` | A quote or code block at the end of a bullet splits the list. | System prompt | Stopped the lists from splitting. |
| `visual-polish` | You want more polished webpages, illustrations or 3D scenes. | User message | Improved most visuals; about 15–40% more output tokens and considerably longer requests. |
| `refusal-note` | You continue a conversation after a safety classifier stop and the model calls the refusal a mistake. | User message after the refusal | The model argued with refusals less often, but became more likely to leave other parts of that request unfinished. |

The text of each snippet is the documented text, word for word. A test fails if it drifts from
`facts.json`, and `python tools/verify_sources.py` checks that the page still says it.

## Install

```bash
pip install git+https://github.com/victorbarrera1/opus-5-6-prompt-kit
```

Python 3.10 or later, no dependencies.

## Use

```bash
opus-prompt-kit list                         # every snippet and where it goes
opus-prompt-kit show research-focus          # text, effect, caveats and source
opus-prompt-kit compose research-focus check-ins --base system.txt > new-system.txt
opus-prompt-kit relay "The deploy was approved." --source app   # mid-conversation system message
opus-prompt-kit check system.txt             # flags grammar-dropping rules and forced status messages
```

`compose` puts start snippets before your prompt and the others after it, and prints a warning
on stderr for every caveat, for snippets that belong somewhere else, and with `--coding` for the
focused-research text, which Anthropic doesn't recommend for coding.

In Python:

```python
from opus_prompt_kit import compose, relay_message

result = compose(["progress-updates", "check-ins"], base="You are a coding agent.")
system_prompt = result.system
messages.append(relay_message("The user approved the migration.", source="app"))
```

## Moving from Opus 5.5

Anthropic's advice is to keep the prompts you run on Opus 5.5 and change them only where you see
a behavior the guide describes ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)).
So don't paste all ten snippets at once. In particular, `check-ins` made the model follow some
system prompt and tool instructions less often in Anthropic's testing, so test it before you keep it.

`opus-prompt-kit check` also flags status messages forced on a schedule, such as "after every three
tool calls". The migration guide suggests the `progress-updates` snippet instead
([source](https://platform.claude.com/docs/en/models/opus-5-6/migration-guide)).

## Rules worth knowing

- Change the system prompt in new conversations only. Mid-conversation, add a system message
  instead ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)).
- A relayed decision or note should open with an introductory line, or the model might ignore it
  ([source](https://platform.claude.com/docs/en/build-with-claude/mid-conversation-system-messages#placement-after-tool-results)). `relay` adds it.
- These prompts are for apps that call the API. Claude Code builds its own
  ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)).
- `check` is a heuristic. It flags lines for you to review against the advice to remove outdated
  style rules ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6#writing-style)).

All 38 facts used here are in [SOURCES.md](SOURCES.md).

## Related

- [opus-5-6-field-guide](https://github.com/victorbarrera1/opus-5-6-field-guide): the rest of the advice, all sourced.

## Disclaimer and license

Unofficial; not affiliated with Anthropic. The code is [MIT](LICENSE). The snippet texts are
quoted from Anthropic's documentation so you can paste them as the guide intends; see [NOTICE](NOTICE).
