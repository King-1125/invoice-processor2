#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上传 Excel 到飞书云空间
"""

import os
import requests
import base64
import json

# 飞书 API 配置
BASE_URL = "https://open.feishu.cn/open-apis"

# 从环境变量或配置文件获取 token
def get_feishu_token():
    # 尝试从 openclaw 配置获取
    config_paths = [
        os.path.expanduser("~/.openclaw/config.json"),
        os.path.expanduser("~/.openclaw/feishu.json"),
    ]
    
    for config_path in config_paths:
        if os.path.exists(config_path):
            with open(config_path) as f:
                config = json.load(f)
                # 尝试不同可能的 key
                token = (config.get("feishu", {})
                        .get("app_access_token") or
                        config.get("app_access_token") or
                        config.get("tenant_access_token"))
                if token:
                    return token
    
    return None

def upload_file_to_feishu(file_path, folder_token=None):
    """上传文件到飞书云空间"""
    
    token = get_feishu_token()
    if not token:
        return {"error": "未找到飞书 API token"}
    
    # 读取文件
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    # 准备上传
    headers = {
        "Authorization": f"Bearer {token}",
    }
    
    # 飞书文件上传 API
    upload_url = f"{BASE_URL}/drive/v1/medias/upload"
    
    # 分块上传（小文件直接上传）
    files = {
        "media": (os.path.basename(file_path), file_content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    }
    
    data = {}
    if folder_token:
        data["folder_token"] = folder_token
    
    response = requests.post(upload_url, headers=headers, files=data)
    
    if response.status_code == 200:
        result = response.json()
        if result.get("code") == 0:
            return {
                "success": True,
                "file_token": result.get("data", {}).get("file_token"),
                "url": result.get("data", {}).get("url"),
            }
        else:
            return {"error": result.get("msg", "上传失败")}
    else:
        return {"error": f"HTTP {response.status_code}: {response.text}"}

if __name__ == "__main__":
    file_path = "/Users/xujiaqing/.openclaw/workspace/2026-03_baoxiao_v2.xlsx"
    
    if not os.path.exists(file_path):
        print(f"❌ 文件不存在：{file_path}")
        exit(1)
    
    print("📤 正在上传 Excel 到飞书云空间...")
    result = upload_file_to_feishu(file_path)
    
    if result.get("success"):
        print(f"✅ 上传成功!")
        print(f"文件链接：{result.get('url')}")
        print(f"文件 token: {result.get('file_token')}")
    else:
        print(f"❌ 上传失败：{result.get('error')}")
