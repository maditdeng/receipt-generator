import time
import uuid
import logging
from fastapi import APIRouter, HTTPException, Request, Header, Depends, status
from app.schemas.receipt import ReceiptRequest, ReceiptResponse, ParsedReceipt
from app.services.ai_client import AIClientService
from app.services.pdf_generator import PDFGeneratorService
from app.services.storage_client import StorageClientService
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/receipts", tags=["Receipts"])

# Simple in-memory token-bucket rate limiter per client IP
ip_buckets = {}  # Format: { ip: { tokens: float, last_update: float } }

def rate_limiter(request: Request):
    """
    Asynchronous token-bucket rate limiter dependency.
    Limits clients to settings.RATE_LIMIT_LIMIT requests per settings.RATE_LIMIT_WINDOW_SECONDS.
    """
    client_ip = request.client.host if request.client else "unknown-ip"
    now = time.time()
    
    limit = settings.RATE_LIMIT_LIMIT
    window = settings.RATE_LIMIT_WINDOW_SECONDS
    fill_rate = limit / window
    
    if client_ip not in ip_buckets:
        ip_buckets[client_ip] = {"tokens": float(limit), "last_update": now}
        
    bucket = ip_buckets[client_ip]
    
    # Calculate delta and replenish tokens
    delta = now - bucket["last_update"]
    bucket["tokens"] = min(float(limit), bucket["tokens"] + delta * fill_rate)
    bucket["last_update"] = now
    
    # Check tokens
    if bucket["tokens"] < 1.0:
        logger.warning(f"Rate limit exceeded for client IP: {client_ip}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Maximum 60 requests per minute."
        )
        
    bucket["tokens"] -= 1.0


def check_anti_fraud(receipt: ParsedReceipt, x_admin_review: str = Header(None)) -> bool:
    """
    Anti-Fraud Engine checks:
    - Triggers review if grand_total exceeds $10,000.
    - Triggers review if high-risk keywords are present in merchant or line item names.
    - Overridden if 'X-Admin-Review' header matches 'bypass-authorized'.
    """
    high_risk_keywords = ["refund bypass", "cashback loop", "chargeback exploit", "wire transfer audit override"]
    
    # Check total
    if receipt.grand_total > 10000.0:
        logger.warning(f"Anti-Fraud trigger: Receipt {receipt.id} grand total (${receipt.grand_total}) exceeds $10,000.")
        if x_admin_review != "bypass-authorized":
            return True
            
    # Check keywords in merchant name
    if any(kw in receipt.merchant.lower() for kw in high_risk_keywords):
        logger.warning(f"Anti-Fraud trigger: Receipt {receipt.id} merchant contains flagged keywords.")
        if x_admin_review != "bypass-authorized":
            return True
            
    # Check keywords in item names
    for item in receipt.items:
        if any(kw in item.name.lower() for kw in high_risk_keywords):
            logger.warning(f"Anti-Fraud trigger: Receipt {receipt.id} item description '{item.name}' contains flagged keywords.")
            if x_admin_review != "bypass-authorized":
                return True
                
    return False


@router.post(
    "/generate",
    response_model=ReceiptResponse,
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(rate_limiter)]
)
async def generate_receipt_endpoint(
    payload: ReceiptRequest,
    x_admin_review: str = Header(None)
):
    """
    Orchestrates the 6 sequential data loops for receipt compilation:
    1. INGEST: Accept and validate payloads.
    2. PROCESS (Outbound AI): Mask PII and request AI structured parser.
    3. PARSE (Inbound): Ingest structured JSON (or trigger regex fallback).
    4. RENDER & COMPILE: Render in Jinja2 template and compile to in-memory PDF.
    5. STORE: Upload memory buffer to Cloud Storage.
    6. RESPOND: Sign download URL and return result under target deadline.
    """
    start_time = time.time()
    receipt_id = f"RCPT-{uuid.uuid4().hex[:8].upper()}"
    
    try:
        # Step 2 & 3: PROCESS & PARSE via AI Client Service
        parsed_receipt: ParsedReceipt = await AIClientService.parse_with_ai(
            raw_input=payload.raw_input,
            currency_code=payload.currency_code
        )
        
        # Override generated ID with unique transaction code if not parsed
        if not parsed_receipt.id or parsed_receipt.id == "RCPT-FALLBACK":
            parsed_receipt.id = receipt_id
        else:
            receipt_id = parsed_receipt.id

        # Security: Anti-Fraud Engine evaluation
        review_required = check_anti_fraud(parsed_receipt, x_admin_review)
        
        # Determine currency symbol
        currency_symbols = {"USD": "$", "EUR": "€", "GBP": "£", "JPY": "¥"}
        currency_symbol = currency_symbols.get(payload.currency_code.upper(), "$")

        # Step 4: RENDER & COMPILE in-memory PDF
        pdf_bytes = PDFGeneratorService.compile_pdf_binary(parsed_receipt, currency_symbol)
        
        # Step 5: STORE in Cloud Storage (GCS or S3)
        file_name = f"receipts/{receipt_id}.pdf"
        signed_url = await StorageClientService.upload_and_sign(pdf_bytes, file_name)
        
        # Step 6: RESPOND
        end_time = time.time()
        execution_time_ms = int((end_time - start_time) * 1000)
        
        # Monitor target deadline
        if execution_time_ms > settings.TARGET_DEADLINE_MS:
            logger.warning(f"Target deadline exceeded: {execution_time_ms}ms (Target: {settings.TARGET_DEADLINE_MS}ms)")

        return ReceiptResponse(
            success=True,
            receipt_id=receipt_id,
            download_url=signed_url,
            execution_time_ms=execution_time_ms,
            review_required=review_required,
            status="REVIEW_PENDING" if review_required else "COMPLETED"
        )

    except Exception as e:
        logger.error(f"Uncaught pipeline exception: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Failed to process and compile receipt data logs: {str(e)}"
        )
