# Security & Trust

[English](#english) | [中文](#中文)

<a id="english"></a>

Installing an Agent Skill means giving a host agent instructions — and sometimes executable scripts. The cross-client convention is `~/.agents/skills/`; individual clients may also use native directories such as Claude Code's `~/.claude/skills/`. You should know exactly what each skill can touch **before** you install it. This page is the honest, per-skill answer.

## How to read this

The matrix describes bundled scripts. To start your own review, inspect the code and check the configured external tools.

```bash
# what executable code a skill ships
find skills/Geek-skills-<name>/scripts -name '*.py' -o -name '*.sh'

# does it reach the network / write / delete / shell out?
grep -rE 'requests|urllib|http|socket'      skills/Geek-skills-<name>/scripts/
grep -rE 'open\([^)]*[wa]|write_text|to_csv' skills/Geek-skills-<name>/scripts/
grep -rE 'os\.remove|unlink|rmtree|shutil'   skills/Geek-skills-<name>/scripts/
grep -rE 'subprocess|os\.system|exec\('       skills/Geek-skills-<name>/scripts/
```

**Two kinds of risk, kept separate:**

1. **Bundled-script risk** — what the skill's own `scripts/*.py` do when run. This is the supply-chain surface and the focus of the matrix below.
2. **Agent-behavior risk** — a prompt-only skill can still instruct the host agent to search the web or write a file. Those actions are governed by **that client's permission model**, which varies by product. A prompt-only skill ships **no code of its own**.

## Risk tiers

| Tier | Meaning | Skills |
|:---:|---|---|
| 🟢 **T0 — Prompt only** | No bundled executable code. Pure instructions; all actions are governed by the host agent's tools and permission model. | `ai-sales-champion` · `keqian-method` · `pair-programming` · `solution-architect` · `threejs-performance` · `weather-forecast-report` *(lab)* · `xuefeng-method` · `llm-wiki` |
| 🟡 **T1 — Local compute** | Ships scripts that read input and write output **on your machine only**. No network, no deletion, no credentials. | `c-drive-cleaner` · `deck-studio`¹ · `deep-research` · `product-manager` · `wechat-article-writer` · `gaokao-expert` *(lab)* · `university-exam-prep` *(lab)* |
| 🟠 **T2 — Network / API** | Scripts reach the network. Some need API credentials (which you supply via env vars). | `a-share-analyst` *(lab)* · `podcast-generator` *(lab)* · `seedream-imagegen` *(lab)* |
| 🔴 **T3 — Shells out / can delete** | Runs external tools via `subprocess`, or deletes/moves files. Read the notes before running. | `security-audit` · `mineru-pdf-parser` |

¹ Deck examples are local Node.js programs. The optional contract suite launches Chromium separately.

## Per-skill capability matrix

Legend: ● = yes · ○ = no · — = n/a (no bundled code) · *(lab)* = experimental skill under `lab/`, not part of the curated set

| Skill | Ships code | Reads files | Writes files | Network | Shells out | Needs creds | Can delete |
|-------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `ai-sales-champion` | ○ | — | — | — | — | — | — |
| `deck-studio` | ● | ● | ● | ○ | ○¹ | ○ | ○ |
| `keqian-method` | ○ | — | — | — | — | — | — |
| `pair-programming` | ○ | — | — | — | — | — | — |
| `product-manager` | ● | ● | ○ | ○ | ○ | ○ | ○ |
| `solution-architect` | ○ | — | — | — | — | — | — |
| `threejs-performance` | ○ | — | — | — | — | — | — |
| `weather-forecast-report` *(lab)* | ○ | — | — | — | — | — | — |
| `wechat-article-writer` | ● | ● | ● | ○ | ○ | ○ | ○ |
| `xuefeng-method` | ○ | — | — | — | — | — | — |
| `llm-wiki` | ○ | — | — | — | — | — | — |
| `gaokao-expert` *(lab)* | ● | ● | ● | ○ | ○ | ○ | ○ |
| `university-exam-prep` *(lab)* | ● | ● | ● | ○ | ○ | ○ | ○ |
| `a-share-analyst` *(lab)* | ● | ○ | ● | ● | ○ | ○² | ○ |
| `deep-research` | ● | ● | ● | ○ | ○ | ○ | ○ |
| `mineru-pdf-parser` | ● | ● | ● | ●³ | ● | ○ | ●⁵ |
| `podcast-generator` *(lab)* | ● | ○ | ● | ● | ○ | ● | ○ |
| `seedream-imagegen` *(lab)* | ● | ○ | ● | ● | ○ | ● | ○ |
| `security-audit` | ● | ● | ● | ●⁴ | ● | ○ | ○ |
| `c-drive-cleaner` | ● | ● | ○ | ○ | ○ | ○ | ○ |

## Notes on the higher-risk skills

- **`c-drive-cleaner` (T1)** Windows-only, read-only disk analysis. The preview counts regular files directly in the current user’s C-drive Temp directory. The former `--execute` option is rejected before scanning.
- **`security-audit` (T3)** External scanners may transmit dependency metadata to registries. Review access and redact any output. Missing tools or failed parsing can leave coverage incomplete even when no findings appear.
- **`deep-research` (T1)** The bundled helpers work on local files. The host can fetch sources separately. The citation checker verifies URL membership, not factual entailment.
- **`podcast-generator` *(lab)* / `seedream-imagegen` *(lab)* (🟠 T2)** — call third-party APIs (Volcano Engine / image-gen) and **require credentials you provide via environment variables** (e.g. `API_KEY`, `APP_ID`). Documented as placeholders — the repo ships **no real keys**. Your inputs are sent to those APIs; treat them as you would any cloud service.
- **`a-share-analyst` *(lab)* (🟠 T2)** — pulls live market data via the `akshare` library (no key needed). Output is de-directivized (strength descriptions, not "buy/sell" instructions) and is **not investment advice**.
- **`mineru-pdf-parser` (T3)** Uses an installed CLI and local model settings. The wrapper does not install software. Review remote inference and postprocessing settings before handling sensitive PDFs. It removes its temporary staging files.

## What this repo does and doesn't guarantee

- Use environment variables for credentials. Inspect and redact logs before sharing.
- ⚠️ **This is a self-audit, not a third-party certification.** Skills receive maintainer and AI-assisted review; there is no external security attestation.
- ⚠️ **Third-party libraries are trusted as-is.** Where a skill imports `akshare`, `mineru`, an API SDK, or an external scanner, that dependency's own supply chain is out of scope here — pin and vet them per your own policy.
- ⚠️ **The host agent's permission model is your backstop.** Review the client's tool, file-write, command-execution, network, and approval settings before running a skill.

## Reporting a concern

Found something that doesn't match this page — a script that reaches the network where the matrix says it shouldn't, or a hardcoded secret? Open an issue on the repository. Please **do not** paste real credentials into the issue.

---

<a id="中文"></a>

# 安全与信任

安装 Agent Skill，等于把指令——有时还有可执行脚本——交给宿主 Agent。跨客户端约定目录是 `~/.agents/skills/`；不同客户端也可能使用自己的原生目录，例如 Claude Code 的 `~/.claude/skills/`。你有权在**安装之前**就知道每个 Skill 能碰什么。这一页给出诚实的逐项答案。

## 怎么读这张表

矩阵描述技能自带的脚本。复查时请同时查看源码和外部工具的实际配置。

```bash
# 这个 skill 打包了哪些可执行代码
find skills/Geek-skills-<name>/scripts -name '*.py' -o -name '*.sh'

# 它会联网 / 写文件 / 删文件 / 调外部命令吗?
grep -rE 'requests|urllib|http|socket'      skills/Geek-skills-<name>/scripts/
grep -rE 'open\([^)]*[wa]|write_text|to_csv' skills/Geek-skills-<name>/scripts/
grep -rE 'os\.remove|unlink|rmtree|shutil'   skills/Geek-skills-<name>/scripts/
grep -rE 'subprocess|os\.system|exec\('       skills/Geek-skills-<name>/scripts/
```

**两种风险,分开看:**

1. **打包脚本风险**——skill 自己的 `scripts/*.py` 运行时干了什么。这是供应链风险面,也是下面矩阵的重点。
2. **Agent 行为风险**——纯 prompt Skill 仍可能指示宿主 Agent 去联网搜索或写文件；这些动作由**当前客户端的权限模型**控制，不同产品并不相同。纯 prompt Skill **本身不带任何代码**。

## 风险分级

| 级别 | 含义 | Skills |
|:---:|---|---|
| 🟢 **T0 — 纯 prompt** | 不带任何可执行代码。纯指令，所有动作由宿主 Agent 的工具和权限模型把关。 | `ai-sales-champion` · `keqian-method` · `pair-programming` · `solution-architect` · `threejs-performance` · `weather-forecast-report` *(lab)* · `xuefeng-method` · `llm-wiki` |
| 🟡 **T1 — 本地计算** | 带脚本,只在**你本机**读输入、写输出。不联网、不删除、不需凭证。 | `c-drive-cleaner` · `deck-studio`¹ · `deep-research` · `product-manager` · `wechat-article-writer` · `gaokao-expert` *(lab)* · `university-exam-prep` *(lab)* |
| 🟠 **T2 — 网络 / API** | 脚本会联网。部分需要 API 凭证(由你通过环境变量提供)。 | `a-share-analyst` *(lab)* · `podcast-generator` *(lab)* · `seedream-imagegen` *(lab)* |
| 🔴 **T3 — 调外部命令 / 可删文件** | 通过 `subprocess` 调外部工具,或删除/移动文件。运行前先看注释。 | `security-audit` · `mineru-pdf-parser` |

¹ 演示示例是本地 Node.js 程序。可选的契约测试另行调用 Chromium。

## 逐 skill 能力矩阵

图例:● = 是 · ○ = 否 · — = 不适用(无打包代码) · *(lab)* = 位于 `lab/` 的实验性 skill,不属于精选集

| Skill | 带代码 | 读文件 | 写文件 | 联网 | 调外部命令 | 需凭证 | 可删文件 |
|-------|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `ai-sales-champion` | ○ | — | — | — | — | — | — |
| `deck-studio` | ● | ● | ● | ○ | ○¹ | ○ | ○ |
| `keqian-method` | ○ | — | — | — | — | — | — |
| `pair-programming` | ○ | — | — | — | — | — | — |
| `product-manager` | ● | ● | ○ | ○ | ○ | ○ | ○ |
| `solution-architect` | ○ | — | — | — | — | — | — |
| `threejs-performance` | ○ | — | — | — | — | — | — |
| `weather-forecast-report` *(lab)* | ○ | — | — | — | — | — | — |
| `wechat-article-writer` | ● | ● | ● | ○ | ○ | ○ | ○ |
| `xuefeng-method` | ○ | — | — | — | — | — | — |
| `llm-wiki` | ○ | — | — | — | — | — | — |
| `gaokao-expert` *(lab)* | ● | ● | ● | ○ | ○ | ○ | ○ |
| `university-exam-prep` *(lab)* | ● | ● | ● | ○ | ○ | ○ | ○ |
| `a-share-analyst` *(lab)* | ● | ○ | ● | ● | ○ | ○² | ○ |
| `deep-research` | ● | ● | ● | ○ | ○ | ○ | ○ |
| `mineru-pdf-parser` | ● | ● | ● | ●³ | ● | ○ | ●⁵ |
| `podcast-generator` *(lab)* | ● | ○ | ● | ● | ○ | ● | ○ |
| `seedream-imagegen` *(lab)* | ● | ○ | ● | ● | ○ | ● | ○ |
| `security-audit` | ● | ● | ● | ●⁴ | ● | ○ | ○ |
| `c-drive-cleaner` | ● | ● | ○ | ○ | ○ | ○ | ○ |

## 高风险 skill 注释

- **`c-drive-cleaner` (T1)** 仅在 Windows 上做只读分析。临时文件预览只统计当前用户 C 盘 Temp 顶层普通文件。旧版 `--execute` 参数会在扫描前被拒绝。
- **`security-audit` (T3)** 外部检查工具可能向软件仓库发送依赖信息。确认权限并对输出脱敏。工具缺失、解析失败和无发现要分开记录。
- **`deep-research` (T1)** 自带脚本读写本地文件。宿主可另行联网查证。脚本核对链接是否登记，论断与证据的关系需要单独检查。
- **`podcast-generator` *(lab)* / `seedream-imagegen` *(lab)*(🟠 T2)**——调第三方 API(火山引擎 / 图像生成),**需要你通过环境变量提供凭证**(如 `API_KEY`、`APP_ID`)。文档里是占位符,仓库**不含任何真实密钥**。你的输入会发送给这些 API,请按对待任何云服务的方式处理。
- **`a-share-analyst` *(lab)*(🟠 T2)**——通过 `akshare` 库拉实时行情(不需 key)。输出已去指令化(强弱描述,而非"买/卖"指令),**不构成投资建议**。
- **`mineru-pdf-parser` (T3)** 使用已安装的 CLI 及本地模型配置，不自动安装。先检查远程推理与后处理配置。转换时会清理自身临时文件。

## 本仓库保证什么、不保证什么

- ✅ **不含任何密钥**——仓库里没有真实 API key、token 或私有数据;凭证需求都以环境变量占位符记录。
- ✅ **审计可复现**——上面的 grep 命令和 `python3 scripts/validate.py` 让你自己复算此页每一条结论。
- ⚠️ **这是自审，不是第三方认证。** Skill 经过维护者与 AI 辅助审阅，没有外部安全背书。
- ⚠️ **第三方库按原样信任。** skill 引入 `akshare`、`mineru`、API SDK 或外部扫描器时,这些依赖自身的供应链不在本页范围内——请按你自己的策略 pin 与审查。
- ⚠️ **宿主 Agent 的权限模型是你的兜底。** 运行 Skill 前，请检查当前客户端对工具、文件写入、命令执行、联网和审批的设置。

## 反馈问题

发现与本页不符的地方——矩阵说不联网的脚本却联网了,或藏着硬编码密钥?请在仓库开 issue。请**不要**把真实凭证粘进 issue。

---

¹ 可选渲染 · ² akshare 无需密钥 · ³ 取决于本地配置 · ⁴ 依赖检查可能联网 · ⁵ 仅清理自建临时文件。
