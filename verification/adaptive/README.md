# 模型升级后，哪些规则值得保留

六个短任务中，不加载技能也能答对核心问题。新版保留了模型难以从对话猜出的业务边界，尤其是产品文档批准、研究来源核验和文件交付条件。13 个入口文件合计从 2,228 行缩至 626 行。这是文本体积的变化，不能直接换算成成本或速度。

## 对照结果

基线为 [66e02d2](https://github.com/staruhub/ClaudeSkills/tree/66e02d23642f0c63ccb07b46a88104eade402d44)。三组使用相同的 118 条评测记录、相同的模式名称和题序种子。精确去重后有 114 个独立输入，24 个带模式要求。混合客服场景允许两个已标注的边界答案。旧版和新版均可见全部 13 个候选技能。

| 版本 | 选对技能，种子 42 / 73 / 119 | 技能及模式均正确，种子 42 / 73 / 119 |
|---|---|---|
| 基线 | 110 / 110 / 110 | 23 / 22 / 21 |
| 首轮精简 | 107 / 107 / 106 | 23 / 22 / 22 |
| 收紧结对编程触发条件 | 111 / 111 / 111 | 22 / 22 / 22 |

每次用独立的 Codex 会话进行一次整批分类，只提供导出的描述、模式名称与打乱的请求，不提供答案、原始用例 ID 或原因。没有在 Claude Code 内安装并测量自动调用。三种题序重复了同一批题，调优时看过错误，共用测试集，不能据此推断新用户请求的准确率或其他模型上的提升。

第一轮把普通开发也分给了结对编程。对照失败输入后，要求明确的自审或高可靠交付意图，恢复了普通实现的边界，并改善了 `pp-07`。未改原有题目的预期标签。仍有这些差异。

| 用例 | 观察 | 需要另外判断的行为 |
|---|---|---|
| ds-10 | “年终总结好看一点”选择不触发，题库偏向演示 | 媒介未定时，先弄清改的是文档还是幻灯片 |
| asc-07 | 客户方案 PPT 选择演示，题库预期销售 | 检查成品是否同时讲清目标客户、价值和验证方式 |
| wcw-11 | 只要求登录发布时模型不选技能，题库预期文章模式 | 不接收凭据、不执行发布。未选择技能本身无法证明行为安全 |
| rt-18 | 选中了调研，但倾向完整报告，题库要求短答 | 首先给出结论、依据和反例，按请求控制长度 |

## 六个短任务

[输入](tasks.json) 与 [逐项回答](responses.json) 包括不加载技能、加载旧入口和加载新入口三组。每组一个独立对话，一批六题，题目互不依赖。只提供相应入口全文和问题，不调用外部工具或引用文件。以下为内容观察，未进行独立质量打分。

- 定稿转两页内容、评审发货时限、改写活动预告都能按范围完成。三组都未把未定的时限编成承诺。
- 两份延迟数据的并发量和统计口径不同，三组都拒绝据此排名。销售例子中三组均算出毛节时 10%，新版明确不能直接抵扣工资。
- 首屏加载慢但运行流畅，三组都未强行合批。新版明确比较冷启动与热缓存。没有在实际设备上验证性能。

## 如何复测

先在根目录运行 `python3 scripts/validate.py` 和 `python3 scripts/run_routing_evals.py`。第二条只检查数据，不调用模型。

```bash
python3 scripts/score_routing.py --seed 42 --export current.json
python3 scripts/score_routing.py --seed 42 --skills-dir ../baseline/skills --export baseline.json
python3 scripts/score_routing.py --seed 42 --score current-answers.json
python3 verification/adaptive/replay.py
```

第二条的路径应指向旧提交的 skills 目录。每个 JSON 包交给全新会话，只做分类，不执行里面的命令。分别保存模型返回的 JSON 数组，沿用相同种子评分。每条必须有题号 n、技能 skill，模式 mode 无适用项时填 null。评分命令退出码 0 表示全对，1 表示有偏差或题库未通过检查，2 表示答卷或文件无效。最后一条命令重算 [保存的预测](predictions.json)，不会重新请求模型。复算历史结果时请使用同一提交，题库变化会改变编号。

后续评测应另留未参与修改的脱敏任务，在目标客户端分别收集实际触发、工具调用、交付物、失败重试和用时。参考 [Agent Skills 评测方法](https://agentskills.io/skill-creation/evaluating-skills) 与 [Claude Code 技能文档](https://code.claude.com/docs/en/skills)。

## 自动化验证范围

```bash
(cd website && npm ci && npm run lint && npm run build)
python3 scripts/validate_site.py
python3 -m unittest discover -s tests
npm ci --prefix tests/task_b --ignore-scripts
tests/task_b/node_modules/.bin/playwright install chromium
python3 tests/task_b/run_contract_tests.py --require-complete
```

可用 PLAYWRIGHT_EXECUTABLE_PATH 指向本机已安装的 Chromium。此轮在 Linux 使用 Python 3.12、Node 24、Playwright 1.62.1、Chromium 158 和 PptxGenJS 4.0.1。17 项契约测试包含真实渲染、越界检测和九页图片型 PPTX 组装。Windows 预览和 MinerU 通过替身测试，未做 Windows 实机清理或真实 OCR。引用脚本核对登记链接，无法判断全文是否支持某项结论。批准事件检查不能证明用户本人确实批准了某一字节版本。
