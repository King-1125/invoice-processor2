#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用飞书 SDK 上传文件
"""

import requests
import os
import json
import base64

# 飞书配置
APP_ID = "cli_a92da5cb9038dbdf"
APP_SECRET = "mbkd0YjUjf71X0bE4OkFRehvWSOCOOpL"

BASE_URL = "https://open.feishu.cn"

def get_tenant_access_token():
    """获取 tenant_access_token"""
    url = f"{BASE_URL}/open-apis/auth/v3/tenant_access_token/internal"
    payload = {
        "app_id": APP_ID,
        "app_secret": APP_SECRET
    }
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    if result.get("code") == 0:
        return result.get("tenant_access_token")
    else:
        print(f"获取 token 失败：{result}")
        return None

def upload_file_v2(file_path):
    """使用飞书云文档 API 上传文件"""
    
    token = get_tenant_access_token()
    if not token:
        return {"error": "无法获取 access token"}
    
    # 读取文件并转为 base64
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    file_base64 = base64.b64encode(file_content).decode('utf-8')
    file_name = os.path.basename(file_path)
    
    # 使用云文档 API 创建文件
    # https://open.feishu.cn/document/server-docs/docs/drive-v1/overview
    create_url = f"{BASE_URL}/open-apis/drive/v1/files"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    # 创建上传 payload
    payload = {
        "file_name": file_name,
        "content": file_base64,
        "encoding": "base64",
    }
    
    print(f"上传文件：{file_name}, 大小：{len(file_content)} bytes")
    response = requests.post(create_url, headers=headers, json=payload)
    
    print(f"响应状态码：{response.status_code}")
    print(f"响应内容：{response.text[:500]}")
    
    try:
        result = response.json()
    except:
        return {"error": f"响应解析失败：{response.text[:200]}"}
    
    return result

if __name__ == "__main__":
    file_path = "/Users/xujiaqing/.openclaw/workspace/2026-03_baoxiao_v2.xlsx"
    
    print("📤 正在上传 Excel 到飞书云空间...")
    result = upload_file_v2(file_path)
    
    if result.get("code") == 0:
        print("\n✅ 上传成功!")
        print(f"文件 token: {result.get('data', {}).get('token')}")
        print(f"文件 URL: {result.get('data', {}).get('url')}")
    else:
        print(f"\n❌ 上传失败：{result}")
