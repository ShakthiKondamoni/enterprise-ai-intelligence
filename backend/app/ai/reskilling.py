def get_reskilling_recommendation(skill: str) -> dict:
    """
    Map an identified skill gap to a reskilling recommendation.
    """

    skill_lower = skill.lower()

    if "machine learning" in skill_lower:
        return {
            "priority": "High",
            "recommendation": "Machine Learning Fundamentals",
            "reason": (
                "The role is increasingly exposed to AI-driven "
                "analysis and requires foundational machine "
                "learning knowledge."
            )
        }

    if "artificial intelligence" in skill_lower or "ai" in skill_lower:
        return {
            "priority": "High",
            "recommendation": "AI Fundamentals and AI-assisted Analytics",
            "reason": (
                "AI is becoming part of the role's workflow, "
                "requiring employees to understand and effectively "
                "use AI tools."
            )
        }

    if "data" in skill_lower and "analysis" in skill_lower:
        return {
            "priority": "Medium",
            "recommendation": "Advanced Data Analytics",
            "reason": (
                "AI changes the role from manual analysis toward "
                "higher-value interpretation and decision-making."
            )
        }

    if "data quality" in skill_lower:
        return {
            "priority": "Medium",
            "recommendation": "Data Quality and Data Governance",
            "reason": (
                "Automated analysis depends on accurate and "
                "well-governed data."
            )
        }

    return {
        "priority": "Medium",
        "recommendation": f"Training in {skill}",
        "reason": (
            f"The role requires additional capability in {skill} "
            "to adapt to AI-enabled workflows."
        )
    }