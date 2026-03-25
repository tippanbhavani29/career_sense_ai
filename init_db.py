import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.ext.asyncio import create_async_engine
from backend.config import get_settings
from backend.database import Base
from backend.models.orm_models import *  # noqa – registers all models

logger = logging.getLogger(__name__)


async def init_database():
    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ All tables created successfully")
    except Exception as e:
        logger.error(f"❌ Database init failed: {e}")
        raise
    finally:
        await engine.dispose()


async def seed_database():
    """Seed initial domain/skill/question data."""
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
    from sqlalchemy import select, text
    from backend.models.orm_models import Domain, Skill, Role
    from backend.services.question_bank import QUESTION_BANK

    settings = get_settings()
    engine = create_async_engine(settings.DATABASE_URL)
    SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with SessionLocal() as db:
        try:
            # Seed roles
            for role_name in ["student", "institution", "admin"]:
                exists = await db.execute(select(Role).where(Role.name == role_name))
                if not exists.scalar_one_or_none():
                    db.add(Role(name=role_name))

            # Seed domains
            domain_data = [
                (1, "AI/ML", "Artificial Intelligence & Machine Learning", "bi-cpu"),
                (2, "Web Development", "Frontend, Backend & Full Stack", "bi-browser-chrome"),
                (3, "Data Science", "Data Analysis & Visualization", "bi-bar-chart"),
                (4, "Cybersecurity", "Security, Ethical Hacking & Defense", "bi-shield-lock"),
                (5, "Cloud Computing", "AWS, GCP, Azure & DevOps", "bi-cloud"),
                (6, "Mobile Development", "iOS, Android & Cross Platform", "bi-phone"),
                (7, "Blockchain", "Smart Contracts & DeFi", "bi-link-45deg"),
                (8, "Game Development", "Unity, Unreal & Game Design", "bi-controller"),
            ]
            for did, name, desc, icon in domain_data:
                exists = await db.execute(select(Domain).where(Domain.name == name))
                if not exists.scalar_one_or_none():
                    db.add(Domain(id=did, name=name, description=desc, icon=icon))

            # Seed skills per domain
            skill_map = {
                1: ["Python", "Machine Learning", "Deep Learning", "Mathematics", "Statistics", "TensorFlow", "PyTorch"],
                2: ["HTML", "CSS", "JavaScript", "React", "Node.js", "SQL", "Docker"],
                3: ["Python", "SQL", "Statistics", "Pandas", "Matplotlib", "Tableau"],
                4: ["Networking", "Linux", "Python", "Security Protocols", "Cryptography"],
                5: ["AWS", "Docker", "Kubernetes", "Terraform", "Linux"],
                6: ["Swift", "Kotlin", "Flutter", "React Native", "UI/UX"],
                7: ["Solidity", "JavaScript", "Cryptography", "Smart Contracts", "Web3"],
                8: ["C#", "Unity", "C++", "Mathematics", "Physics", "Game Design"],
            }
            for domain_id, skills in skill_map.items():
                for skill_name in skills:
                    exists = await db.execute(select(Skill).where(Skill.name == skill_name, Skill.domain_id == domain_id))
                    if not exists.scalar_one_or_none():
                        db.add(Skill(name=skill_name, domain_id=domain_id))

            await db.commit()
            logger.info("✅ Database seeded successfully")
        except Exception as e:
            logger.error(f"❌ Seeding failed: {e}")
            await db.rollback()
            raise
        finally:
            await db.close()
    await engine.dispose()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("🚀 Initializing CareerSense AI database...")
    asyncio.run(init_database())
    print("🌱 Seeding initial data...")
    asyncio.run(seed_database())
    print("✅ Done!")
