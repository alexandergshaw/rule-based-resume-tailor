"""Rule-based bullet scoring engine."""

from __future__ import annotations

from collections import defaultdict

from tailor.models import Bullet, ExtractedKeywords, JobPosting, ScoredBullet, SkillTaxonomy


def _alias_lookup(taxonomy: SkillTaxonomy) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for canonical, entry in taxonomy.skills.items():
        mapping[canonical.lower()] = canonical
        for alias in entry.aliases:
            mapping[alias.lower()] = canonical
    return mapping


def score_bullet(
    bullet: Bullet,
    extracted: ExtractedKeywords,
    taxonomy: SkillTaxonomy,
    job: JobPosting,
    weights: dict[str, float],
) -> ScoredBullet:
    """Score one bullet and provide an explanation breakdown."""
    alias_map = _alias_lookup(taxonomy)
    required = set(extracted.required_skills)
    preferred = set(extracted.preferred_skills)
    keyword_bank = {term.lower() for term in extracted.keywords}

    score = 0.0
    explanation: list[str] = []

    normalized_bullet_skills = {alias_map.get(skill.lower(), skill) for skill in bullet.skills}
    exact_matches = normalized_bullet_skills & (required | preferred)
    if exact_matches:
        delta = len(exact_matches) * weights.get("exact_skill", 5.0)
        score += delta
        explanation.append(f"exact_skill_match={sorted(exact_matches)} (+{delta:.2f})")

    alias_matches = {
        alias_map[skill.lower()]
        for skill in bullet.skills
        if skill.lower() in alias_map and alias_map[skill.lower()] not in exact_matches
    }
    if alias_matches:
        delta = len(alias_matches) * weights.get("alias_skill", 3.0)
        score += delta
        explanation.append(f"alias_skill_match={sorted(alias_matches)} (+{delta:.2f})")

    keyword_matches = {
        keyword for keyword in bullet.keywords if keyword.lower() in keyword_bank or keyword.lower() in job.normalized_text
    }
    if keyword_matches:
        delta = len(keyword_matches) * weights.get("keyword", 2.0)
        score += delta
        explanation.append(f"keyword_match={sorted(keyword_matches)} (+{delta:.2f})")

    category_match = False
    for canonical in exact_matches | alias_matches:
        entry = taxonomy.skills.get(canonical)
        if entry and entry.category.lower() == bullet.target_category.lower():
            category_match = True
            break
    if category_match:
        delta = weights.get("category", 1.5)
        score += delta
        explanation.append(f"category_match={bullet.target_category} (+{delta:.2f})")

    priority_delta = bullet.priority * weights.get("priority", 0.3)
    if priority_delta:
        score += priority_delta
        explanation.append(f"priority_weight={bullet.priority} (+{priority_delta:.2f})")

    if bullet.seniority_level.lower() in job.normalized_text:
        delta = weights.get("seniority", 2.5)
        score += delta
        explanation.append(f"seniority_match={bullet.seniority_level} (+{delta:.2f})")

    return ScoredBullet(bullet=bullet, score=round(score, 4), explanation=explanation)


def score_bullets(
    bullets: list[Bullet],
    extracted: ExtractedKeywords,
    taxonomy: SkillTaxonomy,
    job: JobPosting,
    weights: dict[str, float],
) -> list[ScoredBullet]:
    """Score all bullets and return sorted descending by score."""
    scored = [score_bullet(bullet, extracted, taxonomy, job, weights) for bullet in bullets]
    role_buckets = defaultdict(list)
    for item in scored:
        role_buckets[item.bullet.role_id].append(item)

    ordered: list[ScoredBullet] = []
    for role_items in role_buckets.values():
        ordered.extend(sorted(role_items, key=lambda item: item.score, reverse=True))
    return sorted(ordered, key=lambda item: item.score, reverse=True)
