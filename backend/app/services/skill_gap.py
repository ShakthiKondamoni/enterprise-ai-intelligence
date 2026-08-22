# backend/app/services/skill_gap.py

from typing import Iterable


def normalize_skill(skill: str) -> str:
    """
    Convert AI-generated skill variations into
    a consistent canonical skill name.
    """

    if not skill:
        return ""

    original = skill.strip()
    normalized = original.lower()

    # ---------------------------------------------------------
    # Machine Learning
    # ---------------------------------------------------------

    if (
        "machine learning" in normalized
        or normalized.startswith("ml ")
        or normalized == "ml"
    ):
        return "Machine Learning"

    # ---------------------------------------------------------
    # Data Analysis
    # ---------------------------------------------------------

    if "data analysis" in normalized:
        return "Data Analysis"

    # ---------------------------------------------------------
    # Data Cleaning
    # ---------------------------------------------------------

    if "data cleaning" in normalized:
        return "Data Cleaning"

    # ---------------------------------------------------------
    # Data Preprocessing
    # ---------------------------------------------------------

    if (
        "data preprocessing" in normalized
        or "data pre-processing" in normalized
        or "data preparation" in normalized
    ):
        return "Data Preprocessing"

    # ---------------------------------------------------------
    # Statistical Modeling
    # ---------------------------------------------------------

    if (
        "statistical modeling" in normalized
        or "statistical modelling" in normalized
    ):
        return "Statistical Modeling"

    # ---------------------------------------------------------
    # Statistical Analysis
    # ---------------------------------------------------------

    if "statistical analysis" in normalized:
        return "Statistical Analysis"

    # ---------------------------------------------------------
    # Python
    # ---------------------------------------------------------

    if "python" in normalized:
        return "Python"

    # ---------------------------------------------------------
    # Fallback
    # ---------------------------------------------------------

    return original


def normalize_skills(
    skills: Iterable[str],
) -> list[str]:
    """
    Normalize skills, remove duplicates,
    and return them in sorted order.
    """

    normalized = set()

    for skill in skills or []:
        value = normalize_skill(skill)

        if value:
            normalized.add(value)

    return sorted(normalized)


def calculate_skill_gaps(
    current_skills: Iterable[str],
    future_skills: Iterable[str],
) -> list[str]:
    """
    Return future skills that are not already
    present in the employee's current skills.
    """

    current_normalized = {
        normalize_skill(skill)
        for skill in current_skills or []
        if skill
    }

    future_normalized = normalize_skills(
        future_skills
    )

    return sorted(
        skill
        for skill in future_normalized
        if skill not in current_normalized
    )