# CodeAlpha_Mochi-Chatbot
# 🐱 Mochi: FAQ Chatbot

Mochi is a lightweight FAQ chatbot that finds the best-matching answer to a
user's question using classic NLP. It runs with **zero dependencies** (just
Python 3.8+), ships with a polished chat UI, and has an anime-style cat mascot
that reacts to the conversation.

The demo is a fictional smart cat-feeder store ("Whisker Labs"), but you can
swap in your own product by editing one JSON file.

## Features

- **NLP pipeline**: lowercasing, contraction expansion, tokenization, typo
  correction, synonym normalisation, stop-word removal and stemming
  (uses NLTK's Porter stemmer if installed, built-in fallback otherwise)
- **Matching**: TF-IDF vectors (word uni/bigrams + character n-grams) with
  cosine similarity
- **Safe answers**: confident match → answer; unsure → "Did you mean…?"
  suggestions; off-topic → polite decline instead of a made-up answer
- **Chat UI**: HTML/CSS/JavaScript, responsive, typing indicator, topic
  browser, "Helpful / Not helpful" feedback logged to `data/feedback.jsonl`
- **Animated mascot**: SVG anime-style cat that blinks, thinks and looks
  confused (respects `prefers-reduced-motion`)
- **Evaluation script** with a regression set and a held-out set

## Quick start

    git clone <your-repo-url>
    cd whisker-faq-bot
    python run.py          # open http://127.0.0.1:8000

Optional: `pip install nltk` for a better stemmer.

## Use it for your own product

1. Edit `data/faqs.json` (`id`, `category`, `question`, `variants`, `answer`).
2. Add 4+ alternate phrasings per question.
3. Add real user questions to `tests/test_cases.json`.
4. Run `python scripts/evaluate.py` (add `--holdout` for the unseen set).

## Project structure

    backend/    nlp.py (preprocessing), engine.py (TF-IDF + cosine), server.py (HTTP API)
    frontend/   index.html, style.css, app.js, cat.js (mascot)
    data/       faqs.json
    tests/      test_cases.json, holdout.json
    scripts/    evaluate.py

## Tech stack

Python · JavaScript · HTML · CSS · JSON

## Accuracy and limitations

On the bundled demo data: ~99% on the regression set and ~83% exact
(100% in the top 3 suggestions) on a held-out set, with 100% of off-topic
questions declined. Note that the held-out set was partly used for tuning,
so treat it as indicative, not a guarantee.

No FAQ bot is error-free. Mochi only knows what is in `faqs.json` and
accuracy depends on the quality and coverage of your FAQ data.

## Roadmap ideas

- Sentence embeddings (e.g. spaCy / sentence-transformers) for deeper matching
- Multi-turn context and multilingual support
- Admin page to review feedback and edit FAQs
