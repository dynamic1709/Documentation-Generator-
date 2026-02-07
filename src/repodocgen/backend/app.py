from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import pathlib
from dotenv import load_dotenv

load_dotenv()  # Load .env file into os.environ

from repodocgen.backend import github as gh
from repodocgen.backend import processor
from repodocgen.ai import ai_runner


class GenerateRequest(BaseModel):
    repoUrl: str


app = FastAPI(title='RepoDocGen Python Backend')

# Serve static files (frontend)
static_dir = pathlib.Path(__file__).parent.parent / 'static'
if static_dir.exists():
    app.mount('/static', StaticFiles(directory=str(static_dir)), name='static')


@app.get('/')
def serve_frontend():
    """Serve the frontend HTML."""
    index_file = static_dir / 'index.html'
    if index_file.exists():
        return FileResponse(str(index_file))
    return {'message': 'RepoDocGen API running. POST to /api/generate'}


@app.post('/api/generate')
@app.post('/generate')
def generate(req: GenerateRequest):
    try:
        repo = gh.fetch_repo_files(req.repoUrl)
        prompt = processor.prepare_prompt(repo)

        gen = ai_runner.generate(prompt, repo.get('meta', {}))
        # Extract text from Gemini API response format
        if isinstance(gen, dict):
            # Gemini API returns: {'candidates': [{'content': {'parts': [{'text': '...'}]}}]}
            if 'candidates' in gen and len(gen['candidates']) > 0:
                candidate = gen['candidates'][0]
                if 'content' in candidate and 'parts' in candidate['content'] and len(candidate['content']['parts']) > 0:
                    doc = candidate['content']['parts'][0].get('text', '')
                else:
                    doc = str(gen)
            else:
                doc = gen.get('result') or gen.get('text') or str(gen)
        else:
            doc = gen

        summ = ai_runner.summarize(doc)
        if isinstance(summ, dict):
            summary = summ.get('result') or summ.get('summary') or str(summ)
        else:
            summary = summ

        return {'meta': repo.get('meta'), 'markdown': summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == '__main__':
    import uvicorn
    port = int(os.environ.get('PORT', 8000))
    uvicorn.run('repodocgen.backend.app:app', host='0.0.0.0', port=port, reload=True)
