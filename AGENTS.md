# Portfolio Agent Notes

This file captures implementation decisions for the Flask portfolio app in this repository.

## Current Product Decisions

- Keep a single visual theme across all endpoint pages using the existing light blue/clean style from page 1.
- Keep all five endpoints active: `/1`, `/2`, `/3`, `/4`, `/5`.
- On `/2`, do not render the NAU sample table under the scraper card.
- `/3` should show only:
  - the NBA image gallery
  - the AI course findings table
- Do not re-add the two top dashboard charts on `/3` unless explicitly requested.
- `/4` is a case-studies page and should use challenge/role/process/outcomes format for featured projects.
- `/5` is a cross-project build-notes page (not NAU-only) and should cover all showcased projects.

## `/3` NBA Gallery Rules

- Use exactly two images in the gallery:
  - `static/images/nba_plots/shot_difficulty_vs_actual_efficiency.png`
  - `static/images/nba_plots/player_archetypes_scatter.png`
- Gallery layout must be responsive and fit cleanly on desktop/mobile:
  - keep the framed image container (`.plot-media`)
  - keep `img` width fluid with `height: auto`
  - avoid overflow/cropping

## Content Accuracy Rules

- Keep project descriptions factual and consistent with real work.
- NAU Course Catalog Scraper:
  - Selenium + PDF prefix extraction + cleaning + CSV/export analysis flow
  - AI/ethics analysis in R Markdown
  - supports high-precision and broad recall analysis scripts plus ethics analysis
  - not presented as a SQLite storage project
- NBA Shot Data Engineering Package:
  - multi-source ingestion + cleaning + schema validation
  - rerunnable load/upsert behavior in SQLite
  - GAM modeling, clustering, and shot-archetype analysis
- Any NAU pipeline wording must remain CSV/report based (not NAU SQLite load claims).

## Naming Preferences

- Keep project name: `NBA Shot Data Engineering Package`
- Keep project name: `NAU Course Catalog Scraper`

## Run/Test Commands

- Install deps: `pip install -r requirements.txt`
- Run app: `export FLASK_APP=app.py && flask run --port 5001`
- Run tests: `python3 tests/test_routes.py`

## Deployment Notes

- Deployment target is Azure **Web App** (not Azure Static Web Apps).
- GitHub workflow: `.github/workflows/azure-webapp-deploy.yml`
- Required GitHub config:
  - Secret: `AZURE_WEBAPP_PUBLISH_PROFILE`
  - Variable: `AZURE_WEBAPP_NAME`
- Azure Web App startup command should be:
  - `gunicorn --bind=0.0.0.0 --timeout 600 app:app`

## October 2026 migration

The user requested GitHub Pages hosting. `.github/workflows/pages.yml` is the primary deployment workflow; Azure is manual-only for rollback. Build static output with `python build_static.py` (see the November 2026 note for the base path). Retain the existing page style and factual content rules. Current routes follow the README; the numbered legacy routes redirect.

## November 2026: apex hosting, data files, digital-twin positioning

- The repository is `kalebcoleman/kalebcoleman.github.io` and the site is served from `https://kalebcoleman.github.io/` (base path `/`). `build_static.py` also writes `/portfolio/...` redirect pages and a `404.html` so old `/portfolio/` links keep working.
- Content lives in `data/projects.yaml` (projects and home-page layout) and `data/site.yaml` (profile, skills, experience, education). Add or edit projects there, not in `app.py` or the templates.
- Positioning: digital twins across systems (Unitree G1, contact-rich assembly, twinsmith, quadrotor). Keep every claim scoped to simulation unless hardware results exist, and keep the upstream credits.
- Do not use brick-stacking framing. BrickSim is named only as a credit. LEGO appears only for the contact-assembly ROS 2 package, next to the statement that those checks used fake hardware and have not been run on the robot.
- Never link private repositories. The two-arm UR5e test (`rise-two-arm-research`) was removed from the site and made private in November 2026; do not re-add it. `ur5e-real2sim2real` and the quadrotor repository stay unlinked. The image reconstruction project is older coursework and stays last in the data group.
- The older sections above that describe `/1` to `/5` page content and the NBA gallery predate the current site; the numbered routes only redirect now.

## November 2026: NVIDIA AV and robotics materials

The G1 fall-to-walk figures are the simulation counts in `g1-locomotion-lab` `docs/RESULTS.md` (51.6% of 750, baseline 28.7% of 749). Quadrotor success counts are the team's Nov 16, 2026 simulation update, not a final report: 205, 224, and 248 of 300. Write the quadrotor work as "we" (joint work with John Lok): we designed and improved a prescribed-time controller in simulation, which achieved the best score among all class teams on the disturbance benchmark, and we are working toward a publication. Do not say the team placed first, won a competition, or flew the vehicle. Do not link private repositories or Drive files, and do not add a quadrotor comparison chart.

## December 2026: three groups, plus a collapsed older-work list

This supersedes the November project-order note. `data/projects.yaml` `sections` is the order on the home page and the projects page:

1. Hardware and thesis: UR5e scene scan (in progress, no link, no private media, no validated loop, no Jenga results) and `quadrotor-control` (keep that slug; the résumé links `#quadrotor-control`).
2. Polished data and AI: nba-modeling, nba-data, datafest-2026, halma-ai.
3. Tooling and side projects, the smaller tier: twinsmith, g1-locomotion-lab, and contact-assembly-lab. Contact assembly is not in the main tier.
4. Older work is a collapsed one-line list, not deleted: `turtlebot3-ros2-lidar` (keep that slug; the résumé links it), spatialSportsR (`nba-shot-package`), the NAU capstone (`nau-capstone`, one line, not the feature panel), and ImageReconstruction (visible here, not `hidden`).

`nau-course-scraper` and `ai-multitool-assistant` stay in the YAML with `hidden: true` and are not shown. Do not add an MSU AMR card, and never link `semiconductor-amr-demo`.

Experience facts (in `data/site.yaml`; the résumé PDF is already rebuilt on master — do not edit `resume/` or `static/resume.pdf` in this reorder):

- GRIC: "Information Systems Security Analyst Intern", June 2026 – December 2026 (never "Present"). Keep the ServiceNow, Active Directory, device, Duo, Cisco, Mimecast, and training duties already on the page. Product names allowed: Duo, Cisco, Mimecast, and ServiceNow. Do not say "confidential information".
- RISE Lab: unpaid M.S. research starting August 2026, not a GRA. Do not use the title "Researcher, RISE Lab".
- Walmart: "Online Grocery Associate", January 2019 – August 2021, title and dates only.

