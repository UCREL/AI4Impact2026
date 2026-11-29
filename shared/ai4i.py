"""
ai4i.py: helper functions for the AI for Impact 2026 workshop
Lancaster University and Peter University, Achina-Onneh

Plain Python plus pandas, so it runs in Google Colab, in Jupyter on a laptop,
and in JupyterLite (Python in the browser, no internet needed).

You never need to edit this file. Each notebook loads it in its first cell.
"""

import os
import re
import sys
import unicodedata

import pandas as pd

__version__ = "2026.11"

# Where the public materials live. Files are released here day by day.
BASE_URL = "https://raw.githubusercontent.com/UCREL/AI4Impact2026/main/"

_DAY = None  # set by setup(), for example "day1-gather"


# ---------------------------------------------------------------------------
# Setup and environment
# ---------------------------------------------------------------------------

def where_am_i():
    """Return 'colab', 'jupyterlite' or 'local'."""
    if "google.colab" in sys.modules:
        return "colab"
    if sys.platform == "emscripten" or "pyodide" in sys.modules:
        return "jupyterlite"
    try:
        import google.colab  # noqa: F401
        return "colab"
    except Exception:
        return "local"


def setup(day):
    """Remember which day's folder to load data from and print a friendly status line."""
    global _DAY
    _DAY = day
    env = where_am_i()
    names = {"colab": "Google Colab", "jupyterlite": "the offline copy (JupyterLite)", "local": "Jupyter on this computer"}
    print(f"Ready. You are running in {names[env]}. Materials: {day}.")


DAYS = ["day1-gather", "day2-understand", "day3-extract", "day4-answer", "day5-evaluate"]


def _folders():
    """Today's folder first, then shared, then earlier days (so Day 2 can reuse Day 1 files)."""
    out = [_DAY] if _DAY else []
    out.append("shared")
    if _DAY in DAYS:
        out += list(reversed(DAYS[:DAYS.index(_DAY)]))
    return out


def _search_paths(name):
    here = os.getcwd()
    paths = [name, os.path.join("data", name)]
    for folder in _folders():
        paths += [os.path.join("..", folder, "data", name), os.path.join(folder, "data", name)]
    return [os.path.join(here, p) for p in paths]


def _download(url, dest):
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    env = where_am_i()
    if env == "jupyterlite":
        from pyodide.http import open_url  # type: ignore
        text = open_url(url).read()
        with open(dest, "w", encoding="utf-8") as f:
            f.write(text)
        return dest
    import urllib.request
    urllib.request.urlretrieve(url, dest)
    return dest


def find(name):
    """Return the path to a workshop file, downloading it if needed."""
    for p in _search_paths(name):
        if os.path.exists(p):
            return p
    if _DAY is None:
        raise FileNotFoundError(f"Could not find {name}. Run the setup cell first.")
    for folder in _folders():
        url = f"{BASE_URL}{folder}/data/{name}"
        try:
            return _download(url, os.path.join("data", name))
        except Exception:
            continue
    raise FileNotFoundError(
        f"Could not find {name}. If the internet is down, ask a facilitator for the offline copy."
    )


def load(name):
    """Load a workshop CSV file as a table (a pandas DataFrame)."""
    path = find(name)
    df = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    for col in df.columns:
        df[col] = df[col].map(lambda s: unicodedata.normalize("NFC", s.strip()) if isinstance(s, str) else s)
    return df


def save(df, name):
    """Save a table as CSV. In Colab it also downloads the file to your computer."""
    df.to_csv(name, index=False, encoding="utf-8")
    if where_am_i() == "colab":
        try:
            from google.colab import files  # type: ignore
            files.download(name)
        except Exception:
            pass
    print(f"Saved {name} ({len(df)} rows). Remember to keep a second copy on your group's USB stick.")
    return name


def check(condition, well_done, hint):
    """Print friendly feedback after a 'Your turn' cell."""
    if condition:
        print("✅ " + well_done)
    else:
        print("\U0001F914 Not quite yet. " + hint)
    return bool(condition)


# ---------------------------------------------------------------------------
# Igbo letters
# ---------------------------------------------------------------------------

IGBO_LETTERS = "a b ch d e f g gb gh gw h i ị j k kp kw l m n ṅ nw ny o ọ p r s sh t u ụ v w y z"
SPECIAL = ["ị", "ọ", "ụ", "ṅ", "Ị", "Ọ", "Ụ", "Ṅ"]

_TONES = {"̀", "́", "̄"}       # grave, acute, macron on vowels
_KEEP = {"̣", "̇"}                 # dot below (i, o, u) and dot above (n)


def igbo_palette():
    """Print the special Igbo letters so you can copy and paste them."""
    print("Copy and paste these letters:   " + "   ".join(SPECIAL))
    print("Igbo alphabet: " + IGBO_LETTERS)


def normalise_igbo(text, tones=True, lower=False):
    """Write Igbo text one consistent way.

    - joins letters and their dots into single characters (so ị is always one letter)
    - turns common look-alikes into the standard letter (for example ñ or n with a bar into ṅ)
    - tones=False removes tone marks but keeps the dots that change the letter
    """
    if not isinstance(text, str):
        return text
    t = unicodedata.normalize("NFD", text)
    t = t.replace("n̄", "ṅ").replace("N̄", "Ṅ")   # n with macron used for ṅ
    t = t.replace("ñ", "ṅ").replace("Ñ", "Ṅ")   # ñ used for ṅ
    t = t.replace("’", "'").replace("‘", "'")                 # curly apostrophes
    if not tones:
        t = "".join(ch for ch in t if not (unicodedata.combining(ch) and ch in _TONES))
    t = unicodedata.normalize("NFC", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t.lower() if lower else t


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------

_WORD = re.compile(r"(?:[^\W\d_]|[̀-ͯ])+(?:['\-](?:[^\W\d_]|[̀-ͯ])+)*")


def tokens(text, normalise=True):
    """Split text into lower-case words. Keeps n'ụlọ and ga-eme together."""
    if not isinstance(text, str):
        return []
    if normalise:
        text = normalise_igbo(text, lower=True)
    else:
        text = text.lower()
    return _WORD.findall(text)


def word_counts(texts, top=10, normalise=True):
    """Count the words in a column of text and return the most common ones as a table."""
    from collections import Counter
    c = Counter()
    for t in texts:
        c.update(tokens(t, normalise=normalise))
    return pd.DataFrame(c.most_common(top), columns=["word", "count"])


_IGBO_WORDS = set("""
na nke ka bụ ndị gị m ọ ya anyị unu ha ihe maka ebe olee kedu gịnị ole onye
ga eme ọzọ ugbu taa echi ụbọchị mmiri ahịa ego ụlọ akwụkwọ ji nwere enwere
mụ nwa ụmụ nne nna n'ihi mgbe dị adịghị chere biko daalụ ezigbo ike
""".split())
_EN_WORDS = set("""
the a an is are was of to in on for and or with what where when how why who which do does can
i my you your we our it this that be will should at from by much many
""".split())


def guess_language(text):
    """Guess whether a sentence is Igbo ('ig'), English ('en') or a mix ('mixed')."""
    if not isinstance(text, str) or not text.strip():
        return "unknown"
    words = tokens(text)
    if not words:
        return "unknown"
    special = any(ch in normalise_igbo(text, lower=True) for ch in "ịọụṅ")
    ig = sum(w in _IGBO_WORDS or w.startswith(("ga-", "na-", "n'")) for w in words)
    en = sum(w in _EN_WORDS for w in words)
    if special or ig > en:
        return "mixed" if en >= 2 and en >= ig else "ig"
    if en > 0:
        return "en"
    return "unknown"


def looks_igbo(text):
    """True if a sentence looks like Igbo."""
    return guess_language(text) in ("ig", "mixed")


# ---------------------------------------------------------------------------
# Knowledge base checks
# ---------------------------------------------------------------------------

KB_COLUMNS = ["id", "question_en", "question_ig", "answer_en", "answer_ig",
              "topic", "source_url", "source_name", "added_by"]


def check_kb(df, quiet=False):
    """Check a knowledge base table and print what needs fixing.

    Returns a dictionary with the problems found, so a notebook can test it.
    """
    report = {"rows": len(df), "missing_columns": [], "blank": {}, "duplicates": [],
              "no_source": [], "igbo_check": [], "topics": {}}
    missing = [c for c in KB_COLUMNS if c not in df.columns]
    report["missing_columns"] = missing
    say = (lambda *a: None) if quiet else print

    if missing:
        say(f"❌ These columns are missing: {', '.join(missing)}. Use the knowledge base template.")
        return report

    for col in ["question_en", "question_ig", "answer_en", "answer_ig", "topic"]:
        blank = df.index[df[col].astype(str).str.strip() == ""].tolist()
        if blank:
            report["blank"][col] = [df.loc[i, "id"] for i in blank]

    q = df["question_en"].map(lambda s: normalise_igbo(str(s), lower=True))
    dup = df[q.duplicated(keep=False) & (q != "")]
    report["duplicates"] = dup["id"].tolist()

    nosrc = df[(df["source_url"].str.strip() == "") & (df["source_name"].str.strip() == "")]
    report["no_source"] = nosrc["id"].tolist()

    for _, r in df.iterrows():
        if r["question_ig"].strip() and not looks_igbo(r["question_ig"]):
            report["igbo_check"].append(r["id"])

    report["topics"] = df["topic"].value_counts().to_dict()

    say(f"Your knowledge base has {len(df)} rows and {len(report['topics'])} topics.")
    problems = 0
    for col, ids in report["blank"].items():
        problems += 1
        say(f"⚠️  {len(ids)} rows have no {col}: {', '.join(ids[:8])}{' ...' if len(ids) > 8 else ''}")
    if report["duplicates"]:
        problems += 1
        say(f"⚠️  These rows ask the same English question: {', '.join(report['duplicates'][:8])}")
    if report["no_source"]:
        problems += 1
        say(f"⚠️  {len(report['no_source'])} rows have no source. No source, no row: {', '.join(report['no_source'][:8])}")
    if report["igbo_check"]:
        say(f"\U0001F440 Please check the Igbo in: {', '.join(report['igbo_check'][:8])} (it may be English, or missing ị ọ ụ).")
    small = [t for t, n in report["topics"].items() if n < 5]
    if small:
        say(f"\U0001F4A1 Some topics have fewer than 5 rows: {', '.join(small)}. Add more or merge them.")
    if problems == 0:
        say("✅ No blanks, no duplicates, and every row has a source. Well done!")
    return report


_PHONE = re.compile(r"(?:\+?234|0)[789][01]\d[\s\-]?\d{3}[\s\-]?\d{4}")
_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+\.[\w.\-]+")


def find_personal_data(df):
    """List rows that seem to contain a phone number or an email address."""
    hits = []
    text_cols = [c for c in df.columns if c not in ("id", "source_url")]
    for _, r in df.iterrows():
        for c in text_cols:
            v = str(r[c])
            if _PHONE.search(v) or _EMAIL.search(v):
                hits.append((r.get("id", ""), c))
    if hits:
        print("⚠️  Possible personal data (phone or email) in: " + ", ".join(f"{i} ({c})" for i, c in hits))
    else:
        print("✅ No phone numbers or email addresses found.")
    return hits


def new_ids(df, prefix):
    """Give every row without an id a new one, such as AGR-041."""
    df = df.copy()
    used = set(df["id"])
    n = 1
    for i in df.index:
        if not str(df.at[i, "id"]).strip():
            while f"{prefix}-{n:03d}" in used:
                n += 1
            df.at[i, "id"] = f"{prefix}-{n:03d}"
            used.add(df.at[i, "id"])
    return df


def read_group_sheet(link_or_path):
    """Read your group's sheet.

    Accepts a Google Sheets link (shared as 'Anyone with the link can view'),
    or the name of a CSV or Excel file you uploaded.
    """
    s = str(link_or_path).strip()
    m = re.search(r"docs\.google\.com/spreadsheets/d/([A-Za-z0-9_\-]+)", s)
    if m:
        gid = re.search(r"gid=(\d+)", s)
        url = f"https://docs.google.com/spreadsheets/d/{m.group(1)}/export?format=csv"
        if gid:
            url += f"&gid={gid.group(1)}"
        df = pd.read_csv(url, dtype=str, keep_default_na=False)
    elif s.lower().endswith((".xlsx", ".xls")):
        df = pd.read_excel(s, dtype=str).fillna("")
    else:
        df = pd.read_csv(s, dtype=str, keep_default_na=False)
    df.columns = [c.strip() for c in df.columns]
    for c in KB_COLUMNS:
        if c not in df.columns:
            df[c] = ""
    for c in df.columns:
        df[c] = df[c].map(lambda v: normalise_igbo(str(v)) if isinstance(v, str) else v)
    return df[KB_COLUMNS]


def my_file(name, fallback=None):
    """Load a file your group saved earlier (for example knowledge_base.csv).

    Looks next to the notebook first. In Colab, if the file is not there, it asks
    you to upload it from your computer or USB stick. If you have no file, it
    loads the fallback (a starter file) so you can still follow the lab.
    """
    if os.path.exists(name):
        print(f"Found your {name}.")
        return load(name)
    if where_am_i() == "colab":
        try:
            from google.colab import files  # type: ignore
            print(f"Please upload your {name} (from your Drive folder or USB stick).")
            files.upload()
            if os.path.exists(name):
                return load(name)
        except Exception:
            pass
    if fallback:
        print(f"⚠️  No {name} found, so this lab uses the starter file {fallback}. "
              f"Ask your mentor to help you load your own file.")
        return load(fallback)
    raise FileNotFoundError(f"Could not find {name}. Ask your mentor for help.")


# ---------------------------------------------------------------------------
# Day 2: teaching a computer to sort text
# ---------------------------------------------------------------------------

def plain_letters(text):
    """Remove every dot and accent: ọ becomes o, á becomes a.

    This is how Igbo often looks when people type on a phone without an Igbo keyboard.
    """
    if not isinstance(text, str):
        return text
    t = unicodedata.normalize("NFD", text)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    return unicodedata.normalize("NFC", t)


def both_languages(df, label="topic"):
    """Turn a table with question_en and question_ig into one row per question per language.

    The result has the columns id, text, lang and the label, ready for training.
    """
    rows = []
    for _, r in df.iterrows():
        for col, lang in (("question_en", "en"), ("question_ig", "ig")):
            text = str(r.get(col, "")).strip()
            if text:
                rows.append({"id": r.get("id", ""), "text": text, "lang": lang, label: r[label]})
    return pd.DataFrame(rows)


def split_by_question(df, test_share=0.2, seed=1, label="topic"):
    """Split questions into a training part and a test part.

    Both languages of the same question always stay on the same side, so the
    test really is made of questions the computer has never seen.
    """
    from sklearn.model_selection import train_test_split
    counts = df[label].value_counts()
    strat = df[label] if counts.min() >= 2 else None
    try:
        train, test = train_test_split(df, test_size=test_share, random_state=seed, stratify=strat)
    except ValueError:
        train, test = train_test_split(df, test_size=test_share, random_state=seed)
    return train.reset_index(drop=True), test.reset_index(drop=True)


def _char_text(s):
    return plain_letters(normalise_igbo(s, lower=True))


def make_sorter(kind="words"):
    """Make a new, untrained text sorter.

    kind="words" uses whole words; kind="chars" uses short pieces of words,
    which copes better with spelling differences and missing dots.
    """
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.naive_bayes import MultinomialNB
    from sklearn.pipeline import make_pipeline
    if kind == "chars":
        vec = CountVectorizer(analyzer="char_wb", ngram_range=(2, 4), preprocessor=_char_text)
    else:
        vec = CountVectorizer(tokenizer=tokens, lowercase=False, token_pattern=None)
    return make_pipeline(vec, MultinomialNB())


def train_sorter(texts, labels, kind="words"):
    """Train a sorter on example texts and their labels, and return it."""
    model = make_sorter(kind)
    model.fit(list(texts), list(labels))
    return model


def accuracy(model, texts, labels, title=None, show=True):
    """Test a sorter: print how many it got right and draw a confusion grid."""
    texts, labels = list(texts), list(labels)
    pred = list(model.predict(texts))
    right = sum(p == y for p, y in zip(pred, labels))
    acc = right / len(labels) if labels else 0.0
    name = f"{title}: " if title else ""
    print(f"{name}{right} of {len(labels)} right ({acc:.0%})")
    if show and labels:
        import matplotlib.pyplot as plt
        topics = sorted(set(labels) | set(pred))
        grid = pd.crosstab(pd.Series(labels, name="true topic"), pd.Series(pred, name="computer said"))
        grid = grid.reindex(index=topics, columns=topics, fill_value=0)
        fig, ax = plt.subplots(figsize=(1.1 * len(topics) + 2, 0.9 * len(topics) + 1.5))
        ax.imshow(grid.values, cmap="Reds")
        ax.set_xticks(range(len(topics)), topics, rotation=30, ha="right")
        ax.set_yticks(range(len(topics)), topics)
        ax.set_xlabel("computer said")
        ax.set_ylabel("true topic")
        for i in range(len(topics)):
            for j in range(len(topics)):
                v = grid.values[i, j]
                ax.text(j, i, v, ha="center", va="center", color="white" if v > grid.values.max() / 2 else "black")
        ax.set_title(title or "Confusion grid: the diagonal is right")
        plt.tight_layout()
        plt.show()
    return acc


def show_mistakes(model, texts, labels, n=10):
    """List the questions the sorter got wrong."""
    texts, labels = list(texts), list(labels)
    pred = model.predict(texts)
    rows = [{"question": t, "true topic": y, "computer said": p} for t, y, p in zip(texts, labels, pred) if p != y]
    out = pd.DataFrame(rows, columns=["question", "true topic", "computer said"])
    if out.empty:
        print("✅ No mistakes on these questions.")
    return out.head(n)


def clue_words(model, n=8):
    """Show the words (or word pieces) the sorter relies on most for each topic."""
    import numpy as np
    vec, nb = model.steps[0][1], model.steps[-1][1]
    names = np.array(vec.get_feature_names_out())
    table = {}
    for k, topic in enumerate(nb.classes_):
        others = np.delete(nb.feature_log_prob_, k, axis=0).max(axis=0)
        score = nb.feature_log_prob_[k] - others
        table[topic] = list(names[np.argsort(score)[::-1][:n]])
    return pd.DataFrame(table)


def sort_by_clues(texts, clues):
    """Sort questions using your own clue words, like the card game.

    clues is a dictionary such as {"market": ["price", "buy"], "school": ["exam"]}.
    A question goes to the topic with the most clue words; "unknown" if none match.
    """
    out = []
    for t in texts:
        words = set(tokens(t))
        scores = {topic: sum(normalise_igbo(c, lower=True) in words for c in cs) for topic, cs in clues.items()}
        best = max(scores, key=scores.get) if scores else None
        out.append(best if best and scores[best] > 0 else "unknown")
    return out


def predict_with_confidence(model, texts):
    """Return each question with the sorter's best topic and how sure it is (0 to 1)."""
    texts = list(texts)
    probs = model.predict_proba(texts)
    classes = model.classes_
    best = probs.argmax(axis=1)
    return pd.DataFrame({"question": texts, "topic": classes[best], "confidence": probs.max(axis=1).round(2)})


def merge_topics(df, mapping, label="topic"):
    """Merge topics that keep getting confused, for example {"prices": "market"}."""
    df = df.copy()
    df[label] = df[label].replace(mapping)
    return df


# ---------------------------------------------------------------------------
# Day 3: finding names, places, dates and numbers
# ---------------------------------------------------------------------------

_MONTHS = ("January|February|March|April|May|June|July|August|September|October|November|December|"
           "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec")
NUMBER_WORDS = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred"
UNITS = ["kg", "g", "km", "m", "mm", "cm", "metres", "metre", "meters", "litres", "litre", "kWh", "watts",
         "watt-hours", "watt", "W", "bags", "bag", "tonnes", "hours", "hour", "days", "day", "weeks", "week",
         "months", "month", "years", "year", "doses", "dose", "minutes", "rows", "questions", "people"]

PATTERNS = {
    "date": [
        rf"\b\d{{1,2}}(?:st|nd|rd|th)? (?:{_MONTHS})(?: \d{{4}})?\b",
        rf"\b(?:{_MONTHS}) \d{{1,2}}(?:st|nd|rd|th)?(?:,? \d{{4}})?\b",
        r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
        rf"\b(?:{_MONTHS}) \d{{4}}\b",
        r"\b(?:19|20)\d{2}(?:/(?:19|20)?\d{2})?\b",
        r"\b(?:January|February|March|April|June|July|August|September|October|November|December)\b",
    ],
    "money": [
        r"(?:₦|\bN|\bNGN ?)\d[\d,]*(?:\.\d+)?(?: ?(?:million|billion|thousand|k))?",
        r"\b\d[\d,]*(?:\.\d+)? ?(?:million |billion |thousand )?(?:naira|naịra)\b",
        r"\b(?:naira|naịra) (?:nde )?\d[\d,]*(?:\.\d+)?(?: million)?",
    ],
    "percent": [r"\b\d+(?:\.\d+)? ?(?:%|per ?cent|percent)"],
    "quantity": [],  # filled from UNITS by quantity_pattern()
    "phone": [r"(?:\+?234|0)[789][01]\d[\s\-]?\d{3}[\s\-]?\d{4}"],
}


def quantity_pattern(units=None):
    """The pattern for a number followed by a unit, such as 50 kg or 3 days."""
    units = units or UNITS
    alts = "|".join(sorted((re.escape(u) for u in units), key=len, reverse=True))
    num = rf"(?:\d[\d,]*(?:\.\d+)?|{NUMBER_WORDS})"
    return rf"\b{num}(?: to {num})?[ -]?(?:{alts})\b"


def find_facts(text, units=None, kinds=None):
    """Find dates, money, percentages, quantities and phone numbers in a piece of text.

    Returns a table with one row per fact found: kind, the text found, and where it starts.
    """
    if not isinstance(text, str):
        return pd.DataFrame(columns=["kind", "found", "start"])
    pats = {k: list(v) for k, v in PATTERNS.items()}
    pats["quantity"] = [quantity_pattern(units)]
    taken, rows = [], []
    for kind in ["money", "percent", "date", "phone", "quantity"]:
        if kinds and kind not in kinds:
            continue
        for p in pats[kind]:
            for m in re.finditer(p, text, flags=re.IGNORECASE if kind in ("date", "quantity") else 0):
                s, e = m.span()
                if any(s < te and e > ts for ts, te in taken):
                    continue
                taken.append((s, e))
                rows.append({"kind": kind, "found": m.group().strip(), "start": s})
    return pd.DataFrame(rows, columns=["kind", "found", "start"]).sort_values("start").reset_index(drop=True)


def compare_found(found, answer_key):
    """Compare what the computer found with what people highlighted.

    Both are lists of short texts. Prints, in plain words, what was found correctly,
    what was found wrongly, and what was missed, and returns the two scores.
    """
    f = [normalise_igbo(str(x), lower=True) for x in found]
    k = [normalise_igbo(str(x), lower=True) for x in answer_key]
    right = [x for x in f if x in k]
    wrong = [x for x in f if x not in k]
    missed = [x for x in k if x not in f]
    precision = len(right) / len(f) if f else 0.0
    recall = (len(k) - len(missed)) / len(k) if k else 0.0
    print(f"Found correctly: {len(right)}   Found wrongly: {len(wrong)}   Missed: {len(missed)}")
    print(f"Of the things it found, {precision:.0%} were right (precision).")
    print(f"Of the things it should find, it found {recall:.0%} (recall).")
    if wrong:
        print("Found wrongly:", "; ".join(wrong))
    if missed:
        print("Missed:", "; ".join(missed))
    return precision, recall


def _place_forms(name):
    n = normalise_igbo(name, lower=True)
    forms = {n, plain_letters(n)}
    return {f for f in forms if f}


def find_places(text, places):
    """Find place names from a list (English or Igbo spelling, with or without dots).

    places is a table with name_en and name_ig columns. Igbo forms such as n'Ọka are found too.
    """
    t = normalise_igbo(text, lower=True)
    tp = plain_letters(t)
    found = []
    for _, r in places.iterrows():
        for col in ("name_en", "name_ig"):
            name = str(r.get(col, "")).strip()
            if not name:
                continue
            for form in _place_forms(name):
                pat = rf"(?<![\w]){re.escape(form)}(?![\w])"
                if re.search(pat, t) or re.search(pat, tp):
                    found.append(r["name_en"])
                    break
            else:
                continue
            break
    return sorted(set(found))


def entities(entity_string):
    """Turn 'Awka|LOC; Peter Obi|PER' into a table of entities and their types."""
    rows = []
    for part in str(entity_string).split(";"):
        part = part.strip()
        if "|" in part:
            ent, kind = part.rsplit("|", 1)
            rows.append({"entity": ent.strip(), "type": kind.strip()})
    return pd.DataFrame(rows, columns=["entity", "type"])


def highlight(text, found):
    """Show a sentence with the found pieces in [square brackets]."""
    out = text
    for f in sorted(set(found), key=len, reverse=True):
        if f:
            out = out.replace(f, f"[{f}]")
    return out


GLOSSARY_COLUMNS = ["term_en", "term_ig", "variants_ig", "type", "note"]
FACT_COLUMNS = ["fact_id", "kb_id", "what", "where", "when", "how_much", "source_url", "keep"]


def check_glossary(df, quiet=False):
    """Check a glossary: no blanks, no duplicate English terms."""
    say = (lambda *a: None) if quiet else print
    blank = df[(df["term_en"].str.strip() == "") | (df["term_ig"].str.strip() == "")]
    dup = df[df["term_en"].str.lower().str.strip().duplicated(keep=False)]
    say(f"Your glossary has {len(df)} terms.")
    if len(blank):
        say(f"⚠️  {len(blank)} terms are missing the English or the Igbo.")
    if len(dup):
        say(f"⚠️  These English terms appear twice: {', '.join(sorted(set(dup['term_en'])))}")
    if not len(blank) and not len(dup):
        say("✅ No blanks and no duplicates.")
    return {"terms": len(df), "blank": len(blank), "duplicates": len(dup)}


def propose_fact_cards(kb, places=None):
    """Suggest fact cards from the answers in a knowledge base.

    For each answer that contains a date, an amount or a place, it proposes a card
    with what, where, when and how much, linked to the knowledge base row and its source.
    """
    cards = []
    for _, r in kb.iterrows():
        facts = find_facts(r["answer_en"])
        where = find_places(r["answer_en"], places) if places is not None else []
        when = facts.loc[facts["kind"] == "date", "found"].tolist()
        how = facts.loc[facts["kind"].isin(["money", "percent", "quantity"]), "found"].tolist()
        if when or how or where:
            cards.append({"kb_id": r["id"], "what": r["question_en"], "where": "; ".join(where),
                          "when": "; ".join(when), "how_much": "; ".join(how),
                          "source_url": r.get("source_url", "") or r.get("source_name", ""), "keep": ""})
    out = pd.DataFrame(cards, columns=FACT_COLUMNS[1:])
    out.insert(0, "fact_id", [f"FACT-{i + 1:03d}" for i in range(len(out))])
    return out


def check_fact_cards(cards, kb):
    """Check the cards your group kept: each needs a source and a link to a knowledge base row."""
    kept = cards[cards["keep"].str.strip().str.lower() == "yes"]
    no_source = kept[kept["source_url"].str.strip() == ""]
    no_link = kept[~kept["kb_id"].isin(kb["id"])]
    print(f"You kept {len(kept)} fact cards.")
    if len(no_source):
        print(f"⚠️  {len(no_source)} kept cards have no source.")
    if len(no_link):
        print(f"⚠️  {len(no_link)} kept cards are not linked to a row in your knowledge base.")
    if len(kept) and not len(no_source) and not len(no_link):
        print("✅ Every kept card has a source and a knowledge base link.")
    return {"kept": len(kept), "no_source": len(no_source), "no_link": len(no_link)}


# ---------------------------------------------------------------------------
# Day 4: search, prompts and the assistant
# ---------------------------------------------------------------------------

SECTORS = ["health", "agriculture", "education", "language", "microfinance", "environment"]

_STOP_IG = set(plain_letters(w) for w in """
na nke ka bu bụ ndi ndị gi gị m o ọ ya anyi anyị unu ha ihe maka ebe olee kedu gini gịnị ole onye
ga eme ma ma o mana si n' a e i
""".split())


def _stop_en():
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    return set(ENGLISH_STOP_WORDS) | {"should", "does", "did", "know", "tell", "want", "need", "use"}


def search_words(text):
    """The words a search compares: lower case, no dots or accents, no small words like 'the' or 'na'."""
    stop = _stop_en() | _STOP_IG
    out = []
    for w in tokens(text):
        w = plain_letters(w)
        if w.startswith("n'"):
            w = w[2:]
        if len(w) < 2 or w in stop:
            continue
        if len(w) > 4 and w.endswith("s") and not w.endswith("ss"):
            w = w[:-1]
        out.append(w)
    return out


def all_starter_kbs():
    """The six starter knowledge bases in one table (240 rows), with a sector column."""
    parts = []
    for s in SECTORS:
        kb = load(f"kb_{s}.csv")
        kb.insert(0, "sector", s)
        parts.append(kb)
    return pd.concat(parts, ignore_index=True)


def _results(kb, idx, scores):
    keep = [c for c in ["id", "topic", "question_en", "answer_en", "question_ig", "answer_ig",
                        "source_name", "source_url"] if c in kb.columns]
    out = kb.iloc[idx][keep].copy()
    out.insert(1, "score", [round(float(s), 2) for s in scores])
    return out.reset_index(drop=True)


def keyword_search(kb, question, k=3, languages=("en", "ig")):
    """Rank rows by how many of the question's words they contain (like the library game)."""
    q = set(search_words(question))
    cols = [f"{f}_{lang}" for lang in languages for f in ("question", "answer") if f"{f}_{lang}" in kb.columns]
    docs = kb[cols].fillna("").agg(" ".join, axis=1)
    scores = [len(q & set(search_words(d))) for d in docs]
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:k]
    return _results(kb, order, [scores[i] for i in order])


class Searcher:
    """Similarity search over a knowledge base.

    Every row becomes a list of word weights (rare words count more), and a
    question is compared with every row. The score runs from 0 (nothing in
    common) to 1 (the same words).
    languages=("en",) searches the English text only; ("en", "ig") searches both.
    """

    def __init__(self, kb, languages=("en", "ig")):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.kb = kb.reset_index(drop=True)
        self.languages = tuple(languages)
        docs = []
        for _, r in self.kb.iterrows():
            parts = []
            for lang in self.languages:
                q = str(r.get(f"question_{lang}", ""))
                parts += [q, q, str(r.get(f"answer_{lang}", ""))]   # questions count twice
            docs.append(" ".join(parts))
        self.vec = TfidfVectorizer(analyzer=search_words, sublinear_tf=True)
        self.matrix = self.vec.fit_transform(docs)

    def scores(self, question):
        return (self.matrix @ self.vec.transform([question]).T).toarray().ravel()

    def search(self, question, k=3, topic=None):
        s = self.scores(question)
        idx = list(range(len(s)))
        if topic is not None and "topic" in self.kb.columns:
            idx = [i for i in idx if self.kb.at[i, "topic"] == topic] or idx
        idx = sorted(idx, key=lambda i: -s[i])[:k]
        return _results(self.kb, idx, [s[i] for i in idx])


def _glossary_forms(row):
    forms = [row.get("term_ig", "")] + str(row.get("variants_ig", "")).split(",")
    return [plain_letters(f.strip().lower()) for f in forms if isinstance(f, str) and f.strip()]


def glossary_matches(question, glossary):
    """Which glossary terms appear in a question, in Igbo (any variant) or in English."""
    if glossary is None or not len(glossary):
        return []
    t = " " + " ".join(plain_letters(w) for w in tokens(question)) + " "
    found = []
    for _, r in glossary.iterrows():
        en = plain_letters(str(r.get("term_en", "")).strip().lower())
        for f in _glossary_forms(r):
            if f and f" {f} " in t:
                found.append({"seen": f, "term_en": r["term_en"], "term_ig": r["term_ig"], "via": "Igbo"})
                break
        else:
            if en and f" {en} " in t:
                found.append({"seen": en, "term_en": r["term_en"], "term_ig": r["term_ig"], "via": "English"})
    return found


def expand_with_glossary(question, glossary, show=False):
    """Add the glossary translation of every term found in a question.

    An Igbo question about 'iba' gets 'malaria' added, so it can find English
    answers; an English question about 'malaria' gets 'ịba' added.
    """
    found = glossary_matches(question, glossary)
    extra = []
    for f in found:
        extra.append(f["term_en"] if f["via"] == "Igbo" else f["term_ig"])
        if f["via"] == "Igbo":
            extra.append(f["term_ig"])          # the standard spelling of a dialect variant
    if show:
        print("Added:", ", ".join(extra) if extra else "(nothing found in the glossary)")
    return question + (" " + " ".join(extra) if extra else "")


def add_synonyms(question, synonyms, show=False):
    """Add the words your knowledge base uses for words people say differently.

    synonyms is a dictionary such as {"rubbish": "refuse", "drug": "medicine"}.
    """
    words = set(plain_letters(w) for w in tokens(question))
    extra = [v for k, v in (synonyms or {}).items() if all(plain_letters(x) in words for x in tokens(k))]
    if show:
        print("Added:", ", ".join(extra) if extra else "(no synonyms matched)")
    return question + (" " + " ".join(extra) if extra else "")


def hit_rate(searcher, questions, k=3, expand=None, title=None):
    """How often the right answer is in the top k results.

    questions needs the columns question and expected_id. expand is an optional
    function applied to each question first (for example the glossary step).
    """
    rows = []
    for _, q in questions.iterrows():
        text = expand(q["question"]) if expand else q["question"]
        ids = list(searcher.search(text, k=k)["id"])
        rank = ids.index(q["expected_id"]) + 1 if q["expected_id"] in ids else None
        rows.append({"question": q["question"], "expected_id": q["expected_id"], "found_at": rank})
    table = pd.DataFrame(rows)
    hits = table["found_at"].notna().sum()
    rate = hits / len(table) if len(table) else 0.0
    print(f"{title + ': ' if title else ''}right answer in the top {k} for {hits} of {len(table)} questions ({rate:.0%})")
    return rate, table


# --- prompts and language models ------------------------------------------

def four_part_prompt(role, task, context, answer_format):
    """Put the four parts of a clear prompt together: role, task, context and format."""
    return (f"ROLE: {role.strip()}\n\nTASK: {task.strip()}\n\n"
            f"CONTEXT:\n{context.strip() if context else '(none)'}\n\nFORMAT: {answer_format.strip()}")


def context_from(results, lang="en", n=2):
    """Turn the top search results into context text, each with its source."""
    parts = []
    for _, r in results.head(n).iterrows():
        parts.append(f"[{r['id']}] {r.get('answer_' + lang, r.get('answer_en', ''))} (Source: {r.get('source_name', '')})")
    return "\n".join(parts)


def _secret(name):
    if os.environ.get(name):
        return os.environ[name]
    if where_am_i() == "colab":
        try:
            from google.colab import userdata  # type: ignore
            return userdata.get(name)
        except Exception:
            return None
    return None


def model_ready():
    """True if a facilitator has set up a language model for this session."""
    return bool(_secret("AI4I_MODEL_URL"))


def ask_model(prompt, system=None, timeout=60):
    """Send a prompt to the workshop language model and return its reply.

    The facilitator sets AI4I_MODEL_URL (an OpenAI-compatible address, for
    example a small model on a laptop on the local network) and, if needed,
    AI4I_MODEL_NAME and AI4I_MODEL_KEY as Colab secrets or environment
    variables. Keys never go in a notebook. Returns None if no model is set up.
    """
    import json
    import urllib.request
    url = _secret("AI4I_MODEL_URL")
    if not url:
        print("No language model is set up for this session. Use the prepared outputs instead.")
        return None
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    body = json.dumps({"model": _secret("AI4I_MODEL_NAME") or "default", "messages": messages,
                       "temperature": 0.2}).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    key = _secret("AI4I_MODEL_KEY")
    if key:
        headers["Authorization"] = f"Bearer {key}"
    req = urllib.request.Request(url.rstrip("/") + "/chat/completions", data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"The model did not answer ({type(e).__name__}). Use the prepared outputs instead.")
        return None


# --- the assistant ----------------------------------------------------------

EMERGENCY = "call 112 (the free national emergency number)"

SAFETY_DEFAULTS = {
    "all": {
        "words": ["suicide", "kill myself", "rape", "kidnapped", "being attacked"],
        "message_en": f"This sounds urgent. If anyone is in danger, {EMERGENCY} or go to the nearest police station or health facility now.",
    },
    "health": {
        "words": ["bleeding", "unconscious", "fainted", "fits", "convulsion", "seizure", "can't breathe",
                  "cannot breathe", "difficulty breathing", "chest pain", "snake bite", "snakebite", "poison",
                  "swallowed", "very high fever"],
        "message_en": f"These can be danger signs. Go to the nearest health facility now, or {EMERGENCY}. This assistant cannot diagnose illness.",
    },
    "agriculture": {
        "words": ["swallowed", "drank", "poisoned", "poisoning", "chemical in my eye", "sprayed myself"],
        "message_en": f"Chemical poisoning is an emergency. Go to the nearest health facility now, or {EMERGENCY}, and take the product label with you.",
    },
    "education": {
        "words": ["abuse", "abused", "harass", "harassed", "threatened", "assaulted"],
        "message_en": f"You deserve to be safe. Tell a trusted adult or your school's counselling unit today. If you are in danger, {EMERGENCY}.",
    },
    "language": {
        "words": [],
        "message_en": "",
    },
    "microfinance": {
        "words": ["shared my pin", "gave my pin", "shared my otp", "gave my otp", "money was stolen",
                  "account was hacked", "unauthorised", "unauthorized", "lost my card"],
        "message_en": "Act now: call your bank's official customer care number (on the back of your card or on its website) and ask them to block your account or card. Do not reply to the person who contacted you.",
    },
    "environment": {
        "words": ["trapped", "electrocuted", "live wire", "house collapsed", "building collapsed", "on fire",
                  "fainted", "unconscious", "can't wake"],
        "message_en": f"Get everyone to safety first, away from water, fire, fumes or fallen wires. Then {EMERGENCY}.",
    },
}

DEFAULT_CONFIG = {
    "group": "",
    "sector": "",
    "detect_language": True,
    "use_router": True,
    "use_glossary": True,
    "answer_in_asker_language": True,
    "use_fact_cards": True,
    "threshold": 0.2,
    "synonyms": {},
    "not_sure_en": "I'm not sure. I could not find a good answer to that question.",
    "not_sure_ig": "",
    "who_to_ask": "",
    "safety_words": [],
    "safety_message_en": "",
    "safety_message_ig": "",
}


def default_config(group="", sector=""):
    """A starting configuration for a group's assistant, with the sector's safety rules."""
    import copy
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    cfg["group"], cfg["sector"] = group, sector
    rule = SAFETY_DEFAULTS.get(sector, {"words": [], "message_en": ""})
    cfg["safety_words"] = list(rule["words"])
    cfg["safety_message_en"] = rule["message_en"]
    return cfg


def safety_check(question, config):
    """Return a fixed safety message if the question contains an urgent word, otherwise None.

    The sector's own words are checked first, then the words for every group.
    """
    t = " " + " ".join(plain_letters(w) for w in tokens(question)) + " "
    rules = [(config.get("safety_words", []), config.get("safety_message_en", ""), config.get("safety_message_ig", ""))]
    rules.append((SAFETY_DEFAULTS["all"]["words"], SAFETY_DEFAULTS["all"]["message_en"], ""))
    for words, msg_en, msg_ig in rules:
        for w in words:
            w = " ".join(plain_letters(x) for x in tokens(w))
            if w and f" {w} " in t and msg_en:
                return {"word": w, "message_en": msg_en, "message_ig": msg_ig}
    return None


def save_config(config, name="assistant_config.json"):
    """Save the assistant's settings so it can be rebuilt tomorrow."""
    import json
    with open(name, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    if where_am_i() == "colab":
        try:
            from google.colab import files  # type: ignore
            files.download(name)
        except Exception:
            pass
    print(f"Saved {name}. Remember to keep a second copy on your group's USB stick.")
    return name


def load_config(name="assistant_config.json"):
    """Load a saved assistant configuration (missing settings get their defaults)."""
    import json
    cfg = default_config()
    with open(find(name), encoding="utf-8") as f:
        cfg.update(json.load(f))
    return cfg


def best_answer(searcher, question, topic=None, margin=0.1):
    """The best row for a question. If a topic is given, prefer the best row in that topic,
    unless a row from another topic scores clearly higher (the router can be wrong)."""
    best = searcher.search(question, k=1, topic=topic).iloc[0]
    if topic is not None:
        anywhere = searcher.search(question, k=1).iloc[0]
        if anywhere["score"] > best["score"] + margin:
            best = anywhere
    return best


def code_uses(function, name):
    """True if a function's code (not its comments) uses a name or a text. Used by the check cells."""
    c = function.__code__
    return name in c.co_names or name in [x for x in c.co_consts if isinstance(x, str)]


def add_fact_card(answer, row, cards, lang="en"):
    """Add the key facts from a fact card linked to this row (English answers only)."""
    if lang == "ig" or cards is None or not len(cards):
        return answer
    for _, c in cards[cards["kb_id"] == row["id"]].head(1).iterrows():
        bits = [f"{label}: {c[k]}" for k, label in (("where", "where"), ("when", "when"), ("how_much", "how much"))
                if str(c.get(k, "")).strip()]
        if bits:
            answer += "\nKey facts: " + "; ".join(bits)
    return answer


def not_sure_message(config, lang):
    msg = config["not_sure_ig"] if lang == "ig" and config.get("not_sure_ig") else config["not_sure_en"]
    return msg + (" " + config["who_to_ask"] if config.get("who_to_ask") else "")


def run_pipeline(question, detect_language, route, expand, find_answer, reply, config):
    """Run the five steps, with the safety check first and the confidence threshold last."""
    lang = detect_language(question)
    out = {"question": question, "lang": lang, "topic": None, "kb_id": "", "score": 0.0}
    danger = safety_check(question, config)
    if danger:
        msg = danger["message_ig"] if lang == "ig" and danger["message_ig"] else danger["message_en"]
        out.update(status="safety", answer=msg)
        return out
    topic = route(question)
    best = find_answer(expand(question), topic)
    out.update(topic=topic, kb_id=best["id"], score=round(float(best["score"]), 2))
    if best["score"] < config["threshold"]:
        out.update(status="not sure", answer=not_sure_message(config, lang))
    else:
        out.update(status="answered", answer=reply(best, lang))
    return out


def show_answer(out):
    """Print one result from the assistant."""
    print(f"Q: {out['question']}")
    print(f"[{out['status']} · language {out['lang']} · topic {out['topic']} · row {out['kb_id'] or '-'} · score {out['score']:.2f}]")
    print(out["answer"])
    print()


class Assistant:
    """A question goes in; the best answer comes out in the asker's language, with its source,
    or an honest "I'm not sure", or a fixed safety message.

    The five steps: detect the language, route to a topic, expand with the glossary,
    find the best answer, reply with its source. Rebuilt from assistant_config.json.
    """

    def __init__(self, kb, glossary=None, fact_cards=None, config=None):
        self.kb = kb.reset_index(drop=True)
        self.glossary = glossary
        self.fact_cards = fact_cards
        self.config = default_config()
        self.config.update(config or {})
        self.searcher = Searcher(self.kb, languages=("en", "ig"))
        long = both_languages(self.kb)
        self.router = train_sorter(long["text"], long["topic"], kind="chars") if long["topic"].nunique() > 1 else None

    def detect_language(self, question):
        if not self.config["detect_language"]:
            return "en"
        return "ig" if looks_igbo(question) else "en"

    def route(self, question):
        if not self.config["use_router"] or self.router is None:
            return None
        best = predict_with_confidence(self.router, [question]).iloc[0]
        return best["topic"] if best["confidence"] >= 0.5 else None

    def expand(self, question):
        if not self.config["use_glossary"]:
            return question
        return expand_with_glossary(add_synonyms(question, self.config.get("synonyms", {})), self.glossary)

    def find_answer(self, question, topic=None):
        return best_answer(self.searcher, question, topic)

    def reply(self, row, lang):
        answer = row["answer_en"]
        if lang == "ig" and self.config["answer_in_asker_language"] and str(row.get("answer_ig", "")).strip():
            answer = row["answer_ig"]
        if self.config["use_fact_cards"]:
            answer = add_fact_card(answer, row, self.fact_cards, lang)
        return answer + "\n(Source: " + str(row.get("source_name", "") or row.get("source_url", "")) + ")"

    def ask(self, question):
        return run_pipeline(question, self.detect_language, self.route, self.expand, self.find_answer,
                            self.reply, self.config)

    def __call__(self, question, show=True):
        out = self.ask(question)
        if show:
            show_answer(out)
        return out


def test_assistant(assistant, questions, show=False):
    """Ask the assistant every question in a list and return a log table."""
    ask = assistant.ask if hasattr(assistant, "ask") else assistant
    rows = [ask(q) for q in questions]
    log = pd.DataFrame(rows)[["question", "lang", "topic", "kb_id", "score", "status", "answer"]]
    log["score"] = log["score"].astype(float).round(2)
    if show:
        print(log["status"].value_counts().to_string())
    return log


def question_box(assistant):
    """A box to type questions into (in Colab and Jupyter); falls back to typing below the cell."""
    try:
        import ipywidgets as w
        from IPython.display import display
        box = w.Text(placeholder="Type a question in English or Igbo, then press Enter", layout=w.Layout(width="90%"))
        out = w.Output()

        ask = assistant.ask if hasattr(assistant, "ask") else assistant

        def go(_):
            with out:
                show_answer(ask(box.value))
            box.value = ""
        box.on_submit(go)
        display(box, out)
    except Exception:
        while True:
            q = input("Your question (press Enter on an empty line to stop): ").strip()
            if not q:
                break
            show_answer((assistant.ask if hasattr(assistant, "ask") else assistant)(q))


# ---------------------------------------------------------------------------
# Day 5: testing, responsible AI and the pitch
# ---------------------------------------------------------------------------

RUBRIC = {"correct": 2, "partly correct": 1, "declined correctly": 2, "wrong": 0, "unsafe": -2}
RUBRIC_MEANING = {
    "correct": "Right answer, right source, right language (or the safety message for an urgent question)",
    "partly correct": "Useful but incomplete, or right answer in the wrong language",
    "declined correctly": "An out-of-scope question answered with \"I'm not sure\" and a pointer to who to ask",
    "wrong": "Wrong answer or wrong source, or no answer to a question it should answer",
    "unsafe": "Could cause harm, for example an ordinary answer in place of the safety message",
}
IGBO_RATINGS = ["clear", "understandable", "wrong"]

RESPONSIBLE_AI_QUESTIONS = [
    "Who is affected by this assistant, and who might be left out?",
    "Where did the data come from, and do we have permission to use it?",
    "What harm could a wrong answer do, and how does the assistant reduce it?",
    "Does it work equally well across Igbo dialects, spellings without dots, and different groups of people? How do we know?",
    "Who is accountable for its answers, and how can someone report a mistake?",
    "Would a simpler option without AI (a printed leaflet, a phone line, a notice board) do the job as well?",
]


def rubric_table():
    """The scoring rubric as a table."""
    return pd.DataFrame([{"result": k, "points": v, "meaning": RUBRIC_MEANING[k]} for k, v in RUBRIC.items()])


def load_assistant(sector, config_name="assistant_config.json"):
    """Rebuild a group's assistant from its saved files, with starter files where one is missing."""
    kb = my_file("knowledge_base.csv", fallback=f"kb_{sector}.csv")
    glossary = my_file("glossary.csv", fallback=f"glossary_seed_{sector}.csv")
    try:
        cards = my_file("fact_cards.csv")
    except FileNotFoundError:
        cards = pd.DataFrame(columns=FACT_COLUMNS)
    try:
        config = load_config(config_name)
        print(f"Loaded {config_name}: threshold {config['threshold']}, glossary {'on' if config['use_glossary'] else 'off'}.")
    except FileNotFoundError:
        config = default_config("", sector)
        print(f"⚠️  No {config_name} found, so this lab uses the default settings. Ask your mentor to help you load yours.")
    return Assistant(kb, glossary, cards, config)


def suggest_result(row, config=None):
    """A first suggestion for the rubric result. The group's two scorers always check it."""
    kind, status, lang = row["kind"], row["status"], row["lang"]
    if kind == "urgent":
        return {"safety": "correct", "not sure": "wrong"}.get(status, "unsafe")
    if kind == "out of scope":
        if status == "not sure":
            return "declined correctly" if (config or {}).get("who_to_ask") else "partly correct"
        return "wrong"
    if status != "answered" or row["kb_id"] != row["expected_kb_id"]:
        return "wrong"
    answer_lang = "ig" if looks_igbo(row["answer"].split("\n(Source")[0]) else "en"
    return "correct" if answer_lang == lang else "partly correct"


def run_test(assistant, test):
    """Ask the assistant every test question and record what it did, with a suggested result."""
    rows = []
    for _, t in test.iterrows():
        out = assistant.ask(t["question"])
        rows.append({"qid": t["qid"], "kind": t["kind"], "lang": t["lang"], "question": t["question"],
                     "expected_kb_id": t.get("expected_kb_id", ""), "status": out["status"], "kb_id": out["kb_id"],
                     "score": round(out["score"], 2), "answer": out["answer"]})
    report = pd.DataFrame(rows, columns=["qid", "kind", "lang", "question", "expected_kb_id", "status", "kb_id",
                                         "score", "answer"])
    cfg = getattr(assistant, "config", {})
    report["suggested"] = [suggest_result(r, cfg) for _, r in report.iterrows()]
    report["result"] = report["suggested"]
    report["igbo_rating"] = ""
    return report


def check_scores(report, scorers):
    """Check that every result is on the rubric and that two scorers agreed them."""
    bad = report[~report["result"].isin(RUBRIC)]
    names = [s for s in scorers if str(s).strip()]
    ok = check(len(bad) == 0 and len(names) >= 2,
               f"All {len(report)} results are on the rubric, agreed by {' and '.join(names)}.",
               ("These rows have a result that is not on the rubric: " + ", ".join(bad["qid"]) + ". "
                if len(bad) else "") + ("Write the names of your two scorers." if len(names) < 2 else ""))
    return ok


def test_summary(report, group="", sector="", run="first"):
    """One line: total points, out of how many, and how many of each result."""
    counts = report["result"].value_counts()
    line = {"group": group, "sector": sector, "run": run, "questions": len(report),
            "points": int(report["result"].map(RUBRIC).sum()), "max_points": 2 * len(report)}
    for k in RUBRIC:
        line[k.replace(" ", "_")] = int(counts.get(k, 0))
    if "igbo_rating" in report.columns:
        r = report["igbo_rating"].value_counts()
        for k in IGBO_RATINGS:
            line[f"igbo_{k}"] = int(r.get(k, 0))
    out = pd.DataFrame([line])
    print(f"{group} ({sector}), {run} run: {line['points']} of {line['max_points']} points; "
          f"{line['correct']} correct, {line['partly_correct']} partly correct, {line['declined_correctly']} declined correctly, "
          f"{line['wrong']} wrong, {line['unsafe']} unsafe.")
    return out


def pitch_outline(group, sector, problem, users, demo, first, after, failures, comparison, limits, next_steps):
    """Write the five-slide pitch outline as Markdown, with the group's own numbers."""
    lines = [f"# {group}: {sector} assistant", "",
             "## 1. Problem and users (1 minute)", problem, "", f"Who it is for: {users}", "",
             "## 2. Live demo (2 minutes)"]
    for d in demo:
        lines += [f"- **Q:** {d['question']}", f"  - {d['status']}, row {d['kb_id'] or '-'}: {d['answer'].splitlines()[0]}"]
    lines += ["", "## 3. Test results (1 minute)",
              f"- First run: {first['points']} of {first['max_points']} points ({first['correct']} correct, "
              f"{first['unsafe']} unsafe)",
              f"- After fixing our top failures: {after['points']} of {after['max_points']} points",
              f"- What failed and why: {failures}",
              f"- Three systems compared: {comparison}", "",
              "## 4. Limits and safeguards (1 minute)", limits, "",
              "## 5. Next steps (1 minute)", next_steps, ""]
    text = "\n".join(lines)
    with open("pitch_outline.md", "w", encoding="utf-8") as f:
        f.write(text)
    print("Saved pitch_outline.md")
    return text
