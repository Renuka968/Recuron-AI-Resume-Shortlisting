from __future__ import annotations

import argparse
from pathlib import Path

from job_config import DEFAULT_JOB
from resume_parser import parse_resume, rank_candidates


def main() -> None:
    parser = argparse.ArgumentParser(description="Rank PDF or DOCX resumes")
    parser.add_argument("resume_dir", type=Path)
    args = parser.parse_args()

    candidates = []
    for path in sorted(args.resume_dir.iterdir()):
        if path.suffix.casefold() in {".pdf", ".docx"}:
            candidates.append(parse_resume(path.name, path.read_bytes()))

    for result in rank_candidates(candidates, DEFAULT_JOB):
        print(
            f"{result.candidate.name}: {result.total:.1f}% "
            f"({', '.join(result.matched_required)})"
        )


if __name__ == "__main__":
    main()