import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from backend.database import get_db
from backend.models.orm_models import (
    User, Campaign, CampaignEnrollment, Institution, Domain, Role
)
from backend.models.schemas import CampaignCreate, CampaignOut
from backend.utils.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/campaign", tags=["Campaign"])


@router.get("/{user_id}")
async def get_user_campaigns(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Get enrolled campaigns
        result = await db.execute(
            select(Campaign, CampaignEnrollment)
            .join(CampaignEnrollment, Campaign.id == CampaignEnrollment.campaign_id)
            .where(CampaignEnrollment.user_id == user_id, Campaign.is_active == True)
        )
        enrolled = result.all()

        # Get available campaigns
        available = await db.execute(
            select(Campaign).where(Campaign.is_active == True).limit(10)
        )

        return {
            "enrolled": [
                {
                    "id": str(c.id),
                    "title": c.title,
                    "description": c.description,
                    "target_role": c.target_role,
                    "enrolled_at": e.enrolled_at.isoformat(),
                }
                for c, e in enrolled
            ],
            "available": [
                {
                    "id": str(c.id),
                    "title": c.title,
                    "description": c.description,
                    "target_role": c.target_role,
                    "start_date": c.start_date.isoformat() if c.start_date else None,
                    "end_date": c.end_date.isoformat() if c.end_date else None,
                }
                for c in available.scalars().all()
            ],
        }
    except Exception as e:
        logger.error(f"Get campaigns error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch campaigns")


@router.post("/create", response_model=CampaignOut, status_code=201)
async def create_campaign(
    payload: CampaignCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        # Check role
        role_result = await db.execute(select(Role).where(Role.id == current_user.role_id))
        role = role_result.scalar_one_or_none()
        if not role or role.name not in ["institution", "admin"]:
            raise HTTPException(status_code=403, detail="Only institutions can create campaigns")

        # Get institution
        inst_result = await db.execute(
            select(Institution).where(Institution.admin_id == current_user.id)
        )
        institution = inst_result.scalar_one_or_none()

        # Domain validation
        domain_result = await db.execute(select(Domain).where(Domain.id == payload.domain_id))
        domain = domain_result.scalar_one_or_none()
        if not domain:
            raise HTTPException(status_code=404, detail="Domain not found")

        campaign = Campaign(
            institution_id=institution.id if institution else None,
            title=payload.title,
            description=payload.description,
            domain_id=payload.domain_id,
            target_role=payload.target_role,
            start_date=payload.start_date,
            end_date=payload.end_date,
            created_by=current_user.id,
        )
        db.add(campaign)
        await db.commit()
        await db.refresh(campaign)
        return campaign
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create campaign error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Failed to create campaign")


@router.post("/enroll/{campaign_id}")
async def enroll_campaign(
    campaign_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    try:
        campaign_result = await db.execute(
            select(Campaign).where(Campaign.id == campaign_id, Campaign.is_active == True)
        )
        campaign = campaign_result.scalar_one_or_none()
        if not campaign:
            raise HTTPException(status_code=404, detail="Campaign not found")

        existing = await db.execute(
            select(CampaignEnrollment).where(
                CampaignEnrollment.campaign_id == campaign_id,
                CampaignEnrollment.user_id == current_user.id,
            )
        )
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Already enrolled")

        enrollment = CampaignEnrollment(campaign_id=campaign_id, user_id=current_user.id)
        db.add(enrollment)
        await db.commit()
        return {"message": f"Enrolled in '{campaign.title}'"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Enroll error: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail="Enrollment failed")
