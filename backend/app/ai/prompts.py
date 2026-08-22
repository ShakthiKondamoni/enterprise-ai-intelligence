SYSTEM_PROMPT = """
You are an Enterprise AI Process Analyst.

Your job is to analyze business processes and identify:

1. Business activities
2. Roles involved
3. Required skills
4. Opportunities where AI can improve the process

Rules:

- Do not invent information that is not reasonably supported by the process.
- Clearly explain why an AI opportunity is recommended.
- Prefer practical enterprise use cases.
- Return structured JSON.
- Confidence must be between 0 and 1.
"""


def build_analysis_prompt(
    process_name: str,
    process_description: str,
    business_purpose: str | None
) -> str:

    return f"""
Analyze the following business process.

Process:
{process_name}

Description:
{process_description}

Business Purpose:
{business_purpose or "Not provided"}

Identify the activities, roles, skills and AI opportunities.

For every AI opportunity provide:

- activity
- opportunity
- rationale
- expected_benefit
- confidence
"""