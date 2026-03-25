import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct
from backend.database import get_db
from backend.models.orm_models import (
    User, Role, Score, Domain, UserDomain, Recommendation, Progress,
    CampaignEnrollment, Campaign, Institution, UserSkill, Confidence, PostTest
)
from backend.utils.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/student")
async def student_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        uid = current_user.id

        # Role
        role_r = await db.execute(select(Role).where(Role.id == current_user.role_id))
        role = role_r.scalar_one_or_none()

        # Domain
        domain_r = await db.execute(
            select(UserDomain, Domain).join(Domain, UserDomain.domain_id == Domain.id)
            .where(UserDomain.user_id == uid)
            .order_by(UserDomain.selected_at.desc()).limit(1)
        )
        domain_row = domain_r.first()
        domain_name = domain_row[1].name if domain_row else None

        # Scores
        scores_r = await db.execute(
            select(Score).where(Score.user_id == uid).order_by(Score.created_at.asc())
        )
        scores = scores_r.scalars().all()
        latest_score = scores[-1].score if scores else None

        # Recommendation
        rec_r = await db.execute(
            select(Recommendation).where(Recommendation.user_id == uid)
            .order_by(Recommendation.created_at.desc()).limit(1)
        )
        rec = rec_r.scalar_one_or_none()

        # Skill count
        skill_r = await db.execute(select(func.count(UserSkill.id)).where(UserSkill.user_id == uid))
        skill_count = skill_r.scalar_one() or 0

        # Progress
        prog_r = await db.execute(select(Progress).where(Progress.user_id == uid).limit(1))
        prog = prog_r.scalar_one_or_none()
        progress_pct = prog.completion_pct if prog else 0

        # Campaigns
        camp_r = await db.execute(select(func.count(CampaignEnrollment.id)).where(CampaignEnrollment.user_id == uid))
        camp_count = camp_r.scalar_one() or 0

        # Confidence vs Score chart data
        conf_r = await db.execute(
            select(Confidence).where(Confidence.user_id == uid).order_by(Confidence.created_at.asc())
        )
        confidences = conf_r.scalars().all()

        # Post tests
        pt_r = await db.execute(select(PostTest).where(PostTest.user_id == uid).order_by(PostTest.created_at.asc()))
        post_tests = pt_r.scalars().all()

        return {
            "user": {
                "id": str(uid),
                "name": current_user.full_name,
                "email": current_user.email,
                "role": role.name if role else "student",
            },
            "domain": domain_name,
            "latest_score": latest_score,
            "skill_count": skill_count,
            "top_recommendation": rec.role if rec else None,
            "progress_pct": progress_pct,
            "campaigns_enrolled": camp_count,
            "chart_data": {
                "scores": [{"label": f"Attempt {i+1}", "value": s.score} for i, s in enumerate(scores)],
                "confidence_vs_score": [
                    {"attempt": i+1, "confidence": c.self_rating * 10, "score": scores[i].score if i < len(scores) else 0}
                    for i, c in enumerate(confidences)
                ],
                "post_tests": [{"label": f"Test {i+1}", "score": pt.score, "improvement": pt.improvement} for i, pt in enumerate(post_tests)],
            },
        }
    except Exception as e:
        logger.error(f"Student dashboard error: {e}")
        raise HTTPException(status_code=500, detail="Failed to load student dashboard")


@router.get("/institution")
async def institution_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Get institution
        inst_r = await db.execute(select(Institution).where(Institution.admin_id == current_user.id))
        institution = inst_r.scalar_one_or_none()

        if not institution:
            raise HTTPException(status_code=404, detail="Institution not found for this user")

        inst_id = institution.id

        # Active campaigns
        camp_r = await db.execute(
            select(Campaign).where(Campaign.institution_id == inst_id, Campaign.is_active == True)
        )
        campaigns = camp_r.scalars().all()

        # Total enrolled students
        enroll_r = await db.execute(
            select(func.count(distinct(CampaignEnrollment.user_id)))
            .join(Campaign, CampaignEnrollment.campaign_id == Campaign.id)
            .where(Campaign.institution_id == inst_id)
        )
        total_students = enroll_r.scalar_one() or 0

        # Avg score
        avg_r = await db.execute(select(func.avg(Score.score)))
        avg_score = avg_r.scalar_one() or 0

        # Domain distribution
        domain_r = await db.execute(
            select(Domain.name, func.count(UserDomain.id))
            .join(UserDomain, Domain.id == UserDomain.domain_id)
            .group_by(Domain.name)
        )
        domain_dist = {row[0]: row[1] for row in domain_r.all()}

        return {
            "institution": {"id": str(inst_id), "name": institution.name},
            "total_students": total_students,
            "active_campaigns": len(campaigns),
            "avg_score": round(avg_score, 1),
            "domain_distribution": domain_dist,
            "campaigns": [
                {
                    "id": str(c.id),
                    "title": c.title,
                    "target_role": c.target_role,
                    "start_date": c.start_date.isoformat() if c.start_date else None,
                    "end_date": c.end_date.isoformat() if c.end_date else None,
                }
                for c in campaigns
            ],
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Institution dashboard error: {e}")
        raise HTTPException(status_code=500, detail="Failed to load institution dashboard")


@router.get("/admin")
async def admin_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Total users
        users_r = await db.execute(select(func.count(User.id)))
        total_users = users_r.scalar_one() or 0

        # Total institutions
        inst_r = await db.execute(select(func.count(Institution.id)))
        total_institutions = inst_r.scalar_one() or 0

        # Total campaigns
        camp_r = await db.execute(select(func.count(Campaign.id)))
        total_campaigns = camp_r.scalar_one() or 0

        # Avg score
        avg_r = await db.execute(select(func.avg(Score.score)))
        avg_score = avg_r.scalar_one() or 0

        # Domain distribution
        domain_r = await db.execute(
            select(Domain.name, func.count(UserDomain.id))
            .join(UserDomain, Domain.id == UserDomain.domain_id)
            .group_by(Domain.name)
        )
        domain_dist = {row[0]: row[1] for row in domain_r.all()}

        # Users by role
        role_r = await db.execute(
            select(Role.name, func.count(User.id))
            .join(User, Role.id == User.role_id)
            .group_by(Role.name)
        )
        role_dist = {row[0]: row[1] for row in role_r.all()}

        return {
            "total_users": total_users,
            "total_institutions": total_institutions,
            "total_campaigns": total_campaigns,
            "avg_score": round(avg_score, 1),
            "domain_distribution": domain_dist,
            "role_distribution": role_dist,
        }
    except Exception as e:
        logger.error(f"Admin dashboard error: {e}")
        raise HTTPException(status_code=500, detail="Failed to load admin dashboard")
