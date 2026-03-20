#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🧾 发票自动处理程序 - GUI 版
带界面的发票合规审计系统
"""

import os
import re
import sys
import subprocess
import threading
import pdfplumber
import easyocr
import openpyxl

# poppler 路径
POPPLER_PATH = "/opt/homebrew/bin"

def pdf_to_png(pdf_path, output_path, dpi=100):
    """用 pdftoppm 命令生成 PNG 预览图"""
    try:
        cmd = [
            os.path.join(POPPLER_PATH, "pdftoppm"),
            "-png",
            "-r", str(dpi),
            "-singlefile",
            pdf_path,
            output_path.replace(".png", "")
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        return os.path.exists(output_path)
    except Exception as e:
        print(f"  ⚠️ PDF 转图片失败：{str(e)}")
        return False
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils import column_index_from_string
from openpyxl.cell.cell import MergedCell
from openpyxl.styles import PatternFill
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext


class InvoiceProcessorGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🧾 发票自动处理系统")
        self.root.geometry("900x700")
        
        # OCR 引擎（延迟加载）
        self.reader = None
        
        # 变量
        self.root_folder = tk.StringVar()
        self.template_path = tk.StringVar()
        self.output_excel = tk.StringVar()
        self.target_name = tk.StringVar(value="莫拉（广州）娱乐文化传媒集团有限公司")
        self.target_tax_id = tk.StringVar(value="91440101MA5AP64Q6X")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """创建界面组件"""
        # === 配置区域 ===
        config_frame = ttk.LabelFrame(self.root, text="📋 配置设置", padding=10)
        config_frame.pack(fill="x", padx=10, pady=5)
        
        # 公司名称
        ttk.Label(config_frame, text="目标公司名称:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.target_name, width=60).grid(row=0, column=1, pady=5, padx=5)
        
        # 税号
        ttk.Label(config_frame, text="目标税号:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(config_frame, textvariable=self.target_tax_id, width=60).grid(row=1, column=1, pady=5, padx=5)
        
        # === 文件选择区域 ===
        file_frame = ttk.LabelFrame(self.root, text="📁 文件选择", padding=10)
        file_frame.pack(fill="x", padx=10, pady=5)
        
        # 发票文件夹
        ttk.Label(file_frame, text="发票文件夹:").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(file_frame, textvariable=self.root_folder, width=50).grid(row=0, column=1, pady=5, padx=5)
        ttk.Button(file_frame, text="浏览...", command=self._browse_folder).grid(row=0, column=2, padx=5)
        
        # 模板文件
        ttk.Label(file_frame, text="Excel 模板:").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(file_frame, textvariable=self.template_path, width=50).grid(row=1, column=1, pady=5, padx=5)
        ttk.Button(file_frame, text="浏览...", command=self._browse_template).grid(row=1, column=2, padx=5)
        
        # 输出文件
        ttk.Label(file_frame, text="输出文件:").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(file_frame, textvariable=self.output_excel, width=50).grid(row=2, column=1, pady=5, padx=5)
        ttk.Button(file_frame, text="浏览...", command=self._browse_output).grid(row=2, column=2, padx=5)
        
        # === 按钮区域 ===
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(fill="x", padx=10, pady=10)
        
        self.btn_run = ttk.Button(btn_frame, text="🚀 开始处理", command=self._start_processing)
        self.btn_run.pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="📂 打开输出文件夹", command=self._open_output_folder).pack(side="left", padx=5)
        
        # === 进度条 ===
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.root, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        
        self.status_label = ttk.Label(self.root, text="就绪")
        self.status_label.pack(anchor="w", padx=10)
        
        # === 日志区域 ===
        log_frame = ttk.LabelFrame(self.root, text="📝 处理日志", padding=5)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, wrap="word", font=("Consolas", 9))
        self.log_text.pack(fill="both", expand=True)
        
        # 重定向 print 到日志
        self._setup_print_redirect()
    
    def _setup_print_redirect(self):
        """重定向 print 到日志窗口"""
        class TextRedirector:
            def __init__(self, text_widget):
                self.text = text_widget
            
            def write(self, string):
                self.text.insert(tk.END, string)
                self.text.see(tk.END)
                self.text.update()
            
            def flush(self):
                pass
        
        sys.stdout = TextRedirector(self.log_text)
        sys.stderr = TextRedirector(self.log_text)
    
    def _browse_folder(self):
        folder = filedialog.askdirectory(title="选择发票文件夹")
        if folder:
            self.root_folder.set(folder)
    
    def _browse_template(self):
        file = filedialog.askopenfilename(title="选择 Excel 模板", filetypes=[("Excel 文件", "*.xlsx")])
        if file:
            self.template_path.set(file)
            # 自动设置输出文件名
            if not self.output_excel.get():
                base = os.path.splitext(os.path.basename(file))[0]
                self.output_excel.set(os.path.join(os.path.dirname(file), f"{base}_已填好.xlsx"))
    
    def _browse_output(self):
        file = filedialog.asksaveasfilename(title="保存为", defaultextension=".xlsx", 
                                            filetypes=[("Excel 文件", "*.xlsx")])
        if file:
            self.output_excel.set(file)
    
    def _open_output_folder(self):
        output = self.output_excel.get()
        if output and os.path.exists(output):
            folder = os.path.dirname(output)
            os.system(f'open "{folder}"' if sys.platform == 'darwin' else f'explorer "{folder}"')
        else:
            messagebox.showwarning("提示", "输出文件尚未生成")
    
    def _log(self, message):
        """添加日志"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.update()
    
    def _start_processing(self):
        """开始处理（在新线程中运行）"""
        # 验证输入
        if not self.root_folder.get() or not os.path.isdir(self.root_folder.get()):
            messagebox.showerror("错误", "请选择有效的发票文件夹")
            return
        
        if not self.template_path.get() or not os.path.isfile(self.template_path.get()):
            messagebox.showerror("错误", "请选择有效的 Excel 模板文件")
            return
        
        if not self.output_excel.get():
            messagebox.showerror("错误", "请指定输出文件路径")
            return
        
        # 禁用按钮
        self.btn_run.config(state="disabled")
        self.progress_var.set(0)
        self.log_text.delete(1.0, tk.END)
        
        # 在新线程中运行处理
        thread = threading.Thread(target=self._process_invoices)
        thread.daemon = True
        thread.start()
    
    def _process_invoices(self):
        """处理发票（后台线程）"""
        try:
            self._log("⏳ 正在加载 OCR 引擎，请稍候...")
            self.root.update()
            
            if self.reader is None:
                self.reader = easyocr.Reader(['ch_sim', 'en'])
            
            self._log("✅ OCR 引擎加载完成")
            self._log(f"🚀 启动【全自动合规审计系统】...")
            self._log(f"📂 发票文件夹：{self.root_folder.get()}")
            self._log(f"📋 模板文件：{self.template_path.get()}")
            self._log(f"💾 输出文件：{self.output_excel.get()}")
            self._log(f"🏢 目标公司：{self.target_name.get()}")
            self._log(f"🔖 目标税号：{self.target_tax_id.get()}")
            self._log("-" * 50)
            
            # 调用处理函数
            self._run_processor()
            
            self._log("-" * 50)
            self._log("✨ 处理完成！")
            self.progress_var.set(100)
            self.btn_run.config(state="normal")
            
            messagebox.showinfo("完成", "发票处理完成！\n请查看输出文件和日志。")
            
        except Exception as e:
            self._log(f"❌ 错误：{str(e)}")
            self._log("处理失败，请检查输入文件和配置。")
            self.btn_run.config(state="normal")
            messagebox.showerror("错误", f"处理失败:\n{str(e)}")
    
    def _run_processor(self):
        """执行发票处理逻辑"""
        root_folder = self.root_folder.get()
        template_path = self.template_path.get()
        output_excel = self.output_excel.get()
        target_name = self.target_name.get()
        target_tax_id = self.target_tax_id.get()
        
        # 加载模板
        try:
            wb = openpyxl.load_workbook(template_path)
            ws = wb.active
        except FileNotFoundError:
            self._log(f"❌ 错误：找不到模板文件 '{template_path}'")
            return
        
        # 列号配置
        cols = {
            'item': column_index_from_string('A'),
            'date': column_index_from_string('B'),
            'price': column_index_from_string('C'),
            'qty': column_index_from_string('D'),
            'subtotal': column_index_from_string('E'),
            'user': column_index_from_string('F'),
            'inv_img': 'G',
            'pay_img': 'H',
            'remark': column_index_from_string('J')
        }
        
        current_row = 3
        audit_failures = []
        red_fill = PatternFill(start_color="FFFFCCCC", end_color="FFFFCCCC", fill_type="solid")
        target_name_clean = target_name.replace('（', '(').replace('）', ')')
        
        # 遍历报销人
        people = [p for p in os.listdir(root_folder) 
                  if os.path.isdir(os.path.join(root_folder, p)) and not p.startswith('.')]
        
        total_folders = sum(1 for p in people 
                           for d in os.listdir(os.path.join(root_folder, p)) 
                           if os.path.isdir(os.path.join(root_folder, p, d)))
        processed = 0
        
        for person_name in sorted(people):
            person_path = os.path.join(root_folder, person_name)
            
            # 遍历日期子目录并排序
            date_folders = [d for d in os.listdir(person_path) 
                           if os.path.isdir(os.path.join(person_path, d)) and not d.startswith('.')]
            date_folders.sort(key=self._extract_date_sort_key)
            
            for date_folder in date_folders:
                date_path = os.path.join(person_path, date_folder)
                
                # 获取 PDF 和图片
                all_pdfs = sorted([f for f in os.listdir(date_path) if f.lower().endswith(".pdf")])
                all_pics = sorted([f for f in os.listdir(date_path) 
                                  if f.lower().endswith((".png", ".jpg", ".jpeg")) and "_pre" not in f])
                
                # 多文件配对
                max_count = max(len(all_pdfs), len(all_pics))
                
                for i in range(max_count):
                    pdf_name = all_pdfs[i] if i < len(all_pdfs) else None
                    pdf_path = os.path.join(date_path, pdf_name) if pdf_name else None
                    pay_img = os.path.join(date_path, all_pics[i]) if i < len(all_pics) else None
                    
                    self._log(f"🔍 正在审计：[{person_name}] {date_folder} 第 {i+1} 组")
                    
                    pdf_amt, item_name, inv_preview = None, "", None
                    
                    # A. 购买方双重校验
                    if pdf_path:
                        try:
                            with pdfplumber.open(pdf_path) as pdf:
                                text = pdf.pages[0].extract_text()
                                if text:
                                    clean_text = re.sub(r'\s+', '', text).replace('（', '(').replace('）', ')')
                                    
                                    name_ok = target_name_clean in clean_text
                                    tax_ok = target_tax_id in clean_text
                                    
                                    if not name_ok or not tax_ok:
                                        reason = "抬头不符" if not name_ok else "税号不符/缺失"
                                        if not name_ok and not tax_ok:
                                            reason = "抬头及税号均不符"
                                        
                                        audit_failures.append({
                                            "user": person_name, "date": date_folder,
                                            "file": pdf_name, "reason": reason
                                        })
                                        self._log(f"  ❌ 拦截：{reason}。跳过录入。")
                                        continue
                                    
                                    # 提取数据
                                    item_match = re.search(r"(\S+\*\S+)", text)
                                    item_name = item_match.group(1) if item_match else ""
                                    nums = re.findall(r"[\s¥￥\(小写\)]+([\d\.,]+)", text)
                                    if nums:
                                        float_nums = [float(n.replace(',', '')) for n in nums if '.' in n]
                                        if float_nums:
                                            pdf_amt = max(float_nums)
                            
                            # 生成预览图
                            inv_preview = pdf_path.replace(".pdf", f"_pre_{i}.png")
                            pdf_to_png(pdf_path, inv_preview, dpi=100)
                        except Exception as e:
                            self._log(f"  ⚠️ PDF 处理失败：{str(e)}")
                            continue
                    
                    # B. OCR 支付金额比对
                    ocr_status, is_match = "未找到支付截图", True
                    if pay_img and self.reader:
                        try:
                            ocr_res = self.reader.readtext(pay_img, detail=0)
                            ocr_txt = "".join(ocr_res).replace(',', '').replace(' ', '')
                            if pdf_amt:
                                target_val = f"{pdf_amt:.2f}"
                                if target_val in ocr_txt or str(pdf_amt) in ocr_txt:
                                    ocr_status = "✅ 金额一致"
                                else:
                                    ocr_status = f"❌ 金额不符 ({target_val})"
                                    is_match = False
                        except Exception as e:
                            ocr_status = f"⚠️ OCR 识别失败：{str(e)}"
                    
                    # C. 录入 Excel
                    current_fill = None if is_match else red_fill
                    self._smart_write(ws, current_row, cols['item'], item_name, fill=current_fill)
                    self._smart_write(ws, current_row, cols['date'], date_folder, fill=current_fill)
                    self._smart_write(ws, current_row, cols['qty'], 1, fill=current_fill)
                    self._smart_write(ws, current_row, cols['user'], person_name, fill=current_fill)
                    self._smart_write(ws, current_row, cols['remark'], ocr_status, fill=current_fill)
                    
                    if pdf_amt:
                        self._smart_write(ws, current_row, cols['price'], pdf_amt, fill=current_fill)
                        self._smart_write(ws, current_row, cols['subtotal'], pdf_amt, fill=current_fill)
                    
                    # D. 插入图片
                    if inv_preview and os.path.exists(inv_preview):
                        try:
                            img = OpenpyxlImage(inv_preview)
                            img.width, img.height = 150, 85
                            ws.add_image(img, f"{cols['inv_img']}{current_row}")
                        except:
                            pass
                    
                    if pay_img and os.path.exists(pay_img):
                        try:
                            img = OpenpyxlImage(pay_img)
                            img.width, img.height = 150, 85
                            ws.add_image(img, f"{cols['pay_img']}{current_row}")
                        except:
                            pass
                    
                    ws.row_dimensions[current_row].height = 80
                    current_row += 1
                
                processed += 1
                progress = int((processed / total_folders) * 100) if total_folders > 0 else 0
                self.progress_var.set(progress)
                self.root.update()
        
        # 生成审计报告
        if audit_failures:
            with open("不通过原因报告.md", "w", encoding="utf-8") as f:
                f.write("# 📑 发票合规审计不通过报告\n\n")
                f.write("| 报销人 | 日期 | 文件名 | 拦截原因 |\n")
                f.write("| --- | --- | --- | --- |\n")
                for item in audit_failures:
                    f.write(f"| {item['user']} | {item['date']} | {item['file']} | {item['reason']} |\n")
            self._log(f"\n⚠️ 审计完成！发现 {len(audit_failures)} 张不合规发票，请查看：不通过原因报告.md")
        
        wb.save(output_excel)
        self._log(f"✨ 合规发票已录入 Excel：{output_excel}")
    
    def _smart_write(self, ws, row, col, value, fill=None):
        """智能写入：处理合并单元格"""
        if isinstance(col, str):
            col = column_index_from_string(col)
        
        cell = ws.cell(row=row, column=col)
        if isinstance(cell, MergedCell):
            for merged_range in ws.merged_cells.ranges:
                if cell.coordinate in merged_range:
                    target = ws.cell(row=merged_range.min_row, column=merged_range.min_col)
                    target.value = value
                    if fill:
                        target.fill = fill
                    return
        else:
            cell.value = value
            if fill:
                cell.fill = fill
    
    def _extract_date_sort_key(self, folder_name):
        """提取文件夹名中的日期用于排序"""
        nums = re.findall(r'\d+', folder_name)
        if len(nums) >= 2:
            return int(nums[0]) * 100 + int(nums[1])
        return 0


def main():
    root = tk.Tk()
    app = InvoiceProcessorGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
