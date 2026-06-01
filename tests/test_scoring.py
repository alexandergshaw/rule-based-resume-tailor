from tailor.models import Bullet, ExtractedKeywords, JobPosting, SkillTaxonomy
from tailor.scoring import score_bullet


def test_score_bullet_includes_alias_and_priority() -> None:
    taxonomy = SkillTaxonomy.from_raw({"TypeScript": {"aliases": ["TS"], "category": "programming"}})
    bullet = Bullet(
        id="b1",
        role_id="r1",
        company="Acme",
        target_category="programming",
        text="Built TS services",
        skills=["TS"],
        keywords=["services"],
        metrics=[],
        seniority_level="senior",
        priority=10,
        allowed_sections=["experience"],
    )
    extracted = ExtractedKeywords(required_skills=["TypeScript"], preferred_skills=[], keywords=["services"], responsibility_terms=[])
    job = JobPosting(source_path="x", text="senior", normalized_text="senior", title=None, company=None)

    scored = score_bullet(
        bullet,
        extracted,
        taxonomy,
        job,
        {"exact_skill": 5.0, "alias_skill": 3.0, "keyword": 2.0, "category": 1.5, "priority": 0.3, "seniority": 2.5},
    )

    assert scored.score > 0
    assert any("priority_weight" in part for part in scored.explanation)
