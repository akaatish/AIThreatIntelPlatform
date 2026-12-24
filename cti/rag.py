"""Local sparse retrieval with source-bound, extractive answers."""

import re
from collections import defaultdict
from functools import lru_cache
from math import log

from cti.attack import SAMPLES, TACTICS, TECH
from cti.demo import observations, summarize

STOP = {
    "a",
    "an",
    "and",
    "are",
    "associated",
    "for",
    "from",
    "how",
    "in",
    "is",
    "it",
    "of",
    "on",
    "the",
    "to",
    "what",
    "where",
    "which",
    "who",
    "with",
    "was",
    "were",
    "show",
    "list",
    "me",
    "related",
    "recommended",
}


def tokens(text):
    return set(re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", text.lower())) - STOP


def corpus():
    for code, t in TECH.items():
        phases = ", ".join(TACTICS[p] for p in t["phases"])
        title = f"{code} {t['name']}"
        yield (code, f"{title} belongs to {phases}.", t["url"])
        for kind, tag in [
            ("course-of-action", "Mitigations"),
            ("x-mitre-detection-strategy", "Detections"),
        ]:
            links = [f"{key} {name}" for k, key, name, _ in t["links"] if k == kind]
            if links:
                yield (
                    code + " " + tag,
                    f"{tag} for {title} include " + ", ".join(links) + ".",
                    t["url"],
                )
    for name, text in SAMPLES.items():
        yield (name, f"Synthetic campaign {name}. {text}", "Synthetic report · " + name)
    for row in summarize(observations()).itertuples():
        yield (
            row.Indicator,
            f"{row.Indicator} appears in synthetic campaign {row.Campaign} with {row.Sightings} sightings.",
            "Demo observations · June 2025",
        )


@lru_cache(maxsize=1)
def index():
    docs = list(corpus())
    postings = defaultdict(set)
    for i, (_, text, _) in enumerate(docs):
        for term in tokens(text):
            postings[term].add(i)
    return docs, dict(postings)


def retrieve(question, limit=4):
    docs, postings = index()
    terms = tokens(question[:500])
    required = {s for s in terms if re.fullmatch(r"t\d{4}(?:\.\d{3})?", s) or "." in s}
    scores = defaultdict(float)
    for term in sorted(terms):
        hits = postings.get(term, ())
        for i in hits:
            scores[i] += log((len(docs) + 1) / len(hits))
    result = []
    for i in sorted(scores, key=lambda n: (-scores[n], n)):
        key, text, source = docs[i]
        if required and not required.intersection(tokens(text)):
            continue
        if not required and not (terms & tokens(key) or len(terms & tokens(text)) >= 2):
            continue
        result.append({"id": key, "text": text, "source": source})
        if len(result) >= limit:
            break
    return result


def answer(hits):
    return (
        "\n\n".join(f"[{i}] {hit['text']}" for i, hit in enumerate(hits, 1))
        or "Insufficient local evidence."
    )
