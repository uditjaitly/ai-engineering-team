# AI Engineering Team

A multi-persona AI pipeline that simulates a full software engineering team reviewing a feature request. Five AI personas — Architect, Developer, Security Reviewer, QA Engineer, and Tech Lead — each build on the previous response to produce a comprehensive, end-to-end technical review.

![Streamlit UI](UI.png)

---

## Personas

| Persona | Role |
|---------|------|
| 🏗️ Architect | System design, component breakdown, tech choices |
| 💻 Developer | Implementation plan with code |
| 🔒 Security Reviewer | Threat modeling, vulnerabilities, mitigations |
| 🧪 QA Engineer | Test strategy, edge cases, test suite skeleton |
| ⭐ Tech Lead | Final verdict, risk assessment, ship/no-ship decision |

Each persona sees the full conversation history from the personas before it — so the Security Reviewer critiques the Developer's implementation, and the Tech Lead synthesizes everything.

---

## Services

### REST API (`service.py`)
FastAPI microservice with streaming support.

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/review` | Full synchronous review (all 5 personas) |
| `POST` | `/review/stream` | Server-Sent Events stream (tokens in real-time) |
| `GET` | `/personas` | List available personas |
| `GET` | `/health` | Health check |

### Streamlit UI (`app.py`)
Live streaming interface — watch each persona respond in real-time with colored output.

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Set your API key

```bash
cp .env.example .env  # then fill in your key
```

```env
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Run

**API only:**
```bash
uvicorn service:app --port 8000 --reload
```

**Streamlit UI:**
```bash
streamlit run app.py
```

**Both via Docker:**
```bash
docker-compose up --build
```

---

## Example

**Input:**
```
Build a pipeline service in Python that accepts a GitHub repository URL and a
feature description, clones the repo, analyzes the existing codebase, and
generates a ready-to-merge pull request with implementation code, tests,
and a PR description.
```

**Output:** Five sequential AI responses covering architecture, implementation, security threats, test strategy, and a final tech lead review — each building on the last.

This project was used to design and review [feature-to-pr](https://github.com/uditjaitly/feature-to-pr), a working implementation of the above feature request.

---

## Tech Stack

- **FastAPI** — REST API + Server-Sent Events streaming
- **Streamlit** — Live streaming UI
- **Anthropic Claude** (`claude-sonnet-4-6`) — Powers all 5 personas
- **Docker + docker-compose** — Containerized deployment
