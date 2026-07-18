import io
from jinja2 import Template
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from app.schemas.receipt import ParsedReceipt

class PDFGeneratorService:
    @staticmethod
    def render_html_template(receipt: ParsedReceipt, currency_symbol: str) -> str:
        """
        Renders a Jinja2 template into an HTML string in memory.
        """
        html_template = """
        <html>
        <head>
            <style>
                body { font-family: 'Helvetica', sans-serif; color: #191c1e; padding: 20px; }
                .receipt { border: 1px solid #c6c6cd; border-radius: 12px; padding: 30px; max-width: 400px; margin: auto; }
                .header { text-align: center; border-bottom: 2px dashed #eceef0; padding-bottom: 15px; }
                .item-row { display: flex; justify-content: space-between; margin: 10px 0; }
                .totals { border-top: 2px dashed #eceef0; padding-top: 15px; }
            </style>
        </head>
        <body>
            <div class="receipt">
                <div class="header">
                    <h2>{{ receipt.merchant }}</h2>
                    <p>ID: {{ receipt.id }}</p>
                    <p>{{ receipt.date }}</p>
                </div>
                <h3>Items</h3>
                {% for item in receipt.items %}
                <div class="item-row">
                    <span>{{ item.name }} (x{{ item.qty }})</span>
                    <span>{{ currency_symbol }}{{ "%.2f"|format(item.price) }}</span>
                </div>
                {% endfor %}
                <div class="totals">
                    <div class="item-row"><span>Subtotal</span><span>{{ currency_symbol }}{{ "%.2f"|format(receipt.subtotal) }}</span></div>
                    <div class="item-row"><span>Tax (8.25%)</span><span>{{ currency_symbol }}{{ "%.2f"|format(receipt.tax) }}</span></div>
                    <div class="item-row"><strong>TOTAL</strong><strong>{{ currency_symbol }}{{ "%.2f"|format(receipt.grand_total) }}</strong></div>
                </div>
            </div>
        </body>
        </html>
        """
        template = Template(html_template)
        return template.render(receipt=receipt, currency_symbol=currency_symbol)

    @classmethod
    def compile_pdf_binary(cls, receipt: ParsedReceipt, currency_symbol: str) -> bytes:
        """
        Compiles the parsed receipt data directly into an in-memory PDF binary stream
        using ReportLab. Avoids any temporary disk writes.
        """
        # Create an in-memory bytes buffer
        pdf_buffer = io.BytesIO()
        
        # Setup document template with target dimensions (standard invoice size or letter)
        doc = SimpleDocTemplate(
            pdf_buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36
        )
        
        styles = getSampleStyleSheet()
        
        # Define styles matching corporate modern aesthetic
        merchant_style = ParagraphStyle(
            name="MerchantName",
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            alignment=1, # Center
            textColor=colors.HexColor("#000000")
        )
        
        meta_style = ParagraphStyle(
            name="ReceiptMeta",
            fontName="Helvetica",
            fontSize=9,
            leading=12,
            alignment=1, # Center
            textColor=colors.HexColor("#45464d")
        )
        
        label_style = ParagraphStyle(
            name="LabelStyle",
            fontName="Helvetica-Bold",
            fontSize=10,
            leading=12,
            textColor=colors.HexColor("#76777d")
        )
        
        value_style = ParagraphStyle(
            name="ValueStyle",
            fontName="Helvetica",
            fontSize=10,
            leading=12,
            textColor=colors.HexColor("#191c1e")
        )
        
        number_style = ParagraphStyle(
            name="NumberStyle",
            fontName="Helvetica",
            fontSize=10,
            leading=12,
            alignment=2, # Right
            textColor=colors.HexColor("#191c1e")
        )

        total_style = ParagraphStyle(
            name="TotalStyle",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=14,
            textColor=colors.HexColor("#000000")
        )
        
        total_number_style = ParagraphStyle(
            name="TotalNumberStyle",
            fontName="Helvetica-Bold",
            fontSize=12,
            leading=14,
            alignment=2, # Right
            textColor=colors.HexColor("#0058be") # Electric Blue accent
        )

        story = []
        
        # Header
        story.append(Paragraph(receipt.merchant, merchant_style))
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"ID: {receipt.id}", meta_style))
        story.append(Paragraph(receipt.date, meta_style))
        story.append(Spacer(1, 15))
        
        # Items Table
        table_data = [
            [
                Paragraph("ITEM DESCRIPTION", label_style),
                Paragraph("QTY", ParagraphStyle(name="CenterLabel", parent=label_style, alignment=1)),
                Paragraph("TOTAL PRICE", ParagraphStyle(name="RightLabel", parent=label_style, alignment=2))
            ]
        ]
        
        for item in receipt.items:
            table_data.append([
                Paragraph(item.name, value_style),
                Paragraph(item.qty, ParagraphStyle(name="CenterVal", parent=value_style, alignment=1)),
                Paragraph(f"{currency_symbol}{item.price:.2f}", number_style)
            ])
            
        items_table = Table(table_data, colWidths=[280, 80, 100])
        items_table.setStyle(TableStyle([
            ('LINEBELOW', (0, 0), (-1, 0), 1, colors.HexColor("#c6c6cd")),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(items_table)
        story.append(Spacer(1, 15))
        
        # Summary totals
        summary_data = [
            [Paragraph("Subtotal", value_style), Paragraph(f"{currency_symbol}{receipt.subtotal:.2f}", number_style)],
            [Paragraph("Tax (8.25%)", value_style), Paragraph(f"{currency_symbol}{receipt.tax:.2f}", number_style)],
            [Paragraph("TOTAL AMOUNT", total_style), Paragraph(f"{currency_symbol}{receipt.grand_total:.2f}", total_number_style)]
        ]
        
        summary_table = Table(summary_data, colWidths=[360, 100])
        summary_table.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.HexColor("#eceef0")),
            ('LINEABOVE', (0, 2), (-1, 2), 1.5, colors.HexColor("#000000")),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        story.append(summary_table)
        story.append(Spacer(1, 30))
        
        # Footer
        footer_style = ParagraphStyle(
            name="FooterSig",
            fontName="Helvetica-Bold",
            fontSize=8,
            alignment=1,
            textColor=colors.HexColor("#76777d")
        )
        story.append(Paragraph("SIGNED BY RECEIPTAI SECURE NODES", footer_style))
        
        # Build Document
        doc.build(story)
        
        pdf_buffer.seek(0)
        return pdf_buffer.getvalue()
