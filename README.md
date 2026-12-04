# Mochi AI Chatbot

Mochi is a cute cat-themed assistant with a small Python FAQ matcher and an
optional general-purpose language model. FAQ answers come from `data/faqs.json`.
General questions are sent to a local Ollama model by default, so this project
does not include or upload model weights.

## Features

- Search the demo help center using TF-IDF and cosine similarity.
- Answer general questions through Ollama, or an OpenAI-compatible API.
- Responsive chat interface with an animated anime cat mascot.
- FAQ evaluation scripts and helpful/not-helpful feedback.

## Run locally

Requires Python 3.8+.

1. Install [Ollama](https://ollama.com/) and start its local service.
2. Download the default model once:

   ```powershell
   ollama pull smollm2:360m
   ```

3. Start Mochi from the project directory:

   ```powershell
   python run.py
   ```

4. Open <http://127.0.0.1:8000>.

The FAQ matcher works without Ollama. General questions need a running model
service and may take longer on slower hardware. Set `MOCHI_MODEL` to use another
model already installed in Ollama, for example:

```powershell
$env:MOCHI_MODEL = "qwen2.5:3b"
python run.py
```

### OpenAI-compatible API

To use an API instead of local Ollama, set the provider, model, and API key
before starting the app:

```powershell
$env:MOCHI_MODEL_PROVIDER = "openai"
$env:MOCHI_MODEL = "gpt-4o-mini"
$env:MOCHI_OPENAI_API_KEY = "your-api-key"
python run.py
```

For a compatible provider, set `MOCHI_OPENAI_BASE_URL` to its `/v1` API base.
Keep API keys private and never commit them.

## Run tests

```powershell
python scripts/evaluate.py
python scripts/evaluate.py --holdout
```

## Deploy as a live website

This repository includes a Render Blueprint in `render.yaml`.

1. Sign in to [Render](https://render.com/) and connect your GitHub account.
2. Create a new **Blueprint** and select `DIVYADHARSHINI-creator/CodeAlpha_Mochi-Chatbot`.
3. Review the `mochi-chatbot` web service and deploy it. Render will provide a public `onrender.com` URL.
4. To enable general AI answers, open the service's **Environment** settings and add:
   - `MOCHI_MODEL_PROVIDER` = `openai`
   - `MOCHI_MODEL` = your provider's model name
   - `MOCHI_OPENAI_API_KEY` = your API key
   - Optionally, `MOCHI_OPENAI_BASE_URL` = your provider's `/v1` API URL

Keep API keys in Render's environment settings; never put them in the repository.
Without an AI provider configured, the hosted FAQ and small-talk features work,
but general knowledge questions may not receive an answer. Render's free service
may spin down after inactivity, so its first request after a pause can be slow.

## Customize the FAQ

Edit `data/faqs.json`. Each item has an `id`, `category`, `question`,
`variants`, and `answer`. Add real user questions to
`tests/test_cases.json`, then run the evaluation script.

Feedback is appended to `data/feedback.jsonl` locally and is intentionally
ignored by Git.

## Project structure

```text
backend/   NLP preprocessing, FAQ matching, and HTTP server
frontend/  HTML, CSS, JavaScript, and cat mascot
data/      FAQ data
tests/     Regression and holdout questions
scripts/   FAQ evaluation
run.py     Application entry point
```

## Limitations

The FAQ matcher only knows the content of `data/faqs.json`. General answers
depend on the configured language model and may be incorrect; verify important
information. The local Ollama model must be downloaded separately.

This project is not directly deployable on GitHub Pages because Pages does not
run Python or Ollama. A public deployment needs a Python-capable host and a
separately configured model/API.
