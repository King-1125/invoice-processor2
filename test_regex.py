#!/usr/bin/env python3
import re
import pdfplumber

pdf_path = "test_invoices/许嘉庆/许嘉庆/1219/_25232000000090816295_莫拉（广州）娱乐文化传媒集团有限公司.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

print("=== 测试正则 ===")

patterns = {
    'date': r'(\d{4}) 年 (\d+) 月 (\d+) 日',
    'date2': r'\d{4}年\d+月\d+日',
    'invoice_number': r'发票号码.*?(\d+)',
    'buyer': r'购\s*名称.*?([^\s销]+)',
}

for name, pattern in patterns.items():
    match = re.search(pattern, text)
    if match:
        print(f"✓ {name}: {match.group(0) if name == 'date2' else match.groups() if len(match.groups()) > 1 else match.group(1)}")
    else:
        print(f"✗ {name}: 未匹配")
