import re
import sys
from html import escape
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import app as portfolio  # noqa: E402
from app import PAGE_DESCRIPTIONS, PAGE_SECTIONS, PROFILE, PROJECTS, SKILLS, STATUS_LABELS, app, resolved_sections  # noqa: E402

# twinsmith's former name, in any case and with a hyphen, underscore or space; spelled as a pattern so the repository never contains it.
OLD_PROJECT_NAME = re.compile(r"isaac[- _]mcp", re.IGNORECASE)


class PortfolioRouteTests(unittest.TestCase):
    def setUp(self) -> None:
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_primary_routes_render(self) -> None:
        route_markers = {
            "/home": b"Real robots first",
            "/projects": b"Selected work",
            "/skills": b"Technical toolkit",
            "/experience": b"Applied work, research direction, and recognition",
            "/contact": b"Get in touch",
        }

        for route, marker in route_markers.items():
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertIn(marker, response.data)

    def test_root_redirects_to_home(self) -> None:
        response = self.client.get("/", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/home"))

    def test_resume_redirects_to_repo_pdf(self) -> None:
        response = self.client.get("/resume", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/static/resume.pdf"))

    def test_legacy_routes_redirect_to_new_pages(self) -> None:
        redirect_targets = {
            "/1": "/home",
            "/2": "/projects",
            "/3": "/projects",
            "/4": "/experience",
            "/5": "/projects",
        }

        for route, target in redirect_targets.items():
            with self.subTest(route=route):
                response = self.client.get(route, follow_redirects=False)
                self.assertEqual(response.status_code, 302)
                self.assertTrue(response.headers["Location"].endswith(target))

    def test_capstone_is_an_archive_line_not_a_feature_panel(self) -> None:
        projects = self.client.get("/projects").get_data(as_text=True)
        self.assertIn('id="nau-capstone"', projects)
        self.assertNotIn("nau-capstone-poster", projects)
        self.assertNotIn("layout: feature", projects)
        self.assertFalse(next(p for p in PROJECTS if p["slug"] == "nau-capstone").get("layout"))

    def test_nba_modeling_project_links_render(self) -> None:
        response = self.client.get("/projects")
        self.assertEqual(response.status_code, 200)
        for marker in (
            b"Leakage-Aware NBA Win Modeling",
            b"https://kalebcoleman.github.io/nba-modeling/",
            b"https://kalebcoleman.github.io/nba-modeling/paper/paper.pdf",
            b"https://github.com/kalebcoleman/nba-data",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, response.data)

    def test_curated_content_is_exposed(self) -> None:
        self.assertGreaterEqual(len(PROJECTS), 6)
        self.assertGreaterEqual(len(SKILLS), 5)

        projects_page = self.client.get("/projects").get_data(as_text=True)
        for shown in (
            "UR5e Scene Scan to Simulation",
            "S500 Prescribed-Time Controller",
            "Leakage-Aware NBA Win Modeling",
            "NBAData",
            "DataFest 2026",
            "Halma AI",
            "twinsmith",
            "Unitree G1 Locomotion",
            "Contact-Rich Robotic Assembly",
            "TurtleBot3",
            "NBA Shot Data Engineering Package",
            "NAU Capstone on Shot Difficulty",
            "Diffusion and Autoencoder Image Models",
        ):
            with self.subTest(shown=shown):
                self.assertIn(shown, projects_page)
        for hidden in ("AI Multitool Assistant", "NAU Course Catalog Scraper", "submission-template", "Build Notes Across Portfolio Projects"):
            with self.subTest(hidden=hidden):
                self.assertNotIn(hidden, projects_page)

    def test_navigation_and_resume_action_present(self) -> None:
        home_page = self.client.get("/home")
        self.assertEqual(home_page.status_code, 200)
        self.assertIn(b"Primary navigation", home_page.data)
        self.assertIn(b"Resume", home_page.data)

    def _layout_slugs(self) -> list[str]:
        return [slug for section in PAGE_SECTIONS for slug in section["slugs"]]

    def test_home_layout_is_deliberate_and_media_follows_projects(self) -> None:
        slugs = [project["slug"] for project in PROJECTS]
        self.assertEqual(len(slugs), len(set(slugs)))
        layout = self._layout_slugs()
        visible = [project["slug"] for project in PROJECTS if not project.get("hidden")]
        self.assertEqual(layout, visible)
        self.assertEqual(
            {project["slug"] for project in PROJECTS if project.get("hidden")},
            {"nau-course-scraper", "ai-multitool-assistant"},
        )
        self.assertEqual(len(layout), len(set(layout)))
        for project in PROJECTS:
            for ref in filter(None, [project.get("image"), project.get("media"), *(project.get("gallery") or []), *(project.get("figures") or [])]):
                with self.subTest(project=project["slug"], media=ref.get("src") or ref.get("file")):
                    self.assertTrue((PROJECT_ROOT / "static" / (ref.get("src") or ref.get("file"))).is_file())
                    self.assertGreater(len(ref["alt"]), 30)
        coming_soon = next(project for project in PROJECTS if project["slug"] == "ur5e-real2sim")
        quadrotor = next(project for project in PROJECTS if project["slug"] == "quadrotor-control")
        for unlinked in (coming_soon, quadrotor):
            self.assertFalse(unlinked.get("repo_url"))
            self.assertFalse(unlinked.get("media"))
        # Reordering a section keeps each project's own media attached to it.
        hardware = PAGE_SECTIONS[0]
        original = list(hardware["slugs"])
        hardware["slugs"] = list(reversed(original))
        try:
            html = self.client.get("/home").get_data(as_text=True)
        finally:
            hardware["slugs"] = original
        for project in resolved_sections()[0]["projects"]:
            card = html.split(f'id="sec-{project["slug"]}"')[0].rsplit("<article", 1)[1]
            if project.get("media"):
                self.assertIn(project["media"]["src"], card)
            else:
                self.assertIn(project["placeholder"], card)

    def test_pages_lead_with_hardware_then_data_then_tooling(self) -> None:
        order = (
            "UR5e Scene Scan to Simulation",
            "S500 Prescribed-Time Controller",
            "Leakage-Aware NBA Win Modeling",
            "NBAData",
            "DataFest",
            "Halma AI",
            "Tooling and side projects",
            ">twinsmith<",
            "Unitree G1 Locomotion",
            "Contact-Rich Robotic Assembly",
            "Older work",
            "TurtleBot3",
            "NBA Shot Data Engineering Package",
            "NAU Capstone on Shot Difficulty",
            "Diffusion and Autoencoder Image Models",
        )
        for route in ("/home", "/projects"):
            page = self.client.get(route).get_data(as_text=True)
            positions = [page.index(marker) for marker in order]
            with self.subTest(route=route):
                self.assertEqual(positions, sorted(positions))
        projects = self.client.get("/projects").get_data(as_text=True)
        self.assertIn('id="quadrotor-control"', projects)
        self.assertIn('id="turtlebot3-ros2-lidar"', projects)
        self.assertEqual(
            [section["id"] for section in PAGE_SECTIONS],
            ["hardware", "data", "tooling", "older"],
        )
        tooling = next(section for section in PAGE_SECTIONS if section["id"] == "tooling")
        self.assertIn("contact-assembly-lab", tooling["slugs"])
        self.assertNotIn("contact-assembly-lab", PAGE_SECTIONS[0]["slugs"])

    def test_image_reconstruction_is_a_minor_older_project(self) -> None:
        older = next(section["slugs"] for section in PAGE_SECTIONS if section["id"] == "older")
        self.assertEqual(older[-1], "image-reconstruction")
        project = next(p for p in PROJECTS if p["slug"] == "image-reconstruction")
        self.assertFalse(project.get("hidden"))
        self.assertEqual(project["badge"], "Older coursework")
        for group in SKILLS:
            self.assertNotIn("ImageReconstruction", str(group.get("evidence", "")))

    def test_video_media_is_accessible_and_light(self) -> None:
        home = self.client.get("/home").get_data(as_text=True)
        projects = self.client.get("/projects").get_data(as_text=True)
        self.assertNotIn("autoplay", home)
        self.assertNotIn("autoplay", projects)
        self.assertIn("media/contact-assembly-bridge.mp4", projects)
        self.assertIn('preload="none"', projects)
        size = (PROJECT_ROOT / "static" / "media" / "contact-assembly-bridge.mp4").stat().st_size
        self.assertLess(size, 1_000_000)

    def test_contact_assembly_is_scoped_and_credited(self) -> None:
        html = self.client.get("/projects").get_data(as_text=True)
        for marker in (
            "https://github.com/kalebcoleman/contact-assembly-lab", "docs/STRUCTURES.md", "ros2/README.md",
            "21 of 29", "fake hardware", "has not been run on the robot",
            "Intelligent Control Lab", "LEGO",
        ):
            self.assertIn(marker, html)

    def test_g1_project_uses_the_published_evaluation(self) -> None:
        html = self.client.get("/projects").get_data(as_text=True)
        for marker in (
            "https://github.com/kalebcoleman/g1-locomotion-lab",
            "51.6%", "387 of 750", "28.7%", "215 of 749", "docs/RESULTS.md",
            "Not a hardware result",
        ):
            self.assertIn(marker, html)
        # The older 16-episode twinsmith walking figures are gone.
        self.assertNotIn("16 episodes", html)
        self.assertNotIn("39% of episodes", html)

    def test_claims_stay_scoped(self) -> None:
        text = " ".join(self.client.get(r).get_data(as_text=True) for r in ("/home", "/projects", "/experience", "/skills"))
        self.assertNotIn("Researcher, RISE Lab", text)
        self.assertNotIn("self-calibrating", text.lower())
        self.assertIn("digital twin", text.lower())
        self.assertIn("is not validated", text)
        self.assertIn("no Jenga results", text)
        self.assertIn("Coming soon", text)
        self.assertIn("205", text)
        self.assertIn("224", text)
        self.assertIn("248", text)
        self.assertIn("Nothing has flown", text)
        self.assertNotIn("battery", text.lower())
        self.assertNotIn("John Lok led", text)
        self.assertNotIn("led controller", text.lower())
        self.assertNotIn("My part", text)
        self.assertNotIn("energy-aware", text.lower())
        self.assertNotIn("SUCCEEDED", text)
        self.assertNotIn("PCA", text)
        self.assertNotIn("within the 20 ms", text.lower())
        self.assertNotIn("met the 20 ms", text.lower())

    def test_brick_framing_stays_scoped_to_the_ros2_package(self) -> None:
        for route in ("/home", "/projects", "/skills", "/experience", "/contact"):
            text = self.client.get(route).get_data(as_text=True).lower()
            with self.subTest(route=route):
                self.assertNotIn("brick stacking", text)
                self.assertNotIn("brick", text.replace("bricksim", ""))
        # LEGO is the ROS 2 package's own word, and only next to the fake-hardware limit.
        projects = self.client.get("/projects").get_data(as_text=True)
        self.assertIn("LEGO", projects)
        self.assertIn("fake hardware", projects)
        self.assertLess(projects.lower().count("lego"), 8)

    def test_private_team_repository_is_not_exposed(self) -> None:
        text = self.client.get("/projects").get_data(as_text=True)
        self.assertNotIn("ClearCastLLC", text)
        self.assertNotIn("PrescribedTimeDroneController", text)
        self.assertNotIn("ur5e-real2sim2real", text)

    def test_twinsmith_project_and_status_labels(self) -> None:
        html = self.client.get("/projects").get_data(as_text=True)
        self.assertIn("https://github.com/kalebcoleman/twinsmith", html)
        self.assertIn("11.64 s", html)
        self.assertIn("5.63 s", html)
        self.assertIn("29 clips", html)
        self.assertNotIn("15,178", html)
        self.assertNotIn("PhysX-only", html)
        self.assertNotIn("129 tools", html)
        self.assertIsNone(OLD_PROJECT_NAME.search(html))
        for label in STATUS_LABELS.values():
            self.assertIn(label, html)
        for project in PROJECTS:
            if project["slug"] in ("g1-locomotion-lab", "contact-assembly-lab", "twinsmith", "quadrotor-control"):
                self.assertEqual(set(project["status"]), {"simulated", "developing", "planned"})
        for route in ("/home", "/projects", "/skills", "/experience", "/contact"):
            page = self.client.get(route).get_data(as_text=True)
            with self.subTest(route=route):
                self.assertIsNone(OLD_PROJECT_NAME.search(page))
                self.assertNotIn("129 tools", page)

    def test_seo_description_reflects_current_work(self) -> None:
        html = self.client.get("/home").get_data(as_text=True)
        self.assertIn(f'<meta name="description" content="{PROFILE["site_description"]}">', html)
        self.assertIn("UR5e", PROFILE["site_description"])
        self.assertIn("digital twins", PROFILE["site_description"])
        self.assertLessEqual(len(PROFILE["site_description"]), 170)

    def test_private_repositories_are_not_linked(self) -> None:
        private = (
            "ur5e-digital-twin", "ur5e-real2sim2real", "sim2real-puzzle", "rise-ur5e-twin", "bricksim-learning", "jenga-rl", "jenga-ur5e-twin", "urdf-reaching",
            "semiconductor-amr-demo", "g1-recovery", "drone-controller-validation", "PrescribedTimeDroneController",
            "BrickSim", "rise-two-arm-research", "unsupervised-machine-learning", "malware-analysis", "deep-learning-projects", "neovim-config",
            "nba-outcome-predictor", "free-builder", "free-builder-site", "portfolio",
        )
        for route in ("/home", "/projects", "/skills", "/experience", "/contact"):
            html = self.client.get(route).get_data(as_text=True)
            for name in private:
                with self.subTest(route=route, repo=name):
                    self.assertNotIn(f"github.com/kalebcoleman/{name}", html)
            with self.subTest(route=route, link="old /portfolio/ path"):
                self.assertNotIn("kalebcoleman.github.io/portfolio", html)
            with self.subTest(route=route, removed="two-arm test"):
                self.assertNotIn("rise-two-arm-research", html)
                self.assertNotIn("two-arm", html.lower())
                self.assertNotIn("shared-bar", html.lower())

    def test_x_profile_is_linked(self) -> None:
        for route in ("/home", "/contact"):
            with self.subTest(route=route):
                self.assertIn("https://x.com/kalebcoIeman", self.client.get(route).get_data(as_text=True))

    def test_every_project_entry_is_complete(self) -> None:
        for project in PROJECTS:
            with self.subTest(project=project.get("slug")):
                for key in ("slug", "name", "repo_name", "summary", "stack"):
                    self.assertTrue(project.get(key), key)
                for link in project.get("links", []):
                    self.assertTrue(link.get("label"))
                    self.assertTrue(bool(link.get("url")) != bool(link.get("file")))
                    if link.get("file"):
                        self.assertTrue((PROJECT_ROOT / "static" / link["file"]).is_file())
        for slug in self._layout_slugs():
            project = next(p for p in PROJECTS if p["slug"] == slug)
            self.assertTrue(project.get("tagline"), slug)
            self.assertTrue(project.get("badge"), slug)

    def test_capstone_is_not_a_feature_layout(self) -> None:
        capstone = next(project for project in PROJECTS if project["slug"] == "nau-capstone")
        self.assertNotEqual(capstone.get("layout"), "feature")
        self.assertNotIn("nau-capstone-poster", self.client.get("/projects").get_data(as_text=True))

    def test_static_export_serves_from_root_and_redirects_old_portfolio_paths(self) -> None:
        import tempfile
        import build_static

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            build_static.build(out, "/")
            home = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="/static/css/base.css', home)
            self.assertIn('href="/projects/"', home)
            self.assertNotIn("/portfolio/", home)
            for page in ("", "home/", "projects/", "skills/", "experience/", "contact/", "resume/"):
                with self.subTest(legacy=page):
                    redirect = (out / "portfolio" / page / "index.html").read_text(encoding="utf-8")
                    self.assertIn("http-equiv=\"refresh\"", redirect)
                    self.assertNotIn("url=/portfolio", redirect)
            self.assertIn('url=/projects/"', (out / "portfolio" / "projects" / "index.html").read_text(encoding="utf-8"))
            self.assertIn("/portfolio", (out / "404.html").read_text(encoding="utf-8"))
            self.assertTrue((out / "static" / "resume.pdf").is_file())
            self.assertEqual((out / "favicon.ico").read_bytes(), (PROJECT_ROOT / "static" / "favicon.ico").read_bytes())
            for name in build_static.LEGACY_FILES:
                self.assertTrue((out / "portfolio" / "static" / name).is_file())

    ROUTES = ("/home", "/projects", "/skills", "/experience", "/contact")

    def test_phone_number_is_not_published(self) -> None:
        self.assertNotIn("phone", PROFILE)
        for route in self.ROUTES:
            html = self.client.get(route).get_data(as_text=True)
            with self.subTest(route=route):
                for needle in ("480-359", "4803598122", "tel:", "Phone"):
                    self.assertNotIn(needle, html)

    def test_recruiter_audit_trims(self) -> None:
        pages = {route: self.client.get(route).get_data(as_text=True) for route in self.ROUTES}
        everything = " ".join(pages.values())
        for gone in ("GRAMMY", "Career Accelerator", "TypeScript", "JavaScript", "/ 2026", "System identification",
                     "Model predictive control</span>", ">MPC<", "extends the portfolio", "interlocking bricks"):
            with self.subTest(gone=gone):
                self.assertNotIn(gone, everything)
        self.assertIn("halma-ai", [project["slug"] for project in PROJECTS])
        self.assertIn("S500 Prescribed-Time Controller", pages["/projects"])
        self.assertIn("Nov 16, 2026", pages["/projects"])
        self.assertIn("not a final report", pages["/projects"])
        self.assertIn("Joint work with John Lok", pages["/projects"])
        self.assertIn("June 2026 – December 2026", pages["/experience"])
        self.assertNotIn("June 2026 - Present", pages["/experience"])
        self.assertNotIn("June 2026 – Present", pages["/experience"])
        self.assertIn("disturbance benchmark", pages["/projects"])
        self.assertIn("working toward a publication", pages["/projects"])
        self.assertNotIn("placed first", everything.lower())
        self.assertNotIn("won the competition", everything.lower())
        for route, html in pages.items():
            with self.subTest(route=route):
                self.assertNotIn("brick", html.lower().replace("bricksim", ""))
                self.assertNotIn("John Lok led", html)

    def test_social_preview_and_favicon(self) -> None:
        self.assertEqual(set(PAGE_DESCRIPTIONS), {"home", "projects", "skills", "experience", "contact"})
        self.assertEqual(len(set(PAGE_DESCRIPTIONS.values())), 5)
        for route in self.ROUTES:
            html = self.client.get(route).get_data(as_text=True)
            description = PAGE_DESCRIPTIONS[route.strip("/")]
            with self.subTest(route=route):
                self.assertLessEqual(len(description), 170)
                self.assertIn(f'<meta name="description" content="{description}">', html)
                self.assertIn(f'<meta property="og:description" content="{description}">', html)
                self.assertIn('<meta property="og:image" content="https://kalebcoleman.github.io/static/images/og-card.jpg">', html)
                self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)
                self.assertIn('<meta property="og:title" content="Kaleb Coleman | ', html)
                self.assertIn('rel="icon"', html)

    def test_favicon_files_exist(self) -> None:
        for name in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "images/og-card.jpg"):
            with self.subTest(file=name):
                self.assertTrue((PROJECT_ROOT / "static" / name).is_file())
        self.assertLess((PROJECT_ROOT / "static" / "images" / "og-card.jpg").stat().st_size, 300_000)
        response = self.client.get("/favicon.ico")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[:4], b"\x00\x00\x01\x00")
        response.close()

    def test_resume_file_is_the_approved_version(self) -> None:
        # Pinned so the résumé only changes on purpose: update this hash when a new PDF is approved.
        import hashlib
        data = (PROJECT_ROOT / "static" / "resume.pdf").read_bytes()
        self.assertTrue(data.startswith(b"%PDF"))
        self.assertEqual(hashlib.sha256(data).hexdigest(), "57bd2e4c140912ccde4e1f4aa8538d1061abd3a6f5727ef81276dd5674bb7eee")

    def test_resume_links_resolve_to_the_pdf(self) -> None:
        for route in ("/home", "/projects", "/skills", "/experience", "/contact"):
            with self.subTest(route=route):
                self.assertIn('href="/resume"', self.client.get(route).get_data(as_text=True))
        import re
        pdf = (PROJECT_ROOT / "static" / "resume.pdf").read_bytes()
        links = {m.decode("latin-1") for m in re.findall(rb"/URI\s*\(([^)]*)\)", pdf)}
        slugs = {project["slug"] for project in PROJECTS}
        for link in links:
            with self.subTest(link=link):
                self.assertNotIn("/portfolio", link)
                self.assertNotIn("rise-two-arm-research", link)
                self.assertNotIn("BrickSim", link)
                if "/projects/#" in link:
                    self.assertIn(link.split("#", 1)[1], slugs)
        projects = self.client.get("/projects").get_data(as_text=True)
        self.assertIn('id="quadrotor-control"', projects)
        self.assertIn('id="turtlebot3-ros2-lidar"', projects)

if __name__ == "__main__":
    unittest.main()
