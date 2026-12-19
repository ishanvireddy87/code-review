# ReviewMemory | A Code Review Agent That Learns

> An AI code review agent that learns what your team actually cares about.
> Every accepted or rejected comment is remembered with Hindsight memory, so
> the next review is sharper and noisier comments disappear.

**🔗 [Live demo](https://code-reviewhackathon-1.onrender.com/)** ·
**👥 [Team](#teamasia)** ·
**🐙 [GitHub](https://github.com/ishanvireddy87/code-reviewhackathon.git)**

Built for **Hack with Hyderabad 4.0**, problem statement *AI Agents That Learn Using Hindsight*.

---

## What this is

Most review bots follow rules you wrote down. ReviewMemory learns the
**unwritten** ones, like "we run black in CI, don't comment on formatting".
Features:

1. **Learning-curve demo.** A simulated reviewer with a hidden taste profile
   reacts to every comment. Acceptance climbs from about 43% on PR 1 to 100%
   by PR 8, while a no-memory agent stays flat.
2. **Before vs after.** The same pull request reviewed with and without memory,
   side by side, so the noise reduction is visible.
3. **Teach it yourself.** Accept or reject the agent's comments with a reason,
   review again, and watch it adapt.
4. **Resilient.** Groq calls retry with backoff, malformed JSON gets a repair
   pass, and the app falls back to a built-in reviewer and local memory if a
   service is down. It runs with no API keys at all in demo mode.

---

## Stack

| Layer      | Tools                                               |
|------------|-----------------------------------------------------|
| Frontend   | Streamlit, Altair (plus a standalone HTML/JS demo)  |
| Memory     | Hindsight by Vectorize (`retain` / `recall`)        |
| LLM        | Groq, `openai/gpt-oss-120b` (optional)              |
| Language   | Python 3.10+                                        |
| Testing    | pytest (16 tests), GitHub Actions CI                |
| Deploy     | Render web service                                  |

---

## Run locally

Requirements: Python 3.10 or newer. API keys are optional.

```bash
# 1. Clone the repo
git clone https://github.com/ishanvireddy87/[REPO-NAME].git
cd [code-reviewhackathon]

# 2. Create a virtual environment
python -m venv .venv
# Windows:    .venv\Scripts\activate
# Mac/Linux:  source .venv/bin/activate

# 3. Install and run
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501, click **Review next PR**, then **Run all remaining**.

**Optional keys.** Copy `.env.example` to `.env` and fill in `HINDSIGHT_API_KEY`
and `GROQ_API_KEY`. Without them the app uses local memory and a built-in
reviewer.

**Other commands**

```bash
python scripts/run_simulation.py --demo --csv results.csv --plot curve.png
python -m http.server --directory web 8000    # standalone browser demo
pip install -r requirements-dev.txt && pytest
```

---

## Deployment

**Render (web service):** New + → Web Service → select this repo, then set:

| Setting       | Value                                                                              |
|---------------|------------------------------------------------------------------------------------|
| Runtime       | Python 3                                                                           |
| Build Command | `pip install -r requirements.txt`                                                  |
| Start Command | `streamlit run app.py --server.port $PORT --server.address 0.0.0.0 --server.headless true` |

Add `HINDSIGHT_API_KEY` and `GROQ_API_KEY` under Environment if you want real
memory and LLM reviews. Or use the included `render.yaml` as a Blueprint.

**Render (static site, browser demo only):** New + → Static Site → Publish
Directory `web` (leave Build Command blank).

Every commit to `main` redeploys automatically.

---

## How Hindsight memory is used

1. **Retain.** After each review, the comments, the reviewer's verdicts and
   their reasons are stored in Hindsight.
2. **Recall.** Before each review, the agent recalls what this team accepts
   and rejects.
3. **Adapt.** Recalled memories shape the prompt, so rejected categories are
   skipped and accepted ones are prioritised.

Full diagram and module guide: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

---

## Repository structure

```
.
├── app.py                       # Streamlit UI
├── reviewmemory/                # core package (no UI code)
│   ├── config.py                # settings from env / .env
│   ├── taxonomy.py              # comment categories + hidden team profile
│   ├── agent.py                 # memory-aware review logic
│   ├── llm.py                   # Groq client, retries, JSON parsing
│   ├── feedback.py              # feedback <-> memory text, learned rules
│   ├── simulator.py             # simulated reviewer + review step
│   ├── memory/                  # Hindsight and local memory backends
│   └── data/pull_requests.json  # synthetic pull requests
├── scripts/                     # CLI simulation, web demo builder
├── web/                         # standalone browser demo
├── tests/                       # pytest suite
├── docs/ARCHITECTURE.md
├── render.yaml                  # Render web-service config
├── requirements.txt
└── README.md
```

---

## Customizing

- **Colors and theme:** edit `.streamlit/config.toml` and the CSS block at the top of `app.py`.
- **Team preferences:** edit `HIDDEN_PROFILE` in `reviewmemory/taxonomy.py`.
- **Sample pull requests:** edit `reviewmemory/data/pull_requests.json`, then run `python scripts/build_web_demo.py`.

---

## Team

Built by **Team [TEAM-NAME]** for Hack with Hyderabad 4.0.

| Name                  | Role                                   | GitHub                                          | LinkedIn                                  |
|-----------------------|----------------------------------------|-------------------------------------------------|-------------------------------------------|
| Marri Ishanvi Reddy   |  Agent logic, Hindsight memory   | [ishanvireddy87](https://github.com/ishanvireddy87) | [Ishanvi reddy](https://www.linkedin.com/in/ishanvi-reddy-b39b30417/) |
| Harshavardhani balusu     |  UI and demo               | [HarshavardhaniBalusu]( https://github.com/harshavardhani22) | [Harshavardhani Balusu](:https://www.linkedin.com/in/harshavardhani-balusu-767975315/) |
| V sraavya    | Testing, docs, content        | [VSraavya](https://github.com/Sraavya04)       | [V Sraavya](https://www.linkedin.com/in/sraavya-v-69b5ba325/) |
| Aarthi kothapally   |  Data and sample PRs            | [aarthikothapally](https://github.com/aarthikothapally)       | [Aarthi Kothapally](https://www.linkedin.com/in/aarthi-kothapally-4aa1b2418/) |
| Raahul datta     | Deployment, video, article   | [raahuldatta](https://github.com/raahuldatta)       | [raahul datta nidumoru](https://www.linkedin.com/in/raahul-datta/) |

All team members are B.Tech, Artificial Intelligence & Data Science students at
KL University, Hyderabad.
Contact: ishanvireddy87@gmail.com