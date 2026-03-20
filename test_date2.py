#!/usr/bin/env python3
import re

text = "开票日期：2025 年 12 月 25 日"

# 测试不同的分组方式
patterns = [
    (r'(\d{4}) 年 (\d+) 月 (\d+) 日', '分组'),
    (r'(?P<year>\d{4}) 年 (?P<month>\d+) 月 (?P<day>\d+) 日', '命名分组'),
    (r'\d{4}年\d+月\d+日', '无分组'),
]

for pattern, name in patterns:
    match = re.search(pattern, text)
    print(f"{name}: {match}")
    if match:
        print(f"  group(0): {match.group(0)}")
        if match.groups():
            print(f"  groups: {match.groups()}")
