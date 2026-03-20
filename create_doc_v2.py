#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 openclaw feishu_doc 工具创建报销文档
"""

import requests
import json
import subprocess

# 飞书配置
APP_ID = "cli_a92da5cb9038dbdf"
APP_SECRET = "mbkd0YjUjf71X0bE4OkFRehvWSOCOOpL"
BASE_URL = "https://open.feishu.cn"

def get_tenant_access_token():
    url = f"{BASE_URL}/open-apis/auth/v3/tenant_access_token/internal"
    response = requests.post(url, json={"app_id": APP_ID, "app_secret": APP_SECRET})
    return response.json().get("tenant_access_token")

def create_docx(title):
    token = get_tenant_access_token()
    url = f"{BASE_URL}/open-apis/docx/v1/documents"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    response = requests.post(url, headers=headers, json={"title": title})
    result = response.json()
    if result.get("code") == 0:
        return result.get("data", {}).get("document", {}).get("document_id")
    return None

def get_document_blocks(doc_id):
    """获取文档块列表"""
    token = get_tenant_access_token()
    url = f"{BASE_URL}/open-apis/docx/v1/documents/{doc_id}/blocks"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()

def insert_blocks(doc_id, blocks):
    """在文档开头插入块"""
    token = get_tenant_access_token()
    req_url = f"{BASE_URL}/open-apis/docx/v1/documents/{doc_id}/insert_blocks"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    payload = {
        "blocks": blocks,
        "position": "after",
        "anchor_block_id": "",  # 在开头插入
    }
    
    response = requests.post(req_url, headers=headers, json=payload)
    return response

if __name__ == "__main__":
    # 创建文档
    print("📝 正在创建飞书云文档...")
    doc_id = create_docx("2026-03 报销明细表")
    
    if not doc_id:
        print("❌ 创建失败")
        exit(1)
    
    doc_url = f"https://open.feishu.cn/docx/{doc_id}"
    print(f"✅ 文档创建成功：{doc_url}")
    
    # 准备内容块
    blocks = [
        {
            "block_type": 1,
            "heading1": {
                "elements": [{"text_run": {"text": "📊 2026-03 报销明细表"}}]
            }
        },
        {
            "block_type": 2,
            "text_block": {
                "elements": [{"text_run": {"text": "生成时间：2026-03-19\n总计：¥78.80"}}]
            }
        },
        {
            "block_type": 3,
            "table": {
                "rows_count": 3,
                "cols_count": 8,
            }
        },
    ]
    
    print("\n📊 正在创建表格...")
    
    response = insert_blocks(doc_id, blocks)
    print(f"响应状态码：{response.status_code}")
    print(f"响应内容：{response.text[:500]}")
    
    try:
        result = response.json()
        print(f"插入结果：{json.dumps(result, indent=2, ensure_ascii=False)[:500]}")
    except:
        print("响应不是 JSON 格式")
    
    print(f"\n📄 查看文档：{doc_url}")
