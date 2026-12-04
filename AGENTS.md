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
- Do not use LEGO or brick-stacking framing. The `contact-assembly-lab` project is described as a contact-rich robotic assembly testbed; BrickSim is named only as a credit.
- Never link private repositories. The two-arm UR5e test (`rise-two-arm-research`) was removed from the site and made private in November 2026; do not re-add it. The image reconstruction project is an older coursework entry and stays last, off the home page.
- The older sections above that describe `/1` to `/5` page content and the NBA gallery predate the current site; the numbered routes only redirect now.

## November 2026: NVIDIA AV and robotics materials

Project order on the résumé, home page, and projects page is twinsmith (UR5e wrist-camera reconstruction), the quadrotor study, Unitree G1, then contact assembly and the older work. The G1 fall-to-walk figures are the simulation counts in `g1-locomotion-lab` `docs/RESULTS.md` (51.6% of 750, baseline 28.7% of 749). Quadrotor success counts are the team's Nov 16, 2026 simulation update, not a final report: 205, 224, and 248 of 300. Describe the work as a team project with John Lok: the team designed and improved a prescribed-time quadrotor controller in simulation, which achieved the best score among all class teams on the disturbance benchmark, and is working toward a publication. Do not claim Kaleb solo-designed the controller, and do not say he organized the team. Do not link private repositories or Drive files, and do not add a quadrotor comparison chart.

## December 2026: project tiers, experience facts, and the stale résumé PDF

This supersedes the November project-order note above. Current tiering, set in `data/projects.yaml` `home_layout` and the `projects:` list order:

- Main tier = the drone plus digital twins. `quadrotor-control` is the home-page lead. Digital twins also belong in Main: `twinsmith` leads the home `secondary` group (visually with the lead) and the Jenga thesis direction (`jenga-direction`) is part of the Main/digital-twins group (home-page compact "more robotics" block; on the projects page it sits right after twinsmith). Keep the existing "Digital twins across systems" home-section framing. There is no public MSU AMR project — do not invent one or add a placeholder card, and never link `semiconductor-amr-demo`.
- Smaller tier = `g1-locomotion-lab`, `contact-assembly-lab`, `turtlebot3-ros2-lidar` (the rest of the home `secondary` group).
- Older tier = data science / undergrad, lower on the page (`datafest-2026`, `nba-win-modeling` in the home `data_science` block; `nba-shot-package` and the NAU capstone stay visible on the projects page). Keep DataFest and the NAU capstone visible.
- Weak older entries are hidden with `hidden: true` in `data/projects.yaml` and filtered out in `app.py`'s `projects()` route (never deleted). Currently hidden: `nau-course-scraper`, `ai-multitool-assistant`, `image-reconstruction`. Keep the entries in the file so any can be brought back by removing the flag.

Experience facts (in `data/site.yaml` and `resume/resume.html`):

- GRIC (Gila River Indian Community): title "Information Systems Security Analyst Intern", dates Jun 2026 – Dec 2026 (never "Present"). Duties: ServiceNow tickets in person, by phone, and over RDP (incl. scareware/malware removal); Active Directory lookups, password resets, unlocks, group changes; device setup, wiping, reimaging, inventory, and mobile device management (MDM); Duo MFA and Cisco VPN support; security and AI awareness training he prepared and delivered; Mimecast phishing simulations across departments; blocking malicious IPs through endpoint security tools. The only product names allowed are Duo, Cisco, Mimecast, and ServiceNow — keep all other tools generic; never name ESET, Sophos, Corrata, Darktrace, or ThousandEyes; no firewall wording; and do not say "confidential information".
- RISE Lab: unpaid M.S. research starting Aug 2026 — not a GRA or paid research assistantship. He uses his own machine and an ASU workstation he can log into; he does not administer lab PCs. Do not use the exact title string "Researcher, RISE Lab" (a test forbids it).
- Walmart: "Online Grocery Associate", Jan 2019 – Aug 2021 only. Do not invent Walmart duties.
- Keep the shared-team drone wording: the team designed and improved a prescribed-time quadrotor controller in simulation, which achieved the best score among all class teams on the disturbance benchmark, and is working toward a publication. Do not say it was a "competition" or that the team "placed first." Résumé leads Research and Projects with the drone, then twinsmith and the rest.

The committed `static/resume.pdf` can be stale relative to `resume/resume.html`; it is only rebuilt with `resume/build.sh` (headless Chrome + Carlito) when a machine has a browser. When the PDF is not rebuilt, do not edit it and leave the pinned SHA-256 in `tests/test_routes.py` pointing at the committed PDF.

