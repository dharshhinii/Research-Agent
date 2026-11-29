# Python library selection guide

Install only what your use case needs. The core uses LiteLLM for model calls, jsonschema for tool argument validation, python-dotenv for configuration, and Python's standard library for orchestration and files.

| Task | Library | Why |
|---|---|---|
| Model APIs | litellm / openai / anthropic / google-genai | Unified adapter or direct provider SDK |
| HTTP APIs | httpx / requests | HTTP clients; set timeouts |
| HTML extraction | beautifulsoup4 | Parse HTML |
| Browser automation | playwright | Controlled browser interaction |
| PDF text | pypdf / pymupdf | Extract text and pages |
| Spreadsheets | openpyxl / pandas | Excel and tabular data |
| Data validation | pydantic / jsonschema | Structured inputs and outputs |
| Local database | sqlite3 (standard library) | Lightweight state and memory |
| PostgreSQL | psycopg / sqlalchemy | Persistent relational state |
| Vector search | faiss-cpu / chromadb | Semantic retrieval |
| Embeddings | sentence-transformers | Local embeddings |
| MCP integrations | mcp | Standard tool and resource protocol |
| API server | fastapi / uvicorn | Serve a controlled agent endpoint |
| UI | streamlit / gradio | Interactive interface |
| Testing | unittest / pytest | Deterministic harness and tool checks |
| Agent evals | deepeval / inspect-ai | Optional evaluation frameworks |
| Tracing | opentelemetry-sdk / langfuse | Instrument calls and monitor quality |
| Scheduling | apscheduler | Scheduled tasks |
| CLI interface | rich / typer | Improve terminal UX |

These are options, not installed integrations. Check each project's documentation, license, current version and resource constraints before adding it. Do not hand the model raw shell execution or unrestricted credential access.
