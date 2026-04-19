/**
 * 业主端 - 自助报修页。
 * 包含报修表单和我的报修记录列表。
 */

import { useEffect, useState, FormEvent } from 'react';
import {
  PlusOutlined,
  ClockCircleOutlined,
  ReloadOutlined,
  CheckCircleOutlined,
  ArrowLeftOutlined,
} from '@ant-design/icons';
import api from '../../services/api';

interface WorkOrder {
  id: string;
  order_number: string;
  title: string;
  description: string;
  fault_category: string;
  severity: string;
  status: string;
  created_at: string;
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

const faultCategories = ['水管', '电路', '门窗', '电梯', '空调', '网络', '其他'];

export default function OwnerRepair() {
  const [orders, setOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('水管');
  const [propertyId, setPropertyId] = useState('');
  const [properties, setProperties] = useState<any[]>([]);

  useEffect(() => {
    fetchOrders();
    fetchProperties();
  }, []);

  const fetchProperties = async () => {
    try {
      const res = await api.get('/properties', { params: { size: 50 } });
      const items = res.data.items || [];
      setProperties(items);
      if (items.length > 0) {
        setPropertyId(items[0].id);
      }
    } catch {
      // silent
    }
  };

  const fetchOrders = async () => {
    setLoading(true);
    try {
      const res = await api.get('/work-orders', { params: { page: 1, size: 20 } });
      setOrders(res.data.items || []);
    } catch {
      setOrders([]);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !description.trim() || !propertyId) return;
    setSubmitting(true);
    try {
      await api.post('/work-orders', {
        title,
        description,
        fault_category: category,
        severity: 'moderate',
        priority: 'medium',
        property_id: propertyId,
      });
      setTitle('');
      setDescription('');
      setCategory('水管');
      setShowForm(false);
      await fetchOrders();
    } catch {
      // silent
    } finally {
      setSubmitting(false);
    }
  };

  if (showForm) {
    return (
      <div>
        <div className="mobile-topbar">
          <ArrowLeftOutlined
            style={{ fontSize: 18, color: 'var(--text-primary)', cursor: 'pointer' }}
            onClick={() => setShowForm(false)}
          />
          <span className="mobile-topbar-title">提交报修</span>
          <span style={{ width: 18 }} />
        </div>

        <form onSubmit={handleSubmit} style={{ padding: 16, display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div>
            <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 6, display: 'block' }}>
              故障类型
            </label>
            <div className="mobile-tab-filter" style={{ padding: 0, flexWrap: 'wrap' }}>
              {faultCategories.map((c) => (
                <button
                  key={c}
                  type="button"
                  className={`mobile-filter-chip ${category === c ? 'active' : ''}`}
                  onClick={() => setCategory(c)}
                >
                  {c}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 6, display: 'block' }}>
              报修房产
            </label>
            <select
              className="mobile-input"
              value={propertyId}
              onChange={(e) => setPropertyId(e.target.value)}
              required
              style={{ display: 'block', width: '100%', marginBottom: 16 }}
            >
              {properties.length === 0 && <option value="">无房产 (无法报修)</option>}
              {properties.map(p => (
                <option key={p.id} value={p.id}>
                  {p.building}栋{p.unit}单元{p.room_number}室
                </option>
              ))}
            </select>
          </div>

          <div>
            <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 6, display: 'block' }}>
              报修标题
            </label>
            <input
              className="mobile-input"
              placeholder="简要描述故障"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>

          <div>
            <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 6, display: 'block' }}>
              详细描述
            </label>
            <textarea
              className="mobile-input"
              placeholder="请详细描述故障情况、位置等信息"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={4}
              style={{ resize: 'none', lineHeight: 1.6 }}
              required
            />
          </div>

          <button className="mobile-btn-primary" type="submit" disabled={submitting} style={{ marginTop: 8 }}>
            {submitting ? '提交中...' : '提交报修'}
          </button>
        </form>
      </div>
    );
  }

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">物业报修</span>
        <ReloadOutlined
          style={{ fontSize: 18, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={fetchOrders}
        />
      </div>

      {/* New Repair Button */}
      <div className="mobile-section" style={{ marginTop: 12 }}>
        <div
          className="mobile-card"
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            gap: 8,
            cursor: 'pointer',
            padding: 14,
            border: '1px dashed var(--border)',
          }}
          onClick={() => setShowForm(true)}
        >
          <PlusOutlined style={{ color: 'var(--mobile-accent)' }} />
          <span style={{ color: 'var(--mobile-accent)', fontWeight: 500, fontSize: 14 }}>新建报修</span>
        </div>
      </div>

      {/* Orders List */}
      <div className="mobile-section">
        <div className="mobile-section-title">报修记录</div>

        {loading ? (
          [1, 2, 3].map((i) => (
            <div key={i} className="mobile-skeleton" style={{ height: 72, marginBottom: 10, borderRadius: 12 }} />
          ))
        ) : orders.length === 0 ? (
          <div className="mobile-empty">
            <ClockCircleOutlined className="mobile-empty-icon" />
            <span>暂无报修记录</span>
          </div>
        ) : (
          orders.map((order) => (
            <div key={order.id} className="mobile-card" style={{ marginBottom: 10 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 6 }}>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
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

              <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 6, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                {order.description}
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 12, color: 'var(--text-secondary)' }}>
                <span>
                  <ClockCircleOutlined style={{ marginRight: 4 }} />
                  {new Date(order.created_at).toLocaleDateString('zh-CN')}
                </span>
                {order.completed_at && (
                  <span>
                    <CheckCircleOutlined style={{ marginRight: 4 }} />
                    {new Date(order.completed_at).toLocaleDateString('zh-CN')} 完成
                  </span>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
