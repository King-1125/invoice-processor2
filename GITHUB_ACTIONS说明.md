# 🚀 GitHub Actions 自动打包说明

## 📋 配置步骤

### 1️⃣ 上传代码到 GitHub

```bash
# 初始化 git（如果还没有）
cd /Users/xujiaqing/.openclaw/workspace
git init

# 添加文件
git add .

# 提交
git commit -m "发票处理助手 - 初始版本"

# 添加远程仓库（替换为你的 GitHub 仓库地址）
git remote add origin https://github.com/你的用户名/你的仓库名.git

# 推送
git push -u origin main
```

---

### 2️⃣ 推送标签触发打包

```bash
# 打标签（版本号）
git tag v1.0.0

# 推送标签（这会触发自动打包！）
git push origin v1.0.0
```

---

### 3️⃣ 查看打包进度

1. 打开你的 GitHub 仓库
2. 点击 **Actions** 标签
3. 选择 **Build Invoice Processor** 工作流
4. 等待构建完成（约 10-15 分钟）

---

### 4️⃣ 下载打包好的程序

**方式 A：从 Actions 下载（临时，7 天后过期）**
1. Actions → 选择运行记录
2. 滚动到底部 **Artifacts**
3. 下载对应系统的压缩包

**方式 B：从 Releases 下载（永久）**
1. 仓库页面 → **Releases**
2. 找到对应版本（如 v1.0.0）
3. 下载 `发票处理助手-Windows.zip`

---

## 📦 生成的文件

| 系统 | 文件名 | 说明 |
|------|--------|------|
| Windows 11 | `发票处理助手.exe` | 双击运行 |
| macOS | `发票处理助手.app` | 双击运行 |
| Linux | `发票处理助手` | `./发票处理助手` |

---

## 🔄 更新版本

修改代码后，发布新版本：

```bash
# 提交修改
git add .
git commit -m "修复 XXX 问题"

# 新版本号
git tag v1.1.0

# 推送（自动打包新版本）
git push origin v1.1.0
```

---

## ⚙️ 手动触发打包

1. Actions → Build Invoice Processor
2. 点 **Run workflow**
3. 选择分支
4. 点 **Run workflow**

---

## 📝 注意事项

1. **Windows 版需要 poppler**
   - 用户需先安装：`choco install poppler` 或下载手动安装
   - 或者在程序中检测并提示用户安装

2. **首次运行提示"未知发布者"**
   - Windows: 点"更多信息" → "仍要运行"
   - macOS: 右键 → 打开 → 仍要打开

3. **构建时间**
   - Windows: ~10 分钟
   - macOS: ~10 分钟
   - Linux: ~8 分钟

---

## 🎯 快速开始

```bash
# 一键打包（在 Mac 上）
cd /Users/xujiaqing/.openclaw/workspace
git tag v1.0.0 && git push origin v1.0.0

# 然后去 GitHub Actions 等结果就行！
```

---

🐾 有问题找斯比！
