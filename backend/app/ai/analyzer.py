
import json
import re

from app.ai.model import ai_model
from app.ai.schemas import AIOpportunityResult


def extract_json(text: str) -> dict:
    """
    Extract JSON from an LLM response.

    Handles plain JSON and JSON inside markdown code fences.
    """

    text = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"```\s*",
        "",
        text
    )

    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL
    )

    if not match:
        raise ValueError(
            "No JSON object found in model response"
        )

    json_text = match.group(0)

    return json.loads(json_text)


def analyze_activity(
    activity_name: str,
    description: str | None = None,
    role_name: str | None = None,
    skills: list[str] | None = None
) -> AIOpportunityResult:

    role_name = role_name or "No role specified"
    skills = skills or []

    skills_text = ", ".join(skills) if skills else "No skills specified"

    prompt = f"""
You are an enterprise AI transformation analyst.

Analyze the following business activity.

Activity:
{activity_name}

Description:
{description or "No description provided"}

Role responsible:
{role_name}

Skills required:
{skills_text}

Determine:

Determine how AI could transform this activity.

IMPORTANT:
- Assume AI is being introduced into the activity.
- Do NOT say that AI is not used.
- Do NOT simply describe the current manual process.
- Identify realistic AI capabilities that could automate, assist, or improve the activity.
- Even when automation is High, identify the human responsibilities that remain.
- Explain how the responsible role changes because of AI.
- Identify specific skills that become more important because of AI.
- The role and skill impacts must be directly related to the activity.

Evaluate:

1. AI capability:
   What AI technology/capability could be applied?

2. Automation potential:
   How much of the activity could AI automate?
   Use only Low, Medium, or High.

3. Human involvement:
   What should the employee still do after AI is introduced?

4. Business benefit:
   What measurable or practical business improvement could result?

5. Risk:
   What is the main risk of applying AI?

6. Role impact:
   How would AI change the responsibilities of the current role?

7. Skill impact:
   What skills would become more important for the role?
   Return 2-4 concrete skills whenever possible.
   
The JSON must have exactly these fields:

{{
    "ai_capability": "Describe the AI capability",
    "automation_potential": "Low, Medium, or High",
    "human_involvement": "Describe the required human involvement",
    "business_benefit": "Describe the business benefit",
    "risk": "Describe the main risk",
    "role_impact": "Explain how AI changes the role",
    "skill_impact": [
        "First skill impact",
        "Second skill impact"
    ]
}}
"""

    raw_response = ai_model.generate(prompt)

    print("\n===== AI RAW RESPONSE =====")
    print(raw_response)
    print("===========================\n")

    data = extract_json(raw_response)

    return AIOpportunityResult(
        description=description or "",
        **data
    )