---
name: spec-workflow
description: 规范化的文档编写和设计流程。当任务涉及 PRD、需求文档、设计文档、API 规范、功能规格说明时触发。使用 spec-workflow MCP 进行审批交互，遵循五阶段工作流：Steering → Requirements → Design → Tasks → Implementation。适用于：(1) 创建 PRD/需求文档，(2) 技术方案设计，(3) API 接口规范，(4) 新功能完整规格定义。
---

# Spec Workflow（规范文档工作流）

> 规范化的文档编写和设计流程，使用 spec-workflow MCP 进行审批交互

## 触发条件

任务涉及以下关键词时加载此 Skill：
- PRD、需求文档、产品规格
- 设计文档、技术方案
- API 规范、接口文档
- 功能规格说明
- spec、specification
- 新功能开发（需要完整规范）

## CRITICAL RULES（核心规则）

### MCP 工具规则

- **MUST** 使用 `mcp_spec-workflow_*` 系列工具进行 spec 开发
- **MUST** 每次开始 spec 开发时先调用 `mcp_spec-workflow_spec-workflow-guide` 获取完整流程
- **MUST** 使用 `mcp_spec-workflow_approvals` 进行文档审批（**不是** mcp-feedback）
- **NEVER** 口头确认审批 - 只接受 Dashboard 或 VS Code 的系统审批

### 文档创建规则

- **MUST** 按顺序创建：Requirements  Design  Tasks
- **MUST** 每个文档创建后立即请求审批
- **MUST** 等待审批通过后才能进入下一阶段
- **NEVER** 一次性创建所有文档
- **NEVER** 在审批未通过前进入下一阶段

## 五阶段工作流程

### 流程概览

```mermaid
flowchart LR
    A[指导 Steering] --> B[规格 Spec]
    B --> C[实现 Implementation]
    C --> D[验证 Validation]
```

### 完整流程图

```mermaid
flowchart TD
    Start[开始: 用户请求功能] --> Guide[调用 spec-workflow-guide 获取完整流程]
    Guide --> CheckSteering{检查 Steering 文档是否存在?}
    CheckSteering -->|存在| ReadSteering[读取 steering/*.md]
    CheckSteering -->|不存在| SkipSteering[跳过]
    ReadSteering --> Phase1
    SkipSteering --> Phase1

    subgraph Phase1 [Phase 1: Requirements]
        P1_1[1. 读取 requirements-template.md]
        P1_2[2. 创建 requirements.md]
        P1_3[3. approvals action:request]
        P1_4{4. 轮询 action:status}
        P1_5[needs-revision: 修改后重提交]
        P1_6[approved: action:delete 清理]
        
        P1_1 --> P1_2 --> P1_3 --> P1_4
        P1_4 -->|needs-revision| P1_5 --> P1_3
        P1_4 -->|approved| P1_6
    end

    Phase1 --> Phase2

    subgraph Phase2 [Phase 2: Design]
        P2_1[1. 读取 design-template.md]
        P2_2[2. 创建 design.md]
        P2_3[3. approvals action:request]
        P2_4{4. 轮询 action:status}
        P2_5[needs-revision: 修改后重提交]
        P2_6[approved: action:delete 清理]
        
        P2_1 --> P2_2 --> P2_3 --> P2_4
        P2_4 -->|needs-revision| P2_5 --> P2_3
        P2_4 -->|approved| P2_6
    end

    Phase2 --> Phase3

    subgraph Phase3 [Phase 3: Tasks]
        P3_1[1. 读取 tasks-template.md]
        P3_2[2. 创建 tasks.md]
        P3_3[3. approvals action:request]
        P3_4{4. 轮询 action:status}
        P3_5[needs-revision: 修改后重提交]
        P3_6[approved: action:delete 清理]
        
        P3_1 --> P3_2 --> P3_3 --> P3_4
        P3_4 -->|needs-revision| P3_5 --> P3_3
        P3_4 -->|approved| P3_6
    end

    Phase3 --> Phase4

    subgraph Phase4 [Phase 4: Implementation]
        P4_1[循环执行每个任务]
        P4_2[1. 标记任务 进行中]
        P4_3[2. 实现代码]
        P4_4[3. log-implementation 记录详情]
        P4_5[4. 标记任务 已完成]
        
        P4_1 --> P4_2 --> P4_3 --> P4_4 --> P4_5
        P4_5 -->|下一个任务| P4_1
    end

    Phase4 --> End[完成]
```

### Phase 0: 指导文档（可选）

**目的**：提供项目高级指导，使开发保持一致

**三个指导文档**：

| 文档 | 内容 | 用途 |
|------|------|------|
| `product.md` | 产品愿景、目标用户、核心功能、成功指标 | 指导产品方向 |
| `tech.md` | 架构决策、技术栈、性能要求、安全考虑 | 指导技术选型 |
| `structure.md` | 项目组织、文件约定、命名标准、模块边界 | 指导代码结构 |

**创建时机**：用户明确要求创建 steering 文档时

### Phase 1: 需求文档（Requirements）

**目的**：定义需要构建什么

**内容包含**：
- 功能概述
- 用户故事
- 功能要求
- 非功能要求
- 验收标准
- 约束和假设

### Phase 2: 设计文档（Design）

**目的**：定义如何构建

**内容包含**：
- 技术架构
- 组件设计
- 数据模型
- API 规范
- 集成点
- 实现方法

**格式规范（CRITICAL）**：
- **流程图/架构图**：**MUST** 使用 Mermaid 语法，**NEVER** 使用 ASCII 字符画
- **中文注释**：流程图节点使用中文标签，便于理解
- **emoji 图标**：关键节点使用 emoji 增强可读性（如 📁 📸 ⚙️ ✅ ❌）
- **代码示例**：使用 TypeScript 接口定义数据结构
- **Markdown 分隔线**：**NEVER** 使用 `---` 分隔线（会导致 Markdown 预览解析问题）

**Mermaid 图表规范**：

1. **系统架构图** - 使用 `graph TB` 或 `graph LR`
   - 使用 subgraph 分组相关组件
   - 节点使用中文标签 + emoji
   
2. **数据流/时序图** - 使用 `sequenceDiagram`
   - participant 使用 emoji + 中文名称
   - Note 说明关键阶段
   
3. **流程图** - 使用 `flowchart TD`
   - 决策节点使用菱形 `{}`
   - 开始/结束使用圆角 `([])`

**⚠️ Mermaid 节点文本规范（CRITICAL）**：

以下字符在 Mermaid 节点文本中**可能导致渲染错误**，需要避免或特殊处理：

| 字符 | 问题 | 解决方案 |
|------|------|----------|
| `"` 双引号 | 与节点定义冲突 | 使用中文引号「」或省略 |
| `'` 单引号 | 字符串解析问题 | 使用中文引号『』或省略 |
| `\n` 换行符 | 部分渲染器不支持 | 使用 `<br/>` 或拆分为多个节点 |
| `<br/>` HTML换行 | 某些渲染器不支持 | 拆分为多个节点更安全 |
| `:` 冒号后跟换行 | 解析异常 | 使用中文冒号「：」或省略 |
| `#` 井号 | 可能被解析为注释 | 使用全角 ＃ |
| `&` 符号 | HTML 实体冲突 | 使用「和」代替 |
| `.` 小数点在节点ID中 | 被解析为CSS选择器 | 使用下划线 `_` 代替 |

**⚠️ Mermaid 节点 ID 命名规范**：

| ❌ 错误写法 | ✅ 正确写法 | 说明 |
|------------|-----------|------|
| `1.1 --> 1.2` | `T1_1 --> T1_2` | 节点 ID 不能以数字开头或包含小数点 |
| `task-1 --> task-2` | `task1 --> task2` | 连字符可能有问题，用下划线 |
| `node.name` | `node_name` | 小数点会被解析为 CSS 选择器 |

**✅ 推荐写法**：
```mermaid
flowchart TD
    A[点击浏览按钮] --> B[打开文件选择器]
    B --> C[选择新目录]
    C --> D{检查目录权限}
    D -->|可写入| E[保存配置]
    D -->|无权限| F[显示错误提示]
```

**✅ 带编号的节点推荐写法**：
```mermaid
flowchart TD
    T1_1[1.1 创建目录] --> T1_2[1.2 配置文件]
    T1_2 --> T2_1[2.1 初始化]
```

**❌ 避免写法**：
```mermaid
flowchart TD
    A["点击"浏览"按钮"] --> B["显示提示:\n'新路径已保存'"]
    1.1 --> 1.2
```

**节点文本最佳实践**：
- 保持节点文本简洁（3-10个字）
- 复杂说明放在流程图外部用列表展示
- 使用 subgraph 标题来分组和说明

### Phase 3: 任务分解（Tasks）

**目的**：定义构建的步骤

**任务结构示例**：

```text
1.0 数据库设置
  1.1 创建数据表
  1.2 设置索引
  1.3 创建迁移脚本

2.0 后端实现
  2.1 创建服务层
    2.1.1 核心处理器
    2.1.2 辅助处理器
  2.2 创建 API 端点
  2.3 添加身份验证

3.0 前端实现
  3.1 创建组件
  3.2 与 API 集成
  3.3 添加 UI 交互
```

**任务状态标记（CRITICAL）**：

| 标记 | 状态 | 说明 |
|------|------|------|
| `[ ]` | 待处理 (pending) | 任务尚未开始 |
| `[-]` | 进行中 (in-progress) | 当前正在执行的任务 |
| `[x]` | 已完成 (completed) | 任务已完成 |

**⚠️ 任务状态更新规则（MUST FOLLOW）**：

1. **开始任务时**：**MUST** 立即将 `[ ]` 更新为 `[-]`
2. **完成任务时**：**MUST** 立即将 `[-]` 更新为 `[x]`
3. **任何时候只有一个任务处于 `[-]` 状态**
4. **不能跳过状态**：必须 `[ ]` → `[-]` → `[x]` 顺序变更

**示例**：

```markdown
## Phase 1: 基础架构
- [x] 1.1 创建项目目录结构
- [x] 1.2 创建 TypeScript 类型定义
- [-] 1.3 创建默认配置常量    ← 当前正在执行
- [ ] 1.4 创建工具函数

## Phase 2: 核心模块
- [ ] 2.1 实现 Logger 基础类
- [ ] 2.2 实现控制台输出
```

### Phase 4: 实现与记录

**执行每个任务**：
1. 将任务标记为 `[-]` 进行中
2. 实现代码
3. 调用 `log-implementation` 记录详情
4. 将任务标记为 `[x]` 已完成

## MCP 工具详细用法

### 1. spec-workflow-guide

**目的**：获取完整工作流程指导

**调用时机**：每次开始 spec 开发时 **MUST** 调用

### 2. approvals 工具

#### 请求审批

```json
{
  "action": "request",
  "category": "spec",
  "categoryName": "{spec-name}",
  "type": "document",
  "title": "Review requirements.md",
  "filePath": ".spec-workflow/specs/{spec-name}/requirements.md"
}
```

#### 检查状态（轮询）

```json
{
  "action": "status",
  "approvalId": "{返回的 approvalId}"
}
```

**状态值**：
- `pending` - 等待审批
- `approved` - 已通过
- `rejected` - 已拒绝
- `needs-revision` - 需要修改

#### 清理审批记录（通过后必须调用）

```json
{
  "action": "delete",
  "approvalId": "{approvalId}"
}
```

### 3. spec-status

**目的**：查看规格详细状态

**调用时机**：恢复工作/检查进度时

### 4. log-implementation

**目的**：记录实现详情（CRITICAL - 必须包含 artifacts）

**关键参数**：

```json
{
  "specName": "spec-name",
  "taskId": "1.2.1",
  "summary": "实现了 xxx 功能",
  "filesModified": ["src/service.ts"],
  "filesCreated": ["src/handler.ts"],
  "statistics": { "linesAdded": 150, "linesRemoved": 10 },
  "artifacts": {
    "apiEndpoints": [{
      "method": "POST",
      "path": "/api/users",
      "purpose": "创建用户",
      "location": "src/api/users.ts:45"
    }],
    "components": [{
      "name": "UserForm",
      "type": "React",
      "purpose": "用户表单组件",
      "location": "src/components/UserForm.tsx"
    }],
    "functions": [{
      "name": "validateUser",
      "purpose": "验证用户数据",
      "signature": "(user: User) => ValidationResult",
      "location": "src/utils/validation.ts:23"
    }]
  }
}
```

**artifacts 类型**：
- `apiEndpoints` - API 端点
- `components` - UI 组件
- `functions` - 工具函数
- `classes` - 类
- `integrations` - 集成模式

### 5. steering-guide

**目的**：获取指导文档创建指南

**调用时机**：用户明确要求创建 steering 文档时

## 文件结构

```text
.spec-workflow/
 templates/                        # 模板文件（自动生成）
    requirements-template.md
    design-template.md
    tasks-template.md
 specs/
    {spec-name}/                  # kebab-case 命名
        requirements.md           # Phase 1
        design.md                 # Phase 2
        tasks.md                  # Phase 3
        Implementation Logs/      # Phase 4 实施记录
 steering/                         # 可选：项目级文档
     product.md
     tech.md
     structure.md
```

## 提示模板参考

### 创建规格

**简单请求**：
```
"创建一个用户认证的规格"
```

**详细请求**：
```
"创建一个名为 payment-processing 的规格，包含：
- 通过 Stripe 的信用卡支付
- PayPal 集成
- 退款处理
- 支付事件的 webhook 处理
- PCI 合规性考虑"
```

### 实现任务

**单个任务**：
```
"从 user-auth 规格实现任务 1.2"
```

**批量实现**：
```
"从 user-auth 规格实现所有数据库任务"
```

### 任务刷新（规格变更时）

```
"需求已更新。请刷新 tasks.md 以与当前的 requirements.md 和 design.md 保持一致。

更改内容：
- 删除了报告模块
- 将数据库从 MongoDB 更改为 PostgreSQL
- 添加了社交登录功能

请按照任务刷新过程：
1. 保留所有已完成和进行中的任务
2. 为数据库更改添加迁移任务
3. 删除报告模块的待处理任务
4. 为社交登录添加新任务"
```

## 审批最佳实践

### 提供有效反馈

**好的反馈**：

```
"身份验证流程应该使用 JWT 令牌而不是会话。
向 API 端点添加速率限制。
包含网络故障的错误处理。"
```

**糟糕的反馈**：

```
"这看起来不对。修复它。"
```

### 何时批准

- 需求完整且清晰
- 设计解决了所述问题
- 任务逻辑且全面
- 没有重大关注或差距

### 何时请求更改

- 缺少重要细节
- 规格不清楚
- 有更好的方法可用
- 需要与标准保持一致

## 高级模式

### 迁移场景处理

当架构变更影响已实现代码时：

**REST 到 GraphQL 迁移**：

```mermaid
flowchart TD
    A[保留已完成的 REST 端点任务] --> B[添加 GraphQL 架构定义任务]
    B --> C[添加解析器实现任务]
    C --> D[添加迁移任务包装现有 REST 逻辑]
    D --> E[添加客户端代码更新任务]
    E --> F[添加清理任务 - 验证后删除 REST]
```

**数据库迁移（如 MongoDB  PostgreSQL）**：

```mermaid
flowchart TD
    A[保留已完成的 MongoDB 任务] --> B[添加架构迁移任务]
    B --> C[添加连接逻辑替换任务]
    C --> D[添加查询语法更新任务]
    D --> E[添加数据迁移任务]
    E --> F[添加配置更新任务]
    F --> G[添加依赖清理任务]
```

### MVP 到完整功能

```mermaid
flowchart LR
    A[MVP 规格] --> B[实现核心功能]
    B --> C[创建增强规格]
    C --> D[增量构建]
    D --> E[保持向后兼容性]
```

## 最佳实践总结

1. **先获取流程** - 每次开始前调用 `spec-workflow-guide`
2. **逐步审批** - 一次只处理一个文档
3. **系统审批** - 只接受 Dashboard/VS Code 审批，不接受口头确认
4. **详细记录** - 实施后用 `log-implementation` 记录 artifacts
5. **搜索复用** - 实施前搜索 Implementation Logs 避免重复代码
6. **保持粒度** - 每个功能一个规格，避免过于宽泛
7. **顺序创建** - 永远不要跳过审批阶段

