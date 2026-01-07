---
name: mermaid-diagrams
description: Mermaid 图表绘制规范。当需要在 Markdown 中创建流程图、架构图、时序图、状态图等可视化图表时触发。适用于：(1) 设计文档中的架构图，(2) 流程说明，(3) 系统交互图，(4) 状态流转图。避免使用 ASCII 字符画，使用 Mermaid 语法。
---

# Mermaid 流程图规范

## 问题描述

在 Markdown 文档中绘制流程图、架构图时，应该使用 **Mermaid** 语法，而不是 ASCII 艺术字符画。

## 为什么使用 Mermaid

1. **可维护性**：代码形式，易于修改
2. **可渲染性**：支持 GitHub、VS Code、Obsidian 等主流工具
3. **美观性**：自动布局，样式统一
4. **可读性**：源码也是可读的

## Mermaid 语法示例

### 流程图 (flowchart)

```mermaid
flowchart TD
    A[用户绘画] --> B[PS 事件触发]
    B --> C{事件类型}
    C -->|像素变化| D[截图引擎]
    C -->|文档切换| E[文档追踪器]
    D --> F[存储管理器]
    E --> F
```

### 架构图 (graph)

```mermaid
graph LR
    subgraph UI Layer
        A[MainPanel]
        B[SettingsUI]
    end
    
    subgraph Service Layer
        C[DocumentSvc]
        D[StorageSvc]
    end
    
    subgraph Core Layer
        E[ScreenshotEngine]
        F[TimeTracker]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
```

### 时序图 (sequenceDiagram)

```mermaid
sequenceDiagram
    participant User
    participant Plugin
    participant PS as Photoshop
    participant FS as FileSystem
    
    User->>PS: 绘画操作
    PS->>Plugin: imageChanged 事件
    Plugin->>PS: getPixels()
    PS-->>Plugin: 像素数据
    Plugin->>FS: 保存截图
```

### 状态图 (stateDiagram)

```mermaid
stateDiagram-v2
    [*] --> Idle: 插件启动
    Idle --> Recording: 开始录制
    Recording --> Paused: 用户空闲
    Paused --> Recording: 用户操作
    Recording --> Idle: 停止录制
    Idle --> [*]: 插件关闭
```

## 错误示例（不要使用）

```
❌ ASCII 艺术字符画：

┌─────────────────┐
│   Component A   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   Component B   │
└─────────────────┘
```

## 正确示例

```mermaid
flowchart TD
    A[Component A] --> B[Component B]
```

## 规则总结

1. **流程图/架构图**：使用 `flowchart` 或 `graph`
2. **时序图**：使用 `sequenceDiagram`
3. **状态图**：使用 `stateDiagram-v2`
4. **类图**：使用 `classDiagram`

## 检查清单

在创建设计文档前：

- [ ] 流程图是否使用 Mermaid 语法？
- [ ] 架构图是否使用 Mermaid 语法？
- [ ] 是否避免了 ASCII 字符画？

## 日期

2024-12-31 记录此规范
