from tailor.ats_analyzer import analyze_ats
from tailor.models import EducationEntry, ExtractedKeywords, Project, TailoredResume


def test_ats_analyzer_reports_missing_skills() -> None:
    resume = TailoredResume(
        profile_name="A",
        contact={},
        summary="React engineer",
        skills={"frontend": ["React"]},
        experience=[{"role_id": "r1", "company": "C", "title": "T", "start_date": "2020", "end_date": "Now", "location": None, "bullets": [{"id": "b", "text": "Built React app", "score": 1, "explanation": []}]}],
        projects=[Project(id="p", name="N", description="React project", skills=["React"])],
        education=[EducationEntry(institution="U", degree="BS", year="2020")],
        certifications=[],
    )
    extracted = ExtractedKeywords(required_skills=["React", "TypeScript"], preferred_skills=[], keywords=["react", "typescript"], responsibility_terms=[])

    report = analyze_ats(resume, extracted)

    assert "TypeScript" in report.missing_skills
    assert report.overall_score >= 0
