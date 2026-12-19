# Architecture

ReviewMemory is a code review agent whose value comes from **persistent memory**: every accepted or
rejected review comment is retained in Hindsight, and recalled before the next review.

```mermaid
flowchart LR
    PR[Pull request diff] --> R[Recall from Hindsight]
    R --> A[Review agent<br/>Groq LLM]
    A --> C[Review comments]
    C --> H[Reviewer feedback<br/>accept / reject + reason]
    H --> T[Retain in Hindsight]
    T -.next PR.-> R
```

## Modules

| Path | Responsibility |
|---|---|
| `reviewmemory/config.py` | `Settings` loaded from env / `.env` |
| `reviewmemory/taxonomy.py` | Comment categories and the hidden team profile (simulation only) |
| `reviewmemory/memory/` | `MemoryStore` interface, `HindsightMemory`, `LocalMemory`, factory |
| `reviewmemory/llm.py` | Groq client with retries, tolerant JSON parsing |
| `reviewmemory/agent.py` | `review()`: LLM review or rule-based demo review, filtered by memory |
| `reviewmemory/feedback.py` | Feedback to memory text, memory back to learned rules, acceptance rate |
| `reviewmemory/simulator.py` | Simulated reviewer and `run_step()` (recall, review, react, retain) |
| `reviewmemory/data/` | Synthetic pull requests (`pull_requests.json`) |
| `app.py` | Streamlit UI |
| `scripts/run_simulation.py` | CLI run, CSV and PNG export |
| `web/` | Standalone browser demo (no backend, memory in the tab) |

## How Hindsight is used

1. `retain(bank_id, content)`: after each review round, one memory is stored containing every comment,
   its verdict (ACCEPTED / REJECTED) and the reviewer's reason.
2. `recall(bank_id, query)`: before each review, the agent asks "which kinds of comments does this team
   accept or reject, and why?" and receives the relevant memories.
3. The recalled memories go into the LLM prompt, so it skips categories the team rejects and prioritises
   ones they accept. In demo mode the same decision is made by parsing the tagged feedback.

Each run uses a fresh memory bank (`reviewmemory-<timestamp>`), so demos always start from "generic".

## Reliability

- Groq calls retry with backoff, and malformed JSON gets one repair pass.
- If the LLM fails, the app falls back to the rule-based reviewer and shows a notice.
- If a Hindsight call fails, a local mirror keeps the session going and the sidebar shows the error.

## Evaluation

The simulated reviewer has a hidden taste profile (`taxonomy.HIDDEN_PROFILE`). The primary metric is the
**comment acceptance rate per PR**, compared against a memory-off baseline. Secondary metric: number of
comments per PR (noise reduction). `tests/test_simulator.py` asserts that the curve improves.
