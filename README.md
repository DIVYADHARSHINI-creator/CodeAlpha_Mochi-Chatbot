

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
