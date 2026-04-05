# Butterfly Effect

> *Ask "what if?" — watch history unravel.*

Butterfly Effect is a counterfactual history engine. You give it a historical pivot point, and a multi-agent AI pipeline traces the causal chain: what breaks, what shifts, what accidentally invents the modern world, and whether humanity ends up better or worse off.

---

## How it works

Each query runs through a 4-node LangGraph pipeline:

1. **Analyzer** — identifies the domain, era, and the key dependencies that would snap
2. **Ripple Generator** — builds a causally linked chain of 5–7 consequences across time
3. **Second Order** — finds one non-obvious downstream effect per ripple (the "wait, really?" moments)
4. **Verdict** — delivers a final judgment: net positive, negative, or pure chaos

Results stream back to the UI node-by-node as they complete.

---

## Setup

**Prerequisites:** Python 3.13+, [`uv`](https://github.com/astral-sh/uv)

```bash
# 1. Install dependencies
uv sync

# 2. Copy and fill in your API keys
cp .env.example .env
```

**Minimum `.env` needed to run:**

```env
LLM_PROVIDER=groq
GROQ_API_KEY=your_key_here
MODEL_ID=llama-3.3-70b-versatile
```

Free API keys:
- **Groq** (recommended): [console.groq.com](https://console.groq.com) — 1000 req/day
- **Google AI Studio**: [aistudio.google.com](https://aistudio.google.com) — 1500 req/day

```bash
# 3. Start the server
uv run uvicorn main:app --reload

# 4. Open the UI
open http://localhost:8000
```

---

## Tones

The same pivot, four very different outputs:

| Tone | Vibe |
|---|---|
| **Conversational** | Clear, grounded, slightly opinionated |
| **Academic** | Scholarly, precise, cites institutions and figures |
| **Dramatic** | Cinematic — consequences feel inevitable in hindsight |
| **Meme** | Chronically online historian. Headlines like tweets. Verdicts like +47k Reddit comments. |

---

## Questions to try

**Classic pivots**
- `What if the Library of Alexandria was never burned?`
- `What if the Black Death never reached Europe?`
- `What if Einstein never published the theory of relativity?`

**Political turning points**
- `What if the Cuban Missile Crisis escalated to nuclear war?`
- `What if the Roman Empire never fell?`
- `What if Abraham Lincoln survived assassination?`

**Technology & science**
- `What if the internet was invented in the 1950s?`
- `What if penicillin was never discovered?`
- `What if China's Ming Dynasty continued its naval expeditions?`

**Weird and underrated**
- `What if Genghis Khan died as a child?`
- `What if the Byzantine Empire survived into the modern era?`
- `What if Napoleon won at Waterloo?`

**For Meme tone specifically**
- `What if Christopher Columbus got lost and never reached America?`
- `What if the printing press was never invented?`
- `What if Tesla got more funding than Edison?`

---

## Project structure

```
backend/
  agents/
    nodes/        # analyzer, ripple_generator, second_order, verdict
    graph.py      # LangGraph pipeline
    state.py      # RippleState TypedDict
  llms/           # Groq + Google AI providers, factory
  endpoints/      # FastAPI routes (/api/ripple/stream, /api/health)
  models/         # Pydantic schemas
config/
  settings.py     # Pydantic BaseSettings, loaded from .env
ui/
  index.html
  app.js          # SSE client, timeline rendering
  style.css
main.py           # FastAPI app entry point
```

---

## Optional: LangSmith tracing

Add to `.env` to get full pipeline traces at [smith.langchain.com](https://smith.langchain.com):

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_key_here
LANGSMITH_PROJECT=butterfly-effect
```
