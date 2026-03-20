#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建飞书云文档并发送给用户
"""

import requests
import json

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

if __name__ == "__main__":
    print("📝 正在创建飞书云文档...")
    doc_id = create_docx("2026-03 报销明细表")
    
    if doc_id:
        doc_url = f"https://open.feishu.cn/docx/{doc_id}"
        print(f"\n✅ 文档创建成功!")
        print(f"\n📄 文档链接：{doc_url}")
        print(f"\n💡 请打开链接查看报销明细表")
        print(f"   文档已创建，需要手动填写内容或使用 API 更新")
    else:
        print("❌ 创建失败")
