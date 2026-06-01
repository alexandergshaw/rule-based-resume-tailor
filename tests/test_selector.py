from tailor.models import EducationEntry, ExperienceRole, ExtractedKeywords, Project, ResumeProfile, ScoredBullet, Bullet
from tailor.selector import select_resume_content


def test_selector_preserves_role_order_and_limits() -> None:
    profile = ResumeProfile(
        name="A",
        contact={},
        summary_variants=["React engineer"],
        skills={"frontend": ["React", "TypeScript"]},
        experience=[
            ExperienceRole(role_id="r1", company="C1", title="T1", start_date="2020", end_date="2021"),
            ExperienceRole(role_id="r2", company="C2", title="T2", start_date="2021", end_date="Now"),
        ],
        projects=[Project(id="p", name="P", description="Desc", skills=["React"])],
        education=[EducationEntry(institution="U", degree="BS", year="2020")],
        certifications=[],
    )
    scored = [
        ScoredBullet(bullet=Bullet(id="b1", role_id="r1", company="C1", target_category="frontend", text="one", skills=[], keywords=[], metrics=[], seniority_level="mid", priority=1, allowed_sections=["experience"]), score=10, explanation=[]),
        ScoredBullet(bullet=Bullet(id="b2", role_id="r2", company="C2", target_category="frontend", text="two", skills=[], keywords=[], metrics=[], seniority_level="mid", priority=1, allowed_sections=["experience"]), score=9, explanation=[]),
    ]
    extracted = ExtractedKeywords(required_skills=["React"], preferred_skills=[], keywords=["react"], responsibility_terms=[])

    tailored = select_resume_content(profile, scored, extracted, max_bullets_per_role=1, max_skills_per_category=1, fallback_enabled=True, min_score_threshold=0)

    assert [role["role_id"] for role in tailored.experience] == ["r1", "r2"]
    assert len(tailored.experience[0]["bullets"]) == 1
