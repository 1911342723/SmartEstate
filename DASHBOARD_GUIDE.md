# 管理端数据大盘使用指南

## 功能概述

管理端数据大盘是一个全新的可视化数据分析页面，提供物业管理系统的核心业务指标和趋势分析。

## 主要特性

### 1. 核心指标卡片

显示8个关键业务指标：
- 总房产数（含增长率）
- 进行中工单（含增长率）
- 今日完成工单数
- 待处理工单数
- 总收入（可选时间范围）
- 总支出（可选时间范围）
- 质检次数
- 财务流水总数

每个指标卡片包含：
- SVG图标（替代emoji）
- 数值统计
- 增长趋势（部分指标）
- 彩色背景标识

### 2. 工单趋势图

- 折线图展示最近7天的工单趋势
- 包含"新增工单"和"完成工单"两条曲线
- 支持平滑曲线和区域填充
- 实时数据更新

### 3. 工单分类饼图

- 环形饼图展示工单类别分布
- 自动从数据库统计各类别占比
- 支持鼠标悬停查看详情
- 动态颜色分配

### 4. 财务收支柱状图

- 柱状图展示最近6个月的收支情况
- 绿色柱表示收入，红色柱表示支出
- 按自然月统计
- 支持tooltip详情展示

### 5. 近期工单列表

- 表格展示最近10条工单
- 包含工单号、标题、类别、状态、创建时间
- 支持状态标签显示
- 实时数据同步

## 使用方法

### 访问页面

1. 登录系统后，在左侧导航菜单点击"管理端大盘"
2. 或直接访问：`http://localhost:5173/admin-dashboard`

### 时间范围筛选

页面右上角提供日期范围选择器：
- 默认显示最近30天的数据
- 可自定义选择任意日期范围
- 选择后自动刷新所有统计数据

### 数据刷新

- 页面加载时自动获取最新数据
- 修改日期范围后自动刷新
- 所有API调用并行执行，提升加载速度

## 技术实现

### 前端技术栈

- React + TypeScript
- Ant Design（UI组件）
- ECharts（图表库）
- Framer Motion（动画）
- Axios（HTTP请求）

### 后端API

所有数据通过以下API获取：

```
GET /api/v1/dashboard/stats              # 统计数据
GET /api/v1/dashboard/work-order-trend   # 工单趋势
GET /api/v1/dashboard/order-category     # 工单分类
GET /api/v1/dashboard/financial-trend    # 财务趋势
GET /api/v1/work-orders                  # 近期工单
```

### SVG图标

所有图标使用自定义SVG组件，位于：
```
frontend/src/components/icons/SvgIcons.tsx
```

包含的图标：
- PropertyIcon（房产）
- WorkOrderIcon（工单）
- MoneyIcon（财务）
- AlertIcon（警告）
- CheckCircleIcon（完成）
- UserIcon（用户）
- TrendUpIcon（上升趋势）
- TrendDownIcon（下降趋势）
- ChartIcon（图表）
- InspectionIcon（质检）
- CalendarIcon（日历）
- ChatIcon（聊天）
- BookIcon（书籍）

## 数据说明

### 增长率计算

- **房产增长率**：对比上个统计周期的房产数量变化
- **工单增长率**：对比上个统计周期的工单数量变化
- 正值显示绿色上升箭头，负值显示红色下降箭头

### 统计范围

- 默认统计最近30天
- 财务数据按自然月统计
- 工单趋势按天统计
- 所有时间均使用UTC时区

## 开发指南

### 添加新的统计指标

1. 在后端 `backend/modules/dashboard/schemas.py` 添加字段
2. 在 `backend/modules/dashboard/use_cases/get_statistics.py` 实现统计逻辑
3. 在前端 `frontend/src/pages/AdminDashboard.tsx` 添加卡片展示

### 添加新的图表

1. 在后端创建新的API端点
2. 在前端添加状态管理
3. 配置ECharts图表选项
4. 在页面中渲染图表组件

### 自定义SVG图标

在 `frontend/src/components/icons/SvgIcons.tsx` 中添加新的图标组件：

```typescript
export const NewIcon: React.FC<IconProps> = ({ size = 24, color = 'currentColor', className }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" className={className}>
    {/* SVG路径 */}
  </svg>
);
```

## 性能优化

- 使用 `Promise.allSettled` 并行请求多个API
- 图表数据缓存，避免重复计算
- 使用 Framer Motion 的 `staggerChildren` 实现流畅动画
- 懒加载图表组件

## 浏览器兼容性

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 故障排查

### 数据不显示

1. 检查后端服务是否正常运行
2. 查看浏览器控制台是否有API错误
3. 确认用户已登录且有权限
4. 检查数据库中是否有测试数据

### 图表显示异常

1. 确认ECharts库已正确安装
2. 检查图表配置选项是否正确
3. 查看数据格式是否符合要求

### 性能问题

1. 减少统计时间范围
2. 优化数据库查询索引
3. 启用API响应缓存

## 未来规划

- [ ] 添加实时数据推送（WebSocket）
- [ ] 支持自定义仪表盘布局
- [ ] 导出报表功能（PDF/Excel）
- [ ] 更多维度的数据分析
- [ ] 移动端适配优化
- [ ] 数据对比功能（同比/环比）
