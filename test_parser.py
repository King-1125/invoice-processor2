#!/usr/bin/env python3
import sys
sys.path.insert(0, "skills/pdf-invoice-workflow-2.0.0")
from src.parsers.invoice_parser import InvoiceParser
import pdfplumber

pdf_path = "test_invoices/许嘉庆/许嘉庆/1219/_25232000000090816295_莫拉（广州）娱乐文化传媒集团有限公司.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

parser = InvoiceParser()
result = parser.parse(text)

print("=== 解析结果 ===")
print("置信度:", result['confidence'])
print("字段:", result['fields'])
print("错误:", result['errors'])
