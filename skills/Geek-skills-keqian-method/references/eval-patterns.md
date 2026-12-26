# 质量门禁与Eval模式库

## 多步成功率

只有每一步都必须成功，且使用前面各步成功条件下的通过率时，才可用连乘估算整条链路的成功率。例如每步条件通过率均为 0.99，十步约为 0.904。存在重试、分支或补偿时，另测端到端结果。

## Eval模式

### 模式1：Action-Eval对

每个Agent Action都有对应的Eval检查。

```
Agent执行Action → Eval检查 → Pass/Fail
                                  ↓ Fail
                           自动修复（最多2轮）
                                  ↓ 仍Fail
                           升级给人类
```

适用：高质量要求的核心流程。
成本：高（但缓存命中率也高）。

### 模式2：阶段门禁

每个开发阶段结束时做一次综合eval。

```
Phase完成 → 综合Eval → Pass/Fail
                         ↓ Fail
                    回滚到Phase起点
                    分析失败原因
                    调整后重新执行
```

适用：文档阶段、设计阶段等非代码产出。
成本：中等。

### 模式3：持续监控

后台持续扫描，发现漂移就触发修复。

```
定时扫描 → 发现偏差 → 生成修复PR → 自动/人工审核 → 合并
```

适用：长期维护阶段。参考OpenAI的"黄金原则"定期清理机制。

### 模式4：CICD集成式复盘

借用传统CI/CD的思路来复盘AI产出问题。

```
AI产出 → 跑测试套件 → 生成报告
                        ↓
              分析失败模式 → 改进harness
```

适用：代码类产出，可以跑自动化测试的场景。

---

## 怎样定门槛和计算成本

先规定不可接受的失败，比如未获授权的写入。逐条验证此类约束，不能让其他项的高分抵消。普通质量项按真实基线、样本量和误差成本定目标。记录未通过与未执行两种情况。

比较相同任务集上的每次合格交付总成本。汇总输入、缓存读写、输出、工具、失败重试和人工返工，再除以合格交付数。零交付时直接报告失败。高缓存命中率不能证明总成本下降。

## AI抵抗的Eval策略

当AI"联合"你的skill和门禁来对抗你的修改要求时：

1. **定义明确的断言**：不是"删除这段"，而是"最终文件中不包含关键词X"
2. **用脚本验证**：`grep -c "关键词" file.md` 必须为0
3. **多轮执行**：不通过就重来，不妥协
4. **新会话验证**：在全新context中验证结果
5. **人工最终审核**：肉眼确认关键变更

---

## 实用Eval脚本模板

### 文档完整性检查
```bash
#!/bin/bash
# 检查文档是否包含所有必要章节
REQUIRED_SECTIONS=("## 概述" "## 技术方案" "## 接口定义" "## 测试计划")
MISSING=0
for section in "${REQUIRED_SECTIONS[@]}"; do
  if ! grep -q "$section" "$1"; then
    echo "MISSING: $section"
    MISSING=$((MISSING + 1))
  fi
done
exit $MISSING
```

### 代码质量门禁
```bash
#!/bin/bash
# 基础代码质量检查
ERRORS=0

# 检查是否有未处理的TODO
TODO_COUNT=$(grep -r "TODO" src/ | wc -l)
if [ $TODO_COUNT -gt 5 ]; then
  echo "FAIL: Too many TODOs ($TODO_COUNT)"
  ERRORS=$((ERRORS + 1))
fi

# 检查测试覆盖率（示例）
# coverage run -m pytest && coverage report --fail-under=80

exit $ERRORS
```

### 文档-代码一致性
```bash
#!/bin/bash
# 检查接口文档和实际代码是否一致
# 提取文档中定义的接口列表
# 提取代码中实际的接口列表
# diff比较
echo "需要根据具体项目定制"
```
