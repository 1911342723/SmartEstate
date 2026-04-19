# 数据大盘模块

## 功能概述

数据大盘模块提供物业管理系统的核心统计数据和可视化图表，包括：

- 房产、工单、财务、质检等核心指标统计
- 工单趋势分析（7天/30天）
- 工单分类分布
- 财务收支趋势（6个月/12个月）
- 增长率计算

## API 端点

### 1. 获取统计数据

```
GET /api/v1/dashboard/stats?days=30
```

**参数：**
- `days`: 统计天数范围（1-365，默认30）

**响应：**
```json
{
  "total_properties": 120,
  "active_work_orders": 15,
  "completed_today": 8,
  "urgent_orders": 5,
  "total_ledger_entries": 450,
  "total_revenue": 125000.50,
  "total_expense": 68000.00,
  "total_inspections": 89,
  "property_growth": 5.2,
  "order_growth": -2.3
}
```

### 2. 获取工单趋势

```
GET /api/v1/dashboard/work-order-trend?days=7
```

**参数：**
- `days`: 天数（1-30，默认7）

**响应：**
```json
{
  "dates": ["03-09", "03-10", "03-11", "03-12", "03-13", "03-14", "03-15"],
  "new_orders": [12, 15, 10, 18, 22, 14, 16],
  "completed_orders": [8, 12, 14, 10, 16, 18, 20]
}
```

### 3. 获取工单分类分布

```
GET /api/v1/dashboard/order-category
```

**响应：**
```json
[
  {"name": "水电维修", "value": 35},
  {"name": "设施维护", "value": 28},
  {"name": "清洁服务", "value": 22},
  {"name": "其他", "value": 15}
]
```

### 4. 获取财务趋势

```
GET /api/v1/dashboard/financial-trend?months=6
```

**参数：**
- `months`: 月数（1-12，默认6）

**响应：**
```json
{
  "months": ["1月", "2月", "3月", "4月", "5月", "6月"],
  "income": [32000, 35000, 38000, 42000, 45000, 48000],
  "expense": [18000, 20000, 22000, 25000, 28000, 30000]
}
```

## 前端使用

在前端访问管理端数据大盘：

```
http://localhost:5173/admin-dashboard
```

或在导航菜单中点击"管理端大盘"。

## 数据计算说明

### 增长率计算

- **房产增长率**: `(当前房产数 - 上月房产数) / 上月房产数 * 100%`
- **工单增长率**: `(当前周期工单数 - 上个周期工单数) / 上个周期工单数 * 100%`

### 统计范围

- 默认统计最近30天的数据
- 可通过 `days` 参数自定义统计范围
- 财务趋势按自然月统计

## 权限要求

所有数据大盘API需要用户登录认证（JWT Token）。

## 依赖模块

- `modules.property`: 房产数据
- `modules.work_order`: 工单数据
- `modules.financial`: 财务数据
- `modules.qa_inspection`: 质检数据
