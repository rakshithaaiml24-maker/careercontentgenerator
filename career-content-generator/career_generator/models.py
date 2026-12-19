"""Data models shared by every part of the generator.

The key idea: one `CareerProfile` object is the single source of truth.
The summary, skill-gap report, learning plan and interview prep are all
fields of that one object, so they are generated together and can be
checked against each other.
"""
from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class SkillLevel(BaseModel):
    skill: str
    level: int = Field(ge=1, le=5)


class StudentInput(BaseModel):
    name: str
    degree: str = ""
    skills: List[SkillLevel]
    interests: str = ""
    target_role: str
    goal: str = ""
    experience: str = ""
    hours_per_week: int = Field(default=8, ge=1, le=60)
    weeks: int = Field(default=16, ge=2, le=104)


class Strength(BaseModel):
    skill: str
    level: int = Field(ge=1, le=5)
    evidence: str


class Gap(BaseModel):
    id: str
    skill: str
    current: int = Field(ge=0, le=5)
    required: int = Field(ge=1, le=5)
    priority: Literal["high", "medium", "low"]
    why: str


class Summary(BaseModel):
    headline: str
    paragraph: str
    bullets: List[str]


class LearningStep(BaseModel):
    title: str
    type: Literal["course", "project", "practice", "certification"]
    outcome: str


class LearningBlock(BaseModel):
    gap_id: str
    skill: str
    start_week: int = Field(ge=1)
    weeks: int = Field(ge=1)
    steps: List[LearningStep]
    milestone: str


class TechnicalQuestion(BaseModel):
    q: str
    skill: str
    gap_id: Optional[str] = None
    tip: str


class BehavioralQuestion(BaseModel):
    q: str
    tip: str
    star: str = ""


class Interview(BaseModel):
    pitch: str
    technical: List[TechnicalQuestion]
    behavioral: List[BehavioralQuestion]


class CareerProfile(BaseModel):
    name: str
    target_role: str
    goal: str
    total_hours: int
    strengths: List[Strength]
    gaps: List[Gap]
    summary: Summary
    learning: List[LearningBlock]
    interview: Interview


class CheckResult(BaseModel):
    ok: bool
    title: str
    detail: str
