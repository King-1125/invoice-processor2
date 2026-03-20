#!/usr/bin/env python3
import re

line = '开票日期：2025 年 12 月 25 日'

# 检查每个字符
print("字符分析:")
for i, c in enumerate(line):
    print(f"  {i}: {repr(c)} ord={ord(c)}")

# 测试不同模式
patterns = [
    r'(\d{4}) 年 (\d+) 月 (\d+) 日',
    r'(\d+) 年 (\d+) 月 (\d+) 日',
    r'\d{4}年\d+月\d+日',
    r'2025 年 12 月 25 日',
]

print("\n正则测试:")
for p in patterns:
    m = re.search(p, line)
    print(f"  {p}: {m}")
