"""Resume content selection rules."""

from __future__ import annotations

from collections import defaultdict

from tailor.models import ExtractedKeywords, ResumeProfile, ScoredBullet, TailoredResume


def _choose_summary(summaries: list[str], keyword_terms: set[str]) -> str:
    best = ""
    best_score = -1
    for summary in summaries:
        lower = summary.lower()
        score = sum(1 for term in keyword_terms if term in lower)
        if score > best_score:
            best = summary
            best_score = score
    return best if best else (summaries[0] if summaries else "")


def _select_skills(profile_skills: dict[str, list[str]], keyword_terms: set[str], max_per_category: int) -> dict[str, list[str]]:
    selected: dict[str, list[str]] = {}
    for category, skills in profile_skills.items():
        ranked = sorted(skills, key=lambda skill: (skill.lower() not in keyword_terms, skill.lower()))
        selected[category] = ranked[:max_per_category]
    return selected


def select_resume_content(
    profile: ResumeProfile,
    scored_bullets: list[ScoredBullet],
    extracted: ExtractedKeywords,
    max_bullets_per_role: int,
    max_skills_per_category: int,
    fallback_enabled: bool,
    min_score_threshold: float,
) -> TailoredResume:
    """Select final resume sections while preserving original role order."""
    keyword_terms = {term.lower() for term in [*extracted.keywords, *extracted.required_skills, *extracted.preferred_skills]}

    summary = _choose_summary(profile.summary_variants, keyword_terms)
    skills = _select_skills(profile.skills, keyword_terms, max_skills_per_category)

    grouped: dict[str, list[ScoredBullet]] = defaultdict(list)
    for scored in scored_bullets:
        grouped[scored.bullet.role_id].append(scored)

    used_ids: set[str] = set()
    selected_experience: list[dict[str, object]] = []

    for role in profile.experience:
        candidates = [item for item in sorted(grouped.get(role.role_id, []), key=lambda it: it.score, reverse=True) if item.bullet.id not in used_ids]
        chosen = [item for item in candidates if item.score >= min_score_threshold][:max_bullets_per_role]

        if fallback_enabled and len(chosen) < max_bullets_per_role:
            for fallback in candidates:
                if fallback in chosen:
                    continue
                chosen.append(fallback)
                if len(chosen) >= max_bullets_per_role:
                    break

        for item in chosen:
            used_ids.add(item.bullet.id)

        selected_experience.append(
            {
                "role_id": role.role_id,
                "company": role.company,
                "title": role.title,
                "start_date": role.start_date,
                "end_date": role.end_date,
                "location": role.location,
                "bullets": [
                    {
                        "id": item.bullet.id,
                        "text": item.bullet.text,
                        "score": item.score,
                        "explanation": item.explanation,
                    }
                    for item in chosen
                ],
            }
        )

    project_ranked = sorted(
        profile.projects,
        key=lambda project: sum(1 for skill in project.skills if skill.lower() in keyword_terms),
        reverse=True,
    )

    return TailoredResume(
        profile_name=profile.name,
        contact=profile.contact,
        summary=summary,
        skills=skills,
        experience=selected_experience,
        projects=project_ranked[:3],
        education=profile.education,
        certifications=profile.certifications,
    )
