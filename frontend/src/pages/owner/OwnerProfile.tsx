/**
 * 业主端 - 个人中心页。
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UserOutlined,
  HomeOutlined,
  SettingOutlined,
  LockOutlined,
  PhoneOutlined,
  LogoutOutlined,
  RightOutlined,
} from '@ant-design/icons';
import { message, Spin } from 'antd';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';

interface OwnerStats {
  property_count: number;
  repair_count: number;
  unpaid_bills: number;
}

export default function OwnerProfile() {
  const { username, logout } = useAuthStore();
  const navigate = useNavigate();
  
  const [loading, setLoading] = useState(true);
  const [profile, setProfile] = useState<any>(null);
  const [stats, setStats] = useState<OwnerStats>({
    property_count: 0,
    repair_count: 0,
    unpaid_bills: 0
  });

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [meRes, statsRes] = await Promise.all([
        api.get('/auth/me'),
        api.get('/dashboard/owner-stats')
      ]);
      setProfile(meRes.data);
      setStats(statsRes.data);
    } catch (error) {
      console.error('Failed to fetch profile info', error);
      message.error('加载个人信息失败');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/owner/login', { replace: true });
  };


  const menuGroups = [
    {
      items: [
        { icon: <HomeOutlined />, label: '我的房产', onClick: () => navigate('/owner/properties') },
        { icon: <UserOutlined />, label: '个人信息', onClick: () => navigate('/owner/info') },
        { icon: <LockOutlined />, label: '修改密码', onClick: () => navigate('/owner/password') },
      ],
    },
    {
      items: [
        { icon: <PhoneOutlined />, label: '联系物业', onClick: () => navigate('/owner/contact') },
        { icon: <SettingOutlined />, label: '设置', onClick: () => navigate('/owner/settings') },
      ],
    },
  ];

  if (loading) {
    return <div style={{ textAlign: 'center', padding: '50px 0' }}><Spin /></div>;
  }


  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">个人中心</span>
        <span />
      </div>

      {/* Profile Header */}
      <div className="mobile-profile-header">
        <div className="mobile-avatar">
          <UserOutlined />
        </div>
        <span className="mobile-profile-name">{profile?.full_name || username || '业主'}</span>
        <span className="mobile-profile-role">智驭社区业主</span>
      </div>

      {/* Quick Stats */}
      <div className="mobile-section">
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10 }}>
          <div className="mobile-stat-card" style={{ alignItems: 'center' }} onClick={() => navigate('/owner/properties')}>
            <span className="stat-value" style={{ fontSize: 20 }}>{stats.property_count}</span>
            <span className="stat-label">我的房产</span>
          </div>
          <div className="mobile-stat-card" style={{ alignItems: 'center' }} onClick={() => navigate('/owner/repair')}>
            <span className="stat-value" style={{ fontSize: 20 }}>{stats.repair_count}</span>
            <span className="stat-label">报修记录</span>
          </div>
          <div className="mobile-stat-card" style={{ alignItems: 'center' }} onClick={() => navigate('/owner/payment')}>
            <span className="stat-value" style={{ fontSize: 20 }}>{stats.unpaid_bills}</span>
            <span className="stat-label">待缴费</span>
          </div>
        </div>
      </div>

      {/* Menu Groups */}
      {menuGroups.map((group, gi) => (
        <div key={gi} className="mobile-menu-group">
          {group.items.map((item) => (
            <div key={item.label} className="mobile-menu-item" onClick={item.onClick}>
              <span className="mobile-menu-item-left">
                <span className="menu-icon">{item.icon}</span>
                {item.label}
              </span>
              <RightOutlined className="menu-arrow" />
            </div>
          ))}
        </div>
      ))}

      {/* Logout */}
      <div className="mobile-menu-group">
        <div className="mobile-menu-item" onClick={handleLogout}>
          <span className="mobile-menu-item-left" style={{ color: 'var(--danger)' }}>
            <span className="menu-icon"><LogoutOutlined style={{ color: 'var(--danger)' }} /></span>
            退出登录
          </span>
        </div>
      </div>

      <div style={{ textAlign: 'center', padding: '24px 0', fontSize: 12, color: 'var(--text-secondary)' }}>
        SmartEstate v1.0
      </div>
    </div>
  );
}
