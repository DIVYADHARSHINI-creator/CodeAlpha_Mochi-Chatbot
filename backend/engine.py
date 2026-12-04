"""FAQ matching engine: TF-IDF (word uni+bigrams and char n-grams) + cosine similarity."""
import json
import math
import os
import re
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

from .nlp import Preprocessor, QWORDS

ANSWER_THRESHOLD = 0.50    # confident answer
CLARIFY_THRESHOLD = 0.28   # "Did you mean...?"
WORD_W, CHAR_W = 0.65, 0.35
ANSWER_DOC_WEIGHT = 0.75   # answers are weaker evidence than questions


def _l2(vec):
    n = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {k: v / n for k, v in vec.items()}


def _cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(k, 0.0) for k, v in a.items())


def _word_feats(tokens):
    feats = Counter(tokens)
    for x, y in zip(tokens, tokens[1:]):
        feats[x + "_" + y] += 1
    return feats


def _char_feats(tokens):
    feats = Counter()
    for t in tokens:
        p = f"^{t}$"
        for n in (3, 4):
            for i in range(len(p) - n + 1):
                feats[p[i:i + n]] += 1
    return feats


class Tfidf:
    def __init__(self, docs):
        self.n = len(docs)
        df = Counter()
        for d in docs:
            df.update(set(d))
        self.idf = {k: math.log((1 + self.n) / (1 + v)) + 1 for k, v in df.items()}
        self.vecs = [self.vec(d) for d in docs]

    def vec(self, feats):
        return _l2({k: (1 + math.log(c)) * self.idf[k] for k, c in feats.items() if k in self.idf})


SMALLTALK = [
    ("greeting", r"^(hi+|hello+|hey+|yo|hola|namaste|good (morning|afternoon|evening)|sup|howdy)( there| mochi)?[!. ]*$",
     "Hi there! I'm Mochi, the Whisker Labs help cat. Ask me about orders, setup, shipping, returns or the app.", "happy"),
    ("thanks", r"^(thanks|thank you|thx|ty|thanks a lot|thank you so much|cheers)( mochi)?[!. ]*$",
     "You're welcome! Purr-sonally, I love helping. Anything else?", "happy"),
    ("bye", r"^(bye|goodbye|see you|see ya|good night|that's all|that is all|no thanks|nope)[!. ]*$",
     "Bye for now! Give your cat a scratch behind the ears from me.", "happy"),
    ("how_are_you", r"^(how are you|how's it going|how do you do|what's up|whats up)( today)?\??$",
     "Feeling fluffy and ready to help! What can I do for you?", "happy"),
    ("who_are_you", r"^(who|what) are you\??$|^what('s| is) your name\??$|^are you (a )?(bot|human|real)\??$",
     "I'm Mochi, an FAQ chatbot for Whisker Labs. I'm a bot, not a person, and I answer from our help-center knowledge. For anything else, our support team is a message away.", "happy"),
    ("capabilities", r"^(what can you do|help|help me|what do you know|menu|options)\??$",
     "I can answer questions about:\n- **Products** (feeder, cam, fountain)\n- **Setup & app**\n- **Troubleshooting**\n- **Orders & shipping**\n- **Returns & warranty**\n- **Payments & account**\nJust type your question in your own words.", "happy"),
]

OFF_TOPIC = re.compile(
    r"\b(weather|joke|poem|recipe|bitcoin|crypto|homework|movie|song|lyrics|politics|news|horoscope)\b"
    r"|what('s| is) the (time|date)|what time is it|current (time|date)|capital of")
OFF_TOPIC_REPLY = ("That one is outside what I know. I only answer questions about Whisker Labs products, "
                   "orders, setup and support. Try one of the topics below!")

FALLBACK = ("I couldn't find a reliable answer to that in our help center. "
            "Try rephrasing it, or ask our team at **support@whiskerlabs.example** (Mon-Fri, 9 AM to 6 PM ET).")


class FAQBot:
    def __init__(self, faq_path):
        self.faqs = json.loads(Path(faq_path).read_text(encoding="utf-8"))
        self.by_id = {f["id"]: f for f in self.faqs}
        vocab = set()
        pre0 = Preprocessor()
        for f in self.faqs:
            for t in [f["question"], f["answer"], *f.get("variants", [])]:
                vocab.update(pre0.raw_words(t))
        self.pre = Preprocessor(vocab)
        self._train()

    def _train(self):
        self.entries = []  # (faq_index, weight, tokens)
        for i, f in enumerate(self.faqs):
            for q in [f["question"], *f.get("variants", [])]:
                self.entries.append((i, 1.0, self.pre.process(q, correct_typos=False)))
            self.entries.append((i, ANSWER_DOC_WEIGHT, self.pre.process(f["answer"], correct_typos=False)))
        self.word_model = Tfidf([_word_feats(t) for _, _, t in self.entries])
        self.char_model = Tfidf([_char_feats(t) for _, _, t in self.entries])

    # -- public API ----------------------------------------------------------
    def rank(self, text):
        toks = self.pre.process(text)
        if not toks:
            return []
        wv = self.word_model.vec(_word_feats(toks))
        cv = self.char_model.vec(_char_feats(toks))
        best = {}
        for k, (fi, w, _) in enumerate(self.entries):
            s = (WORD_W * _cos(wv, self.word_model.vecs[k]) + CHAR_W * _cos(cv, self.char_model.vecs[k])) * w
            if s > best.get(fi, 0):
                best[fi] = s
        ranked = sorted(best.items(), key=lambda x: -x[1])
        return [(self.faqs[i], round(s, 4)) for i, s in ranked]

    def ask(self, text):
        text = (text or "").strip()[:500]
        if not text:
            return {"type": "fallback", "answer": "Type a question and I'll look it up!", "mood": "thinking"}
        low = re.sub(r"\s+", " ", text.lower()).strip()
        for name, pat, reply, mood in SMALLTALK:
            if len(low.split()) <= 6 and re.match(pat, low):
                return {"type": "smalltalk", "intent": name, "answer": reply, "mood": mood, "confidence": 1.0}
        product_words = re.compile(r"\b(feeder|fountain|order|shipping|return|refund|warranty|app|wifi|setup|account|payment|mochi|cat)\b")
        general_asked = re.search(
            r"(what is|explain|calculate|solve|capital of|world war|photosynthesis|"
            r"\bhistory\b|\bscience\b|\bmath\b|\bphysics\b|\bchemistry\b|\bbiology\b)",
            low
        )
        if general_asked and not product_words.search(low):
            general = self.general_answer(text)
            if general:
                return general
        in_domain = self.in_domain(text)
        ranked = self.rank(text) if in_domain else []
        if ranked:
            (top, s1), s2 = ranked[0], (ranked[1][1] if len(ranked) > 1 else 0.0)
            suggestions = [{"id": f["id"], "question": f["question"]} for f, _ in ranked[:3]]
            if s1 >= ANSWER_THRESHOLD and (s1 - s2 >= 0.03 or s1 >= 0.6):
                return {"type": "answer", "id": top["id"], "category": top["category"],
                        "matched_question": top["question"], "answer": top["answer"],
                        "confidence": s1, "mood": "happy",
                        "related": [{"id": f["id"], "question": f["question"]} for f, sc in ranked[1:3] if sc >= 0.3][:2]}
            if in_domain and s1 >= CLARIFY_THRESHOLD:
                return {"type": "clarify", "confidence": s1, "mood": "thinking",
                        "answer": "I'm not completely sure what you mean. Is one of these what you're looking for?",
                        "suggestions": suggestions}

        general = self.general_answer(text)
        if general:
            return general
        return {"type": "fallback", "answer": FALLBACK, "confidence": 0.0, "mood": "confused",
                "suggestions": self.suggest_defaults()}

    def general_answer(self, text):
        """Answer general questions through a local or OpenAI-compatible model."""
        provider = os.getenv("MOCHI_MODEL_PROVIDER", "ollama").strip().lower()
        model = os.getenv("MOCHI_MODEL", "smollm2:360m")
        try:
            system = ("You are Mochi, a cute and helpful AI assistant. Answer clearly and accurately. "
                      "For math, show short working and the final answer. For uncertain facts, say what may be uncertain.")
            if provider == "openai":
                base = os.getenv("MOCHI_OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
                key = os.getenv("MOCHI_OPENAI_API_KEY", "")
                if not key:
                    return None
                payload = {"model": model,
                           "messages": [{"role": "system", "content": system},
                                        {"role": "user", "content": text}],
                           "temperature": 0.3}
                req = urllib.request.Request(base + "/chat/completions",
                                             data=json.dumps(payload).encode("utf-8"),
                                             headers={"Content-Type": "application/json", "Authorization": "Bearer " + key},
                                             method="POST")
            else:
                base = os.getenv("MOCHI_OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
                payload = {"model": model, "stream": False,
                           "messages": [{"role": "system", "content": system},
                                        {"role": "user", "content": text}],
                           "options": {"temperature": 0.3}}
                req = urllib.request.Request(base + "/api/chat",
                                             data=json.dumps(payload).encode("utf-8"),
                                             headers={"Content-Type": "application/json"},
                                             method="POST")
            with urllib.request.urlopen(req, timeout=60) as response:
                data = json.loads(response.read().decode("utf-8"))
            if provider == "openai":
                answer = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
            else:
                answer = data.get("message", {}).get("content", "").strip()
            if answer:
                return {"type": "general", "category": "General knowledge", "answer": answer,
                        "confidence": 0.9, "mood": "happy"}
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
            return None
        return None

    def suggest_defaults(self):
        ids = ["track", "return_policy", "setup", "price"]
        return [{"id": i, "question": self.by_id[i]["question"]} for i in ids if i in self.by_id]

    def topics(self):
        cats = {}
        for f in self.faqs:
            cats.setdefault(f["category"], []).append({"id": f["id"], "question": f["question"]})
        return cats

    def in_domain(self, text):
        """Reject queries whose content words are mostly unknown to our FAQ vocabulary."""
        toks = [t for t in self.pre.process(text) if t not in QWORDS]
        if not toks:
            return False
        known = sum(1 for t in toks if t in self.word_model.idf)
        return known / len(toks) >= 0.5

    def answer_by_id(self, faq_id):
        f = self.by_id.get(faq_id)
        if not f:
            return None
        return {"type": "answer", "id": f["id"], "category": f["category"], "matched_question": f["question"],
                "answer": f["answer"], "confidence": 1.0, "mood": "happy", "related": []}

    def suggest_defaults(self):
        ids = ["track", "return_policy", "setup", "price"]
        return [{"id": i, "question": self.by_id[i]["question"]} for i in ids if i in self.by_id]

    def topics(self):
        cats = {}
        for f in self.faqs:
            cats.setdefault(f["category"], []).append({"id": f["id"], "question": f["question"]})
        return cats
