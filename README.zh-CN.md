[![en](https://img.shields.io/badge/lang-English-blue.svg)](README.md) [![zh-CN](https://img.shields.io/badge/语言-简体中文-red.svg)](README.zh-CN.md)

# ClaudeSkills

ClaudeSkills 收录 13 个按 `SKILL.md` 组织的 Agent Skills。简单任务直接交付，复杂任务按需读参考资料，关键结果用脚本核验。

例如，给出已确认的大纲后可以直接制作演示文稿。要把模糊想法变成产品文档时，访谈每轮只问一个决定，等你明确批准后再交付终稿。

[![validate](https://github.com/staruhub/ClaudeSkills/actions/workflows/validate.yml/badge.svg)](https://github.com/staruhub/ClaudeSkills/actions/workflows/validate.yml)
[![release](https://img.shields.io/badge/release-1.0.1-2746d8)](https://github.com/staruhub/ClaudeSkills/releases/tag/1.0.1)
[![license](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**目录**：[快速开始](#快速开始) · [Skill 列表](#skill-列表) · [验证](#验证) · [安装选项](#安装选项) · [贡献](#贡献)

[官网](https://staruhub.github.io/ClaudeSkills/) · [1.0.1 发布说明](https://github.com/staruhub/ClaudeSkills/releases/tag/1.0.1) · [安全说明](SECURITY.md)

<p align="center">
  <img src="assets/social/agent-skills-concept-hero.png" alt="Agent Skills 概念图：把经验封装成可复用能力" width="100%">
</p>

## 快速开始

以 deck-studio 为例，在仓库根目录运行安装脚本。

```bash
git clone --depth 1 https://github.com/staruhub/ClaudeSkills.git && cd ClaudeSkills
python3 scripts/install_skill.py deck-studio
```

装完直接跟你的 Agent 说：

```text
使用 deck-studio，把这份季度复盘做成一套 8 页的咨询风汇报
```

默认安装到 `~/.agents/skills/`。使用 Claude Code 时加 `--client claude-code`，安装到 `~/.claude/skills/`。其他方式见[安装选项](#安装选项)。

## Skill 列表

四个旗舰技能

| Skill | 干什么 |
|---|---|
| [`deep-research`](skills/Geek-skills-deep-research/SKILL.md) | 对比多个来源，交付有依据的短答、完整报告或增量更新。核对引用链接并说明证据局限。 |
| [`product-manager`](skills/Geek-skills-product-manager/SKILL.md) | 直接起草或评审 PRD。逐轮访谈支持断点恢复、无仓库场景和明确批准。 |
| [`deck-studio`](skills/Geek-skills-deck-studio/SKILL.md) | 做大纲、可编辑演示或逐页视觉稿。沿用定稿与母版，支持只改指定页。 |
| [`wechat-article-writer`](skills/Geek-skills-wechat-article-writer/SKILL.md) | 写正文、生成配图提示词或仅排版。不会自动发布。 |

九个专业技能：

<details>
<summary><b>展开</b></summary>

| Skill | 干什么 |
|---|---|
| [`pair-programming`](skills/Geek-skills-pair-programming/SKILL.md) | 结对编程 (Pair Programming)： 辅助编码，并进行结构化自审，专治 AI 代码的常见毛病。 |
| [`security-audit`](skills/Geek-skills-security-audit/SKILL.md) | 安全审计 (Security Audit)： 审计代码与依赖库，排查潜在安全漏洞。 |
| [`solution-architect`](skills/Geek-skills-solution-architect/SKILL.md) | 解决方案架构 (Solution Architect)： 辅助进行系统设计、技术选型与架构评审。 |
| [`threejs-performance`](skills/Geek-skills-threejs-performance/SKILL.md) | Three.js 性能优化： 深入排查并优化 Three.js 应用的性能瓶颈。 |
| [`mineru-pdf-parser`](skills/Geek-skills-mineru-pdf-parser/SKILL.md) | 使用已安装的 MinerU 转换整份 PDF，核对输出文件和页码覆盖。 |
| [`ai-sales-champion`](skills/Geek-skills-ai-sales-champion/SKILL.md) | AI 销售冠军： 将复杂的技术能力，翻译成客户一听就懂的商业价值。 |
| [`keqian-method`](skills/Geek-skills-keqian-method/SKILL.md) | “克谦老师”方法论： 实现基于单一 Agent、SDD 和质量门禁的 AI 产品开发流程。 |
| [`xuefeng-method`](skills/Geek-skills-xuefeng-method/SKILL.md) | 行为开放、模型驱动的 AI Native 产品方法 |
| [`c-drive-cleaner`](skills/Geek-skills-c-drive-cleaner/SKILL.md) | 只读分析 Windows C 盘。已移除脚本删除功能。 |

</details>

实验性的（备考、天气报告、播客生成等）在 [`lab/`](lab/)，不计入精选范围，也不遵循相同的验证标准。

## 验证

路由题库覆盖 13 个技能，118 条记录合并成 114 道不同的题。查看[新版与旧版盲测、失败样例和复测方法](verification/adaptive/README.md)。

```bash
python3 scripts/validate.py                  # 13 个精选 Skill 的结构检查
python3 scripts/run_routing_evals.py         # 118 条路由记录
npm ci --prefix tests/task_b --ignore-scripts
tests/task_b/node_modules/.bin/playwright install chromium
python3 tests/task_b/run_contract_tests.py --require-complete   # 四个旗舰的 17 个契约用例
```

我们同样提供了可供检查的成品。deck-studio 的生成脚本、渲染结果、评分标准及评审意见均已开源。以下是 17 种风格中的 4 种预览：

<p align="center">
<img src="skills/Geek-skills-deck-studio/style-library/creative/bauhaus-preview.png" alt="包豪斯演示文稿风格预览" width="24%"> <img src="skills/Geek-skills-deck-studio/style-library/creative/constructivist-preview.png" alt="构成主义演示文稿风格预览" width="24%"> <img src="skills/Geek-skills-deck-studio/style-library/media/neubrutalism-preview.png" alt="新粗野主义演示文稿风格预览" width="24%"> <img src="skills/Geek-skills-deck-studio/style-library/business/aicher-preview.png" alt="Aicher 演示文稿风格预览" width="24%">
</p>

样例：[构成主义](skills/Geek-skills-deck-studio/examples/constructivist-design-constitution/) · [墨白咨询报告](skills/Geek-skills-deck-studio/examples/moshiro-consulting-report/) · [英黄训练营提案](skills/Geek-skills-deck-studio/examples/yinghuang-bootcamp-proposal/) · [极夜 AI Native](skills/Geek-skills-deck-studio/examples/polar-night-ai-native/)

自测分数：构成主义样例按仓库的评分标准获得 7.1/10；三评委对调位置对比，42.3 对 29.7。所有过程和数据均在仓库中，可供复现。

<details>
<summary><b>每项检查能证明什么、证明不了什么</b></summary>

| 检查 | 能证明 | 证明不了 |
|---|---|---|
| `run_contract_tests.py` | 17 个固定用例，覆盖四个旗舰 Skill 的正常、恢复、失败路径；Deck 另跑真实 Chrome 渲染和 PPTX 组装 | 更换模型后的输出质量、真实出图效果、微信平台实际发布情况 |
| `validate.py` | 13 个精选 Skill 的目录结构符合仓库约定 | 每个 Skill 都在真实业务中经过端到端（E2E）测试 |
| `run_routing_evals.py` | 10 个 Skill、118 条路由记录的 schema、目标、唯一性、冲突检查通过 | 大模型真实执行时的路由准确率 |
| Python / Node 编译检查 | 精选技能中的 Python 和 JavaScript 脚本都能解析 | 网络、外部工具的可用性，以及生产环境的稳定性 |

历史记录见 [`verification/2026-07-31/README.md`](verification/2026-07-31/README.md)。

</details>

## 安装选项

<details>
<summary><b>展开</b></summary>

```bash
python3 scripts/install_skill.py --list                  # 查看全部短名
python3 scripts/install_skill.py deep-research           # 装任意一个
python3 scripts/install_skill.py deep-research --project # 只装到当前项目
python3 scripts/install_skill.py deep-research --client claude-code # Claude Code 目录
cp -r skills/Geek-skills-deep-research ~/.agents/skills/deep-research # 手动复制，目录名即 Skill 名
```

```bash
git pull && python3 scripts/install_skill.py deck-studio --force   # 更新
rm -rf ~/.agents/skills/deck-studio                                # 卸载
```

常见问题：

- 装了没被发现： 请确认您的 Agent 客户端扫描的是否为 ~/.agents/skills/ 目录。如果不是，请使用其原生目录进行安装。
- 不自动触发： 在您的请求中明确点名 Skill。不同客户端的触发方式各异，有的支持自然语言，有的需要使用斜杠命令。
- 更新后需重装： git pull 更新的是仓库本身，已安装的 Skill 是副本，需要重新运行安装命令进行更新。

</details>

## 贡献

我们欢迎任何形式的贡献：发现 Bug、分享使用成果，或提出改进建议，都请大胆提交，欢迎[提 issue](https://github.com/staruhub/ClaudeSkills/issues)，提交时请附上脱敏的输入、产出和复现步骤。如果您想添加新的 Skill，请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)：先进 [`lab/`](lab/)，通过所有检查后方可进入精选列表。

如果觉得这个项目对您有帮助，请不吝点亮一个 Star ⭐。用于微信群或社交媒体宣传的图片和文案已为您准备好，请在 [`assets/social/`](assets/social/)，中取用。

## 安全

每个 Skill 的文件读取权限、网络访问、命令执行、凭证使用等安全相关信息，都已在  [`SECURITY.md`](SECURITY.md)中说明。

## License

[MIT](LICENSE)
