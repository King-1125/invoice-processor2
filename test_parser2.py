#!/usr/bin/env python3
import sys
sys.path.insert(0, "skills/pdf-invoice-workflow-2.0.0")
from src.parsers.invoice_parser import InvoiceParser
import pdfplumber
import re

pdf_path = "test_invoices/许嘉庆/许嘉庆/1219/_25232000000090816295_莫拉（广州）娱乐文化传媒集团有限公司.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

# 直接测试
pattern = r'(\d{4}) 年 (\d+) 月 (\d+) 日'
match = re.search(pattern, text)
print(f"直接匹配：{match}")
if match:
    print(f"  结果：{match.groups()}")

# 测试编译后的
parser = InvoiceParser()
compiled = parser.compiled_patterns['date']
match2 = compiled.search(text)
print(f"\n编译后匹配：{match2}")
if match2:
    print(f"  结果：{match2.groups()}")

# 打印 pattern
print(f"\nPattern: {parser.PATTERNS['date']}")
