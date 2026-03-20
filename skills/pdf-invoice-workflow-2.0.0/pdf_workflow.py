#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 发票自动处理工作流 v2.0
功能：PDF 发票解析 → 购买方筛选 → 自动填写报销 Excel
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# 导入核心模块
from src.core.processor import InvoiceProcessor
from src.outputs.excel_writer import ExcelWriter
from src.outputs.report_generator import ReportGenerator


def main():
    parser = argparse.ArgumentParser(
        description='PDF 发票自动处理工作流 - 解析发票并填写报销表',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  # 单张发票
  python3 pdf_workflow.py invoice.pdf
  
  # 批量处理
  python3 pdf_workflow.py *.pdf
  
  # 生成报销 Excel
  python3 pdf_workflow.py *.pdf --export-excel --template 报销模板.xlsx
  
  # 指定报告文件名
  python3 pdf_workflow.py *.pdf --report 2026-03 报销.md
        '''
    )
    
    # 输入参数
    parser.add_argument('files', nargs='*', help='PDF 发票文件')
    parser.add_argument('--watch', '-w', metavar='DIR', help='监控目录模式')
    
    # 输出参数
    parser.add_argument('--export-excel', '-e', action='store_true', 
                        help='导出报销 Excel')
    parser.add_argument('--template', '-t', metavar='FILE',
                        default='报销模板.xlsx',
                        help='Excel 模板文件 (默认：报销模板.xlsx)')
    parser.add_argument('--output', '-o', metavar='FILE',
                        help='输出 Excel 文件名')
    parser.add_argument('--report', '-r', metavar='FILE',
                        help='生成统计报告文件名')
    
    # 配置参数
    parser.add_argument('--target-company', '-c', metavar='NAME',
                        default='莫拉（广州）娱乐文化传媒集团有限公司',
                        help='目标公司名称')
    parser.add_argument('--threshold-high', type=int, default=85,
                        help='高置信度阈值 (默认：85)')
    parser.add_argument('--threshold-low', type=int, default=60,
                        help='低置信度阈值 (默认：60)')
    
    # 其他选项
    parser.add_argument('--config', metavar='FILE',
                        help='配置文件路径')
    parser.add_argument('--dry-run', action='store_true',
                        help='仅解析不输出 (测试用)')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='详细输出')
    parser.add_argument('--retry-failed', action='store_true',
                        help='重新处理失败的发票')
    
    args = parser.parse_args()
    
    # 验证输入
    if not args.files and not args.watch:
        parser.error('请提供 PDF 文件或使用 --watch 监控目录')
    
    # 初始化处理器
    processor = InvoiceProcessor(
        target_company=args.target_company,
        threshold_high=args.threshold_high,
        threshold_low=args.threshold_low,
        verbose=args.verbose
    )
    
    # 处理文件
    if args.watch:
        print(f"🔍 监控目录：{args.watch}")
        processor.watch_directory(args.watch)
    else:
        print(f"📄 处理 {len(args.files)} 张发票...")
        results = processor.process_batch(args.files)
        
        # 生成输出
        if not args.dry_run:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # 导出 Excel
            if args.export_excel:
                output_file = args.output or f"报销明细_{timestamp}.xlsx"
                excel_writer = ExcelWriter(args.template)
                excel_writer.fill_from_results(results, output_file)
                print(f"✅ 报销 Excel 已生成：{output_file}")
            
            # 生成报告
            if args.report:
                report_gen = ReportGenerator()
                report_gen.generate(results, args.report)
                print(f"✅ 统计报告已生成：{args.report}")
            else:
                # 默认生成报告
                report_file = f"发票处理报告_{timestamp}.md"
                report_gen = ReportGenerator()
                report_gen.generate(results, report_file)
                print(f"✅ 统计报告已生成：{report_file}")
        
        # 打印摘要
        processor.print_summary(results)


if __name__ == '__main__':
    main()
