"""Claude-powered engine using the official Anthropic Python SDK.

One structured-output call returns the whole CareerProfile. The consistency
checker then runs; if anything fails, the failures are sent back for one repair pass.
"""
from __future__ import annotations

import os
from typing import List, Optional, Tuple

import anthropic

from .consistency import check_profile, failures
from .knowledge_base import ROLES
from .models import CareerProfile, CheckResult, StudentInput

MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")

SYSTEM = (
    "You are an experienced career coach for university students. You write honest, specific, "
    "encouraging career content and never invent skills, levels or experience the student did not give."
)


def build_prompt(s: StudentInput, fixes: Optional[List[str]] = None) -> str:
    reference = "; ".join(f"{k} {v}" for k, v in ROLES.get(s.target_role, {}).items()) or "use your judgement"
    fix_text = ""
    if fixes:
        fix_text = "\nA previous draft failed these consistency checks. Fix every one:\n- " + "\n- ".join(fixes) + "\n"
    return f"""Create ONE shared career profile for this student. Every section is built from the same
strengths and gaps, so the sections must never contradict each other.

STUDENT
Name: {s.name}
Year / degree: {s.degree}
Skills (level 1-5): {'; '.join(f'{k.skill} {k.level}' for k in s.skills)}
Academic interests: {s.interests}
Target role: {s.target_role}
Career goal: {s.goal}
Projects / experience: {s.experience or 'none given'}
Time available: {s.hours_per_week} hours per week for {s.weeks} weeks
Typical skill expectations for {s.target_role}: {reference}

RULES
1. strengths: only skills the student listed, with exactly the level they gave.
2. gaps: skills the role needs where current < required (current 0 if not listed). A strength is never also a gap.
   Use ids g1, g2, ... Priority: high if the difference is 3+, medium if 2, low if 1.
3. summary: third person, 70-110 words, uses the student's name and the exact target_role text, cites only the
   projects given. Bullets never present a gap skill as a strength.
4. learning: exactly one block per gap with the same gap_id and skill name, ordered by priority, all finished by
   week {s.weeks}, sized for {s.hours_per_week} hours a week. Each block has a course, a project and a practice step
   and a measurable milestone. Refer to resources generically (e.g. "official documentation"); no URLs.
5. interview: first-person pitch naming the exact target_role; at least one technical question for every high or
   medium gap (with its gap_id), plus two on strengths (gap_id null); three behavioural questions whose tips point
   to the student's real projects or plan milestones.
6. Use identical skill names in every section. total_hours = {s.hours_per_week * s.weeks}.
{fix_text}"""


def _call(client: anthropic.Anthropic, prompt: str) -> CareerProfile:
    response = client.beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        # If a safety classifier declines, the API retries on a fallback model in the same call.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
        output_format=CareerProfile,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude declined this request. Try rewording the inputs.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError("The response was cut off. Try fewer skills or a shorter timeline.")
    if response.parsed_output is None:
        raise RuntimeError("Claude did not return a valid profile.")
    return response.parsed_output


def generate_with_claude(student: StudentInput, client: Optional[anthropic.Anthropic] = None
                         ) -> Tuple[CareerProfile, List[CheckResult], bool]:
    """Return (profile, checks, repaired)."""
    client = client or anthropic.Anthropic()  # reads ANTHROPIC_API_KEY or an `ant auth login` profile
    profile = _call(client, build_prompt(student))
    checks = check_profile(profile, student)
    bad = failures(checks)
    if not bad:
        return profile, checks, False
    repaired = _call(client, build_prompt(student, [f"{c.title}: {c.detail}" for c in bad]))
    repaired_checks = check_profile(repaired, student)
    if len(failures(repaired_checks)) <= len(bad):
        return repaired, repaired_checks, True
    return profile, checks, False
