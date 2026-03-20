#!/usr/bin/env node
// 使用飞书 Node SDK 上传文件

import { Client } from "@larksuiteoapi/node-sdk";
import fs from "fs";
import path from "path";

// 配置
const APP_ID = process.env.FEISHU_APP_ID || "";
const APP_SECRET = process.env.FEISHU_APP_SECRET || "";

const client = new Client({
  appId: APP_ID,
  appSecret: APP_SECRET,
});

async function uploadFile(filePath) {
  try {
    // 获取父 token（根文件夹）
    const rootMeta = await client.request({
      method: "GET",
      url: "/open-apis/drive/explorer/v2/root_folder/meta",
    });
    
    console.log("根文件夹:", rootMeta);
    
    const folderToken = rootMeta.data?.token || "0";
    
    // 上传文件
    const fileContent = fs.readFileSync(filePath);
    const fileName = path.basename(filePath);
    
    const uploadResult = await client.drive.file.upload({
      data: {
        file: new Blob([fileContent]),
        file_name: fileName,
        folder_token: folderToken,
      },
    });
    
    console.log("上传结果:", uploadResult);
    return uploadResult;
  } catch (error) {
    console.error("上传失败:", error);
    throw error;
  }
}

const filePath = process.argv[2];
if (!filePath) {
  console.error("请提供文件路径");
  process.exit(1);
}

uploadFile(filePath);
