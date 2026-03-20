# PDF 发票自动处理工作流 - 已保存为 Skill

**保存时间:** 2026-03-19  
**Skill 位置:** `/Users/xujiaqing/.openclaw/workspace/skills/pdf-invoice-workflow-2.0.0/`

---

## ✅ 已创建文件

```
skills/pdf-invoice-workflow-2.0.0/
├── SKILL.md                 ✅ 技能说明文档
├── _meta.json               ✅ 技能元数据
├── pdf_workflow.py          ✅ 主程序
├── requirements.txt         ✅ Python 依赖
├── README.md                ✅ 使用说明
└── src/
    ├── core/processor.py    ✅ 核心处理器
    ├── parsers/
    │   └── invoice_parser.py ✅ 发票解析器
    ├── filters/
    │   └── buyer_filter.py   ✅ 购买方筛选器
    └── outputs/
        ├── excel_writer.py   ✅ Excel 填写器
        └── report_generator.py ✅ 报告生成器
```

---

## 📊 功能清单

- ✅ PDF 文本提取（pdfplumber）
- ✅ 发票字段解析（正则匹配）
- ✅ 购买方筛选（规则引擎）
- ✅ 报销人提取（文件夹名）
- ✅ 支付截图关联（自动查找）
- ✅ Excel 自动填写
- ✅ Markdown 统计报告

---

## 🚀 使用方法

```bash
cd /Users/xujiaqing/.openclaw/workspace/skills/pdf-invoice-workflow-2.0.0

# 安装依赖
pip3 install -r requirements.txt

# 处理发票
python3 pdf_workflow.py *.pdf \
    --export-excel \
    --template 报销模板.xlsx \
    --output 报销明细.xlsx
```

---

## 📝 待优化项目（明天继续）

1. ⭐⭐⭐⭐⭐ **OCR 支持** - 处理扫描版 PDF
2. ⭐⭐⭐⭐⭐ **飞书多维表格集成** - 自动上传云空间
3. ⭐⭐⭐⭐ **历史去重** - SQLite 记录已处理发票
4. ⭐⭐⭐⭐ **多人自动分表** - 按报销人生成多个 Excel
5. ⭐⭐⭐ **目录监控模式** - watch mode 自动处理
6. ⭐⭐⭐ **商品名称优化** - 简化"餐饮服务餐饮费"为"餐饮费"

---

## 📍 重要文件位置

- **Skill 目录:** `/Users/xujiaqing/.openclaw/workspace/skills/pdf-invoice-workflow-2.0.0/`
- **测试数据:** `/Users/xujiaqing/.openclaw/workspace/test_invoices/`
- **报销模板:** `/Users/xujiaqing/.openclaw/workspace/报销模板.xlsx`
- **生成文件:** `/Users/xujiaqing/.openclaw/workspace/2026-03_baoxiao_v2.xlsx`

---

## 🎯 明日计划

1. 实现 OCR 支持（扫描版发票）
2. 集成飞书多维表格
3. 添加历史去重功能
4. 优化商品名称提取

---

**状态:** ✅ Skill 已保存，可以明天继续优化！  
**作者:** 斯比 (Sibi) 🐾
