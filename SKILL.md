# MergeSkill — Skill Merger with AI-Powered Conflict Resolution

**Version:** v2.8.1  
**Updated:** 2026-06-29  
**Author:** LeoYiChen  
**npm:** `@leoyichen/merge-skill`  
**GitHub:** `https://github.com/LeoYiChen/SkillMerger`

---

## 📑 目录 / Table of Contents

1. [项目概述 / Overview](#overview)
2. [核心特性 / Core Features](#core-features)
3. [快速开始 / Quick Start](#quick-start)
4. [功能编号总览 / Function Code Registry](#function-registry)
5. [功能详解 / Feature Reference](#feature-reference)
6. [合并工作流 / Merge Workflow](#merge-workflow)
7. [Web GUI 用户指南 / Web GUI Guide](#web-gui-guide)
8. [命令行工具 / CLI Tools](#cli-tools)
9. [多用户协作 / Collaboration](#collaboration)
10. [Git 集成 / Git Integration](#git-integration)
11. [ML 冲突解决 / ML Resolver](#ml-resolver)
12. [DL 冲突预测 / DL Predictor](#dl-predictor)
13. [架构与设计 / Architecture](#architecture)
14. [测试 / Testing](#testing)
15. [故障排除 / Troubleshooting](#troubleshooting)
16. [版本历史 / Version History](#version-history)

---

<a id="overview"></a>
## 📖 项目概述 / Overview

MergeSkill 是一个用于**合并 OpenClaw 技能目录**的强大工具。支持 Web GUI 可视化操作、多用户实时协作、Git 版本控制、机器学习冲突解决、以及深度学习冲突预测。

MergeSkill is a powerful tool for merging OpenClaw skill directories, featuring a bilingual Web GUI, real-time multi-user collaboration, Git version control, ML-based conflict resolution, and DL-based conflict prediction.

### 适用场景 / Use Cases

| 场景 | 描述 |
|------|------|
| 🔀 技能合并 | 将两个功能相似的 OpenClaw 技能合并为一个 |
| 🤝 团队协作 | 多人同时编辑技能，实时同步更改 |
| 📦 技能发布 | 合并后的技能打包发布到 GitHub / npm |
| 🧪 冲突分析 | 分析两个技能之间的冲突点并智能解决 |

---

<a id="core-features"></a>
## ⚡ 核心特性 / Core Features

| 特性 | 状态 | 详情 |
|------|------|------|
| 🌐 双语调 Web GUI | ✅ | 中英文界面切换 |
| 🔀 核心合并引擎 | ✅ | 支持全量/部分合并 |
| 👁️ 实时预览 | ✅ | 合并前预览结果 |
| 📊 差异可视化 | ✅ | HTML/Text 格式输出 |
| 🤝 多用户协作 | ✅ | WebSocket 实时同步 |
| 📝 Git 集成 | ✅ | 版本控制/快照/回滚 |
| 🤖 ML 冲突解决 | ✅ | 5 种冲突类型检测 |
| 🧠 DL 冲突预测 | ✅ | PyTorch 模型预测 |
| 🐙 GitHub/GitLab 集成 | ✅ | OAuth/PR/MR/Webhook |
| 🧪 单元测试 | ✅ | 16 个测试用例全部通过 |

---

<a id="quick-start"></a>
## 🚀 快速开始 / Quick Start

### 安装 / Installation

```bash
# 通过 npm 安装
npm install @leoyichen/merge-skill

# 或克隆仓库
git clone https://github.com/LeoYiChen/SkillMerger.git
cd SkillMerger
```

### 使用 Web GUI（推荐） / Web GUI (Recommended)

```bash
# 方式1：直接打开
start web/skill_merger_gui.html

# 方式2：本地服务
npx serve web/
# 浏览器打开 http://localhost:3000
```

### 使用命令行 / CLI

```bash
# 合并两个技能
python scripts/merge_skills.py --skill1 skill-a/ --skill2 skill-b/ --output merged/

# 预览合并
python scripts/preview_merge.py --skill1 skill-a/ --skill2 skill-b/

# 差异对比
python scripts/visualize_diff.py --old v1/ --new v2/ --output diff.html
```

---

<a id="function-registry"></a>
## 🔢 功能编号总览 / Function Code Registry

> 每个功能都有唯一编号：`M[Category][Group][Number]`

### 核心功能 / Core Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M1001** | 技能结构解析 | Core | 解析 SKILL.md 目录结构 |
| **M1002** | 功能编号提取 | Core | 提取功能编号映射 |
| **M1003** | ✅ 源文件完整性验证 | Core | 验证源文件完整性 |
| **M1004** | 文件差异检测 | Core | 检测同名文件差异 |

### 合并功能 / Merge Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M2001** | 主步骤合并 | Merge | 全量/部分主步骤合并 |
| **M2002** | 子步骤合并 | Merge | 子步骤细粒度合并 |
| **M2003** | 功能编号重排 | Merge | 自动重排编号避免冲突 |
| **M2004** | 代码级冲突检测 | Merge | 检测代码级别冲突 |
| **M2005** | 拖拽式合并 | Merge | GUI 拖拽调整步骤顺序 |

### 预览功能 / Preview Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M3001** | 三面板预览 | Preview | 源A / 源B / 合并结果 |
| **M3002** | 实时差异高亮 | Preview | 差异行实时高亮 |
| **M3003** | 冲突区域标记 | Preview | 红色标记冲突区域 |

### 可视化功能 / Visualization Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M4001** | HTML 差异报告 | Viz | 带颜色的 HTML 差异报告 |
| **M4002** | 文本差异输出 | Viz | 控制台文本差异输出 |
| **M4003** | 差异统计 | Viz | 差异统计汇总 |

### 协作功能 / Collaboration Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M5001** | 用户注册/认证 | Collab | WebSocket 用户注册 |
| **M5002** | 会话管理 | Collab | 创建/加入/离开会话 |
| **M5003** | 操作转换 | Collab | 实时操作同步 |
| **M5004** | 锁机制 | Collab | 防止冲突编辑 |

### Git 功能 / Git Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M6001** | 初始化仓库 | Git | 创建 Git 仓库 |
| **M6002** | 提交历史 | Git | 查看提交历史 |
| **M6003** | 版本差异 | Git | 版本间差异比较 |
| **M6004** | 撤销回滚 | Git | 恢复到指定版本 |
| **M6005** | 导出合并结果 | Git | 导出为 zip 包 |

### ML 功能 / ML Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M7001** | 重复源文件检测 | ML | 检测两个技能中的重复文件 |
| **M7002** | 相似F编号检测 | ML | 检测功能编号冲突 |
| **M7003** | 顺序依赖检测 | ML | 检测步骤执行顺序依赖 |
| **M7004** | 功能重叠检测 | ML | 检测功能重叠 |
| **M7005** | 命名冲突检测 | ML | 检测命名冲突 |
| **M7006** | 置信度评分 | ML | 冲突解决置信度评分 |
| **M7007** | 学习历史 | ML | 用户决策持续学习 |

### DL 功能 / DL Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M8001** | 特征提取 | DL | 从技能中提取特征向量 |
| **M8002** | 冲突预测 | DL | 预测潜在的冲突 |
| **M8003** | 模型训练 | DL | 训练/微调预测模型 |
| **M8004** | 批量预测 | DL | 批量处理多个技能对 |

### 版本控制功能 / Version Control Functions

| 编号 | 功能名称 | 模块 | 说明 |
|------|---------|------|------|
| **M9001** | OAuth 认证 | VCS | GitHub/GitLab OAuth 认证 |
| **M9002** | 仓库管理 | VCS | 创建/查看/选择仓库 |
| **M9003** | PR/MR 管理 | VCS | 创建 Pull/Merge Request |
| **M9004** | Webhook 管理 | VCS | 自动触发合并检测 |

---

<a id="feature-reference"></a>
## 📚 功能详解 / Feature Reference

### M1000 — 核心功能 / Core

#### M1001: 技能结构解析
- **模块:** `merge_skills.py`
- **说明:** 自动解析 SKILL.md 中的目录结构，提取章节、功能编号、脚本路径
- **输出:** ```
  [M1001] Parsed skill structure:
  ├── Skills: 15 main steps
  ├── Functions: 42 F-codes
  └── Scripts: 8 Python files
  ```

#### M1002: 功能编号提取
- **模块:** `merge_skills.py`
- **说明:** 从 SKILL.md 中提取所有 F 编号及其描述
- **输出:** ```
  [M1002] F-code mapping:
  ├── F1001: Step1 - Read file
  ├── F2001: Step2 - Extract labels
  └── ...
  ```

#### M1003: 源文件完整性验证
- **模块:** `merge_skills.py`
- **说明:** 验证两个技能源目录的完整性（SKILL.md、scripts/、README 等）
- **输出:** ```
  [M1003] Source validation:
  ├── Skill A: Complete ✓ (12 files)
  ├── Skill B: Complete ✓ (8 files)
  └── Overlap: 3 scripts
  ```

#### M1004: 文件差异检测
- **模块:** `visualize_diff.py`
- **说明:** 对比两个技能中同名/同路径文件的差异
- **输出:** ```
  [M1004] Diff detected in 2 files:
  ├── scripts/main.py: 15 lines changed
  └── README.md: 5 lines changed
  ```

### M2000 — 合并功能 / Merge

#### M2001: 主步骤合并
- **模块:** `merge_skills.py`
- **模式:** `full`: 完全合并所有步骤 | `partial`: 选择性合并
- **流程:**
  1. 解析两个技能的主步骤列表
  2. 按步骤编号排序
  3. 自动重排编号避免冲突
  4. 合并 SKILL.md 中的步骤描述
- **输出:** ```
  [M2001] Merged main steps: 15 → 20
  ├── Unique from A: 5 steps
  ├── Unique from B: 3 steps
  └── Overlapping: 2 steps (auto-resolved)
  ```

#### M2002: 子步骤合并
- **模块:** `merge_skills.py`
- **说明:** 在步骤级别合并完成后，进一步合并子步骤
- **策略:** 编号交叉合并 → 按功能相关性重排
- **输出:** ```
  [M2002] Merged sub-steps for Step 3:
  ├── Step 3.1: Read file (from A)
  ├── Step 3.2: Validate (from B)
  └── Step 3.3: Process (common)
  ```

#### M2003: 功能编号重排
- **模块:** `merge_skills.py`
- **说明:** 自动重排合并后功能编号
- **算法:** `A1,B1,A2,B2,...` 交叉排列
- **输出:** ```
  [M2003] Renumbered F-codes: 42 → 55
  ├── F1001-F1015: Skill A (re-indexed)
  ├── F2001-F2010: Skill B (re-indexed)
  └── Cross-references updated ✓
  ```

### M3000 — 预览功能 / Preview

#### M3001: 三面板预览
- **模块:** `preview_merge.py`
- **布局:**
  ```
  ┌─────────────┬─────────────┬─────────────┐
  │   Skill A   │   Skill B   │   Merged    │
  │  (Source 1) │  (Source 2) │   Result    │
  └─────────────┴─────────────┴─────────────┘
  ```

#### M3002: 实时差异高亮
- **说明:** 合并结果中差异行实时高亮：
  - 🟢 绿色：来自 Skill A
  - 🔵 蓝色：来自 Skill B
  - 🔴 红色：冲突区域
  - ⚪ 白色：公共内容

#### M3003: 冲突区域标记
- **说明:** 冲突区域以红色背景标记，支持点击展开查看详情
- **操作:** 点击冲突区域可选择"保留A"、"保留B"、"手动编辑"

### M4000 — 可视化功能 / Visualization

#### M4001: HTML 差异报告
- **模块:** `visualize_diff.py`
- **输出:** 带颜色编码的 HTML 文件
- **使用:** ```bash
  python scripts/visualize_diff.py --old v1/ --new v2/ --output diff.html
  ```

#### M4002: 文本差异输出
- **模块:** `visualize_diff.py`
- **格式:** 使用 `+` 和 `-` 标记差异
- **输出:** ```
  [Text Diff]
  - F1001: Read LaTeX file
  + F1001: Read input file
  ```

### M5000-M9000
> 详见后续章节。

---

<a id="merge-workflow"></a>
## 🔀 合并工作流 / Merge Workflow

### 完整流程 / Full Pipeline

```
[Prepare]  解析两个技能的结构 (M1001)
  |
  ↓
[Validate] 验证源文件完整性 (M1003)
  |
  ↓
[Diff]     检测文件差异 (M1004)
  |
  ↓
[Analyze]  ML冲突分析 (M7000)
  |           ├── 重复源文件检测 (M7001)
  |           ├── 相似F编号检测 (M7002)
  |           ├── 顺序依赖检测 (M7003)
  |           ├── 功能重叠检测 (M7004)
  |           └── 命名冲突检测 (M7005)
  |
  ↓
[Merge]    执行合并 (M2000)
  |           ├── 主步骤合并 (M2001)
  |           ├── 子步骤合并 (M2002)
  |           └── 编号重排 (M2003)
  |
  ↓
[Preview]  预览合并结果 (M3000)
  |
  ↓
[Resolve]  解决冲突 (M7000)
  |
  ↓
[Export]   导出合并结果 (M6005)
```

### 合并模式 / Merge Modes

| 模式 | 说明 | 适用场景 |
|------|------|----------|
| `full` | 完全合并所有步骤 | 整合两个完整技能 |
| `partial` | 选择性合并指定步骤 | 只取需要的功能 |
| `force` | 强制合并，自动解决所有冲突 | 快速整合 |

---

<a id="web-gui-guide"></a>
## 🌐 Web GUI 用户指南 / Web GUI Guide

### 打开 / Open

```bash
# 方式1：直接双击
start web/skill_merger_gui.html

# 方式2：本地服务器
npx serve web/
```

### 界面布局 / Layout

```
┌──────────────────────────────────────────────────────┐
│  🌐 MergeSkill v2.8     [中文] [English]    🌓 Dark  │
├──────────────────────────────────────────────────────┤
│  [Merge] [Collaborate] [Git Hub/Lab] [AI Predict]    │
├──────────┬──────────┬───────────────────────────────┤
│          │          │                               │
│ Skill A  │ Skill B  │     Merged Skill              │
│          │          │                               │
│ [Select] │ [Select] │  [Preview] [Resolve] [Save]   │
│          │          │                               │
├──────────┴──────────┴───────────────────────────────┤
│  ⚡ Merge Config: [Full] [Auto-resolve] [Renumber]  │
│  [▶ Start Merge]                                    │
└──────────────────────────────────────────────────────┘
```

### 操作步骤 / Steps

1. **选择技能文件夹**
   - 点击"选择 Skill A" 按钮
   - 点击"选择 Skill B" 按钮

2. **配置合并选项**
   - 合并模式：Full / Partial
   - 自动解决冲突：开/关
   - F编号重排：开/关

3. **执行合并**
   - 点击"开始合并"按钮
   - 查看实时进度

4. **预览与冲突解决**
   - 预览合并结果
   - 点击红色冲突区域解决
   - 选择"保留A"、"保留B"或手动编辑

5. **保存合并结果**
   - 点击"保存合并技能"
   - 选择输出目录

### 语言切换 / Language Switch

点击右上角按钮切换中英文界面。

---

<a id="cli-tools"></a>
## 🛠️ 命令行工具 / CLI Tools

### merge_skills.py — 核心合并引擎

```bash
python scripts/merge_skills.py --skill1 PATH --skill2 PATH --output PATH [OPTIONS]
```

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--skill1` | Required | - | 第一个技能目录 |
| `--skill2` | Required | - | 第二个技能目录 |
| `--output` | Required | - | 输出目录 |
| `--mode` | `full\|partial` | `full` | 合并模式 |
| `--auto-resolve` | flag | `false` | 自动解决冲突 |
| `--verbose` | flag | `false` | 详细输出 |

#### 示例 / Examples

```bash
# 基本合并
python scripts/merge_skills.py --skill1 latex-skill/ --skill2 plot-skill/ --output merged/

# 部分合并 + 自动解决
python scripts/merge_skills.py --skill1 latex-skill/ --skill2 plot-skill/ --mode partial --auto-resolve

# 详细输出
python scripts/merge_skills.py --skill1 latex-skill/ --skill2 plot-skill/ --output merged/ --verbose
```

**输出示例 / Sample Output:**

```
======================================================================
MergeSkill v2.8.1 - Skill Merger
======================================================================
[M1001] Parsing Skill A: latex-skill/
  ├── SKILL.md: ✓
  ├── Scripts: 8 files
  └── F-codes: 42

[M1001] Parsing Skill B: plot-skill/
  ├── SKILL.md: ✓
  ├── Scripts: 5 files
  └── F-codes: 28

[M1003] Source validation: OK ✓

[M2001] Merging main steps... [FULL MODE]
  ├── Skill A: 15 steps (42 F-codes)
  ├── Skill B: 10 steps (28 F-codes)
  ├── Overlap: 3 steps (auto-resolved)
  └── Merged: 22 steps (55 F-codes) ✓

[M2003] Renumbering F-codes...
  └── Done: 55 F-codes ✓

[M2002] Merging sub-steps...
  └── Done: 12 sub-steps merged ✓

[Complete] Merged skill saved to: merged/  [M1001-M2003 ✓]
======================================================================
```

### preview_merge.py — 实时预览

```bash
python scripts/preview_merge.py --skill1 PATH --skill2 PATH
```

**输出示例 / Sample Output:**

```
======================================================================
MergeSkill v2.8.1 - Merge Preview
======================================================================
┌─────────────────────────────────────────────────────────┐
│  Skill A (latex-skill)         │  Skill B (plot-skill)  │
│  ├── SKILL.md: 15 steps        │  ├── SKILL.md: 10 steps│
│  ├── scripts/main.py          │  ├── scripts/main.py   │
│  └── scripts/validate.py      │  └── scripts/plot.py   │
├─────────────────────────────────────────────────────────┤
│  Merged Result Preview                                  │
│  ├── SKILL.md: 22 steps (+7) ⚠️ Conflict in Step 3     │
│  ├── scripts/main.py: merged (+12/-5 lines) ✓          │
│  ├── scripts/validate.py: from A only ✓                │
│  └── scripts/plot.py: from B only ✓                    │
└─────────────────────────────────────────────────────────┘
[Preview] Done. Open Web GUI for detailed view.
======================================================================
```

### visualize_diff.py — 差异可视化

```bash
python scripts/visualize_diff.py --old PATH --new PATH [--output PATH] [--format html|text]
```

| 选项 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--old` | Required | - | 旧版本路径 |
| `--new` | Required | - | 新版本路径 |
| `--output` | Optional | `diff.html` | 输出文件 |
| `--format` | `html\|text` | `html` | 输出格式 |

---

<a id="collaboration"></a>
## 👥 多用户协作 / Collaboration

### 启动服务器 / Start Server

```bash
python scripts/collaboration_server.py --port 8765
```

### 连接服务器 / Connect

1. 打开 Web GUI → 点击 **"Collaborate"** 选项卡
2. 输入服务器地址: `ws://localhost:8765`
3. 输入用户名
4. 点击 **"Connect"**

### 协作功能 / Features

| 功能 | 说明 |
|------|------|
| 👤 用户注册 | 每个用户有唯一身份 |
| 🔗 会话管理 | 创建/加入/离开协作会话 |
| 🔄 操作同步 | 实时同步所有用户的更改 |
| 🔒 锁机制 | 防止多人同时编辑同一区域 |
| 💬 内置聊天 | 团队沟通 |
| 📋 操作历史 | 查看所有用户的操作记录 |

### 服务器配置 / Server Config

```python
# collaboration_server.py 配置
{
    "port": 8765,           # WebSocket 端口
    "max_users": 10,        # 最大用户数
    "session_timeout": 3600 # 会话超时（秒）
}
```

---

<a id="git-integration"></a>
## 📝 Git 集成 / Git Integration

```bash
# 初始化仓库
python scripts/git_integration.py init --path merged-skill/

# 提交
python scripts/git_integration.py commit --path merged-skill/ --message "合并v1和v2"

# 查看历史
python scripts/git_integration.py log --path merged-skill/

# 差异对比
python scripts/git_integration.py diff --path merged-skill/ --from v1 --to v2

# 回滚
python scripts/git_integration.py checkout --path merged-skill/ --version v1

# 导出
python scripts/git_integration.py export --path merged-skill/ --output merge-result.zip
```

### GitHub/GitLab 集成 / Provider Integration

```bash
python scripts/git_provider_integration.py [OPTIONS]

Options:
  --token TOKEN        GitHub/GitLab token
  --provider [github|gitlab]  Git provider
  --action [login|repos|push|pr|issues]  Action to perform
```

**示例 / Examples:**
```bash
# OAuth 登录
python scripts/git_provider_integration.py --token ghp_xxx --provider github --action login

# 查看仓库
python scripts/git_provider_integration.py --token ghp_xxx --provider github --action repos

# 创建 PR
python scripts/git_provider_integration.py --token ghp_xxx --provider github --action pr --repo SkillMerger --title "Merge feature-x"
```

---

<a id="ml-resolver"></a>
## 🤖 ML 冲突解决 / ML Resolver

### 冲突类型 / Conflict Types

| 类型 | 代码 | 描述 | 自动解决 | 置信度 |
|------|------|------|----------|--------|
| 重复源文件 | `DUPLICATE_SOURCE` | 两个技能存在相同文件 | ✅ | 95%+ |
| 相似F编号 | `SIMILAR_FCODE` | 功能编号与描述相似 | ✅ | 85%+ |
| 顺序依赖 | `ORDER_DEPENDENCY` | 步骤存在执行顺序依赖 | ⚠️ | 70%+ |
| 功能重叠 | `FUNCTION_OVERLAP` | 功能描述高度重叠 | ⚠️ | 65%+ |
| 命名冲突 | `NAMING_CONFLICT` | 同名但内容不同 | ❌ | 50% |

### 使用 / Usage

```bash
# 训练模型
python scripts/ml_conflict_resolver.py train --data training.json --epochs 50

# 分析合并
python scripts/ml_conflict_resolver.py analyze --skill1 skill-a/ --skill2 skill-b/

# 解决冲突
python scripts/ml_conflict_resolver.py resolve --conflict conflict.json

# 查看学习历史
python scripts/ml_conflict_resolver.py history

# 查看统计
python scripts/ml_conflict_resolver.py stats
```

**分析输出示例 / Analysis Output:**

```
[M7001] Analysing conflicts between latex-skill and plot-skill
  ├── DUPLICATE_SOURCE found: 2 conflicts → auto-resolved ✓
  │   ├── scripts/main.py (confidence: 0.97)
  │   └── SKILL.md (confidence: 0.95)
  │
  ├── SIMILAR_FCODE found: 1 conflict → auto-resolved ✓
  │   └── F3001: Generate figure (confidence: 0.88)
  │
  ├── ORDER_DEPENDENCY found: 1 conflict → requires review ⚠️
  │   └── Step 3 → Step 4 (confidence: 0.72)
  │
  ├── FUNCTION_OVERLAP found: 0 conflicts ✓
  │
  └── NAMING_CONFLICT found: 0 conflicts ✓

[Summary] Total: 4 | Auto-resolved: 3 | Needs review: 1
```

---

<a id="dl-predictor"></a>
## 🧠 深度学习冲突预测 / DL Predictor

### 模型架构 / Model Architecture

```
Input (feature vector: 64 dims)
  ↓
Dense(64 → 128) + ReLU + Dropout(0.3)
  ↓
Dense(128 → 64) + ReLU + Dropout(0.2)
  ↓
Dense(64 → 5) + Sigmoid
  ↓
Output (5 conflict probabilities)
```

### 特征向量 / Feature Vector

| 索引 | 特征 | 说明 |
|------|------|------|
| 0-9 | 技能结构特征 | 步骤数、脚本数、文件数等 |
| 10-19 | 功能编号特征 | F编号分布、密度 |
| 20-34 | 路径相似度 | 文件路径相似度矩阵 |
| 35-44 | 文本特征 | SKILL.md TF-IDF |
| 45-53 | 历史特征 | 历史冲突模式 |
| 54-63 | 元特征 | 版本、大小、更新时间 |

### 使用 / Usage

```bash
# 训练模型
python scripts/dl_conflict_predictor.py train \
  --data training_data.json \
  --epochs 100 \
  --learning-rate 0.001

# 预测冲突
python scripts/dl_conflict_predictor.py predict \
  --skill1 skill-a/ \
  --skill2 skill-b/

# 批量预测
python scripts/dl_conflict_predictor.py batch \
  --skills skills_list.json \
  --output predictions.csv
```

**预测输出示例 / Prediction Output:**

```
[M8002] DL Conflict Prediction
  ├── ⚠️ DUPLICATE_SOURCE: 87.3%  ← likelihood
  ├── ⚠️ SIMILAR_FCODE:    72.1%
  ├── ✅ ORDER_DEPENDENCY: 23.5%
  ├── ✅ FUNCTION_OVERLAP: 15.8%
  └── ✅ NAMING_CONFLICT:   8.2%
  
  → Recommended: Auto-resolve DUPLICATE_SOURCE + SIMILAR_FCODE
```

---

<a id="architecture"></a>
## 🏗️ 架构与设计 / Architecture

### 目录结构 / Directory Structure

```
MergeSkill20260615v2.8.0.4/
│
├── web/
│   └── skill_merger_gui.html     # 🌐 双语调Web界面 (67KB)
│
├── scripts/
│   ├── merge_skills.py           # 🔀 核心合并引擎 (M1000-M2000)
│   ├── preview_merge.py          # 👁️ 实时预览GUI (M3000)
│   ├── visualize_diff.py         # 📊 差异可视化 (M4000)
│   ├── collaboration_server.py   # 🤝 多用户协作 (M5000)
│   ├── git_integration.py        # 📝 Git版本控制 (M6000)
│   ├── git_provider_integration.py # 🐙 GitHub/GitLab集成 (M9000)
│   ├── ml_conflict_resolver.py   # 🤖 ML冲突解决 (M7000)
│   ├── dl_conflict_predictor.py  # 🧠 DL冲突预测 (M8000)
│   └── ...                       # 其他辅助工具
│
├── tests/
│   └── test_merge_skill.py       # 🧪 16个单元测试
│
├── SKILL.md                      # 📖 本文档
├── README.md                     # 📘 用户指南
└── package.json                  # 📦 npm配置
```

### 模块依赖 / Module Dependencies

```
Web GUI (skill_merger_gui.html)
  ├── 调用 → collaboration_server.py (WebSocket)
  └── 调用 → merge_skills.py (结果)

merge_skills.py
  ├── 依赖 → ml_conflict_resolver.py (冲突分析)
  └── 依赖 → git_integration.py (版本控制)

preview_merge.py
  └── 依赖 → merge_skills.py (合并引擎)

visualize_diff.py
  └── 独立工具

collaboration_server.py
  ├── 依赖 → git_integration.py (保存)
  └── 依赖 → git_provider_integration.py (推送)

dl_conflict_predictor.py
  └── 依赖 → PyTorch (模型)
```

### 数据流 / Data Flow

```
[Skill A Directory] ─┐
                     ├─→ [Core Parser] → [ML Analyzer] → [Merge Engine] → [Preview] → [Save]
[Skill B Directory] ─┘                                           ↕
                                                          [Git Integration]
                                                              ↕
                                                          [Web GUI / WebSocket]
```

---

<a id="testing"></a>
## 🧪 测试 / Testing

```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/test_merge_skill.py::test_merge_basic -v

# 测试合并引擎
python -m pytest tests/test_merge_skill.py -k "merge" -v
```

### 测试用例 / Test Cases

| 测试 | 说明 | 状态 |
|------|------|------|
| `test_merge_basic` | 基础合并 | ✅ |
| `test_merge_with_conflict` | 冲突合并 | ✅ |
| `test_merge_partial` | 部分合并 | ✅ |
| `test_merge_auto_resolve` | 自动解决冲突 | ✅ |
| `test_fcode_renumbering` | 功能编号重排 | ✅ |
| `test_missing_skill` | 缺失技能 | ✅ |
| `test_empty_directory` | 空目录 | ✅ |
| `test_invalid_path` | 无效路径 | ✅ |
| `test_duplicate_files` | 重复文件 | ✅ |
| `test_no_overlap` | 无重叠 | ✅ |
| `test_complex_merge` | 复杂合并 | ✅ |
| `test_partial_merge` | 部分合并 | ✅ |
| `test_force_merge` | 强制合并 | ✅ |
| `test_conflict_detection` | 冲突检测 | ✅ |
| `test_fcode_reindex` | 功能编号重索引 | ✅ |
| `test_mixed_case` | 混合场景 | ✅ |

---

<a id="troubleshooting"></a>
## 🔍 故障排除 / Troubleshooting

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| Web GUI 乱码 | 编码问题 | 使用 UTF-8 编码，点击语言切换按钮 |
| Web GUI 空白 | 直接打开文件受限 | 使用 `npx serve web/` |
| 合并无冲突检测 | 缺少 SKILL.md 结构 | 确保技能目录有标准 SKILL.md |
| ML 解决器不工作 | 缺少训练数据 | 运行 `python scripts/ml_conflict_resolver.py train` |
| DL 预测失败 | PyTorch 未安装 | `pip install torch` |
| Git 操作失败 | Git 未安装 | `winget install Git.Git` |
| 协作服务器连接失败 | 端口被占用 | `--port` 指定其他端口 |
| npm 安装 401 | 缺少认证 | 配置 `.npmrc` 中的 Token |

### 日志排查 / Log Check

```bash
# 详细输出
python scripts/merge_skills.py --skill1 a/ --skill2 b/ --output out/ --verbose

# Python 调试
python -m pdb scripts/merge_skills.py --skill1 a/ --skill2 b/ --output out/
```

---

<a id="version-history"></a>
## 📋 版本历史 / Version History

| 版本 | 日期 | 更新说明 |
|------|------|----------|
| **v2.8.1** | 2026-06-29 | 📚 更新 README 双语用户指南 |
| **v2.8.0** | 2026-06-27 | 🌐 Web GUI 重写 + 双语系统 + Git/GitLab集成 + DL预测 |
| **v2.7.0** | 2026-06-27 | 🌐 Web GUI + Git集成 + ML冲突解决 + 协作服务器 |
| **v2.6.0** | 2026-06-26 | 🔀 合并工作流 + 预览GUI + 差异可视化 |
| **v2.5.0** | 2026-06-25 | 🔢 功能编号系统 |
| **v2.0.0** | 2026-06-15 | 🏗️ 初始版本 |

---

## 📄 License

MIT License - 详见 LICENSE 文件

## 🙏 致谢 / Acknowledgments

Built with ❤️ by LeoYiChen

---

<p align="center">
  <a href="https://github.com/LeoYiChen/SkillMerger">GitHub</a> •
  <a href="https://github.com/LeoYiChen/SkillMerger/pkgs/npm/merge-skill">npm</a> •
  <a href="https://github.com/LeoYiChen/SkillMerger/issues">Issues</a>
</p>
