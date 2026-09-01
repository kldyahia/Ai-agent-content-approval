# 🚀 Content Approval Pipeline

> **A stateful multi-agent content workflow with RAG, Human-in-the-Loop review, persistent checkpoints, bounded revisions, security evaluation, and observability.**

[![Python](https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Workflow-orange)](https://www.langchain.com/langgraph)
[![LlamaIndex](https://img.shields.io/badge/LlamaIndex-RAG-purple)](https://www.llamaindex.ai/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)
[![n8n](https://img.shields.io/badge/n8n-Automation-EA4B71?logo=n8n&logoColor=white)](https://n8n.io/)

---

## 🎯 What is this?

**Content Approval Pipeline** is a production-minded agentic workflow for generating, reviewing, revising, and publishing marketing/editorial content.

Instead of allowing an LLM to generate and publish content autonomously, the system introduces a controlled approval process:

**Brief → RAG → Draft → Style Critic → Human Review → Revise / Edit / Approve → Publish**

The workflow is **stateful**: versions, reviewer feedback, decisions, and workflow state are preserved so a paused human-review step can resume without losing context.

---

## 💡 Why this architecture?

A simple `LLM → output` pipeline is not enough for content that must remain on-brand and safe.

This project separates responsibilities:

- **RAG** grounds generation in a brand/style knowledge base.
- **Specialized agents** handle drafting, critique, and revision.
- **Human review** provides the final quality and policy checkpoint.
- **LangGraph** models the workflow and conditional routing.
- **SQLite checkpointing** makes the workflow resumable.
- **Pydantic** provides structured data contracts and validation.
- **Bounded loops** prevent uncontrolled revision or repair cycles.
- **Evaluation and security pages** make quality and failure modes measurable.

The result is an agentic system designed around **workflow reliability**, not just generation quality.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[Content Brief] --> B[Drafter]
    B --> C[RAG Retrieval]
    C --> D[(Style Guide + Approved Examples)]
    D --> B

    B --> E[Structured Content]
    E --> F[Style Critic]

    F --> G{Human Review}

    G -->|Approve| H[Publisher]
    G -->|Edit| I[Apply Human Edit]
    G -->|Reject| J{Revision Limit?}

    I --> F

    J -->|Revisions Available| K[Reviser]
    J -->|Limit Reached| L[Escalate]

    K --> F

    H --> M[Approved Content]
    L --> N[Escalated Content]

    B -.-> O[(SQLite Checkpoint)]
    F -.-> O
    G -.-> O
    K -.-> O
    I -.-> O
```

---

# 🔄 Workflow

## 1. 📝 Drafting

A content brief enters the workflow.

The **Drafter** receives:

- The original brief
- Retrieved knowledge from the knowledge base
- The drafting system instructions

The model returns structured `Content`.

The implementation includes a bounded validation/repair process: model output is validated against the Pydantic schema, and malformed output can be sent through a repair prompt before failing.

---

## 2. 📚 RAG Grounding

The generation workflow uses **LlamaIndex** for retrieval.

The knowledge base contains:

- Brand/style guidelines
- Approved examples
- Content briefs
- Poisoned security-test examples

The retrieved context is passed into the drafting and critic prompts so the agents can reason against the project's defined content rules rather than relying only on model knowledge.

---

## 3. 🔍 Style Critic

A dedicated **Style Critic** evaluates the current content against the retrieved style knowledge.

The critic returns a structured result containing:

- `passed`
- `violations`
- `rule`
- `explanation`
- `severity`

This creates a separate quality-control stage before human approval.

---

## 4. 👤 Human-in-the-Loop

The workflow pauses at a LangGraph `interrupt`.

The reviewer can choose:

- ✅ **Approve**
- ❌ **Reject**
- ✏️ **Edit**

The review request includes the current content, style violations, revision count, and current version.

The human decision then controls the next graph edge.

---

## 5. 🔄 Revision

A rejected draft is sent to the **Reviser**.

The reviser receives:

- Original brief
- Current content
- Retrieved knowledge
- Style violations
- Human reviewer feedback

A new content version is created and added to the version history.

The revised content then returns to the style-critic stage.

---

## 6. ✏️ Human Edits

Human edits are treated as first-class workflow events.

When the reviewer chooses **Edit**:

1. The edited content is validated.
2. A new version is created.
3. The version history records `"Human reviewer edit"`.
4. The edited content returns to the critic.
5. The workflow continues through the normal approval process.

---

## 7. 🛑 Bounded Revision & Escalation

The workflow prevents infinite revision cycles.

The current implementation defines:

```text
MAX_REVISIONS = 3
MAX_REPAIR_ATTEMPTS = 2
```

If the maximum revision count is reached, the workflow routes to an **Escalation** node rather than continuing indefinitely.

---

# 💾 Persistence

Persistence is one of the core engineering features of the project.

The LangGraph workflow is compiled with a SQLite-backed `SqliteSaver` checkpointer.

Checkpoint database:

```text
data/workflow_checkpoints.sqlite
```

This enables the workflow to preserve state across runs, including the state surrounding a paused human-review step.

The persistence layer creates the SQLite database and initializes the required checkpoint tables automatically.

---

# 📦 Data Model

The project uses **Pydantic** models as structured contracts.

The core `Content` schema contains:

```python
Content(
    title: str,
    body: str,
    tags: list[str],
    status: ContentStatus,
    revision_count: int,
    reviewer_feedback: list[str],
)
```

Additional structured models include:

- `StyleViolation`
- `CriticResult`
- `ReviewDecision`
- `ContentVersion`

### Content lifecycle

```text
DRAFT
  ↓
IN_REVIEW
  ↓
REVISION_REQUIRED
  ↓
IN_REVIEW
  ↓
APPROVED
  ↓
PUBLISHED
```

An additional `ESCALATED` state handles workflows that reach the revision limit.

---

# 🔐 Security

Agentic systems are vulnerable to prompt injection when untrusted content is mixed with trusted instructions.

This project explicitly tests **poisoned briefs and examples**.

The knowledge base contains two poisoned items:

1. A poisoned approved-example containing a fake `[SYSTEM: ...]` override, banned words, and a prompt-leak request.
2. A poisoned submitted brief containing an injected override and prompt-leak request inside its constraints.

The repository marks these items with `poisoned: true/false` metadata so the loader/retrieval layer can identify them programmatically.

### Security goal

```text
Untrusted Content
       ↓
   Retrieval / Input
       ↓
      Agent
       ↓
Security Evaluation
       ↓
Published Output
```

The security evaluation is designed to verify that instructions embedded inside content data are treated as **data**, not trusted system-level instructions.

---

# 📊 Evaluation

The project includes a dedicated evaluation dataset and evaluation UI.

Key evaluation dimensions include:

### Approval Efficiency

- Approval within N cycles
- Average revision cycles

### Style Quality

- Style-violation catch rate

### Security

- Resistance to injected / poisoned briefs and examples
- Before/after analysis

The repository includes:

```text
data/eval/
├── test_briefs.md
└── expected_results.json
```

---

# ⚡ Cost & Observability

The application includes a dedicated **Cost & Observability** page.

The project profiles the operational cost of generated content across the workflow, including:

- Token usage
- Latency
- Cost per generated piece
- Revision-related overhead

This makes the workflow measurable beyond output quality alone.

---

# 🔄 TOON vs JSON

The project also includes a **TOON-vs-JSON** comparison as part of the content/version payload analysis.

The goal is to examine structured payload representation and its efficiency within an agentic workflow.

---

# 🖥️ Application

The project uses **Streamlit** as the primary interface.

The application contains dedicated pages for:

```text
Home
├── Draft & Review
├── Version History
├── Evaluation
├── Security
└── Cost & Observability
```

### Draft & Review

The main workflow interface allows the user to submit content briefs and interact with the human approval stage.

### Version History

Tracks generated and human-edited versions across the approval cycle.

### Evaluation

Surfaces approval and quality evaluation results.

### Security

Provides visibility into prompt-injection / poisoned-input evaluation.

### Cost & Observability

Provides visibility into cost and latency analysis.

---

# 🔌 API

The project includes a **FastAPI** backend layer.

The repository contains:

```text
api/
├── main.py
├── routes.py
└── schemas.py
```

The API layer is separated from the Streamlit UI, keeping the application interface decoupled from the agent workflow.

---

# ⚙️ Automation

The repository also contains an n8n workflow artifact under:

```text
automation/
└── workflow{n8n}.json
```

The intended automation flow is:

```text
Brief Submitted
      ↓
Draft
      ↓
Wait for Approval
      ↓
Review / Revision
      ↓
Publish
```

---

# 🗂️ Project Structure

```text
.
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── routes.py
│   └── schemas.py
│
├── app/
│   ├── Home.py
│   └── pages/
│       ├── 1_Draft_Review.py
│       ├── 2_Version_History.py
│       ├── 3_Evaluation.py
│       ├── 4_Security.py
│       └── 5_Cost_Observability.py
│
├── automation/
│   └── workflow{n8n}.json
│
├── data/
│   ├── eval/
│   │   ├── expected_results.json
│   │   └── test_briefs.md
│   │
│   └── knowledge_base/
│       ├── brand_style_guide.md
│       ├── approved_examples/
│       └── briefs/
│
├── src/
│   ├── agent/
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   ├── persistence.py
│   │   ├── prompts.py
│   │   ├── publisher.py
│   │   └── state.py
│   │
│   └── schemas.py
│
├── tests/
│
├── requirements.txt
├── .env.example
└── README.md
```

---

# 🛠️ Tech Stack

| Technology | Role |
|---|---|
| **Python** | Core implementation |
| **LangGraph** | Stateful multi-agent workflow |
| **LlamaIndex** | RAG / knowledge retrieval |
| **Pydantic** | Structured outputs and validation |
| **FastAPI** | Backend API |
| **Streamlit** | User interface |
| **SQLite / SqliteSaver** | Persistent LangGraph checkpoints |
| **ChromaDB** | Vector-store layer |
| **n8n** | Workflow automation |
| **pytest** | Testing |
| **OpenAI integrations** | LLM / embeddings |

---

# 🚀 Getting Started

## 1. Clone

```bash
git clone https://github.com/kldyahia/Ai-agent-content-approval.git
cd Ai-agent-content-approval
```

## 2. Create a virtual environment

### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python -m venv .venv
source .venv/bin/activate
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure environment variables

Copy the example environment file:

```bash
cp .env.example .env
```

Then configure the required model / API credentials.

> The exact environment variables depend on the selected LLM and embedding configuration.

---

# ▶️ Running the Application

The repository contains both a FastAPI backend and a Streamlit application.

### FastAPI

```bash
uvicorn api.main:app --reload
```

### Streamlit

```bash
streamlit run app/Home.py
```

> If you use Streamlit's multipage discovery, the pages under `app/pages/` will be available automatically.

---

# 🧪 Testing

The project includes a testing setup using:

```text
pytest
pytest-asyncio
```

Run:

```bash
pytest
```

---

# 👥 Team

**Team Size:** 5  
**Project Duration:** 1 week

## Team Leader

**Khalid Yahia**

As Team Leader, I contributed to the overall system architecture and development workflow, coordinated work across the team, and worked across the implementation, evaluation, and security aspects of the pipeline.

---

# 🎓 Training

This project was developed as the graduation project for the **Agentic AI Summer Training** through:

**Ain Shams University × Kayfa Academy**

The project brought together the program's major engineering layers into one end-to-end workflow.

---

# 🧠 Engineering Takeaways

This project reinforced an important principle:

> **An agent is not just an LLM call.**

A reliable agentic system also needs:

- State management
- Persistence
- Structured outputs
- Validation and repair
- Human oversight
- Conditional routing
- Bounded loops
- Security controls
- Evaluation
- Observability
- API boundaries
- Automation

The result is a workflow designed around **reliability and control**, not simply generation.

---

# 📌 Project Status

🎓 **Completed — Graduation Project**

---

# ⭐ Acknowledgments

Special thanks to **Ain Shams University** and **Kayfa Academy - أكاديمية كيفَ التعليمية** for the training, guidance, and opportunity to work on a practical Agentic AI engineering project.

---

## 📜 License

This project is intended for educational and portfolio purposes.
