#!/usr/bin/env python3
import re
import pdfplumber

pdf_path = "test_invoices/许嘉庆/许嘉庆/1219/_25232000000090816295_莫拉（广州）娱乐文化传媒集团有限公司.pdf"

with pdfplumber.open(pdf_path) as pdf:
    text = pdf.pages[0].extract_text()

# 找到包含日期的行
for line in text.split('\n'):
    if '年' in line and '月' in line:
        print(f"原始行：{repr(line)}")
        
        # 测试匹配
        pattern = r'(\d{4}) 年 (\d+) 月 (\d+) 日'
        match = re.search(pattern, line)
        print(f"匹配结果：{match}")
        
        if match:
            print(f"  groups: {match.groups()}")
        
        # 测试简单模式
        pattern2 = r'\d+'
        all_digits = re.findall(pattern2, line)
        print(f"  所有数字：{all_digits}")
