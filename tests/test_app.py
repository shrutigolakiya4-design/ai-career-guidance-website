"""Automated tests for routes, recommendation engines, and JSON API."""

import unittest

from app import app
from career_model import MODEL_METADATA, predict_careers, recommend_with_mode
from recommender import CAREERS, recommend_careers


class CareerGuidanceAppTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_pages_render_ok(self):
        routes = [
            "/",
            "/assessment",
            "/careers",
            "/careers/software-developer",
            "/careers/data-analyst",
            "/careers/cybersecurity-analyst",
            "/roadmaps",
            "/roadmaps?career=ui-ux-designer",
            "/methodology",
        ]
        for route in routes:
            with self.subTest(route=route):
                resp = self.client.get(route)
                self.assertEqual(resp.status_code, 200)

    def test_career_filter_and_search(self):
        resp = self.client.get("/careers?category=Data+%26+AI&q=SQL")
        self.assertEqual(resp.status_code, 200)
        body = resp.get_data(as_text=True)
        self.assertIn("Data Analyst", body)
        self.assertNotIn("UI/UX Designer", body)

    def test_missing_career_returns_404(self):
        resp = self.client.get("/careers/does-not-exist")
        self.assertEqual(resp.status_code, 404)

    def test_recommend_get_redirects_to_assessment(self):
        resp = self.client.get("/recommend")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/assessment", resp.headers["Location"])

    def test_recommend_post_valid_and_empty(self):
        ok_resp = self.client.post(
            "/recommend",
            data={
                "name": "Ananya",
                "education": "Undergraduate",
                "work_style": "analytical",
                "mode": "hybrid",
                "interests": ["Data", "Mathematics"],
                "skills": ["Python", "SQL", "Statistics"],
            },
        )
        self.assertEqual(ok_resp.status_code, 200)
        html = ok_resp.get_data(as_text=True)
        self.assertIn("Career matches for Ananya", html)
        self.assertIn("Data Analyst", html)

        bad_resp = self.client.post(
            "/recommend",
            data={"name": "Empty", "education": "Diploma"},
        )
        self.assertEqual(bad_resp.status_code, 400)
        self.assertIn("Please select at least one interest or skill", bad_resp.get_data(as_text=True))

    def test_engines_return_expected_rankings(self):
        baseline = recommend_careers(["Building Apps", "Design"], ["HTML", "CSS", "JavaScript"])
        self.assertEqual(baseline[0]["title"], "Web Developer")

        ml_results = predict_careers(["Security", "Problem Solving"], ["Networking", "Linux"])
        self.assertEqual(len(ml_results), 3)
        self.assertEqual(ml_results[0]["title"], "Cybersecurity Analyst")

        hybrid = recommend_with_mode(
            ["Data", "Research"], ["Python", "Mathematics", "Statistics"], mode="hybrid"
        )
        self.assertEqual(len(hybrid["top_results"]), 3)
        self.assertEqual(len(hybrid["all_results"]), len(CAREERS))
        self.assertEqual(MODEL_METADATA["career_classes"], len(CAREERS))

    def test_json_api(self):
        health = self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.get_json()["careers"], len(CAREERS))

        all_careers = self.client.get("/api/careers?q=Docker")
        self.assertEqual(all_careers.status_code, 200)

        detail = self.client.get("/api/careers/web-developer")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.get_json()["title"], "Web Developer")

        rec = self.client.post(
            "/api/recommend",
            json={
                "interests": ["Automation", "Problem Solving"],
                "skills": ["Testing", "Python", "Git"],
                "mode": "ml",
            },
        )
        self.assertEqual(rec.status_code, 200)
        data = rec.get_json()
        self.assertEqual(data["mode"], "ml")
        self.assertEqual(data["top_results"][0]["title"], "QA & Automation Engineer")

        bad_rec = self.client.post("/api/recommend", json={"interests": [], "skills": []})
        self.assertEqual(bad_rec.status_code, 400)


if __name__ == "__main__":
    unittest.main()
