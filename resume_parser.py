from __future__ import annotations

import io
import re
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from job_config import JobProfile, SKILL_ALIASES


@dataclass(frozen=True)
class Candidate:
    name: str
    email: str
    phone: str
    experience_years: int
    skills: tuple[str, ...]
    text: str
    source: str


@dataclass(frozen=True)
class CandidateScore:
    candidate: Candidate
    total: float
    required_coverage: float
    preferred_coverage: float
    experience_score: float
    matched_required: tuple[str, ...]
    missing_required: tuple[str, ...]
    matched_preferred: tuple[str, ...]
    missing_preferred: tuple[str, ...]


def extract_text(file_name: str, data: bytes) -> str:
    """Extract resume text from PDF or DOCX bytes."""
    suffix = Path(file_name).suffix.casefold()
    if suffix == ".pdf":
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == ".docx":
        document = Document(io.BytesIO(data))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    raise ValueError("Only PDF and DOCX resumes are supported")


def extract_skills(text: str) -> tuple[str, ...]:
    """Extract canonical skill names using aliases and word boundaries."""
    normalized = text.casefold()
    found = []
    for skill, aliases in SKILL_ALIASES.items():
        if any(
            re.search(rf"(?<![\w]){re.escape(alias)}(?![\w])", normalized)
            for alias in aliases
        ):
            found.append(skill)
    return tuple(found)


def extract_experience(text: str) -> int:
    """Extract the largest explicit years-of-experience value."""
    matches = re.findall(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)", text, re.I)
    if not matches:
        return 0
    return int(max(float(value) for value in matches))


def parse_resume(file_name: str, data: bytes) -> Candidate:
    """Parse a PDF or DOCX resume into a searchable candidate record."""
    text = extract_text(file_name, data)
    clean = re.sub(r"[ \t]+", " ", text).strip()
    lines = [line.strip() for line in clean.splitlines() if line.strip()]
    name = lines[0] if lines else Path(file_name).stem.replace("_", " ").title()
    email_match = re.search(r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}", clean, re.I)
    phone_match = re.search(r"(?:\+?\d[\d\s().-]{7,}\d)", clean)
    return Candidate(
        name=name,
        email=email_match.group(0) if email_match else "",
        phone=phone_match.group(0).strip() if phone_match else "",
        experience_years=extract_experience(clean),
        skills=extract_skills(clean),
        text=clean,
        source=file_name,
    )


def score_candidate(candidate: Candidate, profile: JobProfile) -> CandidateScore:
    """Score evidence against required skills, preferred skills, and experience."""
    candidate_skills = {skill.casefold() for skill in candidate.skills}
    required = tuple(
        skill for skill in profile.required_skills if skill.casefold() in candidate_skills
    )
    missing_required = tuple(
        skill for skill in profile.required_skills if skill.casefold() not in candidate_skills
    )
    preferred = tuple(
        skill for skill in profile.preferred_skills if skill.casefold() in candidate_skills
    )
    missing_preferred = tuple(
        skill for skill in profile.preferred_skills if skill.casefold() not in candidate_skills
    )

    required_coverage = (
        len(required) / len(profile.required_skills) if profile.required_skills else 1.0
    )
    preferred_coverage = (
        len(preferred) / len(profile.preferred_skills) if profile.preferred_skills else 1.0
    )
    experience_score = min(
        candidate.experience_years / profile.minimum_experience, 1.0
    )
    total = (
        required_coverage * 70
        + preferred_coverage * 20
        + experience_score * 10
    )
    return CandidateScore(
        candidate=candidate,
        total=round(total, 1),
        required_coverage=round(required_coverage * 100, 1),
        preferred_coverage=round(preferred_coverage * 100, 1),
        experience_score=round(experience_score * 100, 1),
        matched_required=required,
        missing_required=missing_required,
        matched_preferred=preferred,
        missing_preferred=missing_preferred,
    )


def rank_candidates(
    candidates: list[Candidate], profile: JobProfile
) -> list[CandidateScore]:
    """Rank candidates from strongest evidence to weakest."""
    return sorted(
        (score_candidate(candidate, profile) for candidate in candidates),
        key=lambda result: (-result.total, result.candidate.name.casefold()),
    )