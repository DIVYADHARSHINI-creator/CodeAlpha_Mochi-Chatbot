"""Text preprocessing: clean, tokenize, spell-correct, normalise synonyms, stem.

Uses NLTK's PorterStemmer when NLTK is installed (pip install nltk);
otherwise falls back to a small built-in stemmer so the app has zero hard dependencies.
"""
import difflib
import re

try:  # optional upgrade
    from nltk.stem import PorterStemmer
    _porter = PorterStemmer()
    USING_NLTK = True
except Exception:  # pragma: no cover
    _porter = None
    USING_NLTK = False

CONTRACTIONS = {
    "can't": "can not", "cannot": "can not", "won't": "will not", "don't": "do not",
    "doesn't": "does not", "didn't": "did not", "isn't": "is not", "aren't": "are not",
    "wasn't": "was not", "couldn't": "could not", "shouldn't": "should not",
    "i'm": "i am", "it's": "it is", "what's": "what is", "where's": "where is",
    "how's": "how is", "that's": "that is", "i've": "i have", "i'd": "i would",
    "you're": "you are", "there's": "there is", "wanna": "want to", "gonna": "going to",
}

# Words that carry no topical meaning. Negations (no, not) and question words that
# change meaning are deliberately kept.
STOPWORDS = set("""
a an the is are was were be been am do does did to of in on at for with and or my me i you your
it its this that these those can could would should will shall may might have has had get got
there here so if as by from about into than then also just please hi hello hey tell want need
know like us we our us any some much many very really put ok okay thanks thank pls plz
""".split()) - {"not", "no"}

# Canonical forms. Maps many surface words onto one concept token.
SYNONYMS = {
    "cost": "price", "costs": "price", "pricing": "price", "priced": "price",
    "expensive": "price", "cheap": "price", "afford": "price", "fee": "price",
    "fees": "price", "charge": "price", "charges": "price",
    "purchase": "buy", "purchasing": "buy", "bought": "buy",
    "wi-fi": "wifi", "wireless": "wifi", "internet": "wifi", "network": "wifi",
    "router": "wifi", "connection": "connect", "connected": "connect",
    "connecting": "connect", "disconnect": "connect", "disconnecting": "connect",
    "disconnected": "connect", "pair": "connect", "pairing": "connect", "paired": "connect",
    "offline": "offline", "refunded": "refund", "reimbursement": "refund",
    "reimburse": "refund", "repay": "refund", "exchange": "return", "returns": "return",
    "returning": "return", "returned": "return",
    "delivery": "ship", "deliver": "ship", "delivered": "ship", "delivering": "ship",
    "dispatch": "ship", "shipped": "ship", "shipping": "ship", "arrive": "ship",
    "arrives": "ship", "package": "order", "parcel": "order", "purchase_": "order",
    "broken": "broken", "damaged": "broken", "damage": "broken", "damages": "broken", "defective": "broken", "faulty": "broken",
    "cracked": "broken", "crushed": "broken", "malfunction": "broken",
    "guarantee": "warranty", "warrantee": "warranty", "insured": "warranty",
    "kitty": "cat", "kitties": "cat", "feline": "cat", "cats": "cat", "pet": "cat",
    "pets": "cat", "kitten": "kitten", "kittens": "kitten", "baby": "kitten", "young": "kitten", "puppy": "dog",
    "stuck": "jam", "jammed": "jam", "clog": "jam", "clogged": "jam", "blocked": "jam",
    "block": "jam", "choked": "jam",
    "loud": "noise", "noisy": "noise", "sound": "noise", "quiet": "noise",
    "silent": "noise", "volume": "noise", "decibel": "noise", "db": "noise",
    "application": "app", "apps": "app", "iphone": "ios", "ipad": "ios", "apple": "ios",
    "android": "android", "phone": "app", "smartphone": "app",
    "coupon": "discount", "promo": "discount", "voucher": "gift", "sale": "discount",
    "sales": "discount",
    "cheaper": "discount",
    "meal": "meal", "meals": "meal", "feeding": "meal", "feed": "meal", "serving": "portion",
    "portions": "portion", "smaller": "portion", "bigger": "portion", "larger": "portion", "tiny": "portion", "pouches": "wet", "pouch": "wet", "gravy": "wet", "amount": "portion", "ration": "portion", "gram": "portion",
    "grams": "portion",
    "timetable": "schedule", "program": "schedule", "programme": "schedule",
    "timer": "schedule", "breakfast": "schedule", "dinner": "schedule", "lunch": "schedule", "daily": "schedule", "automatically": "schedule", "automatic": "schedule", "auto": "schedule", "scheduled": "schedule", "scheduling": "schedule",
    "hopper": "tank", "container": "tank", "reservoir": "tank", "storage": "tank",
    "capacity": "tank", "store": "tank", "hold": "tank", "holds": "tank",
    "kibble": "food", "biscuits": "food", "treat": "food", "treats": "food", "canned": "wet",
    "blackout": "power", "outage": "power", "electricity": "power", "cut": "power",
    "battery": "power", "batteries": "power",
    "wash": "clean", "washing": "clean", "rinse": "clean", "cleaning": "clean",
    "dishwasher": "clean", "washable": "clean", "sanitize": "clean",
    "login": "password", "log": "password", "signin": "password", "sign": "password",
    "information": "privacy", "info": "privacy", "account": "account", "email": "email", "mail": "email",
    "help": "support", "agent": "support", "human": "support", "representative": "support",
    "customer": "support", "service": "support", "contact": "support", "phone_": "support",
    "bulk": "wholesale", "reseller": "wholesale", "retailer": "wholesale",
    "wholesaler": "wholesale", "distributor": "wholesale",
    "subscribe": "subscription", "subscribed": "subscription", "subscription": "subscription", "monthly": "subscription", "recurring": "subscription",
    "membership": "subscription", "hidden": "subscription",
    "unboxing": "setup", "unboxed": "setup", "install": "setup", "installation": "setup", "configure": "setup", "start": "setup",
    "started": "setup", "begin": "setup", "instructions": "setup", "unbox": "setup",
    "firmware": "update", "upgrade": "update", "software": "update", "version": "update",
    "updates": "update", "updated": "update",
    "factory": "reset", "restore": "reset", "wipe": "reset", "erase": "reset",
    "restart": "reset", "reboot": "reset",
    "camera": "camera", "cam": "camera", "video": "camera", "night": "camera",
    "vision": "camera", "webcam": "camera", "record": "camera", "recording": "camera",
    "privacy": "privacy", "secure": "privacy", "security": "privacy", "encrypted": "privacy",
    "encryption": "privacy", "safe": "privacy", "data": "privacy", "private": "privacy",
    "alexa": "voice", "google": "voice", "siri": "voice", "assistant": "voice",
    "homekit": "voice", "speaker": "voice",
    "germany": "international", "france": "international", "spain": "international", "italy": "international", "eu": "international", "china": "international", "usa": "international", "overseas": "international", "abroad": "international", "worldwide": "international",
    "country": "international", "countries": "international", "india": "international",
    "europe": "international", "canada": "international", "uk": "international",
    "australia": "international", "japan": "international",
    "tracking": "track", "dispatched": "ship",
    "cancel": "cancel", "cancelled": "cancel", "canceling": "cancel", "cancellation": "cancel",
    "address": "address", "location": "address",
    "paypal": "payment", "visa": "payment", "mastercard": "payment",
    "pay": "payment", "paying": "payment", "payments": "payment", "card": "payment",
    "klarna": "payment", "installment": "payment", "installments": "payment",
    "gifting": "gift", "present": "gift", "gifts": "gift",
    "fix": "fix", "repair": "fix", "troubleshoot": "fix", "solve": "fix",
    "dispense": "dispense", "dispensing": "dispense", "dispenses": "dispense",
    "drop": "dispense", "serve": "dispense", "release": "dispense",
    "filters": "filter", "water": "fountain", "drink": "fountain", "drinking": "fountain",
    "replace": "replace", "replacement": "replace", "spare": "replace", "swap": "replace",
}

_WORD_RE = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def _suffix_stem(w: str) -> str:
    """Tiny fallback stemmer (used only when NLTK is not installed)."""
    if len(w) <= 3:
        return w
    for suf, rep in (("ies", "y"), ("ing", ""), ("ed", ""), ("es", ""), ("ly", ""), ("s", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: len(w) - len(suf)] + rep
    return w


def stem(w: str) -> str:
    return _porter.stem(w) if _porter else _suffix_stem(w)


class Preprocessor:
    def __init__(self, vocabulary=()):
        # Vocabulary of raw words in the FAQ text, used for typo correction.
        self.vocab = sorted({w for w in vocabulary if len(w) >= 4})
        self._vocab_set = set(self.vocab) | set(SYNONYMS)
        self._corr_cache = {}

    # -- steps ---------------------------------------------------------------
    def clean(self, text: str) -> str:
        text = text.lower().replace("’", "'").replace("‘", "'")
        text = re.sub(r"https?://\S+", " ", text)
        for k, v in CONTRACTIONS.items():
            text = re.sub(r"\b" + re.escape(k) + r"\b", v, text)
        text = re.sub(r"\bwi[\s-]?fi\b", "wifi", text)
        text = re.sub(r"\b2\.?4\s*ghz\b", "wifi24", text)
        text = re.sub(r"\b5\s*ghz\b", "wifi5", text)
        text = re.sub(r"\bnot\s+working\b", "broken", text)
        text = re.sub(r"\bdoes\s+not\s+work\b", "broken", text)
        text = re.sub(r"\bdoesn t\s+work\b", "broken", text)
        text = re.sub(r"\bmoney\s+back\b", "refund", text)
        text = re.sub(r"\bsend\s+back\b", "return", text)
        text = re.sub(r"\bpower\s+(cut|outage|failure)\b", "power", text)
        text = re.sub(r"\bpet\s+(shops?|stores?)\b", "retailer", text)
        return text

    def tokenize(self, text: str):
        return _WORD_RE.findall(text)

    def correct(self, tok: str) -> str:
        """Fix likely typos by snapping to a known word from the FAQ text."""
        if tok in self._vocab_set or len(tok) < 4 or tok.isdigit():
            return tok
        if tok in self._corr_cache:
            return self._corr_cache[tok]
        pool = list(self._vocab_set)
        m = difflib.get_close_matches(tok, pool, n=1, cutoff=0.85)
        out = m[0] if m else tok
        self._corr_cache[tok] = out
        return out

    def process(self, text: str, correct_typos: bool = True):
        toks = self.tokenize(self.clean(text))
        out = []
        for t in toks:
            if correct_typos:
                t = self.correct(t)
            t = SYNONYMS.get(t, t)
            if t in STOPWORDS:
                continue
            out.append(stem(t))
        return out

    def raw_words(self, text: str):
        return self.tokenize(self.clean(text))


# Question words / fillers ignored when checking whether a query is about our topic.
QWORDS = {"how", "what", "when", "why", "which", "who", "whom", "whose", "where", "do", "does", "is", "are", "can", "will"}
