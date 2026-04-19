/**
 * 物业端 - 个人中心页。
 */

import { useNavigate } from 'react-router-dom';
import {
  UserOutlined,
  SettingOutlined,
  LockOutlined,
  QuestionCircleOutlined,
  InfoCircleOutlined,
  LogoutOutlined,
  RightOutlined,
} from '@ant-design/icons';
import { useAuthStore } from '../../stores/authStore';

const roleLabels: Record<string, string> = {
  admin: '系统管理员',
  security: '保安',
  maintenance: '维修工程师',
  inspector: '巡检员',
  customer_service: '客服专员',
  owner: '业主',
};

export default function StaffProfile() {
  const { username, role, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/staff/login', { replace: true });
  };

  const menuGroups = [
    {
      items: [
        { icon: <UserOutlined />, label: '个人信息', onClick: () => navigate('/staff/info') },
        { icon: <LockOutlined />, label: '修改密码', onClick: () => navigate('/staff/password') },
      ],
    },
    {
      items: [
        { icon: <SettingOutlined />, label: '系统设置', onClick: () => navigate('/staff/settings') },
        { icon: <QuestionCircleOutlined />, label: '帮助与反馈', onClick: () => navigate('/staff/help') },
        { icon: <InfoCircleOutlined />, label: '关于', onClick: () => navigate('/staff/about') },
      ],
    },
  ];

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
        <span className="mobile-profile-name">{username || '工作人员'}</span>
        <span className="mobile-profile-role">{roleLabels[role || ''] || role || '员工'}</span>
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

      {/* Version */}
      <div style={{ textAlign: 'center', padding: '24px 0', fontSize: 12, color: 'var(--text-secondary)' }}>
        SmartEstate v1.0
      </div>
    </div>
  );
}
