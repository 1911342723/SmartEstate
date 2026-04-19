import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { LeftOutlined, HomeOutlined } from '@ant-design/icons';
import { Spin, message } from 'antd';
import api from '../../services/api';

export default function OwnerProperties() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [properties, setProperties] = useState<any[]>([]);

  useEffect(() => {
    fetchProperties();
  }, []);

  const fetchProperties = async () => {
    try {
      setLoading(true);
      const res = await api.get('/properties');
      setProperties(res.data.items || []);
    } catch (error) {
      console.error('Failed to fetch properties', error);
      message.error('加载房产列表失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">我的房产</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 16 }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '50px 0' }}><Spin /></div>
        ) : properties.length === 0 ? (
          <div className="mobile-empty-state">
            <HomeOutlined style={{ fontSize: 48, color: '#ccc', marginBottom: 16 }} />
            <p>暂无绑定的房产</p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {properties.map(p => (
              <div key={p.id} className="mobile-card" style={{ padding: 16 }}>
                <div style={{ fontSize: 16, fontWeight: 500, marginBottom: 8 }}>
                  {p.building} - {p.unit} - {p.room_number}的房产
                </div>
                <div style={{ color: 'var(--text-secondary)', fontSize: 14 }}>
                  面积: {p.area} ㎡ | 楼层: {p.floor}层
                </div>
                <div style={{ marginTop: 12 }}>
                  <span className="status-badge" style={{ background: 'var(--primary-color)', color: '#fff', opacity: 0.8 }}>
                    已绑定
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
