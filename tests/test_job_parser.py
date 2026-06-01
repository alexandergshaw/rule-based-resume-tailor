from pathlib import Path

from tailor.job_parser import parse_job_posting


def test_parse_job_posting_extracts_title_and_company(tmp_path: Path) -> None:
    job_file = tmp_path / "job.txt"
    job_file.write_text("Title: Frontend Engineer\nCompany: Example Co\nNeed React and TypeScript", encoding="utf-8")

    posting = parse_job_posting(job_file)

    assert posting.title == "Frontend Engineer"
    assert posting.company == "Example Co"
    assert "react" in posting.normalized_text
