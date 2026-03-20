#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
购买方筛选器 - 根据规则筛选发票
"""

from typing import Dict, Tuple, Optional


class BuyerFilter:
    """购买方筛选器"""
    
    def __init__(self, target_company: str):
        """
        初始化筛选器
        
        Args:
            target_company: 目标公司名称
        """
        self.target_company = target_company
        # 常见个人标识
        self.personal_indicators = [
            '个人', '先生', '女士', '同志',
        ]
    
    def filter(self, invoice_data: Dict) -> Tuple[str, str]:
        """
        筛选发票
        
        Args:
            invoice_data: 解析后的发票数据
            
        Returns:
            (结果：'PASS'/'SKIP'/'ERROR', 原因)
        """
        fields = invoice_data.get('fields', {})
        buyer_name = fields.get('buyer_name')
        
        # 检查是否可解析
        if not buyer_name:
            return ('ERROR', '无法解析购买方名称')
        
        # 检查是否为目标公司
        if self._is_target_company(buyer_name):
            return ('PASS', '购买方为目标公司')
        
        # 检查是否为个人
        if self._is_personal(buyer_name):
            return ('SKIP', '个人发票')
        
        # 其他公司
        return ('SKIP', f'非目标公司：{buyer_name}')
    
    def _is_target_company(self, buyer_name: str) -> bool:
        """检查是否为目标公司"""
        # 精确匹配
        if buyer_name == self.target_company:
            return True
        
        # 模糊匹配 (包含关键部分)
        # 例如："莫拉（广州）娱乐文化传媒集团有限公司" 匹配 "莫拉广州娱乐文化传媒"
        target_keywords = self._extract_keywords(self.target_company)
        buyer_keywords = self._extract_keywords(buyer_name)
        
        # 检查关键字是否都包含
        for keyword in target_keywords:
            if keyword not in buyer_keywords:
                return False
        
        return True
    
    def _is_personal(self, buyer_name: str) -> bool:
        """检查是否为个人"""
        # 检查是否包含个人标识
        for indicator in self.personal_indicators:
            if indicator in buyer_name:
                return True
        
        # 检查是否为常见中文姓名 (2-4 个字符)
        if 2 <= len(buyer_name) <= 4 and all('\u4e00' <= c <= '\u9fff' for c in buyer_name):
            return True
        
        return False
    
    def _extract_keywords(self, name: str) -> list:
        """提取公司名称关键词"""
        # 移除常见公司后缀
        suffixes = ['有限公司', '有限责任公司', '股份有限公司', '公司', '集团']
        result = name
        for suffix in suffixes:
            result = result.replace(suffix, '')
        
        # 按括号分割
        import re
        parts = re.split(r'[（()）\s]+', result)
        return [p for p in parts if len(p) >= 2]
