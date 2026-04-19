/**
 * 物业端 - 工单管理页。
 * 支持状态Tab筛选、工单列表和展开详情。
 */

import { useEffect, useState, useCallback } from 'react';
import {
  ClockCircleOutlined,
  CheckCircleOutlined,
  RightOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import api from '../../services/api';

interface WorkOrder {
  id: string;
  order_number: string;
  title: string;
  description: string;
  fault_category: string;
  severity: string;
  priority: string;
  status: string;
  image_urls: string[] | null;
  reporter_id: string;
  assignee_id: string | null;
  property_id: string;
  created_at: string;
  assigned_at: string | null;
  completed_at: string | null;
  rating: number | null;
}

const statusLabels: Record<string, string> = {
  pending: '待处理',
  assigned: '已分配',
  in_progress: '处理中',
  completed: '已完成',
  reviewed: '已评价',
  cancelled: '已取消',
};

const severityLabels: Record<string, string> = {
  critical: '紧急',
  high: '高',
  moderate: '中',
  low: '低',
};

const filterTabs = [
  { key: '', label: '全部' },
  { key: 'pending', label: '待处理' },
  { key: 'in_progress', label: '进行中' },
  { key: 'completed', label: '已完成' },
];

export default function StaffWorkOrders() {
  const [orders, setOrders] = useState<WorkOrder[]>([]);
  const [total, setTotal] = useState(0);
  const [activeTab, setActiveTab] = useState('');
  const [loading, setLoading] = useState(true);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [updating, setUpdating] = useState<string | null>(null);

  const fetchOrders = useCallback(async (status?: string) => {
    setLoading(true);
    try {
      const params: Record<string, any> = { page: 1, size: 50 };
      if (status) params.status = status;
      const res = await api.get('/work-orders', { params });
      setOrders(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch {
      setOrders([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchOrders(activeTab || undefined);
  }, [activeTab, fetchOrders]);

  const handleUpdateStatus = async (orderId: string, newStatus: string) => {
    setUpdating(orderId);
    try {
      await api.patch(`/work-orders/${orderId}`, { status: newStatus });
      await fetchOrders(activeTab || undefined);
    } catch {
      // silent
    } finally {
      setUpdating(null);
    }
  };

  const getNextAction = (status: string): { label: string; nextStatus: string } | null => {
    switch (status) {
      case 'pending': return { label: '接单', nextStatus: 'in_progress' };
      case 'assigned': return { label: '开始处理', nextStatus: 'in_progress' };
      case 'in_progress': return { label: '完成', nextStatus: 'completed' };
      default: return null;
    }
  };

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">工单管理</span>
        <ReloadOutlined
          style={{ fontSize: 18, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={() => fetchOrders(activeTab || undefined)}
        />
      </div>

      {/* Filter Tabs */}
      <div className="mobile-tab-filter">
        {filterTabs.map((tab) => (
          <button
            key={tab.key}
            className={`mobile-filter-chip ${activeTab === tab.key ? 'active' : ''}`}
            onClick={() => setActiveTab(tab.key)}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Count */}
      <div style={{ padding: '4px 16px 8px', fontSize: 12, color: 'var(--text-secondary)' }}>
        共 {total} 条工单
      </div>

      {/* Order List */}
      <div className="mobile-section">
        {loading ? (
          [1, 2, 3, 4].map((i) => (
            <div key={i} className="mobile-skeleton" style={{ height: 80, marginBottom: 10, borderRadius: 12 }} />
          ))
        ) : orders.length === 0 ? (
          <div className="mobile-empty">
            <ClockCircleOutlined className="mobile-empty-icon" />
            <span>暂无工单</span>
          </div>
        ) : (
          orders.map((order) => {
            const isExpanded = expandedId === order.id;
            const action = getNextAction(order.status);

            return (
              <div
                key={order.id}
                className="mobile-card"
                style={{ marginBottom: 10, cursor: 'pointer' }}
                onClick={() => setExpandedId(isExpanded ? null : order.id)}
              >
                {/* Header */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {order.title}
                    </div>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      {order.order_number}
                    </div>
                  </div>
                  <span className={`mobile-tag ${order.status}`}>
                    {statusLabels[order.status] || order.status}
                  </span>
                </div>

                {/* Meta */}
                <div style={{ display: 'flex', gap: 16, fontSize: 12, color: 'var(--text-secondary)' }}>
                  <span>{order.fault_category}</span>
                  <span>{severityLabels[order.severity] || order.severity}</span>
                  <span>{new Date(order.created_at).toLocaleDateString('zh-CN')}</span>
                </div>

                {/* Expanded Detail */}
                {isExpanded && (
                  <div style={{ marginTop: 12, paddingTop: 12, borderTop: '1px solid var(--border)' }}>
                    <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 8, lineHeight: 1.6 }}>
                      {order.description}
                    </div>

                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 8, fontSize: 12, color: 'var(--text-secondary)', marginBottom: 12 }}>
                      <span>优先级: {order.priority}</span>
                      {order.assigned_at && <span>分配时间: {new Date(order.assigned_at).toLocaleString('zh-CN')}</span>}
                      {order.completed_at && <span>完成时间: {new Date(order.completed_at).toLocaleString('zh-CN')}</span>}
                      {order.rating && <span>评分: {order.rating}/5</span>}
                    </div>

                    {action && (
                      <button
                        className="mobile-btn-primary"
                        style={{ padding: 10, fontSize: 14 }}
                        disabled={updating === order.id}
                        onClick={(e) => {
                          e.stopPropagation();
                          handleUpdateStatus(order.id, action.nextStatus);
                        }}
                      >
                        {updating === order.id ? '处理中...' : action.label}
                      </button>
                    )}
                  </div>
                )}

                {/* Expand indicator */}
                {!isExpanded && (
                  <div style={{ textAlign: 'center', marginTop: 8 }}>
                    <RightOutlined style={{ fontSize: 10, color: 'var(--text-secondary)', transform: 'rotate(90deg)' }} />
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
