import re
import httpx
import json
import logging
from typing import Dict, Any, List
from app.config import settings
from app.schemas.receipt import ParsedReceipt, ReceiptItem

logger = logging.getLogger(__name__)

class AIClientService:
    @staticmethod
    def mask_pii(text: str) -> str:
        """
        Sanitizer to strip or mask sensitive user credentials or financial PANs:
        - Masks 13-16 digit credit card PAN numbers.
        - Masks password assignments like 'password = secret' or 'pass: secret'.
        """
        # Mask Credit Cards (13 to 16 digits, with optional hyphens or spaces)
        cc_pattern = r"\b(?:\d[ -]*?){13,16}\b"
        sanitized = re.sub(cc_pattern, "[REDACTED-CARD]", text)

        # Mask Password declarations
        pwd_pattern = r"(?i)\b(password|pwd|pass|secret)\b\s*[:=\s]\s*(\S+)"
        sanitized = re.sub(pwd_pattern, r"\1: [REDACTED-PASSWORD]", sanitized)
        
        return sanitized

    @classmethod
    async def parse_with_ai(cls, raw_input: str, currency_code: str) -> ParsedReceipt:
        """
        Sends masked input to LLM for structured JSON extraction.
        Falls back to a deterministic regex parser on failure or timeout.
        """
        # 1. Mask PII before dispatching
        masked_input = cls.mask_pii(raw_input)
        
        # Define prompt schema instructions
        system_prompt = (
            "You are a precise financial document extraction API. "
            "Your output must be strict JSON conforming exactly to this schema:\n"
            "{\n"
            "  \"id\": \"string (e.g. RCPT-12345)\",\n"
            "  \"merchant\": \"string (merchant/store name)\",\n"
            "  \"date\": \"string (date/time of transaction)\",\n"
            "  \"items\": [\n"
            "    { \"name\": \"string\", \"qty\": \"string\", \"price\": float }\n"
            "  ],\n"
            "  \"subtotal\": float,\n"
            "  \"tax\": float,\n"
            "  \"grand_total\": float\n"
            "}\n"
            "Extract data from the transaction log provided. Do not invent items. "
            "Return only raw JSON. Do not include markdown wraps."
        )

        try:
            if settings.AI_API_KEY == "mock-key-for-local-development":
                # Simulated AI response for developer testing
                logger.info("Using simulated AI response for local testing.")
                return cls._simulate_ai_response(masked_input, currency_code)

            async with httpx.AsyncClient(timeout=3.0) as client:
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {settings.AI_API_KEY}"
                }
                payload = {
                    "model": "gpt-4-turbo",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Extract details from:\\n{masked_input}"}
                    ],
                    "temperature": 0.0,
                    "response_format": {"type": "json_object"}
                }
                
                response = await client.post(settings.AI_API_URL, json=payload, headers=headers)
                
                if response.status_code == 200:
                    resp_json = response.json()
                    content = resp_json["choices"][0]["message"]["content"]
                    data = json.loads(content)
                    return ParsedReceipt(**data)
                else:
                    logger.warning(f"AI API failed with status {response.status_code}. Activating fallback parser.")
                    return cls._fallback_regex_parser(masked_input)

        except Exception as e:
            logger.error(f"Error during AI parsing: {str(e)}. Activating fallback parser.")
            return cls._fallback_regex_parser(masked_input)

    @classmethod
    def _fallback_regex_parser(cls, text: str) -> ParsedReceipt:
        """
        Deterministic regex parser to salvage receipt data if external AI fails.
        """
        logger.info("Executing regex-based fallback parser.")
        
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        
        # Default fallback values
        receipt_id = "RCPT-FALLBACK"
        merchant = "Unknown Merchant"
        date_val = "Pending Date"
        items: List[ReceiptItem] = []
        
        # Try to parse ID
        for line in lines:
            id_match = re.search(r"(?i)\b(id|receipt|rcpt|inv)\b[:#\s]+([a-z0-9\-]+)", line)
            if id_match:
                receipt_id = f"RCPT-{id_match.group(2).upper()}"
                break
        
        # Try to parse Merchant (usually first line if not starting with metadata markers)
        for line in lines:
            if not any(token in line.lower() for token in ["id:", "date:", "receipt", "#", "http"]):
                merchant = line
                break
                
        # Try to parse Date
        for line in lines:
            date_match = re.search(r"\b\d{1,2}\s+[a-zA-Z]{3}\s+\d{4}\b|\b\d{4}-\d{2}-\d{2}\b", line)
            if date_match:
                date_val = date_match.group(0)
                break

        # Parse items (matching: name, quantity/units, price)
        # Matches formats: "Cloud Compute 1.0h $45.00" or "Storage Tier 2 $12.50"
        for line in lines:
            # Skip totals/metadata lines
            if any(t in line.lower() for t in ["subtotal", "tax", "total", "grand total", "id:", "date:"]):
                continue
            
            # Match decimal numbers representing price at the end
            price_match = re.search(r"[\$€£]?\s*(\d+\.\d{2})\b", line)
            if price_match:
                price = float(price_match.group(1))
                # Remove price and currency symbols to get item details
                rem_text = re.sub(r"[\$€£]?\s*\d+\.\d{2}\b", "", line).strip()
                
                # Check for quantity (e.g. "50GB", "12k", "2x", "1.0h")
                qty_match = re.search(r"\b(\d+(?:\.\d+)?[a-zA-Z]*)\b$", rem_text)
                qty = "1"
                item_name = rem_text
                if qty_match:
                    qty = qty_match.group(1)
                    item_name = rem_text.replace(qty, "").strip()
                
                items.append(ReceiptItem(name=item_name or "Line Item", qty=qty, price=price))

        # Calculate values
        subtotal = sum(it.price for it in items)
        tax = subtotal * 0.0825  # 8.25% default
        grand_total = subtotal + tax

        return ParsedReceipt(
            id=receipt_id,
            merchant=merchant,
            date=date_val,
            items=items,
            subtotal=round(subtotal, 2),
            tax=round(tax, 2),
            grand_total=round(grand_total, 2)
        )

    @classmethod
    def _simulate_ai_response(cls, text: str, currency_code: str) -> ParsedReceipt:
        """
        Mock response builder for developer mode.
        """
        # Run the fallback regex parser to provide realistic mock extraction
        return cls._fallback_regex_parser(text)
