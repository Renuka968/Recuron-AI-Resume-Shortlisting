from __future__ import annotations

import unittest

from job_config import JobProfile
from resume_parser import Candidate, rank_candidates


class ResumeParserTests(unittest.TestCase):
    def test_rank_candidates_orders_by_evidence(self) -> None:
        profile = JobProfile(
            title="Developer",
            required_skills=("Python", "SQL"),
            preferred_skills=("Docker",),
            minimum_experience=3,
        )
        strong = Candidate(
            name="Strong",
            email="",
            phone="",
            experience_years=5,
            skills=("Python", "SQL", "Docker"),
            text="",
            source="strong.pdf",
        )
        weak = Candidate(
            name="Weak",
            email="",
            phone="",
            experience_years=1,
            skills=("Python",),
            text="",
            source="weak.pdf",
        )

        ranked = rank_candidates([weak, strong], profile)

        self.assertEqual(ranked[0].candidate.name, "Strong")
        self.assertGreater(ranked[0].total, ranked[1].total)

    def test_missing_skills_are_reported(self) -> None:
        profile = JobProfile(
            title="Developer",
            required_skills=("Python", "SQL"),
            preferred_skills=("Docker",),
            minimum_experience=3,
        )
        candidate = Candidate(
            name="Partial",
            email="",
            phone="",
            experience_years=3,
            skills=("Python",),
            text="",
            source="partial.pdf",
        )

        result = rank_candidates([candidate], profile)[0]

        self.assertEqual(result.missing_required, ("SQL",))
        self.assertEqual(result.missing_preferred, ("Docker",))


if __name__ == "__main__":
    unittest.main()
