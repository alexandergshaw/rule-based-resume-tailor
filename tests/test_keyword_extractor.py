from tailor.keyword_extractor import extract_keywords
from tailor.models import JobPosting, SkillTaxonomy


def test_extract_keywords_matches_aliases() -> None:
    taxonomy = SkillTaxonomy.from_raw(
        {
            "React": {"aliases": ["React.js"], "category": "frontend"},
            "TypeScript": {"aliases": ["TS"], "category": "programming"},
        }
    )
    job = JobPosting(
        source_path="test",
        text="Required: React.js and TS",
        normalized_text="required react.js and ts",
        title="Frontend Engineer",
        company="Acme",
    )

    extracted = extract_keywords(job, taxonomy)

    assert "React" in extracted.required_skills
    assert "TypeScript" in extracted.required_skills
