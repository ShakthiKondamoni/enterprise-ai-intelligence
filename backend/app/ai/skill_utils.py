def normalize_skill(skill: str) -> str:
    """
    Normalize a skill name so equivalent skill names
    can be compared.
    """

    skill = skill.lower().strip()

    # Remove common wording differences
    replacements = {
        " skills": "",
        " skill": "",
        " knowledge": "",
        " fundamentals": "",
    }

    for old, new in replacements.items():
        skill = skill.replace(old, new)

    return skill.strip()


def find_skill_gaps(
    current_skills: set[str],
    future_skills: set[str]
) -> list[str]:

    normalized_current = {
        normalize_skill(skill)
        for skill in current_skills
    }

    gaps = []

    for future_skill in future_skills:

        normalized_future = normalize_skill(
            future_skill
        )

        if normalized_future not in normalized_current:
            gaps.append(future_skill)

    return gaps