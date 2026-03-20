#!/usr/bin/env node
// 使用飞书 Node SDK 创建并填写报销文档

import { Client } from "@larksuiteoapi/node-sdk";

const client = new Client({
  appId: "cli_a92da5cb9038dbdf",
  appSecret: "mbkd0YjUjf71X0bE4OkFRehvWSOCOOpL",
});

async function createAndFillDoc() {
  try {
    // 1. 创建文档
    console.log("📝 正在创建飞书云文档...");
    const createResult = await client.docx.document.create({
      data: {
        title: "2026-03 报销明细表",
      },
    });
    
    if (createResult.code !== 0) {
      console.error("创建失败:", createResult);
      return;
    }
    
    const documentId = createResult.data?.document?.document_id;
    const docUrl = `https://open.feishu.cn/docx/${documentId}`;
    
    console.log("✅ 文档创建成功!");
    console.log(`📄 文档链接：${docUrl}`);
    
    // 2. 准备文档内容
    const markdown = `# 📊 2026-03 报销明细表

**生成时间:** 2026-03-19  
**总计:** ¥78.80

| 报销项目 | 日期 | 单价 | 数量 | 小计 | 报销人 | 发票 | 支付截图 |
|----------|------|------|------|------|--------|------|----------|
| 餐饮服务餐饮费 | 2025-12-25 | 78.02 | 1 | 78.8 | 1219 | 25232000000090816295 | IMG_6114.PNG |
| **合计** | | | | **¥78.80** | | | |

---
*此文档由发票自动处理工作流生成*
`;
    
    // 3. 更新文档内容
    console.log("\n📊 正在填写报销数据...");
    
    const updateResult = await client.docx.document.update({
      path: { document_id: documentId },
      data: {
        content: markdown,
      },
    });
    
    console.log("更新结果:", updateResult);
    console.log(`\n✅ 完成！查看文档：${docUrl}`);
    
  } catch (error) {
    console.error("错误:", error);
  }
}

createAndFillDoc();
