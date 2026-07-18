from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Dict, Any

class ReceiptRequest(BaseModel):
    raw_input: str = Field(
        ...,
        max_length=5000,
        description="Raw text, logs, or chat descriptions to compile into a receipt."
    )
    currency_code: str = Field(
        "USD",
        max_length=3,
        description="3-letter ISO currency code (e.g. USD, EUR, GBP)."
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Optional additional client metadata."
    )

    @field_validator("raw_input")
    @classmethod
    def validate_raw_input(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Input data cannot be empty or only whitespace")
        return v

class ReceiptItem(BaseModel):
    name: str = Field(..., description="Description of the item")
    qty: str = Field("1", description="Quantity or unit rate (e.g. '2', '1.5h')")
    price: float = Field(..., description="Total price for the item line")

class ParsedReceipt(BaseModel):
    id: str = Field(..., description="Unique receipt identifier")
    merchant: str = Field(..., description="Merchant name")
    date: str = Field(..., description="Transaction timestamp or date string")
    items: List[ReceiptItem] = Field(default_factory=list, description="Parsed item breakdown")
    subtotal: float = Field(..., description="Subtotal amount before tax")
    tax: float = Field(..., description="Tax amount")
    grand_total: float = Field(..., description="Final transaction total")

class ReceiptResponse(BaseModel):
    success: bool = Field(..., description="Indicates if compilation succeeded")
    receipt_id: str = Field(..., description="Unique receipt ID")
    download_url: str = Field(..., description="Signed cloud storage download link")
    execution_time_ms: int = Field(..., description="Server execution time in milliseconds")
    review_required: bool = Field(False, description="Flag indicating anti-fraud review is triggered")
    status: str = Field("COMPLETED", description="Current status of receipt processing")
