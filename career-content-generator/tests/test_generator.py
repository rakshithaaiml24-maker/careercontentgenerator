import json
from pathlib import Path

import pytest

from career_generator import ROLES, StudentInput, generate, parse_skills
from career_generator.consistency import check_profile
from career_generator.exporters import to_json, to_markdown

SAMPLE = Path(__file__).parent.parent / "examples" / "sample_student.json"


@pytest.fixture
def student() -> StudentInput:
    return StudentInput.model_validate(json.loads(SAMPLE.read_text()))


def test_parse_skills_levels_and_aliases():
    skills = parse_skills("Python 4, sql:2\nML, js 5, python 1")
    assert [(s.skill, s.level) for s in skills] == [("Python", 4), ("SQL", 2), ("Machine learning", 3), ("JavaScript", 5)]


@pytest.mark.parametrize("role", list(ROLES))
def test_offline_profile_passes_all_checks_for_every_role(student, role):
    s = student.model_copy(update={"target_role": role})
    result = generate(s, use_ai=False)
    failed = [c.title for c in result.checks if not c.ok]
    assert not failed, failed


def test_every_gap_has_plan_and_question(student):
    p = generate(student, use_ai=False).profile
    plan_ids = {l.gap_id for l in p.learning}
    q_ids = {q.gap_id for q in p.interview.technical}
    for g in p.gaps:
        assert g.id in plan_ids
        if g.priority != "low":
            assert g.id in q_ids


def test_checker_catches_inconsistency(student):
    p = generate(student, use_ai=False).profile
    bad = p.model_copy(deep=True)
    bad.strengths[0].level = 5          # inflated level
    bad.learning = bad.learning[1:]     # drop one plan
    failed = {c.title for c in check_profile(bad, student) if not c.ok}
    assert "Skill levels match the input" in failed
    assert "Every gap has a learning plan" in failed


def test_exports(student):
    r = generate(student, use_ai=False)
    assert "## Skill-gap report" in to_markdown(r.profile, r.checks)
    assert json.loads(to_json(r.profile, r.checks))["profile"]["name"] == "Aisha Khan"
