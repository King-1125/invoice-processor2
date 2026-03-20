#!/usr/bin/env python3
import re
import pdfplumber

pdf_path = "test_invoices/许嘉庆/许嘉庆/1219/_25232000000090816295_莫拉（广州）娱乐文化传媒集团有限公司.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

print("=== 测试日期正则 ===")

# 原始模式
pattern1 = r'(\d{4}) 年 (\d+) 月 (\d+) 日'
match1 = re.search(pattern1, text)
print(f"pattern1 (原始): {match1}")

# 不带分组
pattern2 = r'\d{4}年\d+月\d+日'
match2 = re.search(pattern2, text)
print(f"pattern2 (不带分组): {match2}")

# 更宽松
pattern3 = r'(\d+) 年 (\d+) 月 (\d+) 日'
match3 = re.search(pattern3, text)
print(f"pattern3 (宽松): {match3}")

# 编译后匹配
compiled = re.compile(pattern1, re.MULTILINE)
match4 = compiled.search(text)
print(f"pattern4 (编译 +MULTILINE): {match4}")

# 检查文本中是否有日期
print("\n=== 包含'年'的行 ===")
for line in text.split('\n'):
    if '年' in line:
        print(f"  {repr(line)}")
