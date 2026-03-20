#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心处理器 - 协调整个发票处理流程
"""

import pdfplumber
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from src.parsers.invoice_parser import InvoiceParser
from src.filters.buyer_filter import BuyerFilter


class InvoiceProcessor:
    """发票处理器"""
    
    def __init__(self, target_company: str, threshold_high: int = 85, 
                 threshold_low: int = 60, verbose: bool = False):
        """
        初始化处理器
        
        Args:
            target_company: 目标公司名称
            threshold_high: 高置信度阈值
            threshold_low: 低置信度阈值
            verbose: 是否详细输出
        """
        self.target_company = target_company
        self.threshold_high = threshold_high
        self.threshold_low = threshold_low
        self.verbose = verbose
        
        self.parser = InvoiceParser()
        self.filter = BuyerFilter(target_company)
    
    def process_batch(self, file_paths: List[str]) -> List[Dict]:
        """
        批量处理发票
        
        Args:
            file_paths: PDF 文件路径列表
            
        Returns:
            处理结果列表
        """
        results = []
        
        for file_path in file_paths:
            result = self.process_single(file_path)
            results.append(result)
            
            if self.verbose:
                status = result.get('status', 'UNKNOWN')
                print(f"  {file_path}: {status}")
        
        return results
    
    def process_single(self, file_path: str) -> Dict:
        """
        处理单张发票
        
        Args:
            file_path: PDF 文件路径
            
        Returns:
            处理结果字典
        """
        result = {
            'filename': Path(file_path).name,
            'filepath': file_path,
            'timestamp': datetime.now().isoformat(),
        }
        
        try:
            # 1. 提取 PDF 文本
            text = self._extract_text(file_path)
            
            if not text or len(text.strip()) < 50:
                result['status'] = 'ERROR'
                result['reason'] = 'PDF 文本内容过少或无法提取'
                return result
            
            # 2. 解析发票字段
            parse_result = self.parser.parse(text)
            result.update(parse_result)
            
            # 3. 检查解析错误
            if parse_result.get('errors'):
                result['status'] = 'ERROR'
                result['reason'] = '; '.join(parse_result['errors'])
                return result
            
            # 4. 检查置信度
            confidence = parse_result.get('confidence', 0)
            if confidence < self.threshold_low:
                result['status'] = 'ERROR'
                result['reason'] = f'置信度过低 ({confidence}%)'
                return result
            
            # 5. 购买方筛选
            status, reason = self.filter.filter(parse_result)
            result['status'] = status
            result['reason'] = reason
            
            return result
            
        except Exception as e:
            result['status'] = 'ERROR'
            result['reason'] = f'处理异常：{str(e)}'
            return result
    
    def _extract_text(self, file_path: str) -> str:
        """
        从 PDF 提取文本
        
        Args:
            file_path: PDF 文件路径
            
        Returns:
            提取的文本内容
        """
        text_parts = []
        
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        
        return '\n'.join(text_parts)
    
    def print_summary(self, results: List[Dict]):
        """打印处理摘要"""
        total = len(results)
        passed = len([r for r in results if r.get('status') == 'PASS'])
        skipped = len([r for r in results if r.get('status') == 'SKIP'])
        errors = len([r for r in results if r.get('status') == 'ERROR'])
        
        total_amount = sum(
            r.get('fields', {}).get('total') or 0 
            for r in results if r.get('status') == 'PASS'
        )
        
        print("\n" + "=" * 50)
        print("📊 处理摘要")
        print("=" * 50)
        print(f"总文件数：{total}")
        print(f"✅ 通过：{passed}")
        print(f"❌ 跳过：{skipped}")
        print(f"❌ 错误：{errors}")
        print(f"💰 通过发票总金额：¥{total_amount:,.2f}")
        print("=" * 50)
    
    def watch_directory(self, dir_path: str):
        """
        监控目录 (简化版，实际需要使用 watchdog)
        
        Args:
            dir_path: 监控目录路径
        """
        print(f"⚠️  目录监控功能需要安装 watchdog: pip install watchdog")
        print(f"   当前仅处理目录中现有文件...")
        
        from pathlib import Path
        pdf_files = list(Path(dir_path).glob('*.pdf'))
        
        if pdf_files:
            results = self.process_batch([str(f) for f in pdf_files])
            self.print_summary(results)
        else:
            print(f"📂 目录中没有 PDF 文件：{dir_path}")
