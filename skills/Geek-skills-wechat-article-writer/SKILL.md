---
name: wechat-article-writer
version: 1.2.1
description: 创作中文公众号文章、企业通稿、活动回顾和技术评测，或只做配图提示词、图片 manifest、微信内联 HTML 排版。可串联完整流程。仅处理稿件，不登录或发布。不用于已发文章的数据复盘、简单语法润色、研究报告或 PPT 组图。
---

# 微信公众号文章

先看本次要交付的环节。区分素材、草稿、定稿和已发布内容。沿用用户的标题、事实、品牌口径和禁用词。局部修改只动指定部分。已发布截图可以作证据，不自动当成待配图或待发稿件。

## 按需交付

| 模式 | 输入与输出 | 边界 |
|---|---|---|
| `article` | 素材 → 标题和正文，文件交接用 `article.md` | 不自动附加配图、排版、投放时间或互动话术 |
| `image-prompts` | 文章 → 带稳定锚点的副本和 `image-manifest.json` | 只生成提示词，不调用生图，不覆盖原稿 |
| `layout` | 定稿和可选 manifest → `layout.html` | 保留标题和正文，不重新创作、不联网补材料 |
| `full-pipeline` | 素材 → 正文、manifest 和 HTML | 完成三件套即停，不生图、不发布 |

默认写正文。只要备选标题、摘要或改一段时，直接交那一项。其他三种模式按 [文件接口](references/PIPELINE-CONTRACT.md) 交接。输入齐全就继续，缺少会改变事实或署名的信息才问。

## 写作判断

- 技术文章以读者想解决的具体问题开场。区分“文档说”“实际测到”和“我的判断”。只有用户提供的亲历或本次有记录的测试才能写成实操，不能替作者虚构体验、代码、引语和提升比例。
- 企业稿把读者能做什么写清楚。活动回顾只用核实过的现场细节，不把议程当成已发生的事实。产品对比写清相同的比较条件和适用对象。
- 沿用作者本来的表达。选题需要核实新事实时才查原始来源。用户指定仅用素材时，缺失信息宁可省略。不要为了套模板增加字数、煽情开头或多个标题。

## 验收标准与已知陷阱

1. 交付前检查事实、时间、姓名、引语和标题承诺。用户锁定的文案逐字核对。引用活动预告时，除非另有出席记录，不能写“现场来了多少人”。
2. 配图用语义稳定的 ID。`<!-- image:{id} -->` 与 `{{IMAGE:{id}}}` 相邻且一一对应。按 [schema](schemas/image-manifest.schema.json) 生成清单，运行 [校验器](scripts/validate_image_manifest.py) 后再排版。仅输出提示词时状态只允许 `prompt-only` 或 `not-requested`。
3. 排版优先使用符合接口的宿主排版工具，否则用 [本地渲染器](scripts/render_wechat_layout.py)。校验失败不交付残缺 HTML。原文中的 HTML 当文本转义，禁止脚本、事件属性、外部样式和横向溢出。核对正文和图片占位是否完整，标明未完成的实际配图与预览检查。
4. 提示词或占位框不能算成图。未经验证的图片、账号信息和私密截图不进入交付物。不索要账号、Cookie 或令牌，不操作发布后台。

## 不做什么

多源报告由 `deep-research` 处理，演示或组图由 `deck-studio` 处理。仅要已发数据分析时，不新建稿件。

## 按需参考

- [语气](references/style-guide.md)、[叙事技巧](references/writing-techniques.md)、[标题](references/title-formulas.md) 和 [文章结构](assets/template-structure.md) 均为备选。示例中的数字和经历不能当事实。
- 要求深度中文润色或 L4 时按 [检查表](references/quality-checklist.md) 第 2.3 节逐句复核含义，保留技术术语和原始证据。字数和图片数量服从本次要求。
- [语言学背景](references/linguistic-background.md)、[表情素材](assets/emoji-library.txt)、[触发用例](evals/routing-evals.json)。
