````markdown
# RepoDocGen — Full Project Documentation

## Project Summary

RepoDocGen is a Python-based documentation generator that analyzes a GitHub repository and produces concise, accurate Markdown documentation suitable for academic or internship reviews. It combines repository scraping, deterministic code/context extraction, and optional AI generation/summarization.

Key capabilities:
- Fetches repository files via the GitHub REST API
- Extracts leading comments and samples from source files
- Detects OpenAPI/Swagger specs and documents endpoints
- Uses a configurable AI runner (`GEMINI_API_URL`) to generate polished prose, with a fallback mock/local synth when API keys are absent
- Offers a small web UI and CLI for convenience

## Architecture Overview

- FastAPI backend ([src/repodocgen/backend/app.py](src/repodocgen/backend/app.py)) — serves the UI and JSON endpoints
- GitHub fetcher ([src/repodocgen/backend/github.py](src/repodocgen/backend/github.py)) — reads repo tree and raw file contents
- Prompt & processing ([src/repodocgen/backend/processor.py](src/repodocgen/backend/processor.py)) — extracts comments and builds prompt context
- Agent (`src/repodocgen/agent.py`) — technical-writing orchestrator that detects API specs, composes prompts, calls the AI runner, and compresses results
- AI runner ([src/repodocgen/ai/ai_runner.py](src/repodocgen/ai/ai_runner.py)) — wrapper for Gemini + summarization endpoints (or mock responses)
- Frontend (`src/repodocgen/static/index.html`) — simple UI to submit repo URLs and view generated Markdown

## File Layout (important files)

- [README.md](README.md) — quickstart and overview
- [FULL_DOCUMENTATION.md](FULL_DOCUMENTATION.md) — this file (full reference)
- [start.py](start.py) — convenience entrypoint to launch the server
- [requirements.txt](requirements.txt) — pinned dependencies
- [src/repodocgen/backend/app.py](src/repodocgen/backend/app.py) — API routes and static mount
- [src/repodocgen/backend/github.py](src/repodocgen/backend/github.py) — GitHub fetch helpers
- [src/repodocgen/backend/processor.py](src/repodocgen/backend/processor.py) — prompt building and sampling
- [src/repodocgen/agent.py](src/repodocgen/agent.py) — technical writing agent and CLI
- [src/repodocgen/ai/ai_runner.py](src/repodocgen/ai/ai_runner.py) — AI integration
- [scripts/run_agent.py](scripts/run_agent.py) — CLI wrapper to run the agent against a repo or an API spec

## Setup & Quick Start

1. Create a virtual environment and activate it:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. (Optional) Copy `.env.example` to `.env` and set keys:

```
GEMINI_API_URL=
GEMINI_API_KEY=
SCALE_DOWN_API_URL=
SCALE_DOWN_API_KEY=
GITHUB_TOKEN=
PORT=8000
```

4. Run the server (recommended with `PYTHONPATH='src'` so package imports resolve):

```powershell
cd c:\Users\dell\OneDrive\Desktop\docGEn
$env:PYTHONPATH='src'
.\.venv\Scripts\python.exe -m uvicorn repodocgen.backend.app:app --host 0.0.0.0 --port 8000 --reload
```

5. Open the UI at `http://localhost:8000` and paste a GitHub repository URL.

## Running the Technical Writing Agent (CLI)

The agent is designed to be used directly for scripted/documented runs.

Run against a GitHub repository:

```powershell
python scripts/run_agent.py --repo https://github.com/owner/repo
```

Run against a raw API spec URL:

```powershell
python scripts/run_agent.py --spec https://raw.githubusercontent.com/owner/repo/main/openapi.yaml
```

Notes:
- For best results configure `GEMINI_API_URL`/`GEMINI_API_KEY` and the optional summarization (`SCALE_DOWN_*`) in your `.env`.
- Without external AI keys, the system falls back to a deterministic local synthesizer and mock responses.

## API Reference (Backend)

Base URL: `http://localhost:8000`

Endpoints:

- `GET /` — serves the frontend HTML
- `POST /api/generate` and `POST /generate` — generate documentation

Request (JSON):

```json
{
  "repoUrl": "https://github.com/owner/repo"
}
```

Response (JSON):

```json
{
  "meta": { "owner": "owner", "repo": "repo", "defaultBranch": "main", "repoUrl": "https://github.com/owner/repo" },
  "markdown": "# Project Name\n\n**Description**..."
}
```

Implementation details live in [src/repodocgen/backend/app.py](src/repodocgen/backend/app.py).

## Agent Behavior & Prompting

- The agent looks for OpenAPI/Swagger files (common names: `openapi.yaml`, `swagger.json`, etc.). See `find_api_spec_in_files()` in `src/repodocgen/agent.py`.
- The agent extracts leading comments and the first portion of files as authoritative context (no guessing). The prompt instructs the AI to reply `Not determinable from source` when source is missing details.
- After generation, the output can be optionally passed to the summarization endpoint to reduce verbosity.

## Environment Variables

See [`.env.example`](.env.example). Important variables:

- `GEMINI_API_URL` and `GEMINI_API_KEY` — primary model endpoint and key
- `SCALE_DOWN_API_URL` and `SCALE_DOWN_API_KEY` — optional summarizer endpoint and key
- `GITHUB_TOKEN` — increases GitHub rate limits when fetching many files
- `PORT` — HTTP server port

## Development Notes

- If `ModuleNotFoundError: No module named 'repodocgen'` occurs when running `uvicorn`, ensure `PYTHONPATH='src'` or run via `python start.py` which adjusts imports.
- The repo fetcher limits files and size to keep prompts concise; increase limits only when you understand cost/latency tradeoffs.

## Troubleshooting

- Short/mock outputs: ensure `GEMINI_API_KEY` or `GEMINI_API_URL` is configured. Otherwise the app will return a mock/local synthesis.
- Rate limits on GitHub: add `GITHUB_TOKEN` to `.env`.

## Example Workflow

1. Start server (see Setup)
2. Open UI and submit a repo URL
3. If you prefer the CLI, run `python scripts/run_agent.py --repo <url>` and capture output
4. Review generated Markdown and optionally commit to repo

## Next Steps & Improvements

- Add end-to-end tests for agent outputs (golden files)
- Add optional auto-commit/PR creation to push generated docs back to repos
- Containerize the app with Docker for reproducible runs
- Add finer-grained API docs extracted from detected OpenAPI specs

---

For quick reference, the main modules are: [src/repodocgen/backend/app.py](src/repodocgen/backend/app.py), [src/repodocgen/agent.py](src/repodocgen/agent.py), and [src/repodocgen/ai/ai_runner.py](src/repodocgen/ai/ai_runner.py).

If you'd like, I can also:
- run the agent for a specific repository now and paste the generated Markdown, or
- add a `docs/` folder and commit the generated docs into it automatically.

---

Generated: 2026-02-06

````
Do NOT commit real credentials to source control.

**Usage**
- Via web UI: visit `http://localhost:8000`, paste a GitHub repo URL, and click Generate.
- Via API: POST JSON to `/api/generate` with body `{ "repoUrl": "https://github.com/owner/repo" }`.

**API Endpoints**
- `GET /` — Serves the static frontend.
- `POST /api/generate` — Generate documentation. Returns JSON with `meta` and `markdown` fields.

Example request (cURL):
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"repoUrl":"https://github.com/owner/repo"}'
```

**Development**
- Project layout is in `src/repodocgen/`:
  - `backend/` — `app.py`, `github.py`, `processor.py`
  - `ai/` — `ai_runner.py` (Gemini integration and summarizer)
  - `static/` — `index.html` frontend
- Utility scripts live in `scripts/` (sample requests, agent runner).

Common commands:
```powershell
# run server (development)
$env:PYTHONPATH='src'
python -m uvicorn repodocgen.backend.app:app --reload --port 8000
```

**Troubleshooting**
- Invalid URL errors: ensure `GEMINI_API_URL` includes the scheme (https://) and a valid model path.
- 401/403 from APIs: verify tokens in `.env` and that they are not expired.
- Module import errors: start uvicorn with `PYTHONPATH='src'` or run `start.py` which sets up imports.
- If the server aborts after a request, check the server log for stack traces and ensure the running process has the latest code and `.env` values.

**Notes & Next Steps**
- The app supports mock fallback for AI output when keys are missing — useful for local testing.
- Suggested enhancements: Dockerfile, automated tests, CI integration, and optional auto-commit of generated docs.

---

If you want, I can also:
- open `README.md` in the editor, or
- commit changes and create a short changelog entry.
# RepoDocGen

**Lightweight AI-powered documentation generator (student project for Intel internship evaluation).**

## Overview

RepoDocGen is a Python FastAPI application that takes a GitHub repository URL and automatically generates clean, structured technical documentation using AI. It combines GitHub's API, Gemini AI, and optional content summarization to produce academic-quality documentation suitable for internship portfolios and college evaluations.

## Features

- **One-click documentation generation** from GitHub repo URLs
- **Smart file extraction** (auto-detects code comments and structure)
- **AI-powered content** using Gemini API
- **Content optimization** via optional scale-down API to reduce verbosity
- **Clean web UI** for easy interaction
- **RESTful backend** (FastAPI) with JSON API endpoints
- **Mock fallback mode** for local development (no API keys required)

## Technology Stack

- **Backend**: Python 3.8+ with FastAPI
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **APIs**: GitHub REST API, Google Gemini API (optional), Scale-down API (optional)
- **Server**: Uvicorn ASGI server
- **Package Management**: pip

## Project Structure

```
docGEn/
├── src/repodocgen/          # Main Python package
│   ├── backend/             # FastAPI app, GitHub fetcher, prompt processor
│   │   ├── app.py           # FastAPI application with endpoints
│   │   ├── github.py        # GitHub API integration
│   │   ├── processor.py     # Repository analysis & prompt building
│   │   └── requirements.txt # Backend dependencies
│   ├── ai/                  # AI module
│   │   ├── ai_runner.py     # Gemini API & summarization caller
│   │   └── requirements.txt # AI dependencies
│   └── static/              # Frontend files
│       └── index.html       # Web UI
├── scripts/                 # Utility scripts
│   └── request_sample.py    # Sample API request script
├── start.py                 # Entrypoint to run the server
├── requirements.txt         # All dependencies (root level)
├── .env.example             # Example environment variables
├── pyproject.toml           # Python project metadata
└── README.md                # This file
```

## Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- A GitHub account (optional, for higher API rate limits)

### Installation

1. **Clone or download the project** to your local machine:
   ```powershell
   cd c:\Users\dell\OneDrive\Desktop\docGEn
   ```

2. **Create and activate a Python virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

4. **(Optional) Configure API keys** by creating a `.env` file in the project root:
   ```
   GEMINI_API_URL=https://...
   GEMINI_API_KEY=your-gemini-key
   SCALE_DOWN_API_URL=https://...
   SCALE_DOWN_API_KEY=your-scaledown-key
   GITHUB_TOKEN=your-github-token
   PORT=8000
   ```
   
   **Without these keys, the app runs in mock mode** (safe for local testing).

### Running the Application

1. **Start the FastAPI server**:
   ```powershell
   python start.py
   ```
   
   Or use uvicorn directly:
   ```powershell
   uvicorn repodocgen.backend.app:app --reload --port 8000
   ```

2. **Open your browser** and visit:
   ```
   http://localhost:8000
   ```

3. **Enter a GitHub repository URL** (e.g., `https://github.com/owner/repo`) and click **"Generate Documentation"**.

4. **View the generated Markdown** documentation in the UI.

## API Reference

### Endpoints

#### `GET /`
Returns the web UI (HTML frontend).

#### `POST /api/generate` or `POST /generate`
Generates documentation for a GitHub repository.

**Request Body**:
```json
{
  "repoUrl": "https://github.com/owner/repo"
}
```

**Response**:
```json
{
  "meta": {
    "owner": "owner",
    "repo": "repo",
    "defaultBranch": "main",
    "repoUrl": "https://github.com/owner/repo"
  },
  "markdown": "# Project Name\n\n**Description**..."
}
```

## Usage Examples

### Via Web UI
1. Go to `http://localhost:8000`
2. Enter a repo URL: `https://github.com/torvalds/linux`
3. Click "Generate Documentation"
4. Read the generated doc in the output box

### Via Python Script
```powershell
python scripts/request_sample.py https://github.com/owner/repo
```

### Via cURL
```bash
curl -X POST http://localhost:8000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"repoUrl": "https://github.com/owner/repo"}'
```

## How It Works

1. **Repository Fetching**: Uses GitHub REST API to fetch repo structure and file contents (first 40 files, max 200KB).
2. **Content Analysis**: Extracts code comments, detects programming languages, and samples key files.
3. **Prompt Generation**: Builds a structured prompt with repository context.
4. **AI Generation**: Sends prompt to Gemini API (or returns mock docs if API key is missing).
5. **Summarization**: Optionally sends the generated docs through a summarization API to reduce verbosity.
6. **Return**: Responds with cleaned Markdown documentation.

## Environment Variables

See `.env.example` for all available options:

- `GEMINI_API_URL` — Endpoint for Gemini API
- `GEMINI_API_KEY` — Authentication key for Gemini
- `SCALE_DOWN_API_URL` — Endpoint for summarization API
- `SCALE_DOWN_API_KEY` — Authentication key for summarization
- `GITHUB_TOKEN` — GitHub API token (optional, improves rate limits)
- `PORT` — Server port (default: 8000)

## Development

### Running Tests

Currently, the project includes a sample request script:
```powershell
python scripts/request_sample.py https://github.com/owner/repo
```

### Project Layout

- **Backend**: `src/repodocgen/backend/` — FastAPI, GitHub integration, prompt processing
- **AI Logic**: `src/repodocgen/ai/` — Gemini and summarization callers
- **Frontend**: `src/repodocgen/static/` — HTML UI
- **Scripts**: `scripts/` — Utility and test scripts
- **Entrypoint**: `start.py` — Server launcher

### Key Dependencies

- `fastapi` — Web framework
- `uvicorn` — ASGI server
- `requests` — HTTP client for API calls
- `python-dotenv` — Environment variable management

## Troubleshooting

### "Invalid GitHub repo URL"
- Ensure the URL format is correct: `https://github.com/owner/repo`
- Check that the repository is public

### "API error 401"
- Verify `GITHUB_TOKEN` is set if the repo has rate-limiting issues
- Verify `GEMINI_API_KEY` and `GEMINI_API_URL` if using Gemini (otherwise mock mode is used)

### Server won't start
- Ensure Python 3.8+ is installed
- Check that all dependencies are installed: `pip install -r requirements.txt`
- Verify port 8000 is not in use (or set a different PORT in `.env`)

## Future Enhancements

- Multi-language documentation output (e.g., Spanish, Chinese)
- UML diagram generation from code structure
- Auto-commit generated docs to repository
- Offline mode with pre-cached docs
- Batch processing for multiple repos
- Enhanced error recovery and logging
- Docker containerization for easy deployment

## License

MIT License — Feel free to use and modify for educational purposes.

## Notes for Intel Internship Review

This project demonstrates:

1. **Problem Understanding**: Solves a real developer pain point (documentation quality and speed)
2. **System Design**: Modular architecture with clear separation of concerns
3. **API Integration**: Practical use of external APIs (GitHub, Gemini, optional summarization)
4. **Responsible AI**: Uses summarization to control AI output and reduce hallucination
5. **Clean Code**: Well-structured, readable Python with proper error handling
6. **User Experience**: Simple, intuitive web interface for non-technical users
7. **Learning Mindset**: Combines modern frameworks (FastAPI) with proven patterns

---

**Built by**: Student (RepoDocGen Project)  
**Date**: February 2026  
**Status**: Production-ready for evaluation
