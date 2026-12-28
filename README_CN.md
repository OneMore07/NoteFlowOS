# NoteFlowOS

给 Obsidian 和 AI 编程助手用的轻量知识库骨架，附带常用技能与校验脚本。

[![Obsidian](https://img.shields.io/badge/Obsidian-1.4%2B-7c3aed.svg)](https://obsidian.md/)
[![Python](https://img.shields.io/badge/Python-仅标准库-16a34a.svg)](./99_System/scripts/)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b.svg)](./LICENSE)

[English](./README.md) | **简体中文**

---

## 为什么做这套结构

把 AI 助手接进 Obsidian 之后，记笔记变快了，但仓库往往过两三个月就开始变乱。网页剪藏和项目草稿混在长期笔记里，再掺进各种数据文件；复杂的标签规则没人坚持填，改个文件夹名字就留下一堆死链。

NoteFlowOS 尽量把规则减到最少，只留人跟 AI 都能长期照做的几条约定：

- **按来源直接放，不搞收件箱队列。** 外部原文放 `40_Sources/`，正在做的项目放 `20_Projects/`，能反复查阅的长期知识放 `30_Wiki/`。`00_Inbox/` 只当临时草稿抽屉，不要求手动改状态，也不催你清理。
- **外部原件只增不改。** 存进 `40_Sources/` 的文章、PDF 转换稿和转写记录保持原样。你自己的分析写在 `20_Projects/` 或 `30_Wiki/` 里，用双链引用原件即可。
- **项目靠主页推进，周记想写再写。** 每个项目建一个文件夹和一份主页，顶部写几行当前进展和下一步。表格和脚本这类杂文件扔进项目里的 `files/`，不跟正文混在一起。`10_Journal/` 默认留空，习惯写周记再用。
- **元数据从简，模板不依赖第三方插件。** 只保留 6 种常用类型（`project` / `source` / `article` / `concept` / `inbox` / `system`）和 2 个必填字段（`type` 和 `created`）。模板全部使用 Obsidian 自带的 `{{date:YYYY-MM-DD}}`。
- **格式和死链交给脚本查。** 自带一个不装第三方包的 Python 脚本（`check_vault.py`），几百毫秒就能查出 YAML 格式错、死链和未替换的日期占位符，也能拦住对 `40_Sources/` 原件的误改。

---

## 目录结构

```text
NoteFlowOS/
├── AGENTS.md                 # 给所有 AI 助手共用的唯一入口说明
├── .agents/skills/           # 指向 99_System/skills/ 的相对软链
├── 00_Inbox/                 # 临时暂存抽屉（不设状态流转）
├── 10_Journal/               # 可选周记或日记，不用就空着
├── 20_Projects/              # 正在推进的项目（一项目一目录一主页）
│   ├── 00_Index.md           # 只记项目列表，不列子文件
│   └── <项目名>/files/       # 杂文件与脚本，自动跳过笔记校验
├── 30_Wiki/                  # 长期可复用的知识
│   ├── 00_Index.md
│   ├── Articles/             # 专题长文（末尾附 ## Sources 或 ## 来源）
│   └── Concepts/             # 短小的原子概念卡片
├── 40_Sources/               # 外部原文与参考资料（只增不改）
│   └── 00_Index.md           # 只记一级主题目录
├── assets/                   # 笔记引用的图片和附件
└── 99_System/
    ├── schema.md             # 完整的目录、字段和链接约定
    ├── templates/            # 5 份通用 Obsidian 模板
    ├── scripts/              # check_vault.py 和 sync_skills.py（仅用 Python 3 标准库）
    └── skills/               # 11 个常用 AI 技能
```

### 内容怎么流动

```mermaid
flowchart LR
    EXT["外部材料<br/>PDF / 网页 / 转写"] --> SRC["40_Sources/<br/>只增不改"]
    IDEA["随手想法"] --> INB["00_Inbox/<br/>临时抽屉"]
    INB -.->|"想整理时再动"| PRJ["20_Projects/<br/>项目工作"]
    SRC -->|"用 [[链接]] 引用"| PRJ
    SRC -->|"跨项目可复用"| WIKI["30_Wiki/<br/>专题与概念"]
    PRJ -->|"沉淀稳定结论"| WIKI
```

---

## 快速开始

需要准备 [Obsidian](https://obsidian.md/) 1.4+、Python 3.8+，以及一款 AI 编程助手（如 Claude Code、Codex、Cursor、GitHub Copilot 或 Antigravity）。

```bash
git clone https://github.com/OneMore07/NoteFlowOS.git
cd NoteFlowOS

# 检查技能软链，顺手跑一次全库校验
python3 99_System/scripts/sync_skills.py --check
python3 99_System/scripts/check_vault.py --all
```

在 Obsidian 里改两项自带设置：

1. **附件位置**：设置 → 文件与链接 → 新附件的默认存放路径 → 选「指定文件夹」→ 填 `assets`
2. **模板位置**：启用核心插件「模板」，模板文件夹路径填 `99_System/templates`

如果你同时用 Claude Code、Codex 或 Cursor，想把技能也挂到对应客户端目录，执行一次：

```bash
python3 99_System/scripts/sync_skills.py --apply --clients claude,codex,cursor
```

之后在仓库根目录打开你的 AI 助手，就可以直接用：

- 输入 `/kickoff` 建第一个项目目录和主页
- 输入 `/import` 把 PDF 或 Word 转成 Markdown 放进 `40_Sources/`（需先装 `pip install markitdown`）
- 输入 `/ask` 先查自己的笔记再带引用回答
- 输入 `/distill` 把对话里有价值的结论存回知识库

---

## 校验脚本

`99_System/scripts/check_vault.py` 只依赖 Python 3 标准库，不需要额外装包：

```bash
# 改完某篇笔记后快速检查
python3 99_System/scripts/check_vault.py --file 20_Projects/Demo/Demo.md

# Git 提交前只查暂存区（旧文件原有的毛病只提醒，新增错误才拦截）
python3 99_System/scripts/check_vault.py --staged

# 全库体检（加 --json 可输出结构化结果）
python3 99_System/scripts/check_vault.py --all
```

脚本会查 YAML 语法、未替换的日期占位符和非法字段值，也会抓出死链（如果文件只是换了目录，会直接提示现存路径）与容易断的 `../` 相对链接。如果有人往 `40_Sources/` 原件里误写了编译标记，脚本同样会报错。项目里的 `files/` 目录和嵌套的 `.git` 子仓库会自动跳过。

---

## 内置技能

全部 11 个技能放在 `99_System/skills/`，通过相对软链挂载到 `.agents/skills/`：

| 技能 | 用途 |
|---|---|
| `/kickoff` | 新建项目目录和主页，并在 `20_Projects/00_Index.md` 加一行记录 |
| `/compile` | 把你指定的收件箱或素材笔记整理进 `20_Projects/` 或 `30_Wiki/` |
| `/distill` | 从当前 AI 对话里提炼值得留下的结论存进库里 |
| `/ask` | 优先搜索库内笔记，带 `[[引用]]` 直接回答 |
| `/import` | 用 `markitdown` 把 PDF/Word/PPT/Excel/HTML 转成 Markdown 存入 `40_Sources/` |
| `/research` | 围绕一个主题调研，原件留 `40_Sources/`，整理稿进 `30_Wiki/` |
| `/lint` | 跑一遍校验脚本，按轻重列出需要修的地方 |
| `/reindex` | 只更新有变动的 `00_Index.md` 行，不重写整张表 |
| `/archive` | 把结束的项目改成 `archived` 或 `done` 并更新索引，不挪动原文件 |
| `/hello-day` | 可选的周计划助手，配合 `10_Journal/` 使用 |
| `obsidian-markdown` | Obsidian Markdown 语法与短双链写法约定 |

---

## 适配的 AI 工具

根目录只放一份不到 30 行的 `AGENTS.md`，避免为不同客户端堆一堆重复说明文件：

- **Codex / Antigravity / Cursor / GitHub Copilot**：直接读取 `AGENTS.md`。
- **Claude Code 或其他只认特定文件名的工具**：按需在本地建一行指向 `AGENTS.md` 的薄文件即可（例如运行 `echo "@AGENTS.md" > CLAUDE.md`），不用复制规则。
- **其他对话客户端**：把 `AGENTS.md` 放进系统提示词即可。

---

## License

[MIT](./LICENSE)
