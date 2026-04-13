"""
test_analyzer.py – Unit tests for the Resume Analyzer core logic
"""

import unittest
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from resume_analyzer import (
    preprocess,
    tokenize,
    extract_skills,
    extract_email,
    extract_phone,
    extract_name,
    extract_experience_years,
    compute_match_score,
    generate_suggestions,
    build_report,
)


class TestPreprocessing(unittest.TestCase):

    def test_lowercase(self):
        self.assertEqual(preprocess("PYTHON Django"), "python django")

    def test_punctuation_removal(self):
        result = preprocess("Python, Java! SQL.")
        self.assertNotIn(",", result)
        self.assertNotIn("!", result)

    def test_stopword_removal(self):
        tokens = tokenize("I am a python developer")
        self.assertNotIn("i", tokens)
        self.assertNotIn("a", tokens)
        self.assertIn("python", tokens)
        self.assertIn("developer", tokens)


class TestExtraction(unittest.TestCase):

    def test_email_extraction(self):
        text = "Contact me at john.doe@example.com for more info"
        self.assertEqual(extract_email(text), "john.doe@example.com")

    def test_phone_extraction(self):
        text = "Phone: +91-9876543210"
        self.assertIn("9876543210", extract_phone(text))

    def test_name_extraction(self):
        text = "Alice Johnson\nalice@email.com\nDeveloper"
        self.assertEqual(extract_name(text), "Alice Johnson")

    def test_experience_years(self):
        text = "I have 3 years of experience in software development"
        self.assertEqual(extract_experience_years(text), "3+ years")

    def test_experience_fresher(self):
        text = "Recent graduate seeking entry-level position"
        self.assertEqual(extract_experience_years(text), "Fresher / Not specified")

    def test_skills_from_text(self):
        text = "Proficient in Python, Django, SQL and Docker"
        skills = extract_skills(text)
        self.assertIn("python", skills)
        self.assertIn("sql", skills)
        self.assertIn("docker", skills)

    def test_multiword_skills(self):
        text = "Experience with machine learning and deep learning"
        skills = extract_skills(text)
        self.assertIn("machine learning", skills)
        self.assertIn("deep learning", skills)


class TestScoring(unittest.TestCase):

    def test_perfect_match(self):
        skills = {"python", "sql", "docker"}
        result = compute_match_score(skills, skills)
        self.assertEqual(result["score"], 100.0)
        self.assertEqual(len(result["missing_skills"]), 0)

    def test_no_match(self):
        resume = {"python"}
        jd     = {"java", "kotlin"}
        result = compute_match_score(resume, jd)
        self.assertEqual(result["score"], 0.0)

    def test_partial_match(self):
        resume = {"python", "sql"}
        jd     = {"python", "sql", "docker"}
        result = compute_match_score(resume, jd)
        self.assertAlmostEqual(result["score"], 66.67, places=1)
        self.assertIn("docker", result["missing_skills"])

    def test_empty_jd(self):
        result = compute_match_score({"python"}, set())
        self.assertEqual(result["score"], 0.0)


class TestSuggestions(unittest.TestCase):

    def test_high_score(self):
        suggestions = generate_suggestions(set(), 85.0)
        self.assertTrue(any("Great match" in s for s in suggestions))

    def test_missing_skills_listed(self):
        missing = {"kubernetes", "terraform"}
        suggestions = generate_suggestions(missing, 55.0)
        joined = "\n".join(suggestions)
        self.assertIn("Kubernetes", joined)
        self.assertIn("Terraform", joined)


class TestFullReport(unittest.TestCase):

    RESUME = (
        "Jane Smith\njane@example.com\n+91-9001234567\n"
        "B.Tech Computer Science 2024\n"
        "Skills: Python, Flask, SQL, Git, REST API\n"
    )
    JD = (
        "Required: Python, Django, SQL, Docker, REST API, Kubernetes\n"
        "Nice to have: AWS, Machine Learning\n"
    )

    def test_report_contains_name(self):
        report = build_report(self.RESUME, self.JD)
        self.assertIn("Jane Smith", report)

    def test_report_contains_score(self):
        report = build_report(self.RESUME, self.JD)
        self.assertIn("MATCH SCORE", report)


if __name__ == "__main__":
    unittest.main(verbosity=2)
