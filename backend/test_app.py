import sys
import os
import unittest

# Add 'app' parent folder to sys.path so we can import modules correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.schemas.receipt import ParsedReceipt, ReceiptItem
from app.services.ai_client import AIClientService
from app.services.pdf_generator import PDFGeneratorService
from app.services.storage_client import StorageClientService
from app.routes.receipt import check_anti_fraud

class TestBackendMicroservice(unittest.TestCase):
    def test_pii_masking(self):
        """
        Verify that credit cards and passwords are correctly masked.
        """
        raw_log = "My password: secretpassword, payment done with card 4111-2222-3333-4444. Thank you!"
        masked = AIClientService.mask_pii(raw_log)
        
        self.assertNotIn("secretpassword", masked)
        self.assertNotIn("4111-2222-3333-4444", masked)
        self.assertIn("[REDACTED-PASSWORD]", masked)
        self.assertIn("[REDACTED-CARD]", masked)

    def test_anti_fraud_trigger_high_value(self):
        """
        Verify that values > $10,000 trigger Requires_Review flag.
        """
        receipt = ParsedReceipt(
            id="RCPT-123",
            merchant="Big Merchant",
            date="2023-10-24",
            items=[ReceiptItem(name="Server Farm Lease", qty="1", price=12000.0)],
            subtotal=12000.0,
            tax=0.0,
            grand_total=12000.0
        )
        
        review_required = check_anti_fraud(receipt)
        self.assertTrue(review_required)

    def test_anti_fraud_trigger_keywords(self):
        """
        Verify that high-risk keywords in item names trigger review.
        """
        receipt = ParsedReceipt(
            id="RCPT-123",
            merchant="Big Merchant",
            date="2023-10-24",
            items=[ReceiptItem(name="Exploit for refund bypass v2", qty="1", price=50.0)],
            subtotal=50.0,
            tax=4.12,
            grand_total=54.12
        )
        
        review_required = check_anti_fraud(receipt)
        self.assertTrue(review_required)

    def test_pdf_generation_binary(self):
        """
        Verify that ReportLab compiles a valid PDF byte buffer starting with '%PDF-'.
        """
        receipt = ParsedReceipt(
            id="RCPT-88291",
            merchant="CloudSystems Inc.",
            date="Oct 24, 2023",
            items=[
                ReceiptItem(name="Cloud Compute (vCPU)", qty="1.0h", price=45.00),
                ReceiptItem(name="Storage Tier 2", qty="50GB", price=12.50)
            ],
            subtotal=57.50,
            tax=4.74,
            grand_total=62.24
        )
        
        pdf_bytes = PDFGeneratorService.compile_pdf_binary(receipt, "$")
        
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

    def test_storage_mock_signing(self):
        """
        Verify that Storage client returns a valid mock signed URL.
        """
        import asyncio
        url = asyncio.run(StorageClientService.upload_and_sign(b"%PDF-...", "receipts/test.pdf"))
        
        self.assertIsInstance(url, str)
        self.assertTrue(url.startswith("https://"))
        self.assertIn("receipts/test.pdf", url)

if __name__ == "__main__":
    unittest.main()
