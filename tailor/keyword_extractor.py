"""Non-LLM keyword extraction for job postings."""

from __future__ import annotations

import re

from sklearn.feature_extraction.text import TfidfVectorizer

from tailor.models import ExtractedKeywords, JobPosting, SkillTaxonomy

RESPONSIBILITY_VERBS = [
    "build",
    "design",
    "lead",
    "ship",
    "optimize",
    "collaborate",
    "architect",
    "mentor",
    "deliver",
]


def _taxonomy_lookup(taxonomy: SkillTaxonomy) -> dict[str, str]:
    lookup: dict[str, str] = {}
    for canonical, entry in taxonomy.skills.items():
        lookup[canonical.lower()] = canonical
        for alias in entry.aliases:
            lookup[alias.lower()] = canonical
    return lookup


def _extract_tfidf_keywords(text: str, top_n: int = 20) -> list[str]:
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=100)
    matrix = vectorizer.fit_transform([text])
    scores = matrix.toarray()[0]
    terms = vectorizer.get_feature_names_out()
    ranked = sorted(zip(terms, scores), key=lambda item: item[1], reverse=True)
    return [term for term, score in ranked[:top_n] if score > 0]


def extract_keywords(job: JobPosting, taxonomy: SkillTaxonomy) -> ExtractedKeywords:
    """Extract required/preferred skills and keywords with deterministic rules."""
    normalized = job.normalized_text
    lookup = _taxonomy_lookup(taxonomy)

    matched_skills = sorted({canonical for token, canonical in lookup.items() if f" {token} " in f" {normalized} "})

    required: set[str] = set()
    preferred: set[str] = set()
    for line in job.text.splitlines():
        lower_line = line.lower()
        line_hits = {canonical for token, canonical in lookup.items() if token in lower_line}
        if any(marker in lower_line for marker in ["required", "must", "minimum qualification"]):
            required.update(line_hits)
        elif any(marker in lower_line for marker in ["preferred", "nice to have", "bonus"]):
            preferred.update(line_hits)

    if not required:
        required.update(matched_skills[: min(8, len(matched_skills))])

    tfidf_keywords = _extract_tfidf_keywords(job.text)

    phrase_keywords = re.findall(r"\b(?:microservices|design system|component library|ci/cd|unit testing)\b", normalized)

    responsibilities = sorted(
        {
            verb
            for verb in RESPONSIBILITY_VERBS
            if re.search(rf"\b{re.escape(verb)}(?:ing|ed)?\b", normalized)
        }
    )

    keyword_set = list(dict.fromkeys([*tfidf_keywords, *phrase_keywords]))

    return ExtractedKeywords(
        required_skills=sorted(required),
        preferred_skills=sorted(preferred),
        keywords=keyword_set,
        responsibility_terms=responsibilities,
    )
