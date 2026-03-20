#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel 写入器 - 填写报销模板
"""

import openpyxl
from openpyxl import load_workbook
from typing import List, Dict
from datetime import datetime
from pathlib import Path


class ExcelWriter:
    """报销 Excel 填写器"""
    
    def __init__(self, template_path: str):
        """
        初始化 Excel 写入器
        
        Args:
            template_path: Excel 模板文件路径
        """
        self.template_path = Path(template_path)
        if not self.template_path.exists():
            raise FileNotFoundError(f"模板文件不存在：{template_path}")
    
    def fill_from_results(self, results: List[Dict], output_path: str):
        """
        从处理结果填写 Excel
        
        Args:
            results: 发票处理结果列表
            output_path: 输出文件路径
        """
        # 加载模板
        wb = load_workbook(self.template_path)
        ws = wb.active
        
        # 找到数据起始行 (跳过标题行)
        start_row = self._find_data_start_row(ws)
        
        # 筛选通过的发票
        passed_invoices = [r for r in results if r.get('status') == 'PASS']
        
        # 填写数据
        current_row = start_row
        total_amount = 0
        
        for invoice in passed_invoices:
            fields = invoice.get('fields', {})
            
            # 提取商品名称 (从 items 或默认)
            items = fields.get('items', [])
            if items and items[0].get('name'):
                project_name = items[0]['name']
            else:
                project_name = '费用'
            
            # 从文件路径提取报销人 (文件夹名)
            reimbursable_person = self._extract_reimbursable_person(invoice.get('filepath', ''))
            
            # 自动查找支付截图 (同文件夹下的图片文件)
            payment_screenshot = self._find_payment_screenshot(invoice.get('filepath', ''))
            
            # 填写行数据
            ws.cell(row=current_row, column=1, value=project_name)  # 报销项目
            ws.cell(row=current_row, column=2, value=fields.get('date'))  # 日期
            ws.cell(row=current_row, column=3, value=fields.get('amount'))  # 单价
            ws.cell(row=current_row, column=4, value=1)  # 数量 (默认 1)
            ws.cell(row=current_row, column=5, value=fields.get('total'))  # 小计
            ws.cell(row=current_row, column=6, value=reimbursable_person)  # 报销人
            ws.cell(row=current_row, column=7, value=fields.get('invoice_number'))  # 发票号码
            ws.cell(row=current_row, column=8, value=payment_screenshot)  # 支付截图
            ws.cell(row=current_row, column=10, value='莫拉公司')  # 备注
            
            total_amount += fields.get('total') or 0
            current_row += 1
        
        # 添加合计行
        ws.cell(row=current_row, column=1, value='合计')
        ws.cell(row=current_row, column=5, value=total_amount)
        
        # 保存文件
        wb.save(output_path)
        print(f"✅ 已填写 {len(passed_invoices)} 条记录，总金额：¥{total_amount:.2f}")
    
    def _find_data_start_row(self, ws) -> int:
        """
        找到数据起始行
        
        查找包含"报销项目"的表头行，返回下一行
        """
        for row_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            for cell in row:
                if cell and '报销项目' in str(cell):
                    return row_idx + 1
        
        # 默认从第 3 行开始 (假设第 1-2 行是标题)
        return 3
    
    def _extract_reimbursable_person(self, filepath: str) -> str:
        """
        从文件路径提取报销人 (文件夹名)
        
        例如：/path/to/张三/invoice.pdf → 张三
        
        Args:
            filepath: PDF 文件路径
            
        Returns:
            报销人姓名 (文件夹名)
        """
        from pathlib import Path
        
        if not filepath:
            return '未知'
        
        # 获取文件所在文件夹名
        parent_folder = Path(filepath).parent.name
        
        # 如果文件夹名是常见占位符，返回未知
        if parent_folder in ['.', '..', '', 'invoices', 'pdfs', 'input']:
            return '未知'
        
        return parent_folder
    
    def _find_payment_screenshot(self, pdf_filepath: str) -> str:
        """
        自动查找支付截图
        
        在同一文件夹下查找图片文件 (png/jpg/jpeg)
        优先级：
        1. 与 PDF 同名的图片 (invoice.pdf → invoice.png)
        2. 包含"支付"/"screenshot"关键词的图片
        3. 文件夹中第一张图片
        
        Args:
            pdf_filepath: PDF 文件路径
            
        Returns:
            支付截图文件名或"[待补充]"
        """
        from pathlib import Path
        
        if not pdf_filepath:
            return '[待补充]'
        
        pdf_path = Path(pdf_filepath)
        folder = pdf_path.parent
        pdf_name = pdf_path.stem  # 不含扩展名的文件名
        
        # 图片扩展名
        image_extensions = {'.png', '.jpg', '.jpeg', '.PNG', '.JPG', '.JPEG'}
        
        # 1. 优先查找同名图片
        for ext in image_extensions:
            same_name_image = folder / (pdf_name + ext)
            if same_name_image.exists():
                return same_name_image.name
        
        # 2. 查找包含关键词的图片
        keywords = ['支付', '截图', 'screenshot', 'payment', '截图']
        for img_file in folder.iterdir():
            if img_file.suffix in image_extensions:
                for keyword in keywords:
                    if keyword.lower() in img_file.name.lower():
                        return img_file.name
        
        # 3. 返回文件夹中第一张图片
        for img_file in folder.iterdir():
            if img_file.suffix in image_extensions:
                return img_file.name
        
        return '[待补充]'
