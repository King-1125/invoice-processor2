---
name: pdf-invoice-workflow
description: |
  PDF 发票自动处理工作流。批量解析 PDF 发票，自动筛选购买方，填写报销 Excel，关联支付截图。
  使用场景：处理公司报销发票，自动提取发票信息并生成报销明细表。
---

# PDF Invoice Workflow Skill

自动处理 PDF 发票，生成报销 Excel 明细表。

## 功能特性

- ✅ **PDF 文本提取** - 使用 pdfplumber 提取发票内容
- ✅ **发票字段解析** - 识别购买方、金额、日期、发票号等
- ✅ **购买方筛选** - 只处理目标公司发票（可配置）
- ✅ **报销人提取** - 从文件夹名自动提取
- ✅ **支付截图关联** - 自动查找同文件夹下的图片
- ✅ **Excel 自动填写** - 按模板生成报销明细
- ✅ **统计报告** - Markdown 格式处理报告

## 快速开始

### 安装依赖

```bash
cd skills/pdf-invoice-workflow-2.0.0
pip3 install -r requirements.txt
```

### 基本用法

```bash
# 单张发票
python3 pdf_workflow.py invoice.pdf

# 批量处理
python3 pdf_workflow.py *.pdf

# 生成报销 Excel
python3 pdf_workflow.py *.pdf \
    --export-excel \
    --template 报销模板.xlsx \
    --output 报销明细.xlsx
```

## 文件夹结构

```
报销发票/
├── 许嘉庆/
│   ├── 1219/
│   │   ├── invoice.pdf
│   │   └── IMG_6114.PNG  (支付截图)
│   └── 1217/
│       └── ...
└── 张三/
    └── ...
```

## 筛选规则

| 购买方 | 结果 | 动作 |
|--------|------|------|
| 莫拉（广州）娱乐文化传媒集团有限公司 | ✅ 通过 | 填写 Excel |
| 个人姓名 | ❌ 跳过 | 记录报告 |
| 其他公司 | ❌ 跳过 | 记录报告 |
| 无法解析 | ❌ 错误 | 记录报告 |

## 命令行参数

```bash
# 输入
python3 pdf_workflow.py *.pdf          # PDF 文件
python3 pdf_workflow.py --watch ./dir  # 监控目录

# 输出
--export-excel                         # 导出 Excel
--template FILE                        # Excel 模板
--output FILE                          # 输出文件名
--report FILE                          # 统计报告文件名

# 配置
--target-company NAME                  # 目标公司
--threshold-high INT                   # 高置信度阈值 (默认 85)
--threshold-low INT                    # 低置信度阈值 (默认 60)

# 其他
--verbose                              # 详细输出
--dry-run                              # 仅解析不输出
```

## 输出示例

### Excel 报销表

| 报销项目 | 日期 | 单价 | 数量 | 小计 | 报销人 | 发票 | 支付截图 | 备注 |
|----------|------|------|------|------|--------|------|----------|------|
| 餐饮费 | 2025-12-25 | 78.02 | 1 | 78.8 | 1219 | 25232000000090816295 | IMG_6114.PNG | 莫拉公司 |

### 统计报告

```markdown
# 发票处理报告

**生成时间:** 2026-03-19  
**总文件数:** 2

| 状态 | 数量 | 占比 |
|------|------|------|
| ✅ 通过 | 1 | 50.0% |
| ❌ 错误 | 1 | 50.0% |

**通过发票总金额:** ¥78.80
```

## 配置

### 目标公司

默认：`莫拉（广州）娱乐文化传媒集团有限公司`

修改：
```bash
python3 pdf_workflow.py *.pdf --target-company "你的公司名称"
```

### 置信度阈值

- **≥85**: 自动处理
- **60-84**: 低置信度（待复核）
- **<60**: 错误

## 技术细节

### 发票解析正则

```python
PATTERNS = {
    'invoice_number': r'发票号码.*?(\d{8,20})',
    'date': r'(\d{4})\s*年\s*(\d+)\s*月\s*(\d+)\s*日',
    'buyer_name': r'购\s*名称.*?([^\s销]+)',
    'total': r'小写.*?¥?([\d.]+)',
}
```

### 置信度评分

| 字段 | 权重 |
|------|------|
| 购买方名称 | 25% |
| 发票代码 | 20% |
| 发票号码 | 20% |
| 总金额 | 15% |
| 开票日期 | 10% |
| 销售方名称 | 10% |

### 支付截图查找

1. 同名图片优先（`invoice.pdf` → `invoice.png`）
2. 关键词匹配（支付/截图/payment）
3. 文件夹中第一张图片
4. 找不到标记 `[待补充]`

## 已知限制

- ⚠️ 不支持扫描版 PDF（需要 OCR）
- ⚠️ 飞书云文档内容写入需额外配置
- ⚠️ PDF 文件损坏会跳过

## 待优化

- [ ] OCR 支持（扫描版发票）
- [ ] 飞书多维表格集成
- [ ] 目录监控模式
- [ ] 历史去重（SQLite）
- [ ] 多人报销自动分表

## 文件结构

```
pdf-invoice-workflow-2.0.0/
├── SKILL.md
├── pdf_workflow.py
├── requirements.txt
├── README.md
└── src/
    ├── core/processor.py
    ├── parsers/invoice_parser.py
    ├── filters/buyer_filter.py
    └── outputs/
        ├── excel_writer.py
        └── report_generator.py
```

## 示例

### 处理许嘉庆的发票

```bash
cd /Users/xujiaqing/.openclaw/workspace/skills/pdf-invoice-workflow-2.0.0

python3 pdf_workflow.py \
    /Users/xujiaqing/.openclaw/workspace/test_invoices/许嘉庆/*/*.pdf \
    --export-excel \
    --template /Users/xujiaqing/.openclaw/workspace/报销模板.xlsx \
    --output /Users/xujiaqing/.openclaw/workspace/2026-03 报销明细.xlsx \
    --report /Users/xujiaqing/.openclaw/workspace/2026-03 发票报告.md
```

## 相关技能

- feishu-doc - 飞书文档操作
- feishu-drive - 飞书云盘管理

## 作者

斯比 (Sibi) 🐾

## 版本

2.0.0 (2026-03-19)
