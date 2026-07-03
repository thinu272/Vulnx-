"""
MongoDB Atlas connection + Beanie ODM initialization.
"""
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from app.core.config import settings
from app.models.user import User, Organization
from app.models.asset import Asset
from app.models.scan import Scan, ScanJob, ScanProfile
from app.models.finding import Finding
from app.models.report import Report, NotificationChannel, AuditLog

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None


async def init_db() -> None:
    global _client
    try:
        _client = AsyncIOMotorClient(settings.MONGODB_URI)
        db = _client[settings.MONGODB_DB_NAME]
        await init_beanie(
            database=db,
            document_models=[
                User,
                Organization,
                Asset,
                Scan,
                ScanJob,
                ScanProfile,
                Finding,
                Report,
                NotificationChannel,
                AuditLog,
            ],
        )
        logger.info("[OK] MongoDB initialized successfully")
    except Exception as e:
        logger.warning(f"[WARN] MongoDB connection failed: {e}")
        logger.warning("[WARN] Running in development mode without database persistence")
        logger.warning("[WARN] API will work but changes won't be saved")
        try:
            from mongomock_motor import AsyncMongoMockClient
            _client = AsyncMongoMockClient()
            db = _client[settings.MONGODB_DB_NAME]
            await init_beanie(
                database=db,
                document_models=[
                    User,
                    Organization,
                    Asset,
                    Scan,
                    ScanJob,
                    ScanProfile,
                    Finding,
                    Report,
                    NotificationChannel,
                    AuditLog,
                ],
            )
            logger.info("[OK] MongoDB initialized via mongomock-motor in memory")
        except Exception as mock_err:
            logger.error(f"Failed to initialize mongomock-motor: {mock_err}")




def get_client() -> AsyncIOMotorClient | None:
    return _client
