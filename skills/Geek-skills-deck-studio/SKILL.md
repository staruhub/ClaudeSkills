---
name: deck-studio
version: 3.1.0
description: 创建或修改 PPT、slides、路演、课件和演示提案。支持大纲、可编辑 PPTX、逐页视觉稿、信息图和小红书组图。按已有模板或指定页局部调整。纯文件拆分合并、单张海报、文章写作或独立调研不使用。
---

# Deck Studio

先读现有演示稿、模板、素材和修改要求。确定受众、要推动的决定、交付格式和不能变的内容。若只是改一页，沿用原母版和相邻页的视觉语言，保留其他页、备注和已确认的文字。

## 按交付物选择流程

| 模式 | 用户需要 | 执行与停止位置 |
|---|---|---|
| A · outline | 先看思路或只要大纲 | 用 [大纲模板](templates/outline-template.md) 给页序、结论和承接关系，到这里停止 |
| B · content | 内容稿、课件或可编辑 PPTX | 按 [页面结构](references/page-schema.md) 组织。要文件就生成原生文字、形状及可编辑图表。只要内容就交内容，无须附 JSON |
| C · visual | 逐页出图或信息图组图 | 按 [视觉流程](references/image-branch.md) 定义页面、组装提示词，再用可用工具出图。未实际出图须说明 |

先理清页序。已有明确大纲、模板、原稿或用户要求直接完成时，在内部完成规划并继续。只在用户要求先审大纲、关键材料缺失会改变结论、或确实需要另行授权时暂停。只问影响交付的那个问题。

例如“按定稿直接做 8 页可编辑课件”走 B，沿用定稿，不重复征求批准。“先给我两个叙事方向”走 A，不生成成品。

## 页面决策

1. 优先遵守用户给的母版、比例、页数、字号与品牌规范。未指定时按 [场景](references/scene-routing.md) 选一种合适风格。用户要比较时再展示备选。定制品牌只在明确指定时使用。
2. 每页定一个信息重点，并选择能表达它的结构。新页面优先使用 [注册版式](references/layout-registry.md) 和 [页级简报](templates/page-brief-template.md)。原稿已有布局时沿用，不强制改成卡片或填满固定数量的要点。
3. 表格、数字和有精确文字要求的图表用原生对象绘制。引用和图像来源放到备注或来源页。讲演型内容补充讲者备注，除非用户不需要。缺数据的案例保留事实与局限，别编增长比例。

## 验收标准与已知陷阱

- 校对指定标题、数字、单位和专名。检查页数与顺序。局部修订要比较未指定页，防止改动扩散。
- 对实际生成的演示稿渲染逐页检查，按 [视觉清单](references/visual-checklist.md) 修复溢出、重叠、乱码、缺图和投影可读性问题。无法渲染时明确说明。缺 Office 或 LibreOffice 实测时不要保证跨端一致。
- 重新打开交付文件，检查可编辑对象、图表数据和备注。整页 PNG 贴进 PPTX 依然是图片，不能宣称文字可编辑。导出成功不能替代视觉验收。
- 示例脚本只写各自示例目录的 `html/`、`png/` 与指定演示文件，不读取凭据、不访问网络、不调用 shell。

## 不做什么

文件拆分合并交给宿主文件工具；独立研究交给 `deep-research`；长文交给 `wechat-article-writer`。单张海报和标志不走整套演示流程。

## 风格库（按需选读）

| 类别 | 风格 | 一句话 |
|------|------|--------|
| 通用商务 | `business/moshiro-consulting.md` 墨白咨询 | 黑白灰+单强调色，咨询报告的克制感 |
| 通用商务 | `business/heibai-ledger.md` 黑白账本 | 表格与数字为主角的数据汇报风（默认模式 B） |
| 通用商务 | `business/aicher-system.md` Aicher 信息系统 | 功能分色+网格图标（慕尼黑 1972），含模板种子 |
| 品牌创意 | `creative/yinghuang-studio.md` 英黄工作室 | 黑+暖黄，高端提案感，大字留白 |
| 品牌创意 | `creative/bauhaus-geometric.md` Bauhaus 几何 | 三原色+圆方三角构成，含模板种子 |
| 品牌创意 | `creative/constructivist-red.md` 构成主义红 | 红黑白+对角线能量，含模板种子 |
| 品牌创意 | `creative/tanghe-frame.md` 糖盒彩框 | 奶油底+彩色块边框，新潮杂志感 |
| 教育培训 | `education/qingfeng-classroom.md` 清风讲堂 | 水蓝清爽，低压迫感课件 |
| 教育培训 | `education/academic-bluegray.md` 学术蓝灰 | 论文答辩与学术报告（默认模式 B） |
| 科技未来 | `tech/polar-night.md` 极夜科技 | 深底霓虹，AI/数据产品发布 |
| 科技未来 | `tech/platinum-future.md` 铂灰未来 | 浅色金属质感，投影友好的科技感 |
| 内容传播 | `media/hot-card.md` 热帖卡片 | 小红书式高对比卡片组图 |
| 内容传播 | `media/notion-handdrawn.md` Notion 手绘 | v2 招牌：手绘线条+便签质感知识图解 |
| 内容传播 | `media/neubrutalism-pop.md` Neubrutalism 硬糖 | 黑描边+硬阴影+撞色贴纸感，含模板种子 |
| 定制品牌 | `custom/chaogeek-pixel.md` ChaoGeek 像素半调 | 霓虹绿/龙虾红/深底 DNA，派生自 chaogeek 视觉系统 |
| 定制品牌 | `custom/clawtime-industrial.md` ClawTime 黑红工业 | 碳黑+机械红，工业咬合感（初稿待品牌校准） |
| 定制品牌 | `custom/workbuddy-modern.md` WorkBuddy 绿色现代 | 生产力绿，效率工具官网感（初稿待品牌校准） |

选择规则：先按类别匹配场景，再看风格文件里的"不适用场景"排除。每个风格文件含 10 字段（色板/字体气质/版式/图像策略/密度/style brief 等）。

## 参考文档（按需加载）

| 文件 | 何时读 |
|------|--------|
| `references/page-schema.md` | 需要结构化交接时 |
| `references/scene-routing.md` | 识别场景和选风格时 |
| `references/image-branch.md` | 模式 C 启动时；引擎适配（gpt-image / seedream / skywork）与中文排版禁止项 |
| `references/layout-registry.md` | 选版式时；14 个注册版式（来自三套实证样例）+ 正交拆维组织原则 |
| `references/visual-checklist.md` | 渲染后自检时；原典量化 12 条（Duarte/Tufte/M-B/Butterick/clreq）+ 实战教训 10 条 |
| `references/style-roadmap.md` | 扩风格库前必读；26 来源普查的评级表 + 反面清单 + ≤14 套终态蓝图 |
| `references/layout-rules.md` | 排版细节拿不准时；CRAP/层级/配色/图片完整理论（承自 ppt-designer） |
| `references/quick-reference.md` | 制作中随时查数值规范（字号/间距/色值） |
| `references/case-examples.md` | 需要整套风格方案参考时；商务/创意/学术三案例 |
| `templates/outline-template.md` | 规划页序时 |
| `templates/page-brief-template.md` | 定义页面时 |
| `templates/image-prompt-template.md` | 模式 C 逐页出 prompt 时 |
| `examples/moshiro-consulting-report/` | 明色系标杆样例（墨白咨询 9 页，HTML→截图管线，盲评验证），改内容不破坏设计要点 |
| `examples/polar-night-ai-native/` | 暗色系样例（极夜科技 AI Native 9 页，含 assemble.js 出 pptx + speaker notes），暗色 deck 照此起步 |
| `examples/yinghuang-bootcamp-proposal/` | 黑金提案系样例（英黄工作室 9 页商业提案，评审 6.6/10），提案类 deck 照此起步 |
| `examples/constructivist-design-constitution/` | 构成主义红 9 页（评审 7.1/10 全场最高，首破 7 分线），需强母题/宣言气质的 deck 照此起步 |

### v2 遗产（references/v2-pipeline/，模式 B/C 实现细节，按需取用）

- `pptx-generation.md` — PptxGenJS 编程生成完整方案（模式 B 直出 pptx 的实现）
- `design-system.md` — v2 设计系统（token/组件，模式 B 的默认视觉参数）
- `style-guide.md` — Notion 手绘风等 v2 风格定义（优先使用当前风格库）
- `aesthetic-design.md` — 审美设计笔记
- `research-notes-format.md` / `subagent-prompt.md` — 子代理并行研究协议（大纲需要资料抓取时）
- `v2-prompt-template.md` — v2 信息图 prompt 模板（新模板未覆盖的手绘风参数可从此取）
- `v2-skill-archive.md` — notion-infographic v2 的原始 SKILL.md 存档

## 回归

- `evals/routing-evals.json` — 触发/模式路由用例，改 description 后用仓库根 `scripts/run_routing_evals.py` 校验
