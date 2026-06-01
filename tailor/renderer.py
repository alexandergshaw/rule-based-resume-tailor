"""Template-based resume rendering outputs."""

from __future__ import annotations

import logging
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from tailor.models import TailoredResume

logger = logging.getLogger(__name__)


def _jinja_env(template_dir: Path) -> Environment:
    return Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(enabled_extensions=("html", "xml")),
        trim_blocks=True,
        lstrip_blocks=True,
    )


def _render_template(template_dir: Path, template_name: str, context: dict[str, object]) -> str:
    env = _jinja_env(template_dir)
    template = env.get_template(template_name)
    return template.render(**context)


def render_markdown(resume: TailoredResume, output_path: Path, template_dir: Path) -> Path:
    content = _render_template(template_dir, "resume_template.md.j2", {"resume": resume})
    output_path.write_text(content, encoding="utf-8")
    return output_path


def render_html(resume: TailoredResume, output_path: Path, template_dir: Path) -> Path:
    content = _render_template(template_dir, "resume_template.html.j2", {"resume": resume})
    output_path.write_text(content, encoding="utf-8")
    return output_path


def render_docx(resume: TailoredResume, output_path: Path) -> Path:
    try:
        from docx import Document
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("python-docx is required for DOCX export") from exc

    doc = Document()
    doc.add_heading(resume.profile_name, level=0)
    doc.add_paragraph(" | ".join(f"{k}: {v}" for k, v in resume.contact.items()))
    doc.add_paragraph(resume.summary)

    doc.add_heading("Skills", level=1)
    for category, skills in resume.skills.items():
        doc.add_paragraph(f"{category}: {', '.join(skills)}")

    doc.add_heading("Experience", level=1)
    for role in resume.experience:
        doc.add_paragraph(f"{role['title']} — {role['company']} ({role['start_date']} to {role['end_date']})")
        for bullet in role["bullets"]:
            doc.add_paragraph(bullet["text"], style="List Bullet")

    doc.save(output_path)
    return output_path


def render_pdf_from_html(html_path: Path, output_path: Path) -> Path | None:
    try:
        from weasyprint import HTML  # type: ignore
    except Exception:
        logger.warning("WeasyPrint unavailable; skipping PDF export and keeping HTML fallback")
        return None

    HTML(filename=str(html_path)).write_pdf(str(output_path))
    return output_path


def render_resume(
    resume: TailoredResume,
    output_base: Path,
    formats: list[str],
    template_dir: Path,
) -> dict[str, str]:
    """Render resume to requested output formats."""
    output_base.parent.mkdir(parents=True, exist_ok=True)

    rendered: dict[str, str] = {}
    html_path: Path | None = None

    for fmt in formats:
        fmt_lower = fmt.lower()
        if fmt_lower == "md":
            path = output_base.with_suffix(".md")
            render_markdown(resume, path, template_dir)
            rendered["md"] = str(path)
        elif fmt_lower == "html":
            html_path = output_base.with_suffix(".html")
            render_html(resume, html_path, template_dir)
            rendered["html"] = str(html_path)
        elif fmt_lower == "docx":
            path = output_base.with_suffix(".docx")
            render_docx(resume, path)
            rendered["docx"] = str(path)
        elif fmt_lower == "pdf":
            if html_path is None:
                html_path = output_base.with_suffix(".html")
                render_html(resume, html_path, template_dir)
                rendered.setdefault("html", str(html_path))
            path = output_base.with_suffix(".pdf")
            pdf_path = render_pdf_from_html(html_path, path)
            if pdf_path:
                rendered["pdf"] = str(pdf_path)
        else:
            raise ValueError(f"Unsupported output format: {fmt}")

    return rendered
