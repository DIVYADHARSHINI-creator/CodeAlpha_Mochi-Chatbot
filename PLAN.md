# Plan: Mochi, the FAQ Chatbot

**Goal:** a cute, trustworthy FAQ bot that matches a user's question to the best FAQ and shows that answer.

| Step | What we do | Where |
|---|---|---|
| 1. Collect FAQs | 41 questions + answers (+ ~250 alternate phrasings) for a sample cat-feeder product | `data/faqs.json` |
| 2. Preprocess | lowercase, expand contractions, tokenize, fix typos, map synonyms, drop stop-words, stem (NLTK Porter if installed, built-in fallback otherwise) | `backend/nlp.py` |
| 3. "Train" | build TF-IDF vectors (word uni/bi-grams + character n-grams) for every question, variant and answer | `backend/engine.py` |
| 4. Match | cosine similarity, best score per FAQ, combined word (65%) + character (35%) | `backend/engine.py` |
| 5. Decide | confident -> answer; unsure -> "Did you mean...?" chips; off-topic -> polite refusal (never a made-up answer) | `backend/engine.py` |
| 6. Serve | zero-dependency Python HTTP server + JSON API | `backend/server.py`, `run.py` |
| 7. UI | HTML + CSS + JavaScript chat, anime-style cat mascot (SVG) that reacts, topic browser, feedback buttons, mobile layout | `frontend/` |
| 8. Test | regression set + held-out set, accuracy report | `scripts/evaluate.py`, `tests/` |

**Languages:** Python (NLP + server), JavaScript (chat logic, mascot), HTML, CSS, JSON (data).

**Design:** dark plum side panel with the cat on a sakura disc; light milk-white chat; rounded bubbles; the mascot blinks, twitches an ear, thinks while searching and looks confused when it does not know.
