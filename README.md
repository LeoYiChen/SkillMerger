# MergeSkill v2.8.0

> Skill Merger with Bilingual Web GUI, Multi-user Collaboration, GitHub/GitLab Integration, and Deep Learning Conflict Prediction

[English](#english) | [中文用户指南](#中文用户指南)

---

## 📦 Installation | 安装

```bash
# Install from GitHub Packages
npm install @leoyichen/merge-skill

# Or clone and use locally
git clone https://github.com/LeoYiChen/SkillMerger.git
cd SkillMerger
```

## 🔧 Requirements | 系统要求

- **Python** 3.8+ (for Python scripts)
- **Node.js** 16+ (for npm package)
- **Web Browser** Chrome/Edge/Firefox (for Web GUI)

## 📁 Project Structure | 项目结构

```
SkillMerger/
├── web/
│   └── skill_merger_gui.html    # 🌐 Bilingual Web GUI (双语调Web界面)
├── scripts/
│   ├── merge_skills.py          # 🔀 Core merge engine (核心合并引擎)
│   ├── preview_merge.py         # 👁️ Real-time preview GUI (实时预览)
│   ├── visualize_diff.py        # 📊 Diff visualization (差异可视化)
│   ├── git_integration.py       # 📝 Git integration (Git集成)
│   ├── collaboration_server.py  # 👥 Multi-user collaboration (多用户协作)
│   ├── ml_conflict_resolver.py  # 🤖 ML conflict resolver (ML冲突解决)
│   └── dl_conflict_predictor.py # 🧠 DL conflict prediction (深度学习冲突预测)
├── tests/
│   └── test_merge_skill.py      # ✅ Unit tests (单元测试)
├── SKILL.md                     # 📖 Skill documentation (技能文档)
└── README.md                    # 📘 This file (说明文档)
```

---

## 🚀 Quick Start | 快速开始

### Option 1: Web GUI (Recommended) | Web界面（推荐）

```bash
# Open in browser
start web/skill_merger_gui.html
# Or use any local server
npx serve web/
```

### Option 2: Command Line | 命令行

```bash
# Merge two skills
python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --output merged/

# Preview merge result
python scripts/preview_merge.py --skill1 skill-a/ --skill2 skill-b/

# Visualize differences
python scripts/visualize_diff.py --old skill-v1/ --new skill-v2/ --output diff.html
```

---

---

# English User Guide

## 🎯 Overview

MergeSkill is a powerful tool for merging OpenClaw skill directories. It features:

- **🌐 Bilingual Web GUI** - Chinese/English interface with real-time preview
- **🤝 Multi-user Collaboration** - Real-time collaboration via WebSocket
- **📝 Git Integration** - Version control for merge history
- **🤖 ML Conflict Resolution** - Intelligent conflict detection and resolution
- **🧠 DL Conflict Prediction** - Deep learning based conflict prediction

## 🔀 Merge Workflow

### Step 1: Prepare Skills

Organize your skills in the following structure:

```
skill-a/
├── SKILL.md
└── scripts/
    └── main.py

skill-b/
├── SKILL.md
└── scripts/
    └── helper.py
```

### Step 2: Open Web GUI

```bash
# Method 1: Direct file
start web/skill_merger_gui.html

# Method 2: Local server
npx serve web/
# Then open http://localhost:3000
```

### Step 3: Select Skills

1. Click **"Select Skill A"** button to choose the first skill folder
2. Click **"Select Skill B"** button to choose the second skill folder
3. The GUI will display both skill structures

### Step 4: Configure Merge

- **Merge Mode**: Full merge / Partial merge
- **Conflict Resolution**: Auto / Manual
- **F-number Renumbering**: Auto / Keep original

### Step 5: Execute Merge

Click **"Start Merge"** button to begin the merge process.

### Step 6: Review and Save

1. Review the merged result in the preview panel
2. Resolve any conflicts manually if needed
3. Click **"Save Merged Skill"** to save the result

## 🔧 Command Line Usage

### merge_skills.py

```bash
python scripts/merge_skills.py [OPTIONS]

Options:
  --skill1 PATH           Path to first skill directory
  --skill2 PATH           Path to second skill directory
  --output PATH            Output directory for merged skill
  --mode [full|partial]   Merge mode (default: full)
  --auto-resolve          Automatically resolve conflicts
  --verbose               Verbose output

Examples:
  python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --output merged/
  python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --mode partial --auto-resolve
```

### preview_merge.py

```bash
python scripts/preview_merge.py [OPTIONS]

Options:
  --skill1 PATH           Path to first skill directory
  --skill2 PATH           Path to second skill directory

Examples:
  python scripts/preview_merge.py --skill1 skill-a/ --skill2 skill-b/
```

### visualize_diff.py

```bash
python scripts/visualize_diff.py [OPTIONS]

Options:
  --old PATH              Path to old version
  --new PATH              Path to new version
  --output PATH           Output HTML file (default: diff.html)
  --format [html|text]    Output format (default: html)

Examples:
  python scripts/visualize_diff.py --old skill-v1/ --new skill-v2/
  python scripts/visualize_diff.py --old skill-v1/ --new skill-v2/ --output report.html
```

## 👥 Multi-user Collaboration

### Starting Collaboration Server

```bash
python scripts/collaboration_server.py --port 8765
```

### Connecting to Server

1. Open Web GUI
2. Click **"Collaborate"** tab
3. Enter server address (e.g., `ws://localhost:8765`)
4. Enter your username
5. Click **"Connect"**

### Collaboration Features

- **Real-time sync**: See other users' changes instantly
- **User presence**: View who's online
- **Conflict highlighting**: Conflicts are highlighted in real-time
- **Chat**: Built-in chat for team communication

## 📝 Git Integration

### Initialize Git Repository

```bash
python scripts/git_integration.py init --path merged-skill/
```

### Commit Merge

```bash
python scripts/git_integration.py commit --path merged-skill/ --message "Merged skill-a and skill-b"
```

### View History

```bash
python scripts/git_integration.py log --path merged-skill/
```

### Diff Between Versions

```bash
python scripts/git_integration.py diff --path merged-skill/ --from v1.0 --to v2.0
```

## 🤖 ML Conflict Resolution

The ML resolver can automatically detect and resolve common conflicts:

| Conflict Type | Description | Auto-resolve |
|---------------|-------------|--------------|
| Duplicate Source | Same file in both skills | ✅ |
| Similar F-number | F1001 vs F1002 | ✅ |
| Order Dependency | Execution order matters | ⚠️ |
| Function Overlap | Similar functions | ⚠️ |
| Naming Conflict | Same name, different content | ❌ |

### Training the Model

```bash
python scripts/ml_conflict_resolver.py train --data training_data.json --epochs 50
```

### Using the Resolver

```bash
python scripts/ml_conflict_resolver.py resolve --conflict conflict.json
```

## 🧠 Deep Learning Conflict Prediction

### Training Prediction Model

```bash
python scripts/dl_conflict_predictor.py train \
  --data training_data.json \
  --epochs 100 \
  --learning-rate 0.001
```

### Predicting Conflicts

```bash
python scripts/dl_conflict_predictor.py predict \
  --skill1 skill-a/ \
  --skill2 skill-b/
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GITHUB_TOKEN` | GitHub API token | - |
| `COLLAB_PORT` | Collaboration server port | 8765 |

### .npmrc Configuration

For GitHub Packages authentication:

```
@leoyichen:registry=https://npm.pkg.github.com/
//npm.pkg.github.com/:_authToken=YOUR_TOKEN
```

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_merge_skill.py::test_merge_basic

# With verbose output
python -m pytest tests/ -v
```

## 🔍 Troubleshooting

### Common Issues

**Q: npm install fails with 401 error**
```
A: Ensure your .npmrc contains the correct auth token:
   //npm.pkg.github.com/:_authToken=YOUR_TOKEN
```

**Q: Web GUI doesn't load**
```
A: Try using a local server instead of opening the file directly:
   npx serve web/
```

**Q: Merge conflicts not detected**
```
A: Ensure both skills have proper SKILL.md files with function codes
```

**Q: ML resolver not working**
```
A: Check if training data exists in .ml_learning/ directory
```

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

Built with ❤️ by LeoYiChen

---

---

# 中文用户指南

## 🎯 概述

MergeSkill 是一个强大的工具，用于合并 OpenClaw 技能目录。其特点包括：

- **🌐 双语调Web界面** - 中英文界面，实时预览
- **🤝 多用户协作** - 通过 WebSocket 实时协作
- **📝 Git 集成** - 合并历史版本控制
- **🤖 ML 冲突解决** - 智能冲突检测与解决
- **🧠 深度学习冲突预测** - 基于深度学习的冲突预测

## 🔀 合并工作流程

### 步骤 1：准备技能

将您的技能整理为以下结构：

```
skill-a/
├── SKILL.md           # 技能说明文档
└── scripts/
    └── main.py        # 主脚本

skill-b/
├── SKILL.md           # 技能说明文档
└── scripts/
    └── helper.py      # 辅助脚本
```

### 步骤 2：打开 Web 界面

```bash
# 方法1：直接打开文件
start web/skill_merger_gui.html

# 方法2：使用本地服务器
npx serve web/
# 然后打开 http://localhost:3000
```

### 步骤 3：选择技能

1. 点击 **"选择技能 A"** 按钮，选择第一个技能文件夹
2. 点击 **"选择技能 B"** 按钮，选择第二个技能文件夹
3. 界面将显示两个技能的结构

### 步骤 4：配置合并

- **合并模式**：完全合并 / 部分合并
- **冲突解决**：自动 / 手动
- **F编号重排**：自动 / 保持原编号

### 步骤 5：执行合并

点击 **"开始合并"** 按钮开始合并过程。

### 步骤 6：预览并保存

1. 在预览面板中查看合并结果
2. 如有需要，手动解决冲突
3. 点击 **"保存合并结果"** 保存结果

## 🔧 命令行使用

### merge_skills.py - 核心合并引擎

```bash
python scripts/merge_skills.py [选项]

选项：
  --skill1 路径            第一个技能目录路径
  --skill2 路径            第二个技能目录路径
  --output 路径            合并结果输出目录
  --mode [full|partial]    合并模式（默认：full）
  --auto-resolve           自动解决冲突
  --verbose               详细输出

示例：
  python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --output merged/
  python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --mode partial --auto-resolve
```

### preview_merge.py - 实时预览工具

```bash
python scripts/preview_merge.py [选项]

选项：
  --skill1 路径            第一个技能目录路径
  --skill2 路径            第二个技能目录路径

示例：
  python scripts/preview_merge.py --skill1 skill-a/ --skill2 skill-b/
```

### visualize_diff.py - 差异可视化工具

```bash
python scripts/visualize_diff.py [选项]

选项：
  --old 路径               旧版本路径
  --new 路径               新版本路径
  --output 路径            输出HTML文件（默认：diff.html）
  --format [html|text]      输出格式（默认：html）

示例：
  python scripts/visualize_diff.py --old skill-v1/ --new skill-v2/
  python scripts/visualize_diff.py --old skill-v1/ --new skill-v2/ --output 报告.html
```

## 👥 多用户协作

### 启动协作服务器

```bash
python scripts/collaboration_server.py --port 8765
```

### 连接到服务器

1. 打开 Web 界面
2. 点击 **"协作"** 选项卡
3. 输入服务器地址（如 `ws://localhost:8765`）
4. 输入您的用户名
5. 点击 **"连接"**

### 协作功能

- **实时同步**：即时查看其他用户的更改
- **用户在线状态**：查看谁在线
- **冲突高亮**：冲突实时高亮显示
- **内置聊天**：团队沟通

## 📝 Git 集成

### 初始化 Git 仓库

```bash
python scripts/git_integration.py init --path merged-skill/
```

### 提交合并

```bash
python scripts/git_integration.py commit --path merged-skill/ --message "合并 skill-a 和 skill-b"
```

### 查看历史

```bash
python scripts/git_integration.py log --path merged-skill/
```

### 版本对比

```bash
python scripts/git_integration.py diff --path merged-skill/ --from v1.0 --to v2.0
```

## 🤖 ML 冲突解决器

ML 解决器可自动检测和解决常见冲突：

| 冲突类型 | 描述 | 自动解决 |
|----------|------|----------|
| 重复源文件 | 两个技能中有相同文件 | ✅ |
| 相近F编号 | F1001 与 F1002 | ✅ |
| 顺序依赖 | 执行顺序很重要 | ⚠️ |
| 功能重叠 | 功能相似的函数 | ⚠️ |
| 命名冲突 | 同名但内容不同 | ❌ |

### 训练模型

```bash
python scripts/ml_conflict_resolver.py train --data training_data.json --epochs 50
```

### 使用解决器

```bash
python scripts/ml_conflict_resolver.py resolve --conflict conflict.json
```

## 🧠 深度学习冲突预测

### 训练预测模型

```bash
python scripts/dl_conflict_predictor.py train \
  --data training_data.json \
  --epochs 100 \
  --learning-rate 0.001
```

### 预测冲突

```bash
python scripts/dl_conflict_predictor.py predict \
  --skill1 skill-a/ \
  --skill2 skill-b/
```

## ⚙️ 配置

### 环境变量

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `GITHUB_TOKEN` | GitHub API 令牌 | - |
| `COLLAB_PORT` | 协作服务器端口 | 8765 |

### .npmrc 配置

用于 GitHub Packages 认证：

```
@leoyichen:registry=https://npm.pkg.github.com/
//npm.pkg.github.com/:_authToken=你的令牌
```

## 🧪 运行测试

```bash
# 运行所有测试
python -m pytest tests/

# 运行特定测试
python -m pytest tests/test_merge_skill.py::test_merge_basic

# 详细输出
python -m pytest tests/ -v
```

## 🔍 故障排除

### 常见问题

**问：npm install 报 401 错误**
```
答：确保您的 .npmrc 包含正确的认证令牌：
   //npm.pkg.github.com/:_authToken=你的令牌
```

**问：Web 界面无法加载**
```
答：尝试使用本地服务器而不是直接打开文件：
   npx serve web/
```

**问：未检测到合并冲突**
```
答：确保两个技能都有正确的 SKILL.md 文件，包含功能代码
```

**问：ML 解决器不工作**
```
答：检查 .ml_learning/ 目录中是否存在训练数据
```

## 📄 许可证

MIT 许可证 - 详见 LICENSE 文件

## 🙏 致谢

由 LeoYiChen 用 ❤️ 构建

---

<p align="center">
  <a href="https://github.com/LeoYiChen/SkillMerger">GitHub</a> •
  <a href="https://github.com/LeoYiChen/SkillMerger/pkgs/npm/merge-skill">npm</a> •
  <a href="https://github.com/LeoYiChen/SkillMerger/issues">Issues</a>
</p>
