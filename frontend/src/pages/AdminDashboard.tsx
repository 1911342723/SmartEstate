import { useEffect, useState } from 'react';
import { Row, Col, Statistic, Table, Tag, message, Card, DatePicker } from 'antd';
import { motion } from 'framer-motion';
import ReactECharts from 'echarts-for-react';
import api from '../services/api';
import {
  PropertyIcon,
  WorkOrderIcon,
  MoneyIcon,
  AlertIcon,
  CheckCircleIcon,
  UserIcon,
  TrendUpIcon,
  TrendDownIcon,
  InspectionIcon,
} from '../components/icons/SvgIcons';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;

interface DashboardStats {
  totalProperties: number;
  activeWorkOrders: number;
  completedToday: number;
  urgentOrders: number;
  totalLedgerEntries: number;
  totalRevenue: number;
  totalExpense: number;
  totalInspections: number;
  propertyGrowth: number;
  orderGrowth: number;
}

interface RecentWorkOrder {
  id: string;
  order_number: string;
  title: string;
  fault_category: string;
  severity: string;
  status: string;
  created_at: string;
}

const statusLabels: Record<string, string> = {
  pending: '待处理',
  assigned: '已分配',
  in_progress: '处理中',
  completed: '已完成',
  reviewed: '已评价',
  cancelled: '已取消',
};

const containerVariants = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.06 } },
};

const cardVariants = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0, transition: { duration: 0.4 } },
};

export default function AdminDashboard() {
  const [stats, setStats] = useState<DashboardStats>({
    totalProperties: 0,
    activeWorkOrders: 0,
    completedToday: 0,
    urgentOrders: 0,
    totalLedgerEntries: 0,
    totalRevenue: 0,
    totalExpense: 0,
    totalInspections: 0,
    propertyGrowth: 0,
    orderGrowth: 0,
  });
  const [recentOrders, setRecentOrders] = useState<RecentWorkOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs, dayjs.Dayjs]>([
    dayjs().subtract(30, 'day'),
    dayjs(),
  ]);
  
  // 图表数据状态
  const [workOrderTrendData, setWorkOrderTrendData] = useState<{
    dates: string[];
    newOrders: number[];
    completedOrders: number[];
  }>({
    dates: [],
    newOrders: [],
    completedOrders: [],
  });
  
  const [orderCategoryData, setOrderCategoryData] = useState<Array<{ name: string; value: number }>>([]);
  
  const [financialTrendData, setFinancialTrendData] = useState<{
    months: string[];
    income: number[];
    expense: number[];
  }>({
    months: [],
    income: [],
    expense: [],
  });

  useEffect(() => {
    fetchDashboardData();
  }, [dateRange]);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      const days = dateRange[1].diff(dateRange[0], 'day');
      
      // 并行获取所有统计数据
      const [statsRes, trendRes, categoryRes, financialRes, recentOrdersRes] = await Promise.allSettled([
        api.get('/dashboard/stats', { params: { days } }),
        api.get('/dashboard/work-order-trend', { params: { days: 7 } }),
        api.get('/dashboard/order-category'),
        api.get('/dashboard/financial-trend', { params: { months: 6 } }),
        api.get('/work-orders', { params: { page: 1, size: 10 } }),
      ]);

      // 处理统计数据
      if (statsRes.status === 'fulfilled') {
        const data = statsRes.value.data;
        setStats({
          totalProperties: data.total_properties,
          activeWorkOrders: data.active_work_orders,
          completedToday: data.completed_today,
          urgentOrders: data.urgent_orders,
          totalLedgerEntries: data.total_ledger_entries,
          totalRevenue: data.total_revenue,
          totalExpense: data.total_expense,
          totalInspections: data.total_inspections,
          propertyGrowth: data.property_growth,
          orderGrowth: data.order_growth,
        });
      }

      // 处理工单趋势数据
      if (trendRes.status === 'fulfilled') {
        const data = trendRes.value.data;
        setWorkOrderTrendData({
          dates: data.dates,
          newOrders: data.new_orders,
          completedOrders: data.completed_orders,
        });
      }

      // 处理工单分类数据
      if (categoryRes.status === 'fulfilled') {
        const data = categoryRes.value.data;
        setOrderCategoryData(data.map((item: any) => ({
          name: item.name,
          value: item.value,
        })));
      }

      // 处理财务趋势数据
      if (financialRes.status === 'fulfilled') {
        const data = financialRes.value.data;
        setFinancialTrendData({
          months: data.months,
          income: data.income,
          expense: data.expense,
        });
      }

      // 处理近期工单
      if (recentOrdersRes.status === 'fulfilled') {
        setRecentOrders(recentOrdersRes.value.data.items);
      }
    } catch (error) {
      console.error('获取仪表盘数据失败:', error);
      message.error('获取仪表盘数据失败');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    {
      title: '总房产数',
      value: stats.totalProperties,
      icon: <PropertyIcon size={24} />,
      trend: stats.propertyGrowth,
      color: '#1890ff',
    },
    {
      title: '进行中工单',
      value: stats.activeWorkOrders,
      icon: <WorkOrderIcon size={24} />,
      trend: stats.orderGrowth,
      color: '#52c41a',
    },
    {
      title: '今日完成',
      value: stats.completedToday,
      icon: <CheckCircleIcon size={24} />,
      color: '#13c2c2',
    },
    {
      title: '待处理工单',
      value: stats.urgentOrders,
      icon: <AlertIcon size={24} />,
      color: '#fa8c16',
    },
    {
      title: '总收入',
      value: stats.totalRevenue,
      icon: <MoneyIcon size={24} />,
      prefix: '¥',
      precision: 2,
      color: '#eb2f96',
    },
    {
      title: '总支出',
      value: stats.totalExpense,
      icon: <MoneyIcon size={24} />,
      prefix: '¥',
      precision: 2,
      color: '#722ed1',
    },
    {
      title: '质检次数',
      value: stats.totalInspections,
      icon: <InspectionIcon size={24} />,
      color: '#fa541c',
    },
    {
      title: '财务流水',
      value: stats.totalLedgerEntries,
      icon: <UserIcon size={24} />,
      color: '#2f54eb',
    },
  ];

  const orderColumns = [
    { title: '工单号', dataIndex: 'order_number', key: 'order_number', width: 130 },
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    { title: '类别', dataIndex: 'fault_category', key: 'fault_category', width: 100 },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (v: string) => <Tag bordered={false}>{statusLabels[v] || v}</Tag>,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      render: (v: string) => new Date(v).toLocaleString('zh-CN'),
    },
  ];

  // 工单趋势图配置
  const workOrderTrendOption = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
      textStyle: { color: '#333' },
    },
    legend: {
      data: ['新增工单', '完成工单'],
      bottom: 0,
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: workOrderTrendData.dates.length > 0 ? workOrderTrendData.dates : ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
    },
    yAxis: {
      type: 'value',
    },
    series: [
      {
        name: '新增工单',
        type: 'line',
        smooth: true,
        data: workOrderTrendData.newOrders.length > 0 ? workOrderTrendData.newOrders : [0, 0, 0, 0, 0, 0, 0],
        itemStyle: { color: '#1890ff' },
        areaStyle: { color: 'rgba(24, 144, 255, 0.1)' },
      },
      {
        name: '完成工单',
        type: 'line',
        smooth: true,
        data: workOrderTrendData.completedOrders.length > 0 ? workOrderTrendData.completedOrders : [0, 0, 0, 0, 0, 0, 0],
        itemStyle: { color: '#52c41a' },
        areaStyle: { color: 'rgba(82, 196, 26, 0.1)' },
      },
    ],
  };

  // 工单分类饼图配置
  const orderCategoryOption = {
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center',
    },
    series: [
      {
        name: '工单类别',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2,
        },
        label: {
          show: false,
          position: 'center',
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold',
          },
        },
        labelLine: {
          show: false,
        },
        data: orderCategoryData.length > 0 
          ? orderCategoryData.map((item) => ({
              value: item.value,
              name: item.name,
              itemStyle: { 
                color: ['#1890ff', '#52c41a', '#fa8c16', '#722ed1', '#eb2f96', '#13c2c2'][
                  orderCategoryData.indexOf(item) % 6
                ]
              },
            }))
          : [
              { value: 0, name: '暂无数据', itemStyle: { color: '#d9d9d9' } },
            ],
      },
    ],
  };

  // 财务收支柱状图配置
  const financialBarOption = {
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: 'rgba(255, 255, 255, 0.95)',
      borderColor: '#e8e8e8',
    },
    legend: {
      data: ['收入', '支出'],
      bottom: 0,
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '10%',
      containLabel: true,
    },
    xAxis: {
      type: 'category',
      data: financialTrendData.months.length > 0 ? financialTrendData.months : ['1月', '2月', '3月', '4月', '5月', '6月'],
    },
    yAxis: {
      type: 'value',
    },
    series: [
      {
        name: '收入',
        type: 'bar',
        data: financialTrendData.income.length > 0 ? financialTrendData.income : [0, 0, 0, 0, 0, 0],
        itemStyle: { color: '#52c41a' },
      },
      {
        name: '支出',
        type: 'bar',
        data: financialTrendData.expense.length > 0 ? financialTrendData.expense : [0, 0, 0, 0, 0, 0],
        itemStyle: { color: '#f5222d' },
      },
    ],
  };

  return (
    <div>
      <motion.div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: 24,
        }}
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
      >
        <h2 style={{ fontSize: 24, fontWeight: 600, margin: 0, color: 'var(--text-primary)' }}>
          管理端数据大盘
        </h2>
        <RangePicker
          value={dateRange}
          onChange={(dates) => dates && setDateRange(dates as [dayjs.Dayjs, dayjs.Dayjs])}
          format="YYYY-MM-DD"
        />
      </motion.div>

      <motion.div variants={containerVariants} initial="hidden" animate="show">
        <Row gutter={[16, 16]}>
          {statCards.map((stat, index) => (
            <Col xs={24} sm={12} lg={6} key={stat.title}>
              <motion.div variants={cardVariants}>
                <Card
                  bordered={false}
                  className="glass-card"
                  style={{ height: '100%' }}
                  bodyStyle={{ padding: '20px' }}
                >
                  <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between' }}>
                    <div style={{ flex: 1 }}>
                      <div style={{ color: 'var(--text-secondary)', fontSize: 14, marginBottom: 8 }}>
                        {stat.title}
                      </div>
                      <Statistic
                        value={stat.value}
                        loading={loading}
                        prefix={stat.prefix}
                        precision={stat.precision}
                        valueStyle={{
                          fontSize: 24,
                          fontWeight: 600,
                          color: 'var(--text-primary)',
                        }}
                      />
                      {stat.trend !== undefined && (
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: 4,
                            marginTop: 8,
                            fontSize: 12,
                            color: stat.trend >= 0 ? '#52c41a' : '#f5222d',
                          }}
                        >
                          {stat.trend >= 0 ? <TrendUpIcon size={14} /> : <TrendDownIcon size={14} />}
                          <span>{Math.abs(stat.trend)}% 较上月</span>
                        </div>
                      )}
                    </div>
                    <div
                      style={{
                        width: 48,
                        height: 48,
                        borderRadius: 12,
                        background: `${stat.color}15`,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        color: stat.color,
                      }}
                    >
                      {stat.icon}
                    </div>
                  </div>
                </Card>
              </motion.div>
            </Col>
          ))}
        </Row>
      </motion.div>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={16}>
          <motion.div
            variants={cardVariants}
            initial="hidden"
            animate="show"
            transition={{ delay: 0.3 }}
          >
            <Card
              bordered={false}
              className="glass-card"
              title={<span style={{ fontSize: 16, fontWeight: 600 }}>工单趋势</span>}
            >
              <ReactECharts option={workOrderTrendOption} style={{ height: 300 }} />
            </Card>
          </motion.div>
        </Col>
        <Col xs={24} lg={8}>
          <motion.div
            variants={cardVariants}
            initial="hidden"
            animate="show"
            transition={{ delay: 0.35 }}
          >
            <Card
              bordered={false}
              className="glass-card"
              title={<span style={{ fontSize: 16, fontWeight: 600 }}>工单分类</span>}
            >
              <ReactECharts option={orderCategoryOption} style={{ height: 300 }} />
            </Card>
          </motion.div>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col xs={24} lg={12}>
          <motion.div
            variants={cardVariants}
            initial="hidden"
            animate="show"
            transition={{ delay: 0.4 }}
          >
            <Card
              bordered={false}
              className="glass-card"
              title={<span style={{ fontSize: 16, fontWeight: 600 }}>财务收支</span>}
            >
              <ReactECharts option={financialBarOption} style={{ height: 300 }} />
            </Card>
          </motion.div>
        </Col>
        <Col xs={24} lg={12}>
          <motion.div
            variants={cardVariants}
            initial="hidden"
            animate="show"
            transition={{ delay: 0.45 }}
          >
            <Card
              bordered={false}
              className="glass-card"
              title={<span style={{ fontSize: 16, fontWeight: 600 }}>近期工单</span>}
              bodyStyle={{ padding: '16px 0' }}
            >
              <Table
                columns={orderColumns}
                dataSource={recentOrders}
                rowKey="id"
                loading={loading}
                pagination={false}
                size="small"
                style={{ background: 'transparent' }}
              />
            </Card>
          </motion.div>
        </Col>
      </Row>
    </div>
  );
}
