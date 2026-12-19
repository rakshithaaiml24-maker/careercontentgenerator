"""AI-Based Personalized Career Content Generator."""
from .generator import Result, generate
from .knowledge_base import ROLES, parse_skills
from .models import CareerProfile, StudentInput

__all__ = ["generate", "Result", "ROLES", "parse_skills", "CareerProfile", "StudentInput"]
__version__ = "1.0.0"
