from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import delete

from app.database.connection import SessionLocal
from app.database.connection import get_db

from app.models.activity import Activity
from app.models.ai_opportunity import AIOpportunity
from app.models.process import Process
from app.models.role import Role
from app.models.skill import Skill
from app.models.relationships import (
    activity_roles,
    role_skills,
)

from app.ai.analyzer import analyze_activity
from app.services.skill_gap import (
    normalize_skills,
    calculate_skill_gaps,
)


router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"],
)




def get_process_or_404(
    process_id: int,
    db: Session,
) -> Process:
    process = (
        db.query(Process)
        .filter(Process.id == process_id)
        .first()
    )

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found",
        )

    return process


def get_process_activities(
    process_id: int,
    db: Session,
):
    return (
        db.query(Activity)
        .filter(
            Activity.process_id == process_id
        )
        .order_by(Activity.sequence)
        .all()
    )


def get_latest_opportunity(
    activity_id: int,
    db: Session,
):
    return (
        db.query(AIOpportunity)
        .filter(
            AIOpportunity.activity_id == activity_id
        )
        .order_by(AIOpportunity.id.desc())
        .first()
    )


def get_role_current_skills(
    role_id: int,
    db: Session,
) -> list[str]:
    skills = (
        db.query(Skill)
        .join(
            role_skills,
            Skill.id == role_skills.c.skill_id,
        )
        .filter(
            role_skills.c.role_id == role_id
        )
        .all()
    )

    return [
        skill.name
        for skill in skills
    ]


def get_activity_roles(
    activity_id: int,
    db: Session,
) -> list[Role]:
    return (
        db.query(Role)
        .join(
            activity_roles,
            Role.id == activity_roles.c.role_id,
        )
        .filter(
            activity_roles.c.activity_id
            == activity_id
        )
        .all()
    )




@router.get("/process/{process_id}")
def get_process_analysis(
    process_id: int,
    db: Session = Depends(get_db),
):
    process = get_process_or_404(
        process_id,
        db,
    )

    activities = get_process_activities(
        process_id,
        db,
    )

    opportunities = []

    for activity in activities:

        opportunity = get_latest_opportunity(
            activity.id,
            db,
        )

        if not opportunity:
            continue

        opportunities.append(
            {
                "activity_id": activity.id,
                "activity": activity.name,
                "ai_capability": (
                    opportunity.ai_capability
                ),
                "automation_potential": (
                    opportunity.automation_potential
                ),
                "human_involvement": (
                    opportunity.human_involvement
                ),
                "business_benefit": (
                    opportunity.business_benefit
                ),
                "risk": opportunity.risk,
                "role_impact": (
                    opportunity.role_impact
                    if opportunity.role_impact
                    else None
                ),
                "skill_impact": (
                    opportunity.skill_impact or []
                ),
            }
        )

    return {
        "process_id": process.id,
        "process_name": process.name,
        "summary": (
            f"Stored AI analysis for {process.name}"
        ),
        "opportunities": opportunities,
    }




@router.get("/summary/{process_id}")
def get_process_summary(
    process_id: int,
    db: Session = Depends(get_db),
):
    process = get_process_or_404(
        process_id,
        db,
    )

    activities = get_process_activities(
        process_id,
        db,
    )

    opportunities = []

    for activity in activities:

        opportunity = get_latest_opportunity(
            activity.id,
            db,
        )

        if opportunity:
            opportunities.append(
                (
                    activity,
                    opportunity,
                )
            )

    if not opportunities:
        raise HTTPException(
            status_code=404,
            detail=(
                "No AI analysis found for this process"
            ),
        )

    # --------------------------------------------------------
    # Automation
    # --------------------------------------------------------

    automation_values = [
        opportunity.automation_potential
        for _, opportunity in opportunities
        if opportunity.automation_potential
    ]

    automation_rank = {
        "Low": 1,
        "Medium": 2,
        "High": 3,
    }

    if automation_values:

        average_automation = (
            sum(
                automation_rank.get(
                    value,
                    1,
                )
                for value in automation_values
            )
            / len(automation_values)
        )

        if average_automation >= 2.5:
            overall_automation = "High"

        elif average_automation >= 1.5:
            overall_automation = "Medium"

        else:
            overall_automation = "Low"

    else:
        overall_automation = "Low"

    # --------------------------------------------------------
    # Roles
    # --------------------------------------------------------

    role_activity_map = defaultdict(list)

    for activity, opportunity in opportunities:

        roles = get_activity_roles(
            activity.id,
            db,
        )

        for role in roles:
            role_activity_map[
                role.id
            ].append(
                (
                    activity,
                    opportunity,
                )
            )

    roles = []

    high_impact_roles = 0
    medium_impact_roles = 0
    low_impact_roles = 0

    all_skill_gaps: set[str] = set()

    for role_id, role_opportunities in (
        role_activity_map.items()
    ):

        role = (
            db.query(Role)
            .filter(Role.id == role_id)
            .first()
        )

        if not role:
            continue

        # ----------------------------------------------------
        # Role automation
        # ----------------------------------------------------

        role_automation = [
            automation_rank.get(
                opportunity.automation_potential,
                1,
            )
            for _, opportunity
            in role_opportunities
        ]

        average_role_automation = (
            sum(role_automation)
            / len(role_automation)
            if role_automation
            else 1
        )

        if average_role_automation >= 2.5:

            impact = "High"
            high_impact_roles += 1

        elif average_role_automation >= 1.5:

            impact = "Medium"
            medium_impact_roles += 1

        else:

            impact = "Low"
            low_impact_roles += 1

        # ----------------------------------------------------
        # Current skills
        # ----------------------------------------------------

        current_skills = get_role_current_skills(
            role.id,
            db,
        )

        # ----------------------------------------------------
        # Future skills from all AI opportunities
        # ----------------------------------------------------

        future_skills = []

        for _, opportunity in role_opportunities:

            future_skills.extend(
                opportunity.skill_impact or []
            )

        # Normalize AI-generated skills
        required_future_skills = normalize_skills(
            future_skills
        )

        # Calculate actual skill gaps
        actual_skill_gaps = calculate_skill_gaps(
            current_skills=current_skills,
            future_skills=required_future_skills,
        )

        skill_gaps = set(
            actual_skill_gaps
        )

        for skill in actual_skill_gaps:
            all_skill_gaps.add(skill)

        # ----------------------------------------------------
        # Recommendations
        # ----------------------------------------------------

        recommendations = set()

        for skill in actual_skill_gaps:

            if skill == "Machine Learning":

                recommendations.add(
                    "Machine Learning Fundamentals"
                )

            elif skill == "Data Cleaning":

                recommendations.add(
                    "Data Cleaning and Preprocessing"
                )

            elif skill == "Data Analysis":

                recommendations.add(
                    "Advanced Data Analysis"
                )

            elif "Python" in skill:

                recommendations.add(
                    "Python for AI and Data Analysis"
                )

            else:

                recommendations.add(
                    f"Training in {skill}"
                )

        roles.append(
            {
                "role_id": role.id,
                "role": role.name,
                "impact": impact,
                "skill_gaps": sorted(
                    skill_gaps
                ),
                "recommendations": sorted(
                    recommendations
                ),
            }
        )

    # --------------------------------------------------------
    # Workforce metrics
    # --------------------------------------------------------

    roles_affected = len(roles)

    high_priority_gaps = sum(
        1
        for role in roles
        if role["skill_gaps"]
    )

    recommendation_count = sum(
        len(role["recommendations"])
        for role in roles
    )

    # --------------------------------------------------------
    # Executive summary
    # --------------------------------------------------------

    if overall_automation == "High":

        executive_summary = (
            f"{process.name} has high AI automation "
            "potential. AI can significantly reduce "
            "repetitive work while employees remain "
            "involved in validation, interpretation, "
            "and decision-making."
        )

    elif overall_automation == "Medium":

        executive_summary = (
            f"{process.name} has moderate AI automation "
            "potential. AI can reduce repetitive work "
            "while employees remain involved in "
            "validation, interpretation, and "
            "decision-making."
        )

    else:

        executive_summary = (
            f"{process.name} has limited AI automation "
            "potential. AI can provide targeted "
            "assistance while employees continue to "
            "perform most core activities."
        )

    return {
        "process_id": process.id,
        "process_name": process.name,
        "executive_summary": executive_summary,
        "automation": {
            "overall_level": overall_automation,
            "activities_analyzed": len(
                opportunities
            ),
        },
        "workforce_impact": {
            "roles_affected": roles_affected,
            "high_impact_roles": high_impact_roles,
            "medium_impact_roles": medium_impact_roles,
            "low_impact_roles": low_impact_roles,
        },
        "skill_gaps": {
            "total_gaps": len(
                all_skill_gaps
            ),
            "high_priority_gaps": (
                high_priority_gaps
            ),
        },
        "reskilling": {
            "recommendations": (
                recommendation_count
            ),
        },
        "roles": roles,
    }




@router.get("/skill-gaps/{process_id}")
def get_skill_gaps(
    process_id: int,
    db: Session = Depends(get_db),
):
    process = get_process_or_404(
        process_id,
        db,
    )

    activities = get_process_activities(
        process_id,
        db,
    )

    # --------------------------------------------------------
    # Collect roles participating in the process
    # --------------------------------------------------------

    role_data = {}

    for activity in activities:

        opportunity = get_latest_opportunity(
            activity.id,
            db,
        )

        if not opportunity:
            continue

        roles = get_activity_roles(
            activity.id,
            db,
        )

        for role in roles:

            if role.id not in role_data:

                role_data[role.id] = {
                    "role": role,
                    "future_skills": [],
                }

            role_data[
                role.id
            ]["future_skills"].extend(
                opportunity.skill_impact or []
            )

    results = []

    # --------------------------------------------------------
    # Calculate gaps per role
    # --------------------------------------------------------

    for role_id, data in role_data.items():

        role = data["role"]

        current_skills = (
            get_role_current_skills(
                role.id,
                db,
            )
        )

        future_skills = data[
            "future_skills"
        ]

        # Normalize AI-generated skills
        required_future_skills = normalize_skills(
            future_skills
        )

        # Calculate actual gaps
        skill_gaps = calculate_skill_gaps(
            current_skills=current_skills,
            future_skills=required_future_skills,
        )

        results.append(
            {
                "role_id": role.id,
                "role": role.name,
                "current_skills": normalize_skills(
                    current_skills
                ),
                "required_future_skills": (
                    required_future_skills
                ),
                "skill_gaps": skill_gaps,
            }
        )

    return {
        "process_id": process.id,
        "process_name": process.name,
        "skill_gaps": results,
    }




@router.get("/recommendations/{process_id}")
def get_recommendations(
    process_id: int,
    db: Session = Depends(get_db),
):
    process = get_process_or_404(
        process_id,
        db,
    )

    activities = get_process_activities(
        process_id,
        db,
    )

    # --------------------------------------------------------
    # Collect gaps per role
    # --------------------------------------------------------

    role_future_skills = {}

    for activity in activities:

        opportunity = get_latest_opportunity(
            activity.id,
            db,
        )

        if not opportunity:
            continue

        roles = get_activity_roles(
            activity.id,
            db,
        )

        for role in roles:

            if role.id not in role_future_skills:

                role_future_skills[
                    role.id
                ] = {
                    "role": role,
                    "skills": [],
                }

            role_future_skills[
                role.id
            ]["skills"].extend(
                opportunity.skill_impact or []
            )

    recommendations = []

    # --------------------------------------------------------
    # Generate recommendations
    # --------------------------------------------------------

    for role_id, data in (
        role_future_skills.items()
    ):

        role = data["role"]

        current_skills = (
            get_role_current_skills(
                role.id,
                db,
            )
        )

        required_future_skills = normalize_skills(
            data["skills"]
        )

        skill_gaps = calculate_skill_gaps(
            current_skills=current_skills,
            future_skills=required_future_skills,
        )

        for skill in skill_gaps:

            if skill == "Machine Learning":

                recommendation = (
                    "Machine Learning Fundamentals"
                )

                priority = "High"

                reason = (
                    "The role is increasingly exposed "
                    "to AI-driven analysis and requires "
                    "foundational machine learning "
                    "knowledge."
                )

            elif skill == "Data Cleaning":

                recommendation = (
                    "Data Cleaning and Preprocessing"
                )

                priority = "Medium"

                reason = (
                    "AI-driven forecasting depends on "
                    "clean, consistent, and properly "
                    "prepared data."
                )

            elif skill == "Data Analysis":

                recommendation = (
                    "Advanced Data Analysis"
                )

                priority = "Medium"

                reason = (
                    "The role will increasingly work "
                    "with AI-generated insights and "
                    "requires stronger analytical "
                    "capabilities."
                )

            elif "Python" in skill:

                recommendation = (
                    "Python for AI and Data Analysis"
                )

                priority = "Medium"

                reason = (
                    "Python skills will help the role "
                    "work effectively with AI-enabled "
                    "analytical workflows."
                )

            else:

                recommendation = (
                    f"Training in {skill}"
                )

                priority = "Medium"

                reason = (
                    "This capability is required for "
                    "effective collaboration with "
                    "AI-enabled workflows."
                )

            recommendations.append(
                {
                    "role_id": role.id,
                    "role": role.name,
                    "skill": skill,
                    "priority": priority,
                    "recommendation": recommendation,
                    "reason": reason,
                }
            )

    # --------------------------------------------------------
    # Remove duplicates
    # --------------------------------------------------------

    unique = {}

    for recommendation in recommendations:

        key = (
            recommendation["role_id"],
            recommendation["skill"],
        )

        unique[key] = recommendation

    return {
        "process_id": process.id,
        "process_name": process.name,
        "recommendations": list(
            unique.values()
        ),
    }



@router.post("/process/{process_id}/run")
def run_process_analysis(
    process_id: int,
    db: Session = Depends(get_db),
):
    """
    Run AI analysis for every activity in a process.

    The endpoint:
    1. Loads the process.
    2. Loads all activities.
    3. Removes previous AI analysis for those activities.
    4. Finds the roles assigned to each activity.
    5. Loads current skills for those roles.
    6. Sends each activity to the AI model.
    7. Stores the generated AI opportunity.
    8. Commits the complete analysis as one transaction.
    """

    process = (
        db.query(Process)
        .filter(Process.id == process_id)
        .first()
    )

    if not process:
        raise HTTPException(
            status_code=404,
            detail="Process not found",
        )

    activities = (
        db.query(Activity)
        .filter(
            Activity.process_id == process_id
        )
        .order_by(Activity.sequence)
        .all()
    )

    if not activities:
        raise HTTPException(
            status_code=404,
            detail="No activities found for this process",
        )

    

    activity_ids = [activity.id for activity in activities]

    if activity_ids:
        db.query(AIOpportunity).filter(
            AIOpportunity.activity_id.in_(activity_ids)
        ).delete(
            synchronize_session=False
        )

    results = []

    

    for activity in activities:

        roles = get_activity_roles(
            activity.id,
            db,
        )

        

        if not roles:

            ai_result = analyze_activity(
                activity_name=activity.name,
                description=activity.description,
            )

            opportunity = AIOpportunity(
                activity_id=activity.id,
                description=ai_result.description,
                ai_capability=ai_result.ai_capability,
                automation_potential=ai_result.automation_potential,
                human_involvement=ai_result.human_involvement,
                business_benefit=ai_result.business_benefit,
                risk=ai_result.risk,
                role_impact=ai_result.role_impact,
                skill_impact=ai_result.skill_impact,
            )

            db.add(opportunity)

            results.append(
                {
                    "activity_id": activity.id,
                    "activity": activity.name,
                    "role": None,
                    "status": "analyzed",
                }
            )

            continue

        

        for role in roles:

            current_skills = get_role_current_skills(
                role.id,
                db,
            )

            print(
                "\n======================================"
            )

            print(
                f"Analyzing activity: "
                f"{activity.name}"
            )

            print(
                f"Role: {role.name}"
            )

            print(
                f"Current skills: "
                f"{current_skills}"
            )

            print(
                "======================================\n"
            )

            ai_result = analyze_activity(
                activity_name=activity.name,
                description=activity.description,
                role_name=role.name,
                skills=current_skills,
            )

            opportunity = AIOpportunity(
                activity_id=activity.id,
                description=ai_result.description,
                ai_capability=ai_result.ai_capability,
                automation_potential=ai_result.automation_potential,
                human_involvement=ai_result.human_involvement,
                business_benefit=ai_result.business_benefit,
                risk=ai_result.risk,
                role_impact=ai_result.role_impact,
                skill_impact=ai_result.skill_impact,
            )

            db.add(opportunity)

            results.append(
                {
                    "activity_id": activity.id,
                    "activity": activity.name,
                    "role_id": role.id,
                    "role": role.name,
                    "status": "analyzed",
                }
            )

    

    try:

        db.commit()

    except Exception as exc:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to save AI analysis: "
                f"{str(exc)}"
            ),
        )

    return {
        "process_id": process.id,
        "process_name": process.name,
        "status": "completed",
        "activities_analyzed": len(activities),
        "results": results,
    }