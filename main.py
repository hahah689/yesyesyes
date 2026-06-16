"""Smart Retail Analytics System - Backend Application"""
import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("smart-retail")

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events"""
    try:
        # Create database if not exists
        import pymysql
        conn = pymysql.connect(host="localhost", port=3306, user="root", password="123456")
        with conn.cursor() as cur:
            cur.execute("CREATE DATABASE IF NOT EXISTS irbas_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        conn.close()
        logger.info("Database irbas_db ensured")

        # Import all 15 models
        import src.models.admin  # noqa
        import src.models.category  # noqa
        import src.models.user  # noqa
        import src.models.product  # noqa
        import src.models.address  # noqa
        import src.models.favorite  # noqa
        import src.models.cart_item  # noqa
        import src.models.order  # noqa
        import src.models.behavior_log  # noqa
        import src.models.rfm_score  # noqa
        import src.models.search_keyword_stat  # noqa
        import src.models.report  # noqa

        from src.database import engine, Base
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("All 15 database tables created")

        # Insert preset data (segment_dict + admin)
        await _seed_data()
        logger.info("Preset data seeded")

        app.state.db_available = True
    except Exception as e:
        logger.warning(f"Database not available: {e}")
        app.state.db_available = False

    # Redis
    try:
        from src.utils.redis_client import init_redis
        await init_redis()
        logger.info("Redis connected")
        app.state.redis_available = True
    except Exception as e:
        logger.warning(f"Redis not available: {e}")
        app.state.redis_available = False

    # Auto-train recommendation engine
    try:
        from src.analytics.recommendation import recommender
        result = await recommender.train()
        logger.info(f"Recommendation engine: {result}")
    except Exception as e:
        logger.warning(f"Recommendation training skipped: {e}")

    # Auto-calculate RFM scores
    try:
        from src.analytics.rfm_calculator import RFMScoringEngine
        engine = RFMScoringEngine()
        rfm_result = await engine.calculate_all_users()
        logger.info(f"RFM scores: {rfm_result}")
    except Exception as e:
        logger.warning(f"RFM calculation skipped: {e}")

    yield

    try:
        if app.state.db_available:
            await engine.dispose()
    except Exception:
        pass


async def _seed_data():
    """Insert preset data if not exists"""
    from src.database import async_session
    from src.models.rfm_score import SegmentDict
    from src.models.admin import Admin
    from sqlalchemy import select

    async with async_session() as db:
        # Segment dictionary (7 groups)
        result = await db.execute(select(SegmentDict).limit(1))
        if not result.scalar_one_or_none():
            segments = [
                ("high_value", "高价值用户", "消费频次高、金额大", "#FF6B6B"),
                ("loyal", "忠实用户", "消费频次高、金额中等", "#4ECDC4"),
                ("potential", "潜力用户", "近期有消费、频次中等", "#45B7D1"),
                ("new_user", "新用户", "首次消费或近期注册", "#96CEB4"),
                ("at_risk", "流失风险用户", "曾高频消费但近期无消费", "#FFEAA7"),
                ("lost", "流失用户", "长期无消费", "#DDA0DD"),
                ("general", "一般用户", "消费频次和金额均偏低", "#B0BEC5"),
            ]
            for code, name, desc, color in segments:
                db.add(SegmentDict(segment_code=code, segment_name=name, description=desc, color=color))
            await db.commit()

        # Admin accounts
        from src.auth.password_handler import hash_password
        result = await db.execute(select(Admin).limit(1))
        if not result.scalar_one_or_none():
            pw = hash_password("123456")
            db.add(Admin(username="admin", password_hash=pw, real_name="超级管理员", role=1))
            db.add(Admin(username="analyst1", password_hash=pw, real_name="数据分析师A", role=2))
            db.add(Admin(username="operator1", password_hash=pw, real_name="运营人员A", role=3))
            await db.commit()


app = FastAPI(
    title="智能零售用户行为分析系统 API",
    description="Smart Retail User Behavior Analytics System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from src.api.v1 import api_router

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "智能零售用户行为分析系统 API v1.0.0"}


@app.get("/health")
async def health_check(request: Request):
    return {
        "status": "running",
        "db": "connected" if getattr(request.app.state, "db_available", False) else "disconnected",
        "redis": "connected" if getattr(request.app.state, "redis_available", False) else "disconnected",
    }
