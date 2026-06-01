# rule-based-resume-tailor

A production-oriented, **non-LLM** resume tailoring system that selects and assembles prewritten resume content using deterministic rules.

## Why this project does not use LLMs

This project intentionally avoids LLMs and external AI APIs. It only uses:
- structured profile data
- keyword extraction (regex + skill taxonomy + TF-IDF)
- rule-based scoring and selection
- template-based rendering

This ensures deterministic behavior and prevents fabricated resume claims.

## Architecture

- `tailor/job_parser.py`: parses `.txt`/`.md` job posts into structured metadata
- `tailor/keyword_extractor.py`: extracts required/preferred skills, TF-IDF keywords, responsibility terms
- `tailor/scoring.py`: scores bullet bank entries against job requirements
- `tailor/selector.py`: selects summary/skills/bullets/projects with role-order and limits preserved
- `tailor/ats_analyzer.py`: computes ATS-style coverage and warnings
- `tailor/renderer.py`: renders Markdown/HTML/DOCX (PDF optional fallback)
- `tailor/main.py`: CLI orchestrator

## Data formats

- `data/resume_profile.json`: structured profile (name, contact, summaries, skills, experience, projects, education, certs)
- `data/bullet_bank.json`: prewritten bullets with metadata (skills, keywords, priority, seniority, allowed sections)
- `data/skill_taxonomy.json`: canonical skills, aliases, categories
- `data/job_postings/*.txt|*.md`: source job postings

## Configuration

`tailor_config.yaml` controls:
- max bullets per role
- max skills per category
- scoring weights
- fallback behavior
- output formats

## How job matching works

1. Parse posting text and metadata (title/company)
2. Extract skill/keyword signals from posting
3. Score each prewritten bullet by skill + alias + keyword + category + priority + seniority
4. Select top bullets per role while preserving original role order and deduplicating bullets
5. Render final resume and generate reports

## CLI usage

```bash
python -m tailor.main \
  --job data/job_postings/example_job.txt \
  --profile data/resume_profile.json \
  --bullets data/bullet_bank.json \
  --skills data/skill_taxonomy.json \
  --config tailor_config.yaml \
  --output outputs/tailored_resume \
  --format md html docx
```

Outputs:
- `outputs/tailored_resume.md`
- `outputs/tailored_resume.html`
- `outputs/tailored_resume.docx`
- `outputs/ats_report.json`
- `outputs/scoring_report.json`

## End-to-end demo walkthrough

Run:

```bash
python -m tailor.main \
  --job data/job_postings/example_frontend_job.txt \
  --profile data/resume_profile.json \
  --bullets data/bullet_bank.json \
  --skills data/skill_taxonomy.json \
  --config tailor_config.yaml \
  --output outputs/demo/tailored_resume \
  --format md html docx
```

Expected demo artifacts are committed in `outputs/demo/`.

Why each demo bullet is selected:
- `mutual-react-library-frontend`: strong React/TypeScript/design-system exact+keyword matches and high priority
- `mutual-web-vitals`: direct performance/web-vitals relevance from required qualifications
- `mutual-testing-automation`: required Jest/Playwright automation match
- `buildertrend-react-migration`: React/frontend migration evidence with fallback role coverage
- `buildertrend-api-collaboration`: preferred backend collaboration + API alignment

## ATS report interpretation

`ats_report.json` includes:
- `matched_skills` and `missing_skills`
- `keyword_coverage_percentage`
- `section_completeness`
- `overall_score`
- `warnings`

Use it to identify missing skill coverage and decide whether to include alternative prewritten bullets.

## Extending scoring rules

Adjust `tailor_config.yaml` scoring weights or add new deterministic rules in `tailor/scoring.py` (for example, metrics weighting or recency weighting).

## Creating and maintaining a bullet bank

Use prevalidated bullets only. Each bullet should include role id, keywords, measurable outcomes, and allowed sections. Do not include fabricated claims.

## Limitations

- No generative rewriting by default
- Matching quality depends on taxonomy and bullet metadata quality
- PDF output requires `weasyprint`; when unavailable, HTML remains the fallback deliverable

## Testing

```bash
pytest -q
```
