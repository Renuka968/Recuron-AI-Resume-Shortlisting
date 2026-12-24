from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JobProfile:
    title: str
    required_skills: tuple[str, ...]
    preferred_skills: tuple[str, ...]
    minimum_experience: int


DEFAULT_JOB = JobProfile(
    title="Senior Python Developer",
    required_skills=("Python", "SQL", "Streamlit", "AWS", "Docker"),
    preferred_skills=("FastAPI", "PySpark", "Data Engineering"),
    minimum_experience=3,
)


SKILL_ALIASES = {
    "Python": ("python", "python3"),
    "SQL": ("sql", "postgresql", "postgres", "mysql", "sqlite"),
    "Streamlit": ("streamlit",),
    "AWS": ("aws", "amazon web services", "s3", "lambda"),
    "Docker": ("docker", "containers"),
    "FastAPI": ("fastapi",),
    "PySpark": ("pyspark", "spark"),
    "Data Engineering": ("data engineering", "data pipeline", "etl"),
}


def parse_skill_list(value: str) -> tuple[str, ...]:
    """Turn a comma-separated skill list into normalized, de-duplicated values."""
    skills = []
    seen = set()
    for item in value.split(","):
        skill = item.strip()
        key = skill.casefold()
        if skill and key not in seen:
            seen.add(key)
            skills.append(skill)
    return tuple(skills)