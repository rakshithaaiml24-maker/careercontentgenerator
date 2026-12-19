"""Cross-format consistency checks. Run on every profile, offline or AI."""
from __future__ import annotations

import re
from typing import List

from .knowledge_base import normalize, same_skill
from .models import CareerProfile, CheckResult, StudentInput


def check_profile(p: CareerProfile, student: StudentInput) -> List[CheckResult]:
    checks: List[CheckResult] = []

    def add(ok: bool, title: str, detail: str) -> None:
        checks.append(CheckResult(ok=ok, title=title, detail=detail))

    role = normalize(p.target_role)
    add(role in normalize(p.summary.headline + " " + p.summary.paragraph) and role in normalize(p.interview.pitch),
        "Same target role everywhere", f'Summary and interview pitch both name "{p.target_role}".')

    first = normalize(p.name.split()[0])
    add(first in normalize(p.summary.paragraph), "Same student name", f"Summary refers to {p.name}.")

    fake = [s.skill for s in p.strengths if not any(same_skill(k.skill, s.skill) for k in student.skills)]
    add(not fake, "Strengths come only from the student's own skills",
        f"Not in the input: {', '.join(fake)}." if fake else "Every strength was entered by the student.")

    changed = [s.skill for s in p.strengths
               if any(same_skill(k.skill, s.skill) and k.level != s.level for k in student.skills)]
    add(not changed, "Skill levels match the input",
        f"Changed: {', '.join(changed)}." if changed else "No level was inflated or lowered.")

    both = [g.skill for g in p.gaps if any(same_skill(s.skill, g.skill) for s in p.strengths)]
    add(not both, "No skill is both a strength and a gap",
        f"Conflicts: {', '.join(both)}." if both else "Strengths and gaps do not overlap.")

    no_plan = [g.skill for g in p.gaps if not any(l.gap_id == g.id or same_skill(l.skill, g.skill) for l in p.learning)]
    add(not no_plan, "Every gap has a learning plan",
        f"Missing: {', '.join(no_plan)}." if no_plan else f"{len(p.gaps)} gaps, {len(p.learning)} plans.")

    orphan = [l.skill for l in p.learning if not any(g.id == l.gap_id or same_skill(l.skill, g.skill) for g in p.gaps)]
    add(not orphan, "Learning plan teaches only reported gaps",
        f"Extra: {', '.join(orphan)}." if orphan else "Nothing in the plan is off-report.")

    priority = [g for g in p.gaps if g.priority in ("high", "medium")]
    no_q = [g.skill for g in priority
            if not any(q.gap_id == g.id or same_skill(q.skill, g.skill) for q in p.interview.technical)]
    add(not no_q, "Interview prep covers high and medium gaps",
        f"No question for: {', '.join(no_q)}." if no_q else f"{len(priority)} priority gaps each have a question.")

    end = max([l.start_week + l.weeks - 1 for l in p.learning] or [0])
    add(end <= student.weeks, "Plan fits the timeline", f"Plan ends in week {end} of {student.weeks}.")

    boast = re.compile(r"\b(expert|advanced|proficient|strong)\b", re.I)
    over = [g.skill for g in p.gaps
            if any(normalize(g.skill) in normalize(b) and boast.search(b) for b in p.summary.bullets)]
    add(not over, "Summary does not overclaim gap skills",
        f"Overclaimed: {', '.join(over)}." if over else "No gap skill is described as a strength.")
    return checks


def failures(checks: List[CheckResult]) -> List[CheckResult]:
    return [c for c in checks if not c.ok]
