/**
 * 物业员工移动端布局 - 底部 TabBar 导航。
 */

import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import {
  HomeOutlined,
  ToolOutlined,
  SafetyCertificateOutlined,
  BellOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { motion, AnimatePresence } from 'framer-motion';

const tabs = [
  { key: '/staff', icon: <HomeOutlined />, label: '首页' },
  { key: '/staff/work-orders', icon: <ToolOutlined />, label: '工单' },
  { key: '/staff/inspection', icon: <SafetyCertificateOutlined />, label: '巡检' },
  { key: '/staff/messages', icon: <BellOutlined />, label: '消息' },
  { key: '/staff/profile', icon: <UserOutlined />, label: '我的' },
];

export default function MobileStaffLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  const activeKey = tabs.find((t) => t.key === location.pathname)?.key
    || tabs.find((t) => location.pathname.startsWith(t.key) && t.key !== '/staff')?.key
    || '/staff';

  return (
    <div className="mobile-page mobile-staff">
      <AnimatePresence mode="wait">
        <motion.div
          key={location.pathname}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -8 }}
          transition={{ duration: 0.15 }}
          className="mobile-content"
        >
          <Outlet />
        </motion.div>
      </AnimatePresence>

      <nav className="mobile-tabbar">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            className={`mobile-tab-item ${activeKey === tab.key ? 'active' : ''}`}
            onClick={() => navigate(tab.key)}
          >
            <span className="tab-icon">{tab.icon}</span>
            <span className="tab-label">{tab.label}</span>
          </button>
        ))}
      </nav>
    </div>
  );
}
