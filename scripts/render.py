"""Regenerate the static GitHub Pages catalog from docs/projects.json."""

from html import escape
from pathlib import Path
import json

DOCS = Path(__file__).resolve().parents[1] / "docs"


def link_action(title, url, label, *, class_name="", status=None, accessible_label=None):
    if status:
        return f'<span class="link-status">{escape(status)}</span>'
    class_attribute = f' class="{class_name}"' if class_name else ""
    return (
        f'<a{class_attribute} href="{escape(url, quote=True)}" aria-label="{escape(accessible_label or label)} for {title}">'
        f'{escape(label)} <span aria-hidden="true">↗</span></a>'
    )


def project_card(project):
    title = escape(project["title"])
    image = escape(project["image"], quote=True)
    rank = project["rank"]
    loading = ' fetchpriority="high"' if rank == 1 else "" if rank < 4 else ' loading="lazy"'
    byline = f'\n            <p class="byline">{escape(project["submittedBy"])}</p>' if project["submittedBy"] else ""
    finalist = '\n              <span class="finalist">Finalist</span>' if project["finalistPlace"] else ""
    submission_url = escape(project["submissionUrl"], quote=True)
    alternative = project.get("projectAlternative")
    if alternative:
        demo = link_action(title, alternative["url"], alternative["label"], class_name="demo")
    else:
        demo = link_action(
            title, project["projectUrl"], "Live project", class_name="demo",
            status=project.get("projectLinkStatus"), accessible_label="Open project",
        )
    github = link_action(
        title, project["githubUrl"], "GitHub", status=project.get("githubLinkStatus"),
        accessible_label="GitHub repository",
    )
    note = alternative.get("note") if alternative else None
    link_note = f'\n            <p class="link-note">{escape(note)}</p>' if note else ""
    slug = escape(project["slug"], quote=True)
    return f"""        <article class="project" id="{slug}">
          <a class="media" href="{image}" aria-label="View full image for {title}">
            <img src="{image}" alt="" width="1088" height="680" decoding="async"{loading}>
          </a>
          <div class="project-body">
            <div class="project-meta">
              <a class="rank" href="{submission_url}" aria-label="Rank {rank}, official submission for {title}">#{rank:02d}</a>{finalist}
            </div>
            <h2>{title}</h2>{byline}
            <p class="description">{escape(project["description"])}</p>
            <div class="project-links">
              {demo}
              {github}
            </div>{link_note}
          </div>
        </article>"""


def render():
    data = json.loads((DOCS / "projects.json").read_text(encoding="utf-8"))
    source = escape(data["source"], quote=True)
    number = len(data["projects"])
    project_cards = "\n".join(project_card(project) for project in data["projects"])
    return f"""<!doctype html>
<html lang="en-SG">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Browse all {number} Singapore submissions from Supabase Builder Day 2026. Screenshots, demos and GitHub links for every project.">
  <meta name="theme-color" content="#f4f4ee">
  <title>Project Catalog · Supabase Builder Day Singapore</title>
  <link rel="stylesheet" href="./styles.css">
  <script src="./catalog.js" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to projects</a>
  <header class="topbar">
    <div class="container">
      <span class="brand">Supabase Builder Day</span>
      <a class="source-link" href="{source}">Official results <span aria-hidden="true">↗</span></a>
    </div>
  </header>
  <main class="container" id="main">
    <header class="hero">
      <div>
        <p class="place">Singapore</p>
        <h1>Project <span>catalog.</span></h1>
      </div>
      <p class="event-date"><strong>10 December 2026</strong></p>
    </header>
    <section aria-label="Hackathon projects">
      <div class="toolbar">
        <div class="controls" id="controls" hidden>
          <label class="search">
            <span class="visually-hidden">Search projects by name, builder or description</span>
            <input id="search" type="search" placeholder="Search projects…" autocomplete="off" aria-controls="projects">
          </label>
          <label>
            <span class="visually-hidden">Sort projects</span>
            <select id="sort" aria-controls="projects">
              <option value="rank">Event rank</option>
              <option value="title">Name A–Z</option>
            </select>
          </label>
        </div>
        <p class="count" id="project-count" role="status">{number} projects</p>
      </div>
      <div class="grid" id="projects">
{project_cards}
      </div>
      <p class="empty" id="empty" hidden>No projects match your search.</p>
    </section>
  </main>
  <footer>
    <div class="container">
      <p>Submission details and images from the <a href="{source}">Singapore Builder Day board</a>.</p>
      <a href="./projects.json" download>Download project data (JSON)</a>
    </div>
  </footer>
</body>
</html>
"""


if __name__ == "__main__":
    (DOCS / "index.html").write_text(render(), encoding="utf-8")
