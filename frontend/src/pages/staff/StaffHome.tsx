/**
 * 物业端 - 首页。
 * 展示今日统计、快捷入口和近期工单。
 */

import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ToolOutlined,
  SafetyCertificateOutlined,
  ScanOutlined,
  AlertOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  BellOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';

interface WorkOrder {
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

export default function StaffHome() {
  const username = useAuthStore((s) => s.username);
  const navigate = useNavigate();
  const [stats, setStats] = useState({ pending: 0, inProgress: 0, completedToday: 0 });
  const [recentOrders, setRecentOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [pendingRes, progressRes, recentRes] = await Promise.allSettled([
        api.get('/work-orders', { params: { status: 'pending', page: 1, size: 1 } }),
        api.get('/work-orders', { params: { status: 'in_progress', page: 1, size: 1 } }),
        api.get('/work-orders', { params: { page: 1, size: 5 } }),
      ]);

      setStats({
        pending: pendingRes.status === 'fulfilled' ? pendingRes.value.data.total : 0,
        inProgress: progressRes.status === 'fulfilled' ? progressRes.value.data.total : 0,
        completedToday: 0,
      });

      if (recentRes.status === 'fulfilled') {
        setRecentOrders(recentRes.value.data.items || []);
      }
    } catch {
      // silent fail
    } finally {
      setLoading(false);
    }
  };

  const quickActions = [
    { icon: <ToolOutlined />, label: '接单', onClick: () => navigate('/staff/work-orders') },
    { icon: <SafetyCertificateOutlined />, label: '巡检', onClick: () => navigate('/staff/inspection') },
    { icon: <ScanOutlined />, label: '扫码', onClick: () => {} },
    { icon: <AlertOutlined />, label: '上报', onClick: () => navigate('/staff/work-orders') },
  ];

  const hour = new Date().getHours();
  const greeting = hour < 12 ? '上午好' : hour < 18 ? '下午好' : '晚上好';

  return (
    <div>
      {/* Top Bar */}
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">工作台</span>
        <BellOutlined
          style={{ fontSize: 20, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={() => navigate('/staff/messages')}
        />
      </div>

      {/* Banner */}
      <div className="mobile-banner">
        <div className="mobile-banner-title">{greeting}，{username || '工作人员'}</div>
        <div className="mobile-banner-desc">
          今日待处理 {stats.pending} 项 | 进行中 {stats.inProgress} 项
        </div>
      </div>

      {/* Stats */}
      <div className="mobile-section" style={{ marginTop: 16 }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10 }}>
          <div className="mobile-stat-card">
            <span className="stat-value">{loading ? '-' : stats.pending}</span>
            <span className="stat-label">待处理</span>
          </div>
          <div className="mobile-stat-card">
            <span className="stat-value">{loading ? '-' : stats.inProgress}</span>
            <span className="stat-label">进行中</span>
          </div>
          <div className="mobile-stat-card">
            <span className="stat-value">{loading ? '-' : stats.completedToday}</span>
            <span className="stat-label">今日完成</span>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="mobile-section">
        <div className="mobile-section-title">快捷入口</div>
      </div>
      <div className="mobile-quick-grid" style={{ marginBottom: 20 }}>
        {quickActions.map((item) => (
          <div key={item.label} className="mobile-quick-item" onClick={item.onClick}>
            <div className="mobile-quick-icon">{item.icon}</div>
            <span className="mobile-quick-label">{item.label}</span>
          </div>
        ))}
      </div>

      {/* Recent Orders */}
      <div className="mobile-section">
        <div className="mobile-section-title">近期工单</div>
        <div className="mobile-card" style={{ padding: 0, overflow: 'hidden' }}>
          {loading ? (
            <div style={{ padding: 16 }}>
              {[1, 2, 3].map((i) => (
                <div key={i} className="mobile-skeleton" style={{ height: 48, marginBottom: 8 }} />
              ))}
            </div>
          ) : recentOrders.length === 0 ? (
            <div className="mobile-empty">
              <ClockCircleOutlined className="mobile-empty-icon" />
              <span>暂无工单</span>
            </div>
          ) : (
            recentOrders.map((order) => (
              <div
                key={order.id}
                className="mobile-list-item"
                onClick={() => navigate('/staff/work-orders')}
                style={{ gap: 12, justifyContent: 'space-between' }}
              >
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 4, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {order.title}
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                    {order.order_number} | {order.fault_category}
                  </div>
                </div>
                <span className={`mobile-tag ${order.status}`}>
                  {statusLabels[order.status] || order.status}
                </span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
