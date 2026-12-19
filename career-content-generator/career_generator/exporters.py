"""Turn a CareerProfile into Markdown or JSON for sharing."""
from __future__ import annotations

import json
from typing import List

from .models import CareerProfile, CheckResult


def to_markdown(p: CareerProfile, checks: List[CheckResult]) -> str:
    out = [f"# {p.name}: {p.target_role}", "", "## Professional summary", f"**{p.summary.headline}**", "",
           p.summary.paragraph, ""]
    out += [f"- {b}" for b in p.summary.bullets]
    out += ["", "## Skill-gap report"]
    out += [f"- **{g.skill}** ({g.priority}): level {g.current} -> {g.required}. {g.why}" for g in p.gaps]
    out += ["", "Strengths: " + ", ".join(f"{s.skill} {s.level}/5" for s in p.strengths), "", "## Learning plan"]
    for l in p.learning:
        out += ["", f"### Weeks {l.start_week}-{l.start_week + l.weeks - 1}: {l.skill}"]
        out += [f"- {s.title} ({s.type}): {s.outcome}" for s in l.steps]
        out.append(f"- Milestone: {l.milestone}")
    out += ["", "## Interview prep", f"**Pitch:** {p.interview.pitch}", "", "### Technical"]
    out += [f"- {q.q}\n  - Tip: {q.tip}" for q in p.interview.technical]
    out += ["", "### Behavioural"]
    out += [f"- {q.q}\n  - Tip: {q.tip}" for q in p.interview.behavioral]
    passed = sum(c.ok for c in checks)
    out += ["", f"## Consistency: {passed}/{len(checks)} checks passed"]
    out += [f"- {'PASS' if c.ok else 'FAIL'} {c.title}: {c.detail}" for c in checks]
    return "\n".join(out) + "\n"


def to_json(p: CareerProfile, checks: List[CheckResult]) -> str:
    return json.dumps({"profile": p.model_dump(), "consistency": [c.model_dump() for c in checks]}, indent=2)
