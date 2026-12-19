"""One entry point for both engines."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .consistency import check_profile
from .models import CareerProfile, CheckResult, StudentInput
from .offline_engine import generate_offline


@dataclass
class Result:
    profile: CareerProfile
    checks: List[CheckResult]
    mode: str
    repaired: bool = False


def generate(student: StudentInput, use_ai: bool = True) -> Result:
    """Generate with Claude when asked, otherwise (or on error) use the offline engine."""
    if use_ai:
        from .ai_engine import generate_with_claude  # imported lazily so offline mode needs no API setup
        profile, checks, repaired = generate_with_claude(student)
        return Result(profile, checks, "Claude", repaired)
    profile = generate_offline(student)
    return Result(profile, check_profile(profile, student), "Offline rules engine")
