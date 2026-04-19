import { useEffect, useState } from 'react';
import { Row, Col, Statistic, Table, Tag, message } from 'antd';
import { motion } from 'framer-motion';
import api from '../services/api';
import {
  PropertyIcon,
  WorkOrderIcon,
  MoneyIcon,
  AlertIcon,
  CheckCircleIcon,
} from '../components/icons/SvgIcons';

interface DashboardStats {
  totalProperties: number;
  activeWorkOrders: number;
  completedToday: number;
  urgentOrders: number;
  totalLedgerEntries: number;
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
  show: { opacity: 1, transition: { staggerChildren: 0.08 } },
};

const cardVariants = {
  hidden: { opacity: 0, y: 15 },
  show: { opacity: 1, y: 0, transition: { duration: 0.3 } },
};

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats>({
    totalProperties: 0,
    activeWorkOrders: 0,
    completedToday: 0,
    urgentOrders: 0,
    totalLedgerEntries: 0,
  });
  const [recentOrders, setRecentOrders] = useState<RecentWorkOrder[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      // 并行获取多个数据源
      const [propRes, allOrdersRes, activeOrdersRes, urgentRes, ledgerRes] = await Promise.allSettled([
        api.get('/properties', { params: { page: 1, size: 1 } }),
        api.get('/work-orders', { params: { page: 1, size: 5 } }),
        api.get('/work-orders', { params: { status: 'in_progress', page: 1, size: 1 } }),
        api.get('/work-orders', { params: { status: 'pending', page: 1, size: 1 } }),
        api.get('/financial/ledger', { params: { page: 1, size: 1 } }),
      ]);

      const newStats: DashboardStats = {
        totalProperties: propRes.status === 'fulfilled' ? propRes.value.data.total : 0,
        activeWorkOrders: activeOrdersRes.status === 'fulfilled' ? activeOrdersRes.value.data.total : 0,
        completedToday: 0,
        urgentOrders: urgentRes.status === 'fulfilled' ? urgentRes.value.data.total : 0,
        totalLedgerEntries: ledgerRes.status === 'fulfilled' ? ledgerRes.value.data.total : 0,
      };

      // 计算今日完成数
      if (allOrdersRes.status === 'fulfilled') {
        const allItems = allOrdersRes.value.data.items as RecentWorkOrder[];
        setRecentOrders(allItems);
        const today = new Date().toDateString();
        newStats.completedToday = allItems.filter(
          (o) => o.status === 'completed' && new Date(o.created_at).toDateString() === today,
        ).length;
      }

      setStats(newStats);
    } catch {
      message.error('获取仪表盘数据失败');
    } finally {
      setLoading(false);
    }
  };

  const statCards = [
    { title: '总房产数', value: stats.totalProperties, icon: <PropertyIcon size={20} />, color: '#1890ff' },
    { title: '进行中工单', value: stats.activeWorkOrders, icon: <WorkOrderIcon size={20} />, color: '#52c41a' },
    { title: '今日完成', value: stats.completedToday, icon: <CheckCircleIcon size={20} />, color: '#13c2c2' },
    { title: '待处理工单', value: stats.urgentOrders, icon: <AlertIcon size={20} />, color: '#fa8c16' },
    { title: '财务流水', value: stats.totalLedgerEntries, icon: <MoneyIcon size={20} />, color: '#722ed1' },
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

  return (
    <div>
      <motion.h2
        style={{ fontSize: 24, fontWeight: 600, marginBottom: 24, color: 'var(--text-primary)' }}
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
      >
        仪表盘
      </motion.h2>

      <motion.div variants={containerVariants} initial="hidden" animate="show">
        <Row gutter={[16, 16]}>
          {statCards.map((stat) => (
            <Col xs={24} sm={12} lg={8} xl={4} key={stat.title}>
              <motion.div variants={cardVariants} className="glass-card" style={{ padding: 20 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div
                    style={{
                      width: 40,
                      height: 40,
                      borderRadius: 8,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: 18,
                      color: stat.color,
                      background: `${stat.color}15`,
                    }}
                  >
                    {stat.icon}
                  </div>
                  <div>
                    <div style={{ color: 'var(--text-secondary)', fontSize: 13, marginBottom: 4 }}>{stat.title}</div>
                    <Statistic
                      value={stat.value}
                      loading={loading}
                      valueStyle={{
                        fontSize: 22,
                        fontWeight: 600,
                        color: 'var(--text-primary)',
                        lineHeight: 1,
                      }}
                    />
                  </div>
                </div>
              </motion.div>
            </Col>
          ))}
        </Row>
      </motion.div>

      <Row gutter={[16, 16]} style={{ marginTop: 24 }}>
        <Col xs={24}>
          <motion.div
            className="glass-card"
            style={{ padding: 24 }}
            initial={{ opacity: 0, y: 15 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <h3 style={{ fontSize: 16, fontWeight: 600, marginBottom: 16, color: 'var(--text-primary)' }}>
              近期工单
            </h3>
            <Table
              columns={orderColumns}
              dataSource={recentOrders}
              rowKey="id"
              loading={loading}
              pagination={false}
              size="small"
              style={{ background: 'transparent' }}
            />
          </motion.div>
        </Col>
      </Row>
    </div>
  );
}
