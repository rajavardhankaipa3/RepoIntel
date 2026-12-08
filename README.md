
# RepoIntel

### AI-Powered Codebase Intelligence & Change Impact Analysis

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit)
![Gemini](https://img.shields.io/badge/Google-Gemini-4285F4?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-28_Passed-brightgreen?style=flat-square)
![Deployment](https://img.shields.io/badge/Deployment-Cloudflare-F38020?style=flat-square&logo=cloudflare)

**Understand code. Trace dependencies. Analyze change.**

[Features](#features) | [Architecture](#architecture) | [Installation](#installation) | [Deployment](#deployment) | [API Reference](#api-reference)

## Overview

RepoIntel is an AI-powered developer intelligence platform that helps developers understand unfamiliar Python codebases, explore module dependencies, retrieve relevant source code, and analyze the potential impact of code changes.

The platform combines static code analysis, graph algorithms, retrieval-augmented generation (RAG), and LLM-powered tool calling to deliver explainable, evidence-grounded repository insights.

Unlike conventional document-based RAG applications, RepoIntel uses deterministic dependency analysis to identify relationships between source code modules before generating AI-powered explanations.

**Live Demo:** Available on request through a password-protected Cloudflare Tunnel.

![Dashboard](screenshots/overview.png)

## Features

- **Static Code Analysis:** Extract functions, classes, imports and source locations using Python AST.
- **Dependency Graph:** Visualize module relationships using NetworkX and Plotly.
- **Change Impact Analysis:** Identify direct and indirect dependents with dependency evidence.
- **Intelligent Code Search:** Retrieve relevant source code using TF-IDF and cosine similarity.
- **AI Repository Assistant:** Answer natural-language questions using Gemini and automatic function calling.
- **Explainable AI:** Display tool execution traces, source references and collected evidence.
- **Multi-Repository Support:** Switch between local repositories and rebuild indexes.
- **Analysis History:** Store previous analyses and execution metrics using SQLite.
- **Protected Deployment:** Password-protected dashboard with remote HTTPS access.

## Architecture

```mermaid
flowchart TD
    U[User] --> S[Streamlit Dashboard]
    S --> F[FastAPI Backend]
    F --> R[Repository Manager]
    R --> A[Python AST Analyzer]
    A --> G[Dependency Graph]
    G --> I[Impact Analyzer]
    A --> C[Code Retrieval Engine]
    F --> L[AI Agent]
    L <--> M[Google Gemini]
    L --> T[Repository Tools]
    T --> A
    T --> G
    T --> I
    T --> C
    F --> D[(SQLite Database)]
```

### AI Agent Tools

| Tool | Description |
|---|---|
| `list_modules()` | Discover repository modules |
| `inspect_module()` | Inspect functions, classes and imports |
| `get_dependencies()` | Identify module dependencies |
| `analyze_impact()` | Calculate potential change impact |
| `search_code()` | Retrieve relevant source code |

The AI agent dynamically selects tools, collects structured evidence and generates repository-specific responses. A fallback synthesis mechanism handles cases where the tool-calling workflow does not produce a final answer.

## Change Impact Analysis

```mermaid
flowchart LR
    main --> orders
    orders --> auth
    orders --> cart
    orders --> database
    auth --> database
    cart --> inventory
    cart --> database
    inventory --> database
    orders --> payment
    orders --> notification

    classDef changed fill:#DC2626,color:white
    classDef direct fill:#EA580C,color:white
    classDef indirect fill:#EAB308,color:black

    class database changed
    class auth,cart,inventory,orders direct
    class main indirect
```

**Example:** What happens if `database.py` is modified?

| Impact | Modules |
|---|---|
| Direct | auth, cart, inventory, orders |
| Indirect | main |
| Total Potentially Affected | 5 |

Dependency traversal is performed using deterministic graph algorithms rather than LLM predictions. Results indicate potential impact, not guaranteed runtime failures.

![Impact Analysis](screenshots/impact.png)

## Technology Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| AI | Google Gemini, Google GenAI SDK |
| Static Analysis | Python AST |
| Graph Analysis | NetworkX |
| Retrieval | Scikit-learn, TF-IDF |
| Backend | FastAPI, Pydantic, Uvicorn |
| Frontend | Streamlit, Plotly, Pandas |
| Database | SQLite |
| Testing | Pytest, HTTPX |
| Deployment | Cloudflare Tunnel |
| Version Control | Git, GitHub |

## Project Structure

```text
RepoIntel/
├── backend/
│   ├── analyzer/           # AST and dependency analysis
│   ├── retrieval/          # Code chunking and retrieval
│   ├── intelligence/       # LLM agent, prompts and tools
│   ├── database/           # SQLite persistence
│   ├── api/                # REST endpoints and schemas
│   ├── repository_manager.py
│   └── main.py
├── frontend/
│   └── dashboard.py
├── sample_repos/
│   ├── demo_project/
│   └── ecommerce_project/
├── tests/
├── screenshots/
├── .streamlit/
├── app.py
├── create_demo_repo.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

### Prerequisites

- Python 3.11
- Git
- Gemini API key
- Internet connection for AI functionality

### 1. Clone and Install

```bash
git clone https://github.com/YOUR_USERNAME/RepoIntel.git
cd RepoIntel
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

For Linux or macOS:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 2. Environment Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
API_URL=http://127.0.0.1:8000/api
REPOINTEL_DEMO_PASSWORD=your_strong_password
REPOINTEL_API_TOKEN=
```

Get an API key from [Google AI Studio](https://aistudio.google.com/apikey).

Model availability and API quotas depend on the configured account. Never commit the actual `.env` file.

### 3. Run the Application

**Terminal 1 — Backend**

```bash
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Terminal 2 — Frontend**

```bash
python -m streamlit run app.py --server.address 127.0.0.1 --server.port 8503 --server.enableWebsocketCompression false
```

| Service | URL |
|---|---|
| Dashboard | http://127.0.0.1:8503 |
| Backend | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |

## Deployment

RepoIntel supports remote HTTPS demonstrations through Cloudflare Quick Tunnel while keeping the FastAPI backend bound to localhost.

```mermaid
flowchart LR
    U[Remote User] -->|HTTPS| C[Cloudflare Tunnel]
    C --> S[Streamlit :8503]
    S --> A[FastAPI :8000]
    A --> G[Gemini API]
    A --> D[(SQLite)]
```

### Install Cloudflare Tunnel

```powershell
winget install --id Cloudflare.cloudflared --exact
```

Start the backend and frontend using the commands in the installation section.

Open a third terminal and execute:

```bash
cloudflared tunnel --url http://127.0.0.1:8503
```

Cloudflare generates a temporary HTTPS URL. Open the URL and authenticate using the configured application password.

**Deployment status:** Remote dashboard rendering and dependency visualization have been verified.

**Note:** Quick Tunnel URLs are temporary. The host machine, backend, frontend and tunnel must remain running. This deployment is intended for controlled demonstrations, not permanent production hosting.

## API Reference

Interactive documentation: `http://127.0.0.1:8000/docs`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/repositories` | List repositories |
| POST | `/api/repository/load` | Load repository |
| POST | `/api/repository/reindex` | Rebuild index |
| GET | `/api/modules` | List modules |
| GET | `/api/module/{module}` | Inspect module |
| GET | `/api/graph` | Dependency graph |
| POST | `/api/impact` | Change impact analysis |
| POST | `/api/search` | Source code retrieval |
| POST | `/api/ask` | AI repository analysis |
| GET | `/api/history` | Analysis history |
| GET | `/api/statistics` | Execution metrics |

## Application Screenshots

### AI Repository Assistant

![AI Assistant](screenshots/assistant.png)

### Dependency Graph

![Dependency Graph](screenshots/graph.png)

### Intelligent Code Search

![Code Search](screenshots/search.png)

### Analysis History

![Analysis History](screenshots/history.png)

### Protected Application Access

![Login](screenshots/login.png)

## Testing

Run automated tests:

```bash
python -m pytest tests -v
```

| Test Category | Verified Passing Tests |
|---|---:|
| AST Parsing | 4 |
| Impact Analysis | 6 |
| Code Retrieval | 5 |
| Repository Management | 8 |
| Database Persistence | 5 |
| **Total** | **28** |

## Development Metrics

| Metric | Observed Result |
|---|---:|
| Verified Automated Tests | 28 |
| Recorded AI Analyses | 7 |
| Agent Tool Executions | 31 |
| Average AI Response Time | 14.84 seconds |
| E-Commerce Sample Modules | 8 |
| Dependency Edges | 10 |

These metrics represent a development-session snapshot rather than a controlled production benchmark.

## Security and Limitations

- Credentials are managed through environment variables.
- The dashboard uses password-based access and session management.
- Repository access is restricted to allowed local directories.
- Relevant source code may be transmitted to the Gemini API.
- Static analysis may not detect dynamic imports or runtime dependencies.
- TF-IDF retrieval is lexical rather than semantic.
- LLM-generated explanations may contain inaccuracies.
- Repository state and analysis history are shared across sessions.
- Historical evidence and repository attribution are incomplete.
- Authentication and temporary deployment are intended for controlled demonstrations.

## Future Enhancements

- GitHub repository URL ingestion
- Git diff and pull request impact analysis
- Semantic code embeddings and hybrid retrieval
- Multi-language repository support
- Automated LLM evaluation
- Multi-user authentication
- Docker and CI/CD integration
- Permanent cloud deployment

---

**RepoIntel v1.2.0**

Combining deterministic software analysis with agentic artificial intelligence.
