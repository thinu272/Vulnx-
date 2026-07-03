"""
MinIO object storage wrapper used to persist scan artifacts, evidence
screenshots, and generated reports outside the database.
"""
import io
import logging
from datetime import timedelta

from minio import Minio
from minio.error import S3Error

from app.core.config import settings

logger = logging.getLogger(__name__)

_client = None
_init_attempted = False


def get_client() -> Minio | None:
    global _client, _init_attempted
    if _init_attempted:
        return _client
    
    _init_attempted = True
    try:
        _client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        logger.info("[OK] MinIO client initialized")
        return _client
    except Exception as e:
        logger.warning(f"[WARN] MinIO client initialization failed: {e}")
        return None


def ensure_buckets() -> None:
    client = get_client()
    if client is None:
        logger.warning("MinIO client not available, skipping bucket initialization")
        return
    try:
        for bucket in (settings.MINIO_BUCKET_REPORTS, settings.MINIO_BUCKET_EVIDENCE):
            if not client.bucket_exists(bucket):
                client.make_bucket(bucket)
    except Exception as e:
        logger.warning(f"Failed to ensure buckets: {e}")


def upload_bytes(bucket: str, object_key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
    client = get_client()
    if client is None:
        raise RuntimeError("MinIO client not available")
    ensure_buckets()
    client.put_object(bucket, object_key, io.BytesIO(data), length=len(data), content_type=content_type)
    return object_key


def get_presigned_url(bucket: str, object_key: str, expires_minutes: int = 60) -> str:
    client = get_client()
    if client is None:
        raise RuntimeError("MinIO client not available")
    try:
        return client.presigned_get_object(bucket, object_key, expires=timedelta(minutes=expires_minutes))
    except S3Error as e:
        raise RuntimeError(f"Failed to generate presigned URL: {e}")


def download_bytes(bucket: str, object_key: str) -> bytes:
    response = _client.get_object(bucket, object_key)
    try:
        return response.read()
    finally:
        response.close()
        response.release_conn()
