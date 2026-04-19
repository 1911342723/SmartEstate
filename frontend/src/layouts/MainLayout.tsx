import { useState } from 'react';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import { Layout, Menu, Avatar, Dropdown } from 'antd';
import {
  UserOutlined,
  LogoutOutlined,
  MenuFoldOutlined,
  MenuUnfoldOutlined,
  TeamOutlined,
  HomeOutlined,
  DollarOutlined,
  FileTextOutlined,
  UserSwitchOutlined,
  CarOutlined,
  SafetyCertificateOutlined,
  ToolOutlined,
  AlertOutlined,
  ClearOutlined,
  NotificationOutlined,
  BarChartOutlined,
  SwapOutlined,
  BookOutlined,
} from '@ant-design/icons';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuthStore } from '../stores/authStore';
import {
  PropertyIcon,
  WorkOrderIcon,
  MoneyIcon,
  InspectionIcon,
  ChartIcon,
} from '../components/icons/SvgIcons';

const { Sider, Header, Content } = Layout;

const menuItems = [
  { key: '/', icon: <ChartIcon size={18} />, label: '仪表盘' },
  { key: '/work-orders', icon: <WorkOrderIcon size={18} />, label: '工单' },
  { key: '/properties', icon: <PropertyIcon size={18} />, label: '房产' },
  { key: '/ai-chat', icon: <svg width="18" height="18" viewBox="0 0 24 24" fill="none"><path d="M21 15C21 15.5304 20.7893 16.0391 20.4142 16.4142C20.0391 16.7893 19.5304 17 19 17H7L3 21V5C3 4.46957 3.21071 3.96086 3.58579 3.58579C3.96086 3.21071 4.46957 3 5 3H19C19.5304 3 20.0391 3.21071 20.4142 3.58579C20.7893 3.96086 21 4.46957 21 5V15Z" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/><circle cx="9" cy="10" r="1" fill="currentColor"/><circle cx="12" cy="10" r="1" fill="currentColor"/><circle cx="15" cy="10" r="1" fill="currentColor"/></svg>, label: 'AI 助手' },
  { key: '/knowledge', icon: <BookOutlined style={{ fontSize: 18 }} />, label: '知识库' },
  { key: '/financial', icon: <MoneyIcon size={18} />, label: '财务' },
  { key: '/inspection', icon: <InspectionIcon size={18} />, label: '巡检' },
  { key: '/staff-management', icon: <TeamOutlined style={{ fontSize: 18 }} />, label: '员工管理' },
  { type: 'divider' as const },
  { key: '/communities', icon: <HomeOutlined style={{ fontSize: 18 }} />, label: '小区管理' },
  { key: '/billing-config', icon: <DollarOutlined style={{ fontSize: 18 }} />, label: '收费配置' },
  { key: '/bill-management', icon: <FileTextOutlined style={{ fontSize: 18 }} />, label: '账单管理' },
  { key: '/tenant-management', icon: <UserSwitchOutlined style={{ fontSize: 18 }} />, label: '租客管理' },
  { key: '/parking', icon: <CarOutlined style={{ fontSize: 18 }} />, label: '停车管理' },
  { key: '/access-control', icon: <SafetyCertificateOutlined style={{ fontSize: 18 }} />, label: '门禁管理' },
  { type: 'divider' as const },
  { key: '/renovation', icon: <ToolOutlined style={{ fontSize: 18 }} />, label: '装修管理' },
  { key: '/sentiment', icon: <AlertOutlined style={{ fontSize: 18 }} />, label: '舆情监控' },
  { key: '/cleaning', icon: <ClearOutlined style={{ fontSize: 18 }} />, label: '保洁绿化' },
  { key: '/notices', icon: <NotificationOutlined style={{ fontSize: 18 }} />, label: '公告管理' },
  { key: '/reports', icon: <BarChartOutlined style={{ fontSize: 18 }} />, label: '报表中心' },
  { key: '/data-exchange', icon: <SwapOutlined style={{ fontSize: 18 }} />, label: '数据导入导出' },
];

export default function MainLayout() {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const { username, logout } = useAuthStore();

  const userMenuItems = [
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true,
      onClick: () => { logout(); navigate('/login'); },
    },
  ];

  return (
    <Layout style={{ minHeight: '100vh', background: 'var(--bg-primary)' }}>
      <Sider
        collapsible
        collapsed={collapsed}
        onCollapse={setCollapsed}
        trigger={null}
        width={240}
        style={{
          background: 'var(--bg-secondary)',
          borderRight: '1px solid var(--border)',
          overflow: 'auto',
          height: '100vh',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0,
          zIndex: 10,
        }}
      >
        <motion.div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: '1px solid var(--border)',
          }}
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
        >
          <h1
            style={{
              fontSize: collapsed ? 18 : 20,
              fontWeight: 600,
              margin: 0,
              whiteSpace: 'nowrap',
              color: 'var(--text-primary)',
            }}
          >
            {collapsed ? 'SE' : '物业管理系统'}
          </h1>
        </motion.div>

        <Menu
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ background: 'transparent', borderRight: 0, marginTop: 8 }}
        />
      </Sider>

      <Layout style={{ marginLeft: collapsed ? 80 : 240, transition: 'margin-left 0.2s', background: 'var(--bg-primary)' }}>
        <Header
          style={{
            background: 'var(--bg-primary)',
            borderBottom: '1px solid var(--border)',
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            position: 'sticky',
            top: 0,
            zIndex: 9,
          }}
        >
          <motion.div
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => setCollapsed(!collapsed)}
            style={{ cursor: 'pointer', fontSize: 18, color: 'var(--text-secondary)' }}
          >
            {collapsed ? <MenuUnfoldOutlined /> : <MenuFoldOutlined />}
          </motion.div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>

            <Dropdown menu={{ items: userMenuItems }} placement="bottomRight">
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, cursor: 'pointer' }}>
                <Avatar
                  style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)', border: '1px solid var(--border)' }}
                  icon={<UserOutlined />}
                />
                <span style={{ color: 'var(--text-primary)', fontSize: 14 }}>{username || '用户'}</span>
              </div>
            </Dropdown>
          </div>
        </Header>

        <Content style={{ padding: 24, minHeight: 'calc(100vh - 64px)', background: 'var(--bg-primary)' }}>
          <AnimatePresence mode="wait">
            <motion.div
              key={location.pathname}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              transition={{ duration: 0.2 }}
            >
              <Outlet />
            </motion.div>
          </AnimatePresence>
        </Content>
      </Layout>
    </Layout>
  );
}
