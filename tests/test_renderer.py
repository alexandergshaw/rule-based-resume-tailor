from pathlib import Path

from tailor.models import EducationEntry, Project, TailoredResume
from tailor.renderer import render_markdown


def test_render_markdown_outputs_name(tmp_path: Path) -> None:
    resume = TailoredResume(
        profile_name="Alex Shaw",
        contact={"email": "a@example.com"},
        summary="Summary",
        skills={"frontend": ["React"]},
        experience=[{"role_id": "r1", "company": "C", "title": "T", "start_date": "2020", "end_date": "Now", "location": None, "bullets": [{"id": "b", "text": "Built app", "score": 2.0, "explanation": []}]}],
        projects=[Project(id="p", name="Project", description="Desc", skills=[])],
        education=[EducationEntry(institution="U", degree="BS", year="2020")],
        certifications=[],
    )

    template_dir = Path(__file__).resolve().parent.parent / "templates"
    output_path = tmp_path / "resume.md"
    render_markdown(resume, output_path, template_dir)

    assert "Alex Shaw" in output_path.read_text(encoding="utf-8")
