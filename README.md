# Campus Policy Helpdesk — Multi-Agent RAG

A GitHub-ready academic project implementing a campus policy assistant with **three distinct agents**, retrieval-augmented generation (RAG), section-level citations, conflict detection, and a human-review workflow.

> **Important:** The included handbook and circulars are fictional sample data for demonstration. Replace them with authorized institutional documents before any real use.

## Features

- Query Agent classifies attendance, examination, library, scholarship, or general questions.
- Policy Agent retrieves relevant passages from indexed Markdown documents and drafts an evidence-grounded response.
- Review Agent checks for missing evidence and conflicting attendance thresholds. Unsupported or conflicting requests are escalated instead of answered speculatively.
- Citations show source document and section.
- Human reviewer can approve, correct, or escalate the response in the Streamlit UI.
- Optional OpenAI generation; without an API key, the app runs in deterministic evidence-summary mode.
- Includes sample documents, test cases, workflow diagram, Dockerfile, and Streamlit deployment configuration.

## Architecture / RAG workflow

```mermaid
flowchart TD
    A[Student question] --> B[Query Agent]
    B --> C[TF-IDF Retriever]
    D[(Handbook and circulars)] --> C
    C --> E[Policy Agent]
    E --> F[Review Agent]
    F -->|Evidence consistent| G[Answer with citations]
    F -->|Missing or conflicting evidence| H[Human review / escalation]
    G --> I[Reviewer: approve or correct]
    H --> I
```

**RAG pipeline:** Markdown documents → section-aware ingestion → TF-IDF indexing → top-k passage retrieval → evidence-grounded draft → citation display → review checks.

## Run locally

Python 3.10–3.12 recommended.

```bash
git clone <YOUR_REPOSITORY_URL>
cd campus-policy-helpdesk
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Windows CMD:
```bat
.venv\Scripts\activate.bat
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install and run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`).

## Optional LLM configuration

The project works without an API key. To enable optional OpenAI grounded generation, set environment variables before starting Streamlit:

PowerShell:
```powershell
$env:OPENAI_API_KEY="your-key"
$env:OPENAI_MODEL="gpt-4o-mini"
streamlit run app.py
```

macOS/Linux:
```bash
export OPENAI_API_KEY="your-key"
export OPENAI_MODEL="gpt-4o-mini"
streamlit run app.py
```

Never commit API keys. `.env` is ignored by Git. Do not paste credentials into source files.

## Docker

Build and run:
```bash
docker build -t campus-policy-helpdesk .
docker run --rm -p 8501:8501 campus-policy-helpdesk
```

Then open `http://localhost:8501`.

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub.
2. In Streamlit Community Cloud, create an app from the repository.
3. Set the main file path to `app.py`.
4. Deploy. No secrets are required for the default demo mode.
5. If using OpenAI, add `OPENAI_API_KEY` and optionally `OPENAI_MODEL` under the app's Secrets settings.

## Demonstration checklist

Try the following in the app:

| Scenario | Example question | Expected behavior |
|---|---|---|
| Supported policy | What is the minimum attendance required to be eligible for exams? | Retrieves handbook attendance section and cites it. |
| Library restriction | Can I borrow reference books from the library? | Returns the in-library consultation restriction with citation. |
| Scholarship details | What is the income limit and deadline for the merit scholarship? | Retrieves the specific scholarship notice and cites its section. |
| Conflicting circular | The latest circular says attendance is 70%, but the handbook says 75%. Which applies? | Review Agent detects 75% vs proposed 70% draft and escalates for authoritative confirmation. |
| Unsupported question | Can I get a scholarship if my family income is ₹9 lakh? | Explains the evidence limitation; asks for human review rather than inventing eligibility. |

The conflict example intentionally includes a **DRAFT** circular. The application flags the different percentages; it does not assume the draft overrides the handbook.

## Tests

```bash
pytest -q
```

## Repository structure

```text
campus-policy-helpdesk/
├── app.py
├── policy_helpdesk/
│   ├── __init__.py
│   ├── agents.py
│   ├── ingest.py
│   ├── pipeline.py
│   └── retrieval.py
├── data/documents/
│   ├── Student_Handbook.md
│   ├── Circular_2026_07_Attendance.md
│   ├── Circular_2026_09_Library.md
│   └── Scholarship_Notice_2026.md
├── tests/
├── docs/
├── requirements.txt
├── Dockerfile
├── .streamlit/config.toml
└── README.md
```

## Limitations and responsible use

- Sample policies are fictional.
- TF-IDF is a lightweight local retriever, not a semantic embedding model.
- Conflict detection is intentionally conservative and currently focuses on attendance percentages.
- Optional LLM output is constrained by retrieved evidence, but reviewers should still verify important decisions.
- For production, add authenticated reviewer roles, audit logs, document version/effective-date metadata, richer contradiction detection, and institution-approved source documents.
