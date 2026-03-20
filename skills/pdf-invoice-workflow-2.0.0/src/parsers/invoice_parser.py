#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
发票解析器 - 从 PDF 文本中提取发票字段
"""

import re
from typing import Dict, Optional, List
from datetime import datetime


class InvoiceParser:
    """发票字段解析器"""
    
    # 发票字段正则模式
    PATTERNS = {
        'invoice_code': r'发票代码.*?(\d{10,20})',
        'invoice_number': r'发票号码.*?(\d{8,20})',
        'date': r'(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日',
        'buyer_name': r'购\s*名称.*?([^\s销]+)',
        'seller_name': r'销\s*名称.*?([^\s]+)',
        'amount': r'合\s*计.*?¥([\d.]+)',
        'tax': r'税\s*额.*?¥([\d.]+)',
        'total': r'小写.*?¥?([\d.]+)',
        'total_cn': r'价税合计.*？大写.*?([零壹贰叁肆伍陆柒捌玖拾佰仟万亿圆角整]+)',
    }
    
    def __init__(self):
        self.compiled_patterns = {
            key: re.compile(pattern) 
            for key, pattern in self.PATTERNS.items()
        }
    
    def parse(self, text: str) -> Dict:
        """
        解析发票文本，提取结构化字段
        
        Args:
            text: PDF 提取的原始文本
            
        Returns:
            发票字段字典
        """
        result = {
            'raw_text': text[:500],
            'confidence': 0,
            'fields': {},
            'errors': []
        }
        
        fields = {}
        
        # 发票代码
        match = self.compiled_patterns['invoice_code'].search(text)
        fields['invoice_code'] = match.group(1) if match else None
        
        # 发票号码
        match = self.compiled_patterns['invoice_number'].search(text)
        fields['invoice_number'] = match.group(1) if match else None
        
        # 开票日期
        match = self.compiled_patterns['date'].search(text)
        if match:
            # 组合成标准格式
            fields['date'] = f"{match.group(1)}-{match.group(2).zfill(2)}-{match.group(3).zfill(2)}"
        else:
            fields['date'] = None
        
        # 购买方名称
        match = self.compiled_patterns['buyer_name'].search(text)
        fields['buyer_name'] = self._clean_name(match.group(1)) if match else None
        
        # 销售方名称
        match = self.compiled_patterns['seller_name'].search(text)
        fields['seller_name'] = self._clean_name(match.group(1)) if match else None
        
        # 金额
        match = self.compiled_patterns['amount'].search(text)
        fields['amount'] = self._parse_amount(match.group(1)) if match else None
        
        # 税额
        match = self.compiled_patterns['tax'].search(text)
        fields['tax'] = self._parse_amount(match.group(1)) if match else None
        
        # 价税合计
        match = self.compiled_patterns['total'].search(text)
        fields['total'] = self._parse_amount(match.group(1)) if match else None
        
        # 提取商品明细
        fields['items'] = self._extract_items(text)
        
        result['fields'] = fields
        result['confidence'] = self._calculate_confidence(fields)
        
        # 检查错误
        if not fields.get('buyer_name'):
            result['errors'].append('无法识别购买方名称')
        if not fields.get('total'):
            result['errors'].append('无法识别金额')
        if not fields.get('date'):
            result['errors'].append('无法识别开票日期')
        
        return result
    
    def _parse_amount(self, amount_str: str) -> Optional[float]:
        """解析金额字符串为浮点数"""
        try:
            amount_str = amount_str.replace(',', '')
            return float(amount_str)
        except:
            return None
    
    def _clean_name(self, name: str) -> str:
        """清理名称中的前缀符号（如冒号）"""
        # 移除开头和结尾的空白和标点符号
        return name.strip().lstrip(': ：').strip()
    
    def _extract_items(self, text: str) -> List[Dict]:
        """提取商品明细列表"""
        items = []
        lines = text.split('\n')
        for line in lines:
            # 查找包含金额的行（商品明细行）
            if re.search(r'[\d,]+\.?\d*\s*[\d,]+\.?\d*\s*[\d,]+\.?\d*', line):
                parts = line.split()
                if len(parts) >= 4:
                    # 提取商品名称，清理特殊字符
                    name = parts[0]
                    # 处理 "*餐饮服务*餐饮费" 格式，提取有意义的部分
                    if name.startswith('*') and '*' in name[1:]:
                        # 提取星号之间的内容或之后的内容
                        name = name.replace('*', '')
                    # 跳过单字符名称（通常是表格列头的一部分）
                    if len(name) <= 1 and name in ['信', '息', '合', '项', '目']:
                        continue
                    items.append({
                        'name': name if len(name) > 1 else None,
                        'unit_price': self._parse_amount(parts[-2]) if len(parts) >= 2 else None,
                        'quantity': self._parse_amount(parts[-3]) if len(parts) >= 3 else 1,
                        'amount': self._parse_amount(parts[-1]) if parts else None,
                    })
        return items[:10]
    
    def _calculate_confidence(self, fields: Dict) -> int:
        """计算解析置信度 (0-100)"""
        weights = {
            'buyer_name': 25,
            'invoice_code': 20,
            'invoice_number': 20,
            'total': 15,
            'date': 10,
            'seller_name': 10,
        }
        
        score = 0
        for field, weight in weights.items():
            if fields.get(field):
                score += weight
        
        return score
