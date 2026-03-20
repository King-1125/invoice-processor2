#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
上传 Excel 到飞书云空间
"""

import requests
import os
import json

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

def upload_file(file_path, folder_token=None):
    """上传文件到飞书云空间"""
    
    token = get_tenant_access_token()
    if not token:
        return {"error": "无法获取 access token"}
    
    # 读取文件
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    # 获取根文件夹 token
    if not folder_token:
        meta_url = f"{BASE_URL}/open-apis/drive/explorer/v2/root_folder/meta"
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(meta_url, headers=headers)
        result = response.json()
        
        if result.get("code") == 0:
            folder_token = result.get("data", {}).get("token")
            print(f"根文件夹 token: {folder_token}")
        else:
            folder_token = "0"  # 使用默认根文件夹
    
    # 上传文件 - 使用正确的飞书 API
    # 参考：https://open.feishu.cn/document/server-docs/docs/drive-v1/overview-1/upload-a-file
    upload_url = f"{BASE_URL}/open-apis/drive/v1/medias/upload_all"
    headers = {
        "Authorization": f"Bearer {token}",
    }
    
    # 准备分块上传参数
    import hashlib
    file_hash = hashlib.md5(file_content).hexdigest()
    file_size = len(file_content)
    
    # 第一步：创建上传任务
    create_task_url = f"{BASE_URL}/open-apis/drive/v1/medias/upload_request"
    task_payload = {
        "file_name": os.path.basename(file_path),
        "size": file_size,
        "content_md5": file_hash,
        "folder_token": folder_token,
    }
    
    print(f"创建上传任务...")
    response = requests.post(create_task_url, headers=headers, json=task_payload)
    print(f"创建任务响应：{response.status_code}")
    
    try:
        task_result = response.json()
    except:
        return {"error": f"创建任务响应解析失败：{response.text[:200]}"}
    
    if task_result.get("code") != 0:
        return {"error": f"创建任务失败：{task_result}"}
    
    upload_id = task_result.get("data", {}).get("upload_id")
    file_token = task_result.get("data", {}).get("file_token")
    print(f"upload_id: {upload_id}, file_token: {file_token}")
    
    # 第二步：上传文件内容
    files = {
        "file": (os.path.basename(file_path), file_content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    }
    
    upload_payload = {
        "upload_id": upload_id,
    }
    
    response = requests.post(upload_url, headers=headers, files=files, data=upload_payload)
    
    # 调试输出
    print(f"上传响应状态码：{response.status_code}")
    print(f"上传响应内容：{response.text[:500]}")
    
    try:
        result = response.json()
    except:
        return {"error": f"响应解析失败：{response.text[:200]}"}
    
    return result

if __name__ == "__main__":
    file_path = "/Users/xujiaqing/.openclaw/workspace/2026-03_baoxiao_v2.xlsx"
    
    print("📤 正在上传 Excel 到飞书云空间...")
    result = upload_file(file_path)
    
    if result.get("code") == 0:
        print("✅ 上传成功!")
        print(f"文件 token: {result.get('data', {}).get('token')}")
        print(f"文件 URL: {result.get('data', {}).get('url')}")
    else:
        print(f"❌ 上传失败：{result}")
