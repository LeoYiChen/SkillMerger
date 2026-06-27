# LaTeX MATLAB Figure Placeholder Skill

**Version:** 2.5.0.1  
**Updated:** 2026-06-27  
**Author:** WorkBuddy AI Assistant
**Merged from:** v2.2.4.0 + v2.5.0.0

---

## 功能编号总览 / Function Code Registry

> 每个功能都有唯一编号：`F[Step][Group][Number]`
> 每个 Python 方法输出其对应的功能编号，便于追踪和问题诊断�?
| 功能编号 | 功能名称 | 所属步�?| Python 方法 | 说明 |
|---------|---------|---------|------------|------|
| **F1001** | 读取 LaTeX 文件 | Step 1 | `read_file()` | 自动检测编�?(UTF-8/Latin-1/CP1252) |
| **F1002** | 修复编码乱码 | Step 1.5 | `fix_encoding()` | 修复 18 �?GB2312/GBK 双编码问�?|
| **F2001** | 提取章节目录标签 | Step 2 | `extract_chapter_label()` | �?`\chapter{}` �?`\label{}` 提取 |
| **F2002** | 提取 MATLAB 代码�?| Step 2 | `extract_matlab_listings()` | 提取所�?`lstlisting` 代码 |
| **F2003** | 标准�?lstlisting 标签 | Step 2 | (集成�?F2002) | 统一�?`chapter_XXX` 前缀格式 |
| **F2004** | 预验证源文件 | Step 2 | (集成�?F2002) | 检�?lstlisting 格式和完整�?|
| **F3001** | 创建/检查输出文件夹 | Step 2.5 | `create_folders()` | 创建 `figsXXX/` �?`mfilesXXX/` |
| **F3002** | 预检查已有文�?| Step 2.5 | `create_folders()` | 检查已�?figure/mfile 是否跳过 |
| **F3003** | 生成 figure 文件�?| Step 3 | `generate_figure_name()` | 生成 `figC0307_01_label` 格式名称 |
| **F3004** | 执行 MATLAB 生成图片 | Step 3 | `run_matlab_and_generate_figures()` | 运行 MATLAB 输出 PNG/JPG/EPS/FIG |
| **F3005** | MATLAB 内存清理 | Step 3 | (集成�?F3004) | `clear all; close all; home;` |
| **F3006** | 自动修复 MATLAB 错误 | Step 3 | `fix_matlab_errors()` | 4 大类错误的自动修�?|
| **F3007** | 插入 figure 占位�?| Step 3 | `add_figure_placeholder()` | �?`\begin{figure}` 插入 LaTeX |
| **F4001** | 写入更新后的 LaTeX 文件 | Step 4 | `write_file()` | 保存修改后的 .tex 文件 |
| **F5001** | 扫描 NotebookLM 提示�?| Step 5 | `generate_diagrams()` | 检�?3 种格式的图描述提示词 |
| **F5002** | 生成 TikZ 图占位符 | Step 5 | `generate_diagrams()` | 生成 LaTeX TikZ 占位符代�?|
| **F6001** | 路径管理�?| 全局 | `PathManager` �?| 管理所有路径和命名规范 |
| **F6002** | 状态文件管理器 | 全局 | `StatusManager` �?| 保存每步状态到 `.md` 文件 |
| **F6003** | 全局配置 | 全局 | `Config` �?| 存储图片格式和模�?|
| **F7001** | 快速修�?MATLAB 语法 | 独立工具 | `quick_fix_matlab.py` | 无需 MATLAB 离线修复语法 |
| **F7002** | 手动修复 MATLAB 代码 | 独立工具 | `fix_matlab_listings.py` | 交互式手动修复工�?|
| **F7003** | 标签标准化工�?| 独立工具 | `standardize_labels.py` | 批量标准�?lstlisting 标签 |
| **F7004** | 源文件预验证工具 | 独立工具 | `pre_validate_source.py` | 验证源文件完整性和格式 |

---

## Overview

本技能自动处理包�?MATLAB 代码�?LaTeX 文件，从 `lstlisting` 环境中提�?MATLAB 代码，运�?MATLAB 生成高质量图片（PNG/JPG/EPS/FIG�?00 DPI），并将 `\begin{figure}` 环境插入 LaTeX 文档�?
**核心能力�?*
- 自动提取并运�?LaTeX 中的 MATLAB 代码
- 生成多格式、高分辨率图片（600 DPI�?- 智能错误自动修复�? 大类�? 次重试）
- 处理编码乱码问题�?8 �?GB2312/GBK 模式�?- 标签和命名规范化
- NotebookLM 提示�?�?TikZ 图占位符

---

## 快速开�?/ Quick Start

### 前置条件

- **Python 3.7+**（标准库，无需额外依赖�?- **MATLAB R2018b+**（用于图片生成）
- **LaTeX 发行�?*（TeX Live、MiKTeX 等）

### 基本用法

```bash
# 进入技能目�?cd "D:\Working\Skills\Book Chapters\Latex-add-codes-figures-MATLAB20260610v2.4.0.0"

# 首次建议使用 --dry-run 预览
python scripts/add_figure_placeholders_v3.py "yourfile.tex" --dry-run

# 实际运行（生成图片）
python scripts/add_figure_placeholders_v3.py "yourfile.tex"

# 仅添加占位符（跳�?MATLAB 执行�?python scripts/add_figure_placeholders_v3.py "yourfile.tex" --skip-matlab

# 指定 MATLAB 路径
python scripts/add_figure_placeholders_v3.py "yourfile.tex" --matlab-path "C:\Program Files\MATLAB\R2023a\bin\matlab.exe"
```

---

## 功能详解 / Feature Reference

### F1000 �?文件 I/O 与编码处�?
#### F1001: 读取 LaTeX 文件
- **方法:** `read_file()`
- **步骤:** Step 1
- **说明:** 自动检测文件编码，依次尝试 UTF-8、Latin-1、CP1252、ISO-8859-1
- **输出:** `  [Info] File read with utf-8 encoding`

#### F1002: 修复编码乱码
- **方法:** `fix_encoding()`
- **步骤:** Step 1.5
- **说明:** 修复 18 �?GB2312/GBK 双编码错误，包括�?  - 破折�?(�?、引�?('/"/")、度�?(°)
  - 希腊字母 α, β, γ, δ, λ, μ, π, σ, θ, φ
  - 省略�?(±)、根�?(�?
- **输出:** `  [Info] Encoding fixes applied: 107`

---

### F2000 �?MATLAB 代码块提取与标签管理

#### F2001: 提取章节目录标签
- **方法:** `extract_chapter_label()`
- **步骤:** Step 2
- **说明:** �?`\chapter{}` 后的第一�?`\label{}` 提取标签
- **输出:** `  [Info] Found chapter label: chapter_C0307`

#### F2002: 提取 MATLAB 代码�?- **方法:** `extract_matlab_listings()`
- **步骤:** Step 2
- **说明:** 提取所�?`lstlisting` 中的 MATLAB 代码，同时完�?F2003 �?F2004
- **输出:** `  [Info] Found 124 MATLAB listing(s)`

#### F2003: 标准�?lstlisting 标签
- **说明:** �?lstlisting �?label 统一�?`chapter_XXX` 前缀格式
- **示例:** `lstlisting` label `lst_example_01` �?`chapter_AIEFA_example_01`

#### F2004: 预验证源文件
- **说明:** 检�?lstlisting 格式完整性、编码是否正�?- **功能:** �?F2002 集成，无需独立运行

---

### F3000 �?文件夹管理与图片生成

#### F3001: 创建/检查输出文件夹
- **方法:** `create_folders()`
- **步骤:** Step 2.5
- **说明:** 检查并创建 `figsC0307Economics/` �?`mfilesC0307Economics/`
- **输出:** `  [Info] Creating figs folder: figsC0307Economics`

#### F3002: 预检查已有文�?- **方法:** `create_folders()` �?- **步骤:** Step 2.5
- **说明:** 检查已有图片文件和 .m 脚本，跳过已存在的文�?- **输出:** `  [Info] All figure files already exist, skipping MATLAB execution`

#### F3003: 生成 figure 文件�?- **方法:** `generate_figure_name()`
- **步骤:** Step 3
- **格式:** `fig{章节代码}_{序号}_{标签清理名}`
- **示例:** `figC0307_01_chapter_AIEFA_MATLABexample_02`

#### F3004: 执行 MATLAB 生成图片
- **方法:** `run_matlab_and_generate_figures()`
- **步骤:** Step 3
- **说明:** 运行 MATLAB，生�?4 种格式图片（PNG/JPG/EPS/FIG），均为 600 DPI
- **输出:** `[Step 3.figC0307_01] Starting: Generate figures for figC0307_01...`
- **功能编号输出:** `  [F3004] Running MATLAB with memory cleanup...`

#### F3005: MATLAB 内存清理
- **说明:** 每次运行前执�?`clear all; close all; home;` 防止内存溢出
- **集成:** 自动嵌入�?F3004 �?MATLAB 脚本�?
#### F3006: 自动修复 MATLAB 错误
- **方法:** `fix_matlab_errors()`
- **步骤:** Step 3（自动触发，重试时调用）
- **4 大类错误自动修复�?*

| 类别 | 检测关键词 | 修复策略 |
|-----|---------|---------|
| **Category 1** 缺失数据文件 | file not found / cannot open | 生成合成数据 (.mat/.csv) |
| **Category 2** 未定义变�?| undefined variable / unrecognized function | 初始化为 `[]` 并加 TODO 注释 |
| **Category 3** 脚本中定义函�?| function definition in script | 移动函数到脚本末尾（R2016b+�?|
| **Category 4** 其他常见错误 | missing end / concatenation / operator | �?end 语句、`+` �?`strcat()` |

- **重试逻辑:** 每次失败自动修复，最�?3 次重�?- **输出:** `  [Auto-fix] Applied 2 fix(es):`

#### F3007: 插入 figure 占位�?- **方法:** `add_figure_placeholder()`
- **步骤:** Step 3
- **说明:** �?`\begin{figure}[htbp]` + `\includegraphics` + `\caption` + `\end{figure}` 插入 `\end{lstlisting}` 之后

---

### F4000 �?输出文件写入

#### F4001: 写入更新后的 LaTeX 文件
- **方法:** `write_file()`
- **步骤:** Step 4
- **说明:** 将所有修改后的内容写回原 .tex 文件（UTF-8 编码�?- **输出:** `  [✓] File updated: EconomicsFinancial20220216.tex`

---

### F5000 �?图表占位符生�?
#### F5001: 扫描 NotebookLM 提示�?- **方法:** `generate_diagrams()`
- **步骤:** Step 5
- **支持 3 种提示词格式�?*

```latex
% 格式 1：NotebookLM 显式提示
\textbf{NotebookLM.} Create a white background system architecture diagram...

% 格式 2：NotebookLM 注释
% NotebookLM: Create a workflow diagram showing...

% 格式 3：简写注�?% Diagram: Data flow for portfolio optimization
```

#### F5002: 生成 TikZ 图占位符
- **方法:** `generate_diagrams()`
- **步骤:** Step 5
- **说明:** 为每个提示词生成完整�?LaTeX TikZ 图占位符
- **命名:** `diagram_{章节代码}_{序号}`，如 `diagram_C0307_01`
- **输出:** `  [✓] Generated diagram placeholder: diagram_C0307_01`

---

### F6000 �?核心工具�?
#### F6001: 路径管理�?(PathManager)
- **职责:** 管理所有文件路径、章节代码提取、相对路径计�?- **关键方法:** `_get_relative_path()` �?计算 LaTeX `\includegraphics` 相对路径
- **输出:** `  [Info] Relative path: 03-tex/P03/P0302main/C0307Economics/figsC0307Economics`

#### F6002: 状态文件管理器 (StatusManager)
- **职责:** 每步操作后保存状态到 `.md` 文件
- **生成文件:** `Step01_status.md` ~ `Step05_status.md`
- **输出:** `  [Status] Saved to Step02.5_status.md`

#### F6003: 全局配置 (Config)
- **内容:** 图片格式列表 (`PNG/JPG/EPS/FIG`)、LaTeX figure 模板
- **模板变量:** `{fig_path}`, `{caption}`, `{label}`

---

### F7000 �?独立工具脚本

#### F7001: 快速修�?MATLAB 语法
```bash
python scripts/quick_fix_matlab.py "chapter.tex" --dry-run  # 预览
python scripts/quick_fix_matlab.py "chapter.tex"            # 实际修复
```
**功能:** 修复未匹配引号、缺�?`end` 语句、`+` 字符串拼接问题，无需 MATLAB，完全离�?
#### F7002: 手动修复 MATLAB 代码
```bash
python scripts/fix_matlab_listings.py "chapter.tex" --dry-run  # 预览
python scripts/fix_matlab_listings.py "chapter.tex" --force    # 强制修复
```
**功能:** 交互式手动修复工具，�?listing 修复

#### F7003: 标签标准化工�?```bash
python scripts/standardize_labels.py "chapter.tex"
```
**功能:** 批量�?lstlisting �?label 标准化为 `chapter_XXX` 前缀

#### F7004: 源文件预验证工具
```bash
python scripts/pre_validate_source.py "chapter.tex"
```
**功能:** 验证源文件完整性、lstlisting 格式、编�?
---

## 完整工作�?/ Complete Workflow

```
[Step 1]   F1001  读取 LaTeX 文件（自动检测编码）
  �?[Step 1.5] F1002  修复编码乱码�?8 �?GB2312/GBK 模式�?  �?[Step 2]   F2001  提取章节目录标签
            F2002  提取所�?MATLAB 代码�?            F2003  标准�?lstlisting 标签
            F2004  预验证源文件完整�?  �?[Step 2.5] F3001  创建/检查输出文件夹
            F3002  预检查已有图片和脚本
  �?[Step 3]   F3003  生成 figure 文件�?            F3004  执行 MATLAB 生成图片�? 格式 × 600 DPI�?            F3005  MATLAB 内存清理
            F3006  自动修复错误�? 大类�? 次重试）
            F3007  插入 figure 占位�?  �?[Step 4]   F4001  写入更新后的 LaTeX 文件
  �?[Step 5]   F5001  扫描 NotebookLM 提示�?            F5002  生成 TikZ 图占位符
  �?[Complete] All Steps Done!
```

---

## 预期输出示例 / Expected Output

```
======================================================================
LaTeX Figure Placeholder Generator (Updated)
Version: 2.5.0.0
======================================================================
  [Info] Chapter code: C0307
  [Info] Chapter name: Economics
  [Info] Figs folder: figsC0307Economics
  [Info] MFiles folder: mfilesC0307Economics
  [Info] Relative path: 03-tex/P03/P0302main/C0307Economics/figsC0307Economics
======================================================================

[Step 1] Starting: Read LaTeX file...  [F1001]
  [Info] File read with utf-8 encoding
  [✓] File read successfully (1441735 characters)
[Step 1] Done!  [F1001 ✓]

[Step 1.5] Starting: Fix encoding issues...  [F1002]
  [Info] Encoding fixes applied: 107
[Step 1.5] Done!  [F1002 ✓]

[Step 2] Starting: Extract chapter label and MATLAB listings...  [F2001-F2004]
  [Info] Found chapter label: chapter_AIEFA
  [Info] Found 124 MATLAB listing(s)
[Step 2] Done!  [F2002 ✓]

[Step 2.5] Checking folders...  [F3001-F3002]
  [Info] Figs folder already exists
  [Info] MFiles folder already exists
[Step 2.5] Done!  [F3001 ✓]

[Step 3] Starting: Process each listing (with auto-fix on failure)...  [F3003-F3007]
  [1/124] [Step 3.figC0307_01] Starting: Processing listing 1...  [F3003]
    [F3004] Running MATLAB with memory cleanup...  [F3005]
    [✓] [Step 3.figC0307_01] Done: MATLAB ran successfully (attempt 1)
    [Info] Generated figure files:
      �?figsC0307Economics/figC0307_01.png
      �?figsC0307Economics/figC0307_01.jpg
      �?figsC0307Economics/figC0307_01.eps
      �?figsC0307Economics/figC0307_01.fig
    [F3007] Inserting figure placeholder...  [F3007 ✓]

[Step 3] Done!  [F3003-F3007 ✓]
  [Stats] Successful: 124
  [Stats] Failed: 0

[Step 4] Starting: Write output file...  [F4001]
  [✓] File updated: EconomicsFinancial20220216.tex
[Step 4] Done!  [F4001 ✓]

[Step 5] Starting: Generate diagram placeholders...  [F5001-F5002]
  [Info] Found 2 diagram prompt(s):
  [✓] Generated diagram placeholder: diagram_C0307_01
  [✓] Generated diagram placeholder: diagram_C0307_02
[Step 5] Done!  [F5001-F5002 ✓]

======================================================================
[Complete] All Steps Done!  [F1001-F5002 ✓]
======================================================================
```

---

## 错误自动修复详情 / Auto-Fix Details

### Category 1: 缺失数据文件
**检�?** `file not found`, `cannot open`, `no such file`  
**修复:** 生成合成数据，自动保存到 `.mat` / `.csv` 文件  
**示例:**
```matlab
% Auto-fix: Generate synthetic data for data.mat
if ~exist('data.mat', 'file')
    rng(42);  % Reproducible results
    synth_X = randn(100, 10);
    synth_y = randn(100, 1);
    save('data.mat', 'synth_X', 'synth_y');
end
load('data.mat');
```

### Category 2: 未定义变�?**检�?** `undefined variable`, `unrecognized function`  
**修复:** 初始化变量为 `[]`，添�?TODO 注释  
**示例:**
```matlab
% Auto-fix: Initialize undefined variable 'data'
if ~exist('data', 'var')
    data = [];  % TODO: Initialize with appropriate value
end
```

### Category 3: 脚本中定义函�?**检�?** `function definition in script`  
**修复:** 移动函数到脚本末尾（MATLAB R2016b+ 支持�? 
**示例:**
```matlab
% Main script code
x = 1:10;
y = myFunc(x);
plot(x, y);

%%%%% ... Local Functions (Auto-fix) ... %%%%%
function result = myFunc(x)
    result = x.^2;
end
```

### Category 4: 其他常见错误
**检�?** `missing end`, `concatenation`, `operator`  
**修复:** �?end 语句、`+` �?`strcat()`、添加清理语�?
---

## 文件结构 / File Structure

```
Latex-add-codes-figures-MATLAB20260610v2.4.0.0/
├── SKILL.md                               # 本文档（含完整功能编号）
├── UPDATE_SUMMARY_v2.5.0.0.md             # 本次更新说明
├── requirements.txt                       # Python 依赖（标准库，无需安装�?├── scripts/
�?  ├── add_figure_placeholders_v3.py     # 主脚本（v2.5.0.0, �?F 代码输出�?�?  ├── add_figure_placeholders_v2.py     # 上一版本
�?  ├── add_figure_placeholders.py          # 原始版本
�?  ├── standardize_labels.py               # F7003: 标签标准化工�?�?  ├── fix_matlab_listings.py              # F7002: 手动修复工具
�?  ├── pre_validate_source.py              # F7004: 源文件预验证
�?  └── quick_fix_matlab.py                 # F7001: 快速语法修�?└── examples/
    ├── input.tex                         # 示例输入文件
    ├── figsinput/                        # 示例图片输出目录
    └── Step02.5_status.md               # Step 2.5 状态示�?```

---

## 最佳实�?/ Best Practices

1. **始终先用 `--dry-run` 预览** �?不修改文件，提前发现问题
2. **查看状态文�?* �?`Step02.5_status.md` 了解已有文件，`Step03_status.md` 了解错误详情
3. **保留备份** �?建议使用 git 版本控制
4. **检查生成的 MATLAB 脚本** �?�?`mfilesC0307/` 目录查看自动生成�?.m 文件
5. **查看生成的图�?* �?�?`figsC0307/` 目录确认图片质量
6. **使用 F 代码追踪** �?输出信息中的 `[Fxxxx]` 代码便于快速定位问�?
---

## 故障排除 / Troubleshooting

| 问题 | 解决方案 |
|-----|---------|
| MATLAB 未找�?| 使用 `--matlab-path` 指定完整路径 |
| 图片生成失败 | 检�?`Step03_status.md` 中的 F3006 自动修复记录 |
| 编码乱码 | F1002 自动处理 18 种模式；或手动用 `iconv` 转换 |
| 文件已存�?| F3002 自动跳过，无需担心重复 |
| 函数定义错误 | F3006 Category 3 自动移动函数到脚本末�?|
| 缺失数据文件 | F3006 Category 1 自动生成合成数据 |

---

## 版本历史 / Version History

### v2.5.0.0 (2026-06-25)
- �?**功能编号系统** �?所有功能增�?Fxxxx 代码标识
- �?SKILL.md 全面重构 �?按功能编号组织文�?- �?主脚本输�?F 代码 �?运行时显示每步对应的功能编号

### v2.4.0.0 (2026-06-12)
- �?F5001-F5002: Step 5 NotebookLM 图表生成
- �?F3006: MATLAB 错误自动修复�? 大类�? 次重试）
- �?所�?12 项计划更新全部完�?
### v2.3.0.0 (2026-06-12)
- �?F2001-F2004: 标签提取与标准化
- �?F1002: 编码修复�?8 �?GB2312/GBK 模式�?- �?F3001-F3002: 文件夹检�?- �?F3004: 600 DPI 高清图片质量
- �?F3005: MATLAB 内存清理

### v2.2.0.x (2026-06-10~11)
- 初始版本 + 自动错误修复

---

## License

MIT License - Free to use and modify

