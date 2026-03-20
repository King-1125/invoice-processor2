# PDF 发票自动处理工作流 v2.0 - 优化版

**优化时间:** 2026-03-19  
**版本:** 2.0 (优化版)

---

## 🔄 优化后的工作流架构

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              输入层 (Input Layer)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │  单文件输入   │  │  批量输入     │  │  目录监控     │  │  API 调用      │    │
│  │  invoice.pdf  │  │  *.pdf       │  │  watch ./in  │  │  POST /api   │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
└─────────┼─────────────────┼─────────────────┼─────────────────┼─────────────┘
          │                 │                 │                 │
          └─────────────────┴────────┬────────┴─────────────────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                           预处理层 (Preprocessing)                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐             │
│  │   PDF 有效性检查   │  │   去重检测       │  │   文件分类      │             │
│  │  (损坏/加密/空)  │  │  (hash 比对)     │  │  (文本/扫描)    │             │
│  └────────┬────────┘  └────────┬────────┘  └────────┬────────┘             │
└───────────┼────────────────────┼────────────────────┼───────────────────────┘
            │                    │                    │
            └────────────────────┴─────────┬──────────┘
                                           ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                            提取层 (Extraction)                              │
│                     ┌───────────────────────────────┐                       │
│                     │        智能提取策略            │                       │
│                     │  ┌─────────┐  ┌─────────────┐ │                       │
│                     │  │ 文本 PDF │  │  扫描 PDF   │ │                       │
│                     │  │pdfplumber│  │ OCR + 校正  │ │                       │
│                     │  └────┬────┘  └──────┬──────┘ │                       │
│                     └───────┼──────────────┼────────┘                       │
└─────────────────────────────┼──────────────┼────────────────────────────────┘
                              │              │
                              └──────┬───────┘
                                     ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                            解析层 (Parsing)                                 │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                    多策略发票解析器                                   │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │   │
│  │  │  规则引擎     │  │  模板匹配     │  │  ML 模型 (可选)│              │   │
│  │  │  (正则/关键词)│  │  (发票类型)   │  │  (字段提取)   │              │   │
│  │  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘              │   │
│  │         └─────────────────┴─────────────────┴─────────┐             │   │
│  │                    置信度评分 (0-100)                  │             │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────┬──────────────────────────────────┘
                                           ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                          决策层 (Decision)                                  │
│  ┌─────────────────────────────────────────────────────────────────────┐   │
│  │                      购买方筛选 + 置信度阈值                          │   │
│  │                                                                     │   │
│  │   置信度 < 60  →  ❌ 错误队列 (需人工复核)                            │   │
│  │   置信度 60-85 →  ⚠️  待复核队列 (标记低置信度)                        │   │
│  │   置信度 > 85  →  进入购买方筛选                                     │   │
│  │                                                                     │   │
│  │   购买方 = 莫拉公司     →  ✅ 通过队列                                │   │
│  │   购买方 = 个人/其他公司 →  ❌ 跳过队列                               │   │
│  └─────────────────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────┬──────────────────────────────────┘
                                           ↓
                    ┌──────────────────────┴──────────────────────┐
                    ↓                                              ↓
          ┌─────────────────┐                            ┌─────────────────┐
          │   ✅ 通过队列     │                            │   ❌ 跳过/错误队列 │
          │  (莫拉公司发票)  │                            │  (其他情况)      │
          └────────┬────────┘                            └────────┬────────┘
                   ↓                                              ↓
          ┌─────────────────┐                            ┌─────────────────┐
          │  并行输出        │                            │  记录到报告      │
          │  ┌───────────┐  │                            │  (所有发票)      │
          │  │飞书文档    │  │                            └─────────────────┘
          │  │飞书多维表格│  │
          │  │邮件通知   │  │
          │  └───────────┘  │
          └─────────────────┘
```

---

## 🎯 核心优化点

### 1️⃣ 智能 PDF 分类处理

```python
def classify_pdf(pdf_path):
    """
    智能分类 PDF 类型，选择最优提取策略
    """
    with pdfplumber.open(pdf_path) as pdf:
        # 检查是否加密
        if pdf.is_encrypted:
            return "ENCRYPTED"
        
        # 检查是否有文本层
        first_page = pdf.pages[0]
        text = first_page.extract_text()
        
        if text and len(text.strip()) > 100:
            return "TEXT_PDF"  # 文本 PDF，直接提取
        else:
            return "SCANNED_PDF"  # 扫描 PDF，需要 OCR
```

### 2️⃣ 去重检测机制

```python
import hashlib

def get_file_hash(filepath):
    """计算文件 MD5，用于去重检测"""
    with open(filepath, 'rb') as f:
        return hashlib.md5(f.read()).hexdigest()

def is_duplicate(file_hash, processed_db):
    """检查是否已处理过"""
    return file_hash in processed_db
```

### 3️⃣ 置信度评分系统

```python
class ConfidenceScorer:
    """
    发票解析置信度评分
    """
    def __init__(self):
        self.weights = {
            'buyer_name': 0.25,      # 购买方名称权重最高
            'invoice_code': 0.20,    # 发票代码
            'invoice_number': 0.20,  # 发票号码
            'amount': 0.15,          # 金额
            'date': 0.10,            # 日期
            'seller_name': 0.10,     # 销售方
        }
    
    def calculate(self, parsed_fields):
        """
        计算整体置信度 (0-100)
        """
        score = 0
        for field, weight in self.weights.items():
            field_score = self._score_field(parsed_fields.get(field))
            score += field_score * weight
        return score * 100
```

### 4️⃣ 三队列处理机制

| 队列 | 条件 | 处理方式 |
|------|------|----------|
| ✅ 通过队列 | 置信度>85 + 莫拉公司 | 创建飞书记录 + 计入报告 |
| ⚠️ 待复核队列 | 置信度 60-85 | 标记低置信度 + 人工确认 |
| ❌ 错误/跳过队列 | 置信度<60 或 非目标公司 | 记录报告 + 详细原因 |

### 5️⃣ 配置化管理

```yaml
# config.yaml
target_company: "莫拉（广州）娱乐文化传媒集团有限公司"
confidence_thresholds:
  high: 85      # 高置信度，自动处理
  low: 60       # 低置信度，需复核
output:
  feishu:
    enabled: true
    doc_folder: "发票管理"
    table_token: "xxxxx"
  report:
    format: "markdown"
    default_name: "invoice_report_{timestamp}.md"
ocr:
  enabled: true
  engine: "tesseract"  # 或 "feishu_api"
  language: "chi_sim"
```

### 6️⃣ 增强的报告系统

```markdown
# 发票处理报告

**生成时间:** 2026-03-19 12:00:00  
**处理批次:** batch_20260319_120000  
**总文件数:** 25

## 📊 统计汇总

| 状态 | 数量 | 占比 |
|------|------|------|
| ✅ 通过 | 15 | 60% |
| ⚠️ 待复核 | 3 | 12% |
| ❌ 跳过 | 5 | 20% |
| ❌ 错误 | 2 | 8% |

**通过发票总金额:** ¥125,680.00

## ❌ 跳过/错误详情

### 跳过发票 (5 张)
| 文件名 | 购买方 | 金额 | 跳过原因 |
|--------|--------|------|----------|
| inv_001.pdf | 许嘉庆 | ¥500.00 | 个人发票 |
| inv_002.pdf | XX 科技公司 | ¥2,000.00 | 非目标公司 |

### 错误发票 (2 张)
| 文件名 | 错误信息 |
|--------|----------|
| inv_003.pdf | PDF 损坏，无法读取 |
| inv_004.pdf | 置信度过低 (45%)，关键字段缺失 |

## ⚠️ 待复核发票 (3 张)
| 文件名 | 置信度 | 缺失/可疑字段 |
|--------|--------|---------------|
| inv_005.pdf | 72% | 购买方名称模糊 |
| inv_006.pdf | 68% | 金额识别不确定 |

## ✅ 通过发票详情
(完整列表 + 飞书链接)
```

### 7️⃣ 目录监控模式 (Watch Mode)

```python
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class InvoiceWatcher(FileSystemEventHandler):
    def on_created(self, event):
        if event.src_path.endswith('.pdf'):
            print(f"📄 发现新发票：{event.src_path}")
            process_invoice(event.src_path)

# 启动监控
observer = Observer()
observer.schedule(InvoiceWatcher(), path='./inbox', recursive=False)
observer.start()
```

### 8️⃣ 并行处理优化

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

def process_batch(pdf_files, max_workers=4):
    """
    批量并行处理发票
    """
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_single, pdf): pdf for pdf in pdf_files}
        for future in as_completed(futures):
            results.append(future.result())
    return results
```

---

## 🔧 优化后的命令行接口

```bash
# ========== 基础用法 ==========
# 单张发票
python3 pdf_workflow.py invoice.pdf

# 批量处理
python3 pdf_workflow.py *.pdf

# 指定报告文件名
python3 pdf_workflow.py *.pdf --report march_2026.md

# ========== 高级用法 ==========
# 目录监控模式 (后台运行)
python3 pdf_workflow.py --watch ./inbox

# 指定目标公司
python3 pdf_workflow.py *.pdf --target "莫拉（广州）娱乐文化传媒集团有限公司"

# 调整置信度阈值
python3 pdf_workflow.py *.pdf --threshold-high 90 --threshold-low 65

# 仅解析不输出 (测试用)
python3 pdf_workflow.py invoice.pdf --dry-run --verbose

# 重新处理失败的发票
python3 pdf_workflow.py --retry-failed

# 查看已处理记录
python3 pdf_workflow.py --list-processed

# 导出为不同格式
python3 pdf_workflow.py *.pdf --export csv --output ./exports

# ========== 配置管理 ==========
# 使用自定义配置文件
python3 pdf_workflow.py *.pdf --config ./my_config.yaml

# 生成默认配置
python3 pdf_workflow.py --init-config
```

---

## 📁 优化后的文件结构

```
skills/pdf-invoice-workflow-2.0.0/
├── SKILL.md                      # 技能说明
├── pdf_workflow.py               # 主入口 (CLI)
├── config.yaml                   # 默认配置
├── requirements.txt              # Python 依赖
│
├── src/                          # 源代码
│   ├── __init__.py
│   ├── core/
│   │   ├── processor.py          # 主处理器
│   │   ├── classifier.py         # PDF 分类器
│   │   └── dedup.py              # 去重检测
│   ├── extractors/
│   │   ├── __init__.py
│   │   ├── text_extractor.py     # 文本 PDF 提取
│   │   └── ocr_extractor.py      # OCR 提取
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── invoice_parser.py     # 发票解析器
│   │   ├── rules.py              # 解析规则
│   │   └── scorer.py             # 置信度评分
│   ├── filters/
│   │   └── buyer_filter.py       # 购买方筛选
│   ├── outputs/
│   │   ├── __init__.py
│   │   ├── feishu_writer.py      # 飞书输出
│   │   ├── report_generator.py   # 报告生成
│   │   └── exporters.py          # 多格式导出
│   └── utils/
│       ├── __init__.py
│       ├── logger.py             # 日志配置
│       └── helpers.py            # 工具函数
│
├── storage/                      # 数据存储
│   ├── processed.db              # SQLite 处理记录
│   ├── cache/                    # 缓存目录
│   └── logs/                     # 日志文件
│
├── tests/                        # 测试
│   ├── test_classifier.py
│   ├── test_parser.py
│   ├── test_filter.py
│   └── fixtures/                 # 测试样本
│       ├── text_invoices/
│       └── scanned_invoices/
│
├── docs/                         # 文档
│   ├── README.md
│   ├── CONFIG.md                 # 配置说明
│   └── TROUBLESHOOTING.md        # 故障排查
│
└── scripts/                      # 辅助脚本
    ├── migrate_db.py             # 数据库迁移
    └── batch_rename.py           # 批量重命名
```

---

## 🆕 新增功能对比

| 功能 | v1.0 | v2.0 优化版 |
|------|------|-------------|
| PDF 类型识别 | ❌ | ✅ 自动区分文本/扫描 |
| OCR 支持 | ❌ | ✅ 集成 Tesseract |
| 去重检测 | ❌ | ✅ MD5 哈希比对 |
| 置信度评分 | ❌ | ✅ 0-100 评分系统 |
| 三队列处理 | ❌ | ✅ 通过/待复核/错误 |
| 配置化管理 | ❌ | ✅ YAML 配置文件 |
| 目录监控 | ❌ | ✅ Watch Mode |
| 并行处理 | ❌ | ✅ 多线程批量处理 |
| 多格式导出 | ❌ | ✅ TXT/Markdown/CSV |
| 处理记录持久化 | ❌ | ✅ SQLite 数据库 |
| 详细日志 | ❌ | ✅ 分级日志系统 |
| 重试机制 | ❌ | ✅ 失败发票重处理 |

---

## 🚀 实施建议

### 阶段 1: 核心功能 (1-2 天)
- [ ] 实现 PDF 分类器
- [ ] 实现基础解析器 + 置信度评分
- [ ] 实现购买方筛选
- [ ] 实现报告生成

### 阶段 2: 输出集成 (1 天)
- [ ] 飞书 API 集成
- [ ] 多维表格写入
- [ ] 配置化管理

### 阶段 3: 增强功能 (1-2 天)
- [ ] OCR 集成
- [ ] 去重检测
- [ ] 目录监控模式
- [ ] 并行处理优化

### 阶段 4: 完善 (1 天)
- [ ] 测试用例
- [ ] 文档编写
- [ ] 错误处理优化

---

## ⚡ 性能预期

| 场景 | v1.0 | v2.0 |
|------|------|------|
| 单张文本 PDF | ~2s | ~1.5s |
| 单张扫描 PDF | N/A | ~5-10s (含 OCR) |
| 批量 10 张 | ~20s | ~8s (并行) |
| 批量 100 张 | ~200s | ~60s (并行) |

---

**下一步:** 老大，需要我开始实现这个优化版本吗？🐾
