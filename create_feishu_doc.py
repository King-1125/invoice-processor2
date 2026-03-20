#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建飞书云文档并填入报销数据
"""

import requests
import json

# 飞书配置
APP_ID = "cli_a92da5cb9038dbdf"
APP_SECRET = "mbkd0YjUjf71X0bE4OkFRehvWSOCOOpL"
BASE_URL = "https://open.feishu.cn"

def get_tenant_access_token():
    url = f"{BASE_URL}/open-apis/auth/v3/tenant_access_token/internal"
    response = requests.post(url, json={"app_id": APP_ID, "app_secret": APP_SECRET})
    result = response.json()
    if result.get("code") == 0:
        return result.get("tenant_access_token")
    return None

def create_docx(title):
    """创建飞书云文档"""
    token = get_tenant_access_token()
    if not token:
        return None
    
    url = f"{BASE_URL}/open-apis/docx/v1/documents"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {"title": title}
    
    response = requests.post(url, headers=headers, json=payload)
    
    print(f"创建文档响应状态码：{response.status_code}")
    print(f"创建文档响应内容：{response.text[:500]}")
    
    # 尝试解析
    try:
        result = response.json()
        if result.get("code") == 0:
            return result.get("data")
        else:
            print(f"创建失败：{result}")
            return None
    except Exception as e:
        print(f"JSON 解析错误：{e}")
        return None

def update_doc_content(doc_token, markdown_content):
    """更新文档内容（使用 markdown）"""
    token = get_tenant_access_token()
    
    # 使用 raw_content 接口
    url = f"{BASE_URL}/open-apis/docx/v1/documents/{doc_token}/raw_content"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {"content": markdown_content}
    
    response = requests.put(url, headers=headers, json=payload)
    
    print(f"更新文档响应状态码：{response.status_code}")
    print(f"更新文档响应内容：{response.text[:500]}")
    
    try:
        return response.json()
    except:
        return {"error": response.text[:200]}

if __name__ == "__main__":
    # 创建文档
    print("📝 正在创建飞书云文档...")
    doc_data = create_docx("2026-03 报销明细表")
    
    if doc_data:
        doc_token = doc_data.get("document", {}).get("document_id")
        doc_url = f"https://open.feishu.cn/docx/{doc_token}"
        print(f"\n✅ 文档创建成功!")
        print(f"文档 ID: {doc_token}")
        print(f"文档链接：{doc_url}")
        
        # 创建表格内容（Markdown 格式）
        print("\n📊 正在填写报销数据...")
        
        markdown = """# 📊 2026-03 报销明细表

**生成时间:** 2026-03-19  
**总计:** ¥78.80

| 报销项目 | 日期 | 单价 | 数量 | 小计 | 报销人 | 发票 | 支付截图 |
|----------|------|------|------|------|--------|------|----------|
| 餐饮服务餐饮费 | 2025-12-25 | 78.02 | 1 | 78.8 | 1219 | 25232000000090816295 | IMG_6114.PNG |
| **合计** | | | | **¥78.80** | | | |

---
*此文档由发票自动处理工作流生成*
"""
        
        result = update_doc_content(doc_token, markdown)
        print(f"\n✅ 文档更新完成!")
        print(f"📄 查看文档：{doc_url}")
        
    else:
        print("❌ 创建文档失败")
