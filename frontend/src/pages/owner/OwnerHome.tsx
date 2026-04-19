/**
 * 业主端 - 首页。
 * 顶部横幅、快捷服务入口、我的工单追踪、社区公告。
 */

import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ToolOutlined,
  DollarOutlined,
  NotificationOutlined,
  CustomerServiceOutlined,
  ClockCircleOutlined,
  BellOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';

interface WorkOrder {
  id: string;
  order_number: string;
  title: string;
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

const notices = [
  { id: '1', title: '关于小区道路施工的通知', time: '2026-03-15' },
  { id: '2', title: '2026年3月物业费缴纳提醒', time: '2026-03-10' },
  { id: '3', title: '春季绿化养护安排', time: '2026-03-08' },
];

export default function OwnerHome() {
  const username = useAuthStore((s) => s.username);
  const navigate = useNavigate();
  const [myOrders, setMyOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMyOrders();
  }, []);

  const fetchMyOrders = async () => {
    try {
      const res = await api.get('/work-orders', { params: { page: 1, size: 3 } });
      setMyOrders(res.data.items || []);
    } catch {
      setMyOrders([]);
    } finally {
      setLoading(false);
    }
  };

  const quickActions = [
    { icon: <ToolOutlined />, label: '物业报修', onClick: () => navigate('/owner/repair') },
    { icon: <DollarOutlined />, label: '在线缴费', onClick: () => navigate('/owner/payment') },
    { icon: <NotificationOutlined />, label: '通知公告', onClick: () => navigate('/owner/notices') },
    { icon: <CustomerServiceOutlined />, label: '联系物业', onClick: () => navigate('/owner/chat') },
  ];

  return (
    <div>
      {/* Top Bar */}
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">智驭社区</span>
        <BellOutlined
          style={{ fontSize: 20, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={() => navigate('/owner/notices')}
        />
      </div>

      {/* Banner */}
      <div className="mobile-banner">
        <div className="mobile-banner-title">欢迎回家，{username || '业主'}</div>
        <div className="mobile-banner-desc">您的智慧社区生活助手</div>
      </div>

      {/* Quick Actions */}
      <div className="mobile-section" style={{ marginTop: 16 }}>
        <div className="mobile-section-title">便捷服务</div>
      </div>
      <div className="mobile-quick-grid" style={{ marginBottom: 20 }}>
        {quickActions.map((item) => (
          <div key={item.label} className="mobile-quick-item" onClick={item.onClick}>
            <div className="mobile-quick-icon">{item.icon}</div>
            <span className="mobile-quick-label">{item.label}</span>
          </div>
        ))}
      </div>

      {/* My Orders */}
      <div className="mobile-section">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <span className="mobile-section-title" style={{ marginBottom: 0 }}>我的报修</span>
          <span
            style={{ fontSize: 13, color: 'var(--mobile-accent)', cursor: 'pointer' }}
            onClick={() => navigate('/owner/repair')}
          >
            查看全部
          </span>
        </div>
        <div className="mobile-card" style={{ padding: 0, overflow: 'hidden' }}>
          {loading ? (
            <div style={{ padding: 16 }}>
              {[1, 2].map((i) => (
                <div key={i} className="mobile-skeleton" style={{ height: 48, marginBottom: 8 }} />
              ))}
            </div>
          ) : myOrders.length === 0 ? (
            <div className="mobile-empty">
              <ClockCircleOutlined className="mobile-empty-icon" />
              <span>暂无报修记录</span>
            </div>
          ) : (
            myOrders.map((order) => (
              <div
                key={order.id}
                className="mobile-list-item"
                onClick={() => navigate('/owner/repair')}
                style={{ gap: 12, justifyContent: 'space-between' }}
              >
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-primary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {order.title}
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginTop: 2 }}>
                    {order.order_number}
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

      {/* Notices */}
      <div className="mobile-section">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <span className="mobile-section-title" style={{ marginBottom: 0 }}>社区公告</span>
          <span
            style={{ fontSize: 13, color: 'var(--mobile-accent)', cursor: 'pointer' }}
            onClick={() => navigate('/owner/notices')}
          >
            更多
          </span>
        </div>
        <div className="mobile-card" style={{ padding: 0, overflow: 'hidden' }}>
          {notices.map((n) => (
            <div key={n.id} className="mobile-list-item" style={{ justifyContent: 'space-between' }}>
              <span style={{ fontSize: 14, color: 'var(--text-primary)', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                {n.title}
              </span>
              <span style={{ fontSize: 12, color: 'var(--text-secondary)', flexShrink: 0, marginLeft: 12 }}>
                {n.time}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
