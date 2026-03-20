#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器 - 生成 Markdown 格式统计报告
"""

from typing import List, Dict
from datetime import datetime
from pathlib import Path


class ReportGenerator:
    """统计报告生成器"""
    
    def generate(self, results: List[Dict], output_path: str):
        """
        生成统计报告
        
        Args:
            results: 发票处理结果列表
            output_path: 输出文件路径
        """
        # 统计数据
        total = len(results)
        passed = [r for r in results if r.get('status') == 'PASS']
        skipped = [r for r in results if r.get('status') == 'SKIP']
        errors = [r for r in results if r.get('status') == 'ERROR']
        
        # 计算总金额
        total_amount = sum(
            r.get('fields', {}).get('total') or 0 
            for r in passed
        )
        
        # 生成报告内容
        report = f"""# 发票处理报告

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**总文件数:** {total}

## 📊 统计汇总

| 状态 | 数量 | 占比 |
|------|------|------|
| ✅ 通过 | {len(passed)} | {self._percentage(len(passed), total)} |
| ❌ 跳过 | {len(skipped)} | {self._percentage(len(skipped), total)} |
| ❌ 错误 | {len(errors)} | {self._percentage(len(errors), total)} |

**通过发票总金额:** ¥{total_amount:,.2f}

"""
        
        # 跳过发票详情
        if skipped:
            report += "## ❌ 跳过发票详情\n\n"
            report += "| 文件名 | 购买方 | 金额 | 跳过原因 |\n"
            report += "|--------|--------|------|----------|\n"
            
            for item in skipped:
                fields = item.get('fields', {})
                report += f"| {item.get('filename', 'N/A')} | {fields.get('buyer_name', 'N/A')} | "
                report += f"¥{fields.get('total') or 0:,.2f} | {item.get('reason', 'N/A')} |\n"
            
            report += "\n"
        
        # 错误发票详情
        if errors:
            report += "## ❌ 错误发票详情\n\n"
            report += "| 文件名 | 错误信息 |\n"
            report += "|--------|----------|\n"
            
            for item in errors:
                report += f"| {item.get('filename', 'N/A')} | {item.get('reason', 'N/A')} |\n"
            
            report += "\n"
        
        # 通过发票详情
        if passed:
            report += "## ✅ 通过发票详情\n\n"
            report += "| 文件名 | 日期 | 购买方 | 金额 | 发票号码 |\n"
            report += "|--------|------|--------|------|----------|\n"
            
            for item in passed:
                fields = item.get('fields', {})
                report += f"| {item.get('filename', 'N/A')} | {fields.get('date', 'N/A')} | "
                report += f"{fields.get('buyer_name', 'N/A')} | ¥{fields.get('total') or 0:,.2f} | "
                report += f"{fields.get('invoice_number', 'N/A')} |\n"
            
            report += "\n"
        
        # 保存报告
        Path(output_path).write_text(report, encoding='utf-8')
    
    def _percentage(self, part: int, total: int) -> str:
        """计算百分比"""
        if total == 0:
            return "0%"
        return f"{(part / total * 100):.1f}%"
