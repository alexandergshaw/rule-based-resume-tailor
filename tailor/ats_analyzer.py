"""ATS-style coverage analyzer."""

from __future__ import annotations

from tailor.models import ATSReport, ExtractedKeywords, TailoredResume


def analyze_ats(resume: TailoredResume, extracted: ExtractedKeywords) -> ATSReport:
    """Compare tailored resume against extracted job requirements."""
    required = {skill.lower(): skill for skill in extracted.required_skills + extracted.preferred_skills}

    resume_skill_terms = {
        skill.lower()
        for skill_list in resume.skills.values()
        for skill in skill_list
    }

    matched_skills = sorted({required[key] for key in required if key in resume_skill_terms})
    missing_skills = sorted({required[key] for key in required if key not in resume_skill_terms})

    keyword_terms = {keyword.lower() for keyword in extracted.keywords}
    resume_text = " ".join(
        [
            resume.summary,
            " ".join(resume_skill_terms),
            " ".join(bullet["text"] for role in resume.experience for bullet in role["bullets"]),
            " ".join(project.description for project in resume.projects),
        ]
    ).lower()

    matched_keywords = {term for term in keyword_terms if term in resume_text}
    coverage = (len(matched_keywords) / len(keyword_terms) * 100.0) if keyword_terms else 100.0

    section_completeness = {
        "summary": bool(resume.summary.strip()),
        "skills": any(resume.skills.values()),
        "experience": any(role["bullets"] for role in resume.experience),
        "education": bool(resume.education),
    }

    completeness_ratio = sum(1 for value in section_completeness.values() if value) / len(section_completeness)
    skill_ratio = (len(matched_skills) / len(required)) if required else 1.0
    overall_score = round((coverage * 0.5) + (skill_ratio * 100 * 0.4) + (completeness_ratio * 100 * 0.1), 2)

    warnings: list[str] = []
    if missing_skills:
        warnings.append(f"Missing skills: {', '.join(missing_skills)}")
    if coverage < 50:
        warnings.append("Keyword coverage below 50%")
    if not section_completeness["experience"]:
        warnings.append("No experience bullets selected")

    return ATSReport(
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        keyword_coverage_percentage=round(coverage, 2),
        section_completeness=section_completeness,
        overall_score=overall_score,
        warnings=warnings,
    )
