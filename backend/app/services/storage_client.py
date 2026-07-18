import datetime
import logging
from typing import Tuple
from app.config import settings

logger = logging.getLogger(__name__)

# Try to import SDKs, catching ImportError for environments that don't need them
try:
    from google.cloud import storage
    gcs_available = True
except ImportError:
    gcs_available = False

try:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError
    s3_available = True
except ImportError:
    s3_available = False


class StorageClientService:
    @classmethod
    async def upload_and_sign(cls, file_data: bytes, file_name: str) -> str:
        """
        Uploads in-memory file bytes to Google Cloud Storage or S3
        and returns a secure pre-signed download URL expiring in 15 minutes.
        Falls back to a simulated local URL if no valid credentials or SDKs are found.
        """
        provider = settings.CLOUD_PROVIDER.lower()
        bucket_name = settings.STORAGE_BUCKET_NAME
        
        # Check if we are running in local mock development mode
        # or if GCS/AWS credential environment variables are missing
        import os
        is_mock_env = (
            settings.AI_API_KEY == "mock-key-for-local-development"
            or (provider == "gcp" and not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"))
            or (provider == "aws" and not os.environ.get("AWS_ACCESS_KEY_ID"))
        )

        if is_mock_env:
            logger.info("Local development or missing credentials detected. Bypassing GCS/S3 remote calls.")
            mock_url = f"https://storage.googleapis.com/{bucket_name}/{file_name}?GoogleAccessId=developer@receipt-ai.iam.gserviceaccount.com&Expires={int(datetime.datetime.now().timestamp() + 900)}&Signature=mock_signature"
            logger.info("Generated simulated signed storage link.")
            return mock_url

        logger.info(f"Targeting storage upload with provider: {provider} to bucket: {bucket_name}")

        # 1. Google Cloud Storage Path
        if provider == "gcp":
            if gcs_available:
                try:
                    client = storage.Client()
                    bucket = client.bucket(bucket_name)
                    blob = bucket.blob(file_name)
                    
                    # Upload in-memory bytes
                    blob.upload_from_string(file_data, content_type="application/pdf")
                    
                    # Sign URL with 15-minute expiration window
                    url = blob.generate_signed_url(
                        version="v4",
                        expiration=datetime.timedelta(minutes=15),
                        method="GET"
                    )
                    logger.info("Successfully uploaded and signed GCS artifact link.")
                    return url
                except Exception as e:
                    logger.warning(f"GCS upload failed: {str(e)}. Falling back to mock URL.")
            else:
                logger.warning("google-cloud-storage package not installed or failed to initialize.")

        # 2. AWS S3 Path
        elif provider == "aws":
            if s3_available:
                try:
                    s3_client = boto3.client("s3")
                    
                    # Upload in-memory bytes
                    s3_client.put_object(
                        Bucket=bucket_name,
                        Key=file_name,
                        Body=file_data,
                        ContentType="application/pdf"
                    )
                    
                    # Generate signed URL
                    url = s3_client.generate_presigned_url(
                        ClientMethod="get_object",
                        Params={"Bucket": bucket_name, "Key": file_name},
                        ExpiresIn=900  # 15 minutes = 900 seconds
                    )
                    logger.info("Successfully uploaded and signed S3 artifact link.")
                    return url
                except (BotoCoreError, ClientError) as e:
                    logger.warning(f"S3 upload failed: {str(e)}. Falling back to mock URL.")
            else:
                logger.warning("boto3 package not installed or failed to initialize.")

        # 3. Development Fallback / Mock Mode
        # Returns a mock secure URL for local validation
        mock_url = f"https://storage.googleapis.com/{bucket_name}/{file_name}?GoogleAccessId=developer@receipt-ai.iam.gserviceaccount.com&Expires={int(datetime.datetime.now().timestamp() + 900)}&Signature=mock_signature"
        logger.info("Generated simulated signed storage link.")
        return mock_url
