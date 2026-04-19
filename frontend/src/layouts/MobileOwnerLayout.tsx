/**
 * 业主 H5 移动端布局 - 底部 TabBar 导航。
 */

import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import {
  HomeOutlined,
  ToolOutlined,
  DollarOutlined,
  BellOutlined,
  UserOutlined,
} from '@ant-design/icons';
import { motion, AnimatePresence } from 'framer-motion';

const tabs = [
  { key: '/owner', icon: <HomeOutlined />, label: '首页' },
  { key: '/owner/repair', icon: <ToolOutlined />, label: '报修' },
  { key: '/owner/payment', icon: <DollarOutlined />, label: '缴费' },
  { key: '/owner/notices', icon: <BellOutlined />, label: '公告' },
  { key: '/owner/profile', icon: <UserOutlined />, label: '我的' },
];

export default function MobileOwnerLayout() {
  const navigate = useNavigate();
  const location = useLocation();

  const activeKey = tabs.find((t) => t.key === location.pathname)?.key
    || tabs.find((t) => location.pathname.startsWith(t.key) && t.key !== '/owner')?.key
    || '/owner';

  return (
    <div className="mobile-page mobile-owner">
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
