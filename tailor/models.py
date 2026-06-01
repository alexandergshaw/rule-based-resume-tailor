"""Pydantic models used across the tailoring pipeline."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ExperienceRole(BaseModel):
    """Resume experience role metadata."""

    role_id: str
    company: str
    title: str
    start_date: str
    end_date: str
    location: str | None = None


class Project(BaseModel):
    """Resume project entry."""

    id: str
    name: str
    description: str
    skills: list[str] = Field(default_factory=list)


class EducationEntry(BaseModel):
    """Education entry."""

    institution: str
    degree: str
    year: str


class ResumeProfile(BaseModel):
    """Structured source-of-truth resume profile."""

    name: str
    contact: dict[str, str]
    summary_variants: list[str]
    skills: dict[str, list[str]]
    experience: list[ExperienceRole]
    projects: list[Project]
    education: list[EducationEntry]
    certifications: list[str]


class Bullet(BaseModel):
    """Prewritten resume bullet metadata."""

    id: str
    role_id: str
    company: str
    target_category: str
    text: str
    skills: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    seniority_level: str
    priority: int = 0
    allowed_sections: list[str] = Field(default_factory=lambda: ["experience"])


class SkillEntry(BaseModel):
    """Taxonomy record for one canonical skill."""

    aliases: list[str] = Field(default_factory=list)
    category: str


class SkillTaxonomy(BaseModel):
    """Taxonomy map keyed by canonical skill name."""

    skills: dict[str, SkillEntry]

    @classmethod
    def from_raw(cls, raw: dict[str, Any]) -> "SkillTaxonomy":
        return cls(skills=raw)


class JobPosting(BaseModel):
    """Parsed job posting text and metadata."""

    source_path: str
    text: str
    normalized_text: str
    title: str | None = None
    company: str | None = None


class ExtractedKeywords(BaseModel):
    """Keyword extraction results for job matching."""

    required_skills: list[str]
    preferred_skills: list[str]
    keywords: list[str]
    responsibility_terms: list[str]


class ScoredBullet(BaseModel):
    """Bullet with total score and breakdown."""

    bullet: Bullet
    score: float
    explanation: list[str] = Field(default_factory=list)


class TailoredResume(BaseModel):
    """Final selected resume content before rendering."""

    profile_name: str
    contact: dict[str, str]
    summary: str
    skills: dict[str, list[str]]
    experience: list[dict[str, Any]]
    projects: list[Project]
    education: list[EducationEntry]
    certifications: list[str]


class ATSReport(BaseModel):
    """ATS-style analysis summary."""

    matched_skills: list[str]
    missing_skills: list[str]
    keyword_coverage_percentage: float
    section_completeness: dict[str, bool]
    overall_score: float
    warnings: list[str]
