"""Rule-based engine: builds a CareerProfile with no API key or internet."""
from __future__ import annotations

import re
from typing import List

from .knowledge_base import PROJECT_IDEAS, ROLES, same_skill
from .models import (BehavioralQuestion, CareerProfile, Gap, Interview, LearningBlock,
                     LearningStep, StudentInput, Strength, Summary, TechnicalQuestion)


def _listify(items: List[str]) -> str:
    if len(items) < 2:
        return items[0] if items else ""
    return ", ".join(items[:-1]) + " and " + items[-1]


def _priority(diff: int) -> str:
    return "high" if diff >= 3 else "medium" if diff == 2 else "low"


def generate_offline(student: StudentInput) -> CareerProfile:
    if student.target_role not in ROLES:
        raise ValueError(f"Unknown role '{student.target_role}'. Choose one of: {', '.join(ROLES)}")
    required = ROLES[student.target_role]
    role = student.target_role

    def current_level(skill: str) -> int:
        match = next((s for s in student.skills if same_skill(s.skill, skill)), None)
        return match.level if match else 0

    # 1. Skill gaps: role requirement minus current level, biggest first.
    raw = []
    for skill, need in required.items():
        cur = current_level(skill)
        if need > cur:
            why = (f"At level {cur}; {role} roles expect about {need}." if cur
                   else f"Not listed yet; {role} roles expect about {need}.")
            raw.append((need - cur, skill, cur, need, why))
    raw.sort(key=lambda r: -r[0])
    gaps = [Gap(id=f"g{i + 1}", skill=s, current=c, required=n, priority=_priority(d), why=w)
            for i, (d, s, c, n, w) in enumerate(raw)]

    # 2. Strengths: student's own skills at level 3+ that are not gaps.
    strengths = [
        Strength(skill=s.skill, level=s.level,
                 evidence=f"Core skill for {role}" if s.skill in required else "Transferable strength")
        for s in sorted(student.skills, key=lambda s: -s.level)
        if s.level >= 3 and not any(same_skill(g.skill, s.skill) for g in gaps)
    ][:5]
    top = [s.skill for s in strengths[:3]]
    first = student.name.split()[0]
    exps = [e for e in re.split(r"(?<=\.)\s+", student.experience.strip()) if e]
    degree_short = student.degree.split(",")[0] + " student" if student.degree else "student"

    # 3. Learning plan: one block per gap, weeks shared by gap size, capped to the timeline.
    weight = sum(g.required - g.current for g in gaps) or 1
    week, learning = 1, []
    for g in gaps:
        start = min(week, student.weeks)
        span = max(1, min(student.weeks - start + 1, round(student.weeks * (g.required - g.current) / weight)))
        week = start + span
        learning.append(LearningBlock(
            gap_id=g.id, skill=g.skill, start_week=start, weeks=span,
            steps=[
                LearningStep(title=(f"Close the gap from level {g.current} to {g.required}" if g.current
                                    else f"Learn the fundamentals of {g.skill}"),
                             type="course", outcome="Notes and exercises completed"),
                LearningStep(title=PROJECT_IDEAS.get(g.skill, f"Build one small project that uses {g.skill} for a {role} task"),
                             type="project", outcome="Public repository or write-up"),
                LearningStep(title=f"Explain your {g.skill} project out loud in under two minutes",
                             type="practice", outcome="Ready for the matching interview question"),
            ],
            milestone=f"Can show {g.skill} at level {g.required} with a portfolio piece"))

    # 4. Summary, built from the same strengths and gaps.
    parts = [f"{student.name} is a {student.degree or 'student'} preparing for a {role} role."]
    if top:
        parts.append(f"Their strongest skills are {_listify(top)}"
                     + (f", backed by academic interest in {student.interests.lower()}." if student.interests else "."))
    if exps:
        parts.append(exps[0].rstrip(".") + ".")
    building = _listify([g.skill for g in gaps[:3]]) if gaps else "deeper expertise"
    parts.append(f"{first} is now building {building} to reach the goal: {student.goal or 'a first ' + role + ' role'}")
    summary = Summary(
        headline=f"{degree_short[:1].upper() + degree_short[1:]} aiming for a {role} role",
        paragraph=" ".join(parts),
        bullets=[f"{s.skill} at level {s.level} of 5" for s in strengths[:3]] + exps[:2])

    # 5. Interview prep: questions on strengths and on every high/medium gap.
    used = ""
    if exps:
        e = re.sub(r"^I\s+", "", exps[0], flags=re.I).rstrip(".")
        used = f", which I used when I {e[:1].lower() + e[1:]}"
    pitch = (f"I'm {first}, a {degree_short} focused on becoming a {role}. "
             f"{'My strongest skill is ' + top[0] if top else 'I learn quickly'}{used}. "
             f"I'm currently strengthening {gaps[0].skill if gaps else 'my core skills'} through a structured plan.")
    technical = [TechnicalQuestion(q=f"Walk me through how you used {s.skill} in a real project.", skill=s.skill,
                                   tip="Name the problem, your approach, a number that shows the result, and what you would change.")
                 for s in strengths[:2]]
    technical += [TechnicalQuestion(q=f"How would you use {g.skill} in a typical {role} task?", skill=g.skill, gap_id=g.id,
                                    tip=f"Answer with your plan project: {PROJECT_IDEAS.get(g.skill, 'your ' + g.skill + ' project')}.")
                  for g in gaps if g.priority != "low"]
    interest = student.interests.split(",")[0].strip().lower()
    behavioral = [
        BehavioralQuestion(q="Tell me about a time you learned a new skill quickly.",
                           tip="Use one of your learning-plan milestones as the story.", star="Situation, Task, Action, Result"),
        BehavioralQuestion(q=f"Why do you want to be a {role}?",
                           tip=f"Tie it to your interest in {interest}." if interest else "Tie it to a project you enjoyed.",
                           star="Keep it to 60 seconds"),
        BehavioralQuestion(q="Describe a time you explained something complex to a non-expert.",
                           tip=f"Use: {exps[1]}" if len(exps) > 1 else "Pick a group project or tutoring moment.",
                           star="Situation, Task, Action, Result"),
    ]
    return CareerProfile(name=student.name, target_role=role, goal=student.goal,
                         total_hours=student.hours_per_week * student.weeks, strengths=strengths, gaps=gaps,
                         summary=summary, learning=learning,
                         interview=Interview(pitch=pitch, technical=technical, behavioral=behavioral))
