"""Role requirements, skill aliases and project ideas used by both engines."""
from __future__ import annotations

import re
from typing import Dict, List

from .models import SkillLevel

# Skill levels (1-5) that entry-level roles typically expect.
ROLES: Dict[str, Dict[str, int]] = {
    "Data Analyst": {"Excel": 4, "SQL": 4, "Python": 3, "Statistics": 4, "Data visualization": 4, "Power BI or Tableau": 3, "Communication": 4},
    "Data Scientist": {"Python": 4, "Statistics": 4, "Machine learning": 4, "SQL": 3, "Data visualization": 3, "Git": 3, "Communication": 3},
    "Software Engineer": {"Data structures and algorithms": 4, "Python": 3, "JavaScript": 3, "Git": 4, "System design": 3, "Testing": 3, "SQL": 3},
    "Machine Learning Engineer": {"Python": 5, "Machine learning": 4, "Deep learning": 3, "MLOps": 3, "Cloud basics": 3, "Git": 4, "Statistics": 3},
    "Web Developer": {"HTML": 4, "CSS": 4, "JavaScript": 4, "React": 3, "Git": 3, "REST APIs": 3, "Testing": 2},
    "Cloud / DevOps Engineer": {"Linux": 4, "Cloud basics": 4, "Docker": 4, "CI/CD": 3, "Networking": 3, "Python": 3, "Git": 4},
    "Cybersecurity Analyst": {"Networking": 4, "Linux": 4, "Security fundamentals": 4, "Python": 3, "SIEM tools": 3, "Incident response": 3, "Communication": 3},
    "UX Designer": {"User research": 4, "Figma": 4, "Prototyping": 4, "Interaction design": 4, "Visual design": 3, "Communication": 4},
    "Product Manager": {"Communication": 5, "Product strategy": 4, "User research": 3, "Data analysis": 3, "Prioritization": 4, "Stakeholder management": 4},
    "Digital Marketer": {"SEO": 4, "Content writing": 4, "Social media": 4, "Analytics": 4, "Paid ads": 3, "Communication": 4},
}

ALIASES: Dict[str, str] = {
    "ml": "Machine learning", "dl": "Deep learning", "dsa": "Data structures and algorithms",
    "js": "JavaScript", "powerbi": "Power BI or Tableau", "power bi": "Power BI or Tableau",
    "tableau": "Power BI or Tableau", "stats": "Statistics", "aws": "Cloud basics", "azure": "Cloud basics",
    "gcp": "Cloud basics", "viz": "Data visualization", "data viz": "Data visualization",
    "matplotlib": "Data visualization", "google analytics": "Analytics", "ci": "CI/CD",
    "github": "Git", "reactjs": "React",
}

PROJECT_IDEAS: Dict[str, str] = {
    "SQL": "Answer 15 business questions on a public sales dataset with joins, window functions and CTEs",
    "Data visualization": "Rebuild one dashboard with clear titles, one story per chart and accessible colours",
    "Power BI or Tableau": "Publish an interactive dashboard with filters and a one-page written insight",
    "Statistics": "Run and write up an A/B test analysis with confidence intervals",
    "Python": "Automate a data-cleaning pipeline with pandas and unit tests",
    "Git": "Keep every project in a public repository with branches, pull requests and a README",
    "Machine learning": "Train, tune and compare three models on one dataset and explain the trade-offs",
    "Data structures and algorithms": "Solve 60 graded problems across arrays, trees, graphs and dynamic programming",
    "JavaScript": "Build a small interactive web app with no framework",
    "Testing": "Add unit and integration tests to an existing project to 80% coverage",
    "System design": "Write a design doc for a URL shortener covering scale, storage and caching",
    "Excel": "Build a model with lookups, pivot tables and a clear summary sheet",
    "Communication": "Present one project in five minutes to peers and collect feedback",
    "Docker": "Containerise a web app and run it with docker compose",
    "Linux": "Set up and harden a Linux server, scripting routine tasks in bash",
    "Cloud basics": "Deploy a small app on a free cloud tier with storage and logging",
    "Figma": "Design a three-screen mobile flow with components and auto layout",
    "User research": "Interview five users and synthesise findings into an affinity map",
}


def normalize(text: str) -> str:
    text = re.sub(r"[^a-z0-9+#/ ]", "", str(text).lower())
    return re.sub(r"\s+", " ", text).strip()


def canonical(skill: str) -> str:
    """Map a skill name to the knowledge base's spelling when it is known."""
    n = normalize(skill)
    if n in ALIASES:
        return ALIASES[n]
    for reqs in ROLES.values():
        for known in reqs:
            if normalize(known) == n:
                return known
    s = str(skill).strip()
    return s[:1].upper() + s[1:]


def same_skill(a: str, b: str) -> bool:
    return normalize(canonical(a)) == normalize(canonical(b))


def parse_skills(text: str) -> List[SkillLevel]:
    """Parse 'Python 4, SQL:2, Git' into SkillLevel items (missing level = 3)."""
    out: List[SkillLevel] = []
    for part in re.split(r"[\n,;]+", text):
        m = re.match(r"^(.*?)[\s:\-]*([1-5])?\s*$", part.strip())
        if not m or not m.group(1).strip():
            continue
        skill = canonical(m.group(1))
        if not any(same_skill(s.skill, skill) for s in out):
            out.append(SkillLevel(skill=skill, level=int(m.group(2) or 3)))
    return out
