---
name: sequential-thinking
description: 系统性深度思考方法论。当面对复杂问题需要多步分析时触发（至少5轮思考）。适用于：(1) 技术方案设计，(2) 架构决策，(3) 多方案对比评估，(4) 需要分支探索和回退的问题分析。支持 isRevision、branchFromThought 等高级功能。
---

# Sequential Thinking 深度思考

> 系统性分析问题的方法论，每个任务至少 5 轮思考

## 基本要求

- 思考轮数: **≥5 轮**
- 每轮包含: 目标/假设 → 分析 → 反思 → 下一步

## 标准思考框架

```
第1轮: 理解问题，识别关键点
第2轮: 探索方案 A
第3轮: 探索方案 B
第4轮: 对比方案，评估优劣
第5轮: 确定最优方案，规划步骤
第6轮+: 如有需要，继续深入
```

## 分支与回退机制

### 回退重新评估
当发现当前方案有重大缺陷时：
```
使用 isRevision: true + revisesThought: N
→ 回退到思考 N 重新评估
```

### 创建新分支
当需要探索新方向时：
```
使用 branchFromThought: N + branchId: "B"
→ 从思考 N 创建新分支
```

### 示例流程
```
思考1: 方案A分析
思考2: 方案A深入 → 发现问题
思考3: [isRevision=true, revisesThought=1] 回退重新评估
思考4: [branchFromThought=1, branchId="B"] 创建方案B
思考5: 对比A和B → 选择最优
```

## 参数说明

| 参数 | 类型 | 说明 |
|------|------|------|
| `thought` | string | 当前思考步骤内容 |
| `thoughtNumber` | int | 当前思考编号 |
| `totalThoughts` | int | 预估总思考轮数（可调整） |
| `nextThoughtNeeded` | bool | 是否需要继续思考 |
| `isRevision` | bool | 是否修正之前的思考 |
| `revisesThought` | int | 要修正的思考编号 |
| `branchFromThought` | int | 分支起点编号 |
| `branchId` | string | 分支标识符 |

## 最佳实践

1. 不要急于得出结论，充分探索多个方案
2. 发现问题时勇于回退，不要硬撑错误方向
3. 复杂问题可以超过 5 轮，根据需要调整 `totalThoughts`
4. 每轮思考聚焦一个明确的目标
5. 最终轮次应输出清晰的行动计划
