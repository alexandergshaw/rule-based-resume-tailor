"""CLI entry point for rule-based resume tailoring."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from tailor.ats_analyzer import analyze_ats
from tailor.job_parser import parse_job_posting
from tailor.keyword_extractor import extract_keywords
from tailor.models import Bullet, ResumeProfile, SkillTaxonomy
from tailor.renderer import render_resume
from tailor.scoring import score_bullets
from tailor.selector import select_resume_content
from tailor.utils import load_json, load_yaml, write_json

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Create argument parser."""
    parser = argparse.ArgumentParser(description="Rule-based resume tailor")
    parser.add_argument("--job", required=True, help="Path to job posting (.txt or .md)")
    parser.add_argument("--profile", required=True, help="Path to resume_profile.json")
    parser.add_argument("--bullets", required=True, help="Path to bullet_bank.json")
    parser.add_argument("--skills", required=True, help="Path to skill_taxonomy.json")
    parser.add_argument("--config", default="tailor_config.yaml", help="Path to tailoring config YAML")
    parser.add_argument("--output", required=True, help="Output file base path (without extension)")
    parser.add_argument("--format", nargs="+", default=None, help="Formats: md html docx pdf")
    return parser


def run_pipeline(args: argparse.Namespace) -> dict[str, object]:
    """Run full tailoring pipeline and write outputs."""
    job = parse_job_posting(args.job)
    profile = ResumeProfile.model_validate(load_json(args.profile))
    bullets = [Bullet.model_validate(item) for item in load_json(args.bullets)]
    taxonomy = SkillTaxonomy.from_raw(load_json(args.skills))

    config = load_yaml(args.config)
    weights = config.get("scoring_weights", {})
    max_bullets_per_role = int(config.get("max_bullets_per_role", 3))
    max_skills_per_category = int(config.get("max_skills_per_category", 5))
    fallback_config = config.get("fallback_behavior", {})
    fallback_enabled = bool(fallback_config.get("enabled", True))
    min_score_threshold = float(fallback_config.get("min_score_threshold", 6.0))
    output_formats = args.format or config.get("output_formats", ["md", "html", "docx"])

    extracted = extract_keywords(job, taxonomy)
    scored = score_bullets(bullets, extracted, taxonomy, job, weights)

    tailored = select_resume_content(
        profile=profile,
        scored_bullets=scored,
        extracted=extracted,
        max_bullets_per_role=max_bullets_per_role,
        max_skills_per_category=max_skills_per_category,
        fallback_enabled=fallback_enabled,
        min_score_threshold=min_score_threshold,
    )

    output_base = Path(args.output)
    template_dir = Path(__file__).resolve().parent.parent / "templates"
    rendered = render_resume(tailored, output_base, output_formats, template_dir)

    ats_report = analyze_ats(tailored, extracted)
    write_json(output_base.parent / "ats_report.json", ats_report.model_dump())

    scoring_payload = {
        "job": job.model_dump(),
        "keywords": extracted.model_dump(),
        "scored_bullets": [item.model_dump() for item in scored],
    }
    write_json(output_base.parent / "scoring_report.json", scoring_payload)

    return {
        "rendered_outputs": rendered,
        "ats_report": ats_report.model_dump(),
        "selected_summary": tailored.summary,
    }


def main() -> None:
    """CLI main function."""
    parser = build_parser()
    args = parser.parse_args()
    result = run_pipeline(args)
    logger.info("Generated outputs: %s", ", ".join(f"{k}={v}" for k, v in result["rendered_outputs"].items()))


if __name__ == "__main__":
    main()
