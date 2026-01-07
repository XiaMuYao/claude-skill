---
name: postgresql-optimization
description: PostgreSQL 数据库设计与优化指南。当任务涉及数据库设计、表结构、索引策略、查询优化或性能调优时触发。适用于：(1) 创建新数据表，(2) 设计索引策略，(3) 优化慢查询，(4) 多对多关系设计，(5) 分区表设计，(6) 权限管理 GRANT 授权。
---

# PostgreSQL Optimization - 数据库优化

> 表设计、索引策略、查询优化、性能调优

## 概述

本 Skill 提供 PostgreSQL 数据库设计和优化的最佳实践，涵盖表结构、索引、查询优化和性能调优。

## 核心原则

### 1. 表设计规范

#### 主键设计
```sql
-- ✅ 使用 SERIAL 或 BIGSERIAL 自增主键
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ✅ 使用 UUID（分布式系统）
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id BIGINT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL
);

-- ❌ 避免使用业务字段作为主键
CREATE TABLE users (
    email VARCHAR(255) PRIMARY KEY,  -- 不推荐
    name VARCHAR(100)
);
```

#### 字段类型选择
```sql
-- ✅ 合适的数据类型
CREATE TABLE products (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,              -- 字符串限定长度
    description TEXT,                         -- 长文本用 TEXT
    price DECIMAL(10, 2) NOT NULL,           -- 货币用 DECIMAL
    stock_quantity INTEGER NOT NULL,          -- 数量用 INTEGER
    is_active BOOLEAN DEFAULT TRUE,           -- 布尔值
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),  -- 带时区时间戳
    metadata JSONB                            -- JSON 数据用 JSONB
);

-- ❌ 避免
CREATE TABLE products (
    price FLOAT,              -- 货币不要用 FLOAT
    created_at VARCHAR(50),   -- 时间不要用 VARCHAR
    metadata TEXT             -- JSON 不要用 TEXT
);
```

#### 外键约束
```sql
-- ✅ 定义外键关系
CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- 外键约束 + 级联删除
    CONSTRAINT fk_user
        FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE
);

-- ✅ 复合外键
CREATE TABLE order_items (
    id BIGSERIAL PRIMARY KEY,
    order_id BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    quantity INTEGER NOT NULL,
    
    CONSTRAINT fk_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    CONSTRAINT fk_product FOREIGN KEY (product_id) REFERENCES products(id)
);
```

#### 约束和默认值
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    age INTEGER CHECK (age >= 0 AND age <= 150),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'banned')),
    created_at TIMESTAMPTZ DEFAULT NOW() NOT NULL,
    updated_at TIMESTAMPTZ DEFAULT NOW() NOT NULL
);
```

## 索引策略

### 1. 基本索引类型

#### B-Tree 索引（默认）
```sql
-- ✅ 单列索引
CREATE INDEX idx_users_email ON users(email);

-- ✅ 复合索引（顺序很重要）
CREATE INDEX idx_orders_user_created ON orders(user_id, created_at DESC);

-- ✅ 部分索引（条件索引）
CREATE INDEX idx_active_users ON users(email) WHERE is_active = TRUE;

-- ✅ 表达式索引
CREATE INDEX idx_users_lower_email ON users(LOWER(email));
```

#### 唯一索引
```sql
-- ✅ 保证唯一性
CREATE UNIQUE INDEX idx_users_email_unique ON users(email);

-- ✅ 部分唯一索引
CREATE UNIQUE INDEX idx_active_users_email 
ON users(email) 
WHERE deleted_at IS NULL;
```

#### GIN 索引（全文搜索、JSONB、数组）
```sql
-- ✅ JSONB 索引
CREATE INDEX idx_products_metadata ON products USING GIN(metadata);

-- ✅ 全文搜索索引
CREATE INDEX idx_posts_search ON posts USING GIN(to_tsvector('english', content));

-- ✅ 数组索引
CREATE INDEX idx_users_tags ON users USING GIN(tags);
```

#### GiST 索引（地理数据、范围类型）
```sql
-- ✅ 地理位置索引
CREATE INDEX idx_locations_point ON locations USING GIST(coordinates);

-- ✅ 范围索引
CREATE INDEX idx_events_period ON events USING GIST(event_period);
```

### 2. 索引设计原则

#### 外键必须有索引
```sql
-- ✅ 外键字段创建索引
CREATE TABLE orders (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE INDEX idx_orders_user_id ON orders(user_id);  -- 必须！
```

#### 复合索引的列顺序
```sql
-- 查询: WHERE user_id = ? AND created_at > ?
-- ✅ 正确顺序：等值查询在前
CREATE INDEX idx_orders_user_created ON orders(user_id, created_at);

-- ❌ 错误顺序
CREATE INDEX idx_orders_created_user ON orders(created_at, user_id);
```

#### 覆盖索引（Covering Index）
```sql
-- 查询: SELECT id, email, name FROM users WHERE is_active = TRUE
-- ✅ 包含所有查询字段，避免回表
CREATE INDEX idx_users_active_covering 
ON users(is_active) 
INCLUDE (email, name);
```

## 查询优化

### 1. 使用 EXPLAIN ANALYZE

```sql
-- 分析查询执行计划
EXPLAIN ANALYZE
SELECT u.name, o.total_amount
FROM users u
JOIN orders o ON u.id = o.user_id
WHERE u.is_active = TRUE
  AND o.created_at > NOW() - INTERVAL '30 days';
```

**关注指标**：
- **Seq Scan**: 全表扫描（需要优化）
- **Index Scan**: 索引扫描（好）
- **Index Only Scan**: 仅索引扫描（最好）
- **Execution Time**: 执行时间

### 2. 避免 N+1 查询

```sql
-- ❌ N+1 查询（在应用层循环）
SELECT * FROM users WHERE is_active = TRUE;
-- 然后对每个用户执行：
-- SELECT * FROM orders WHERE user_id = ?

-- ✅ JOIN 一次性获取
SELECT u.*, o.*
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
WHERE u.is_active = TRUE;

-- ✅ 或使用子查询聚合
SELECT u.*, 
       (SELECT COUNT(*) FROM orders WHERE user_id = u.id) as order_count
FROM users u
WHERE u.is_active = TRUE;
```

### 3. 分页优化

```sql
-- ❌ OFFSET 在大数据量时很慢
SELECT * FROM orders
ORDER BY created_at DESC
LIMIT 20 OFFSET 10000;

-- ✅ 使用游标分页（Keyset Pagination）
SELECT * FROM orders
WHERE created_at < '2024-01-01'  -- 上一页最后一条的 created_at
ORDER BY created_at DESC
LIMIT 20;

-- ✅ 使用主键分页
SELECT * FROM orders
WHERE id < 12345  -- 上一页最后一条的 id
ORDER BY id DESC
LIMIT 20;
```

### 4. 批量操作

```sql
-- ❌ 逐条插入
INSERT INTO users (name, email) VALUES ('Alice', 'alice@example.com');
INSERT INTO users (name, email) VALUES ('Bob', 'bob@example.com');

-- ✅ 批量插入
INSERT INTO users (name, email) VALUES
    ('Alice', 'alice@example.com'),
    ('Bob', 'bob@example.com'),
    ('Charlie', 'charlie@example.com');

-- ✅ 批量更新
UPDATE users
SET updated_at = NOW()
WHERE id IN (1, 2, 3, 4, 5);
```

## 多对多关系设计

### 关联表设计

```sql
-- ✅ 多对多关联表
CREATE TABLE students (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE courses (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

CREATE TABLE student_courses (
    id BIGSERIAL PRIMARY KEY,
    student_id BIGINT NOT NULL,
    course_id BIGINT NOT NULL,
    enrolled_at TIMESTAMPTZ DEFAULT NOW(),
    
    -- 外键
    CONSTRAINT fk_student FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    CONSTRAINT fk_course FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    
    -- 防止重复注册
    CONSTRAINT unique_student_course UNIQUE (student_id, course_id)
);

-- ✅ 创建外键索引
CREATE INDEX idx_student_courses_student ON student_courses(student_id);
CREATE INDEX idx_student_courses_course ON student_courses(course_id);
```

## 性能优化技巧

### 1. 使用物化视图

```sql
-- ✅ 创建物化视图缓存复杂查询结果
CREATE MATERIALIZED VIEW user_order_stats AS
SELECT 
    u.id,
    u.name,
    COUNT(o.id) as order_count,
    SUM(o.total_amount) as total_spent
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name;

-- 创建索引
CREATE INDEX idx_user_order_stats_id ON user_order_stats(id);

-- 刷新视图
REFRESH MATERIALIZED VIEW CONCURRENTLY user_order_stats;
```

### 2. 分区表（Partitioning）

```sql
-- ✅ 按时间分区
CREATE TABLE orders (
    id BIGSERIAL,
    user_id BIGINT NOT NULL,
    total_amount DECIMAL(10, 2),
    created_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);

-- 创建分区
CREATE TABLE orders_2024_01 PARTITION OF orders
    FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');

CREATE TABLE orders_2024_02 PARTITION OF orders
    FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
```

### 3. 使用 VACUUM 和 ANALYZE

```sql
-- 清理死行
VACUUM ANALYZE users;

-- 自动 VACUUM（确保已启用）
ALTER TABLE users SET (autovacuum_enabled = true);
```

## GRANT 授权模板

```sql
-- ✅ 授予表权限
GRANT SELECT, INSERT, UPDATE, DELETE ON public.users TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.orders TO app_user;

-- ✅ 授予序列权限（自增 ID）
GRANT USAGE, SELECT ON SEQUENCE public.users_id_seq TO app_user;
GRANT USAGE, SELECT ON SEQUENCE public.orders_id_seq TO app_user;

-- ✅ 授予 schema 权限
GRANT USAGE ON SCHEMA public TO app_user;

-- ✅ 只读用户
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user;
```

## 检查清单

**表设计**：
- [ ] 主键使用 BIGSERIAL 或 UUID？
- [ ] 字段类型是否合适（DECIMAL for money, TIMESTAMPTZ for time）？
- [ ] 外键是否定义了约束？
- [ ] 是否有必要的 CHECK 约束？

**索引**：
- [ ] 所有外键字段是否有索引？
- [ ] 常用查询字段是否有索引？
- [ ] 复合索引列顺序是否正确？
- [ ] 是否使用了部分索引减少索引大小？

**查询优化**：
- [ ] 是否避免了 N+1 查询？
- [ ] 分页是否使用游标而非 OFFSET？
- [ ] 是否使用了 EXPLAIN ANALYZE 分析？

**权限**：
- [ ] 是否执行了 GRANT 授权？
- [ ] 序列（SEQUENCE）是否也授权了？

## 常用维护命令

```sql
-- 查看表大小
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- 查看索引使用情况
SELECT 
    schemaname,
    tablename,
    indexname,
    idx_scan,
    idx_tup_read,
    idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

-- 查看慢查询
SELECT 
    query,
    calls,
    total_time,
    mean_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;
```
