import { Routes, Route, Navigate, Outlet } from 'react-router-dom';
import MainLayout from './layouts/MainLayout';
import MobileStaffLayout from './layouts/MobileStaffLayout';
import MobileOwnerLayout from './layouts/MobileOwnerLayout';
import AdminDashboard from './pages/AdminDashboard';
import WorkOrders from './pages/WorkOrders';
import Properties from './pages/Properties';
import AIChat from './pages/AIChat';
import Financial from './pages/Financial';
import Inspection from './pages/Inspection';
import StaffManagement from './pages/StaffManagement';
import CommunityManagement from './pages/CommunityManagement';
import BillingConfig from './pages/BillingConfig';
import BillManagement from './pages/BillManagement';
import TenantManagement from './pages/TenantManagement';
import ParkingManagement from './pages/ParkingManagement';
import AccessControlPage from './pages/AccessControl';
import RenovationManagement from './pages/RenovationManagement';
import SentimentDashboard from './pages/SentimentDashboard';
import CleaningManagement from './pages/CleaningManagement';
import NoticeManagement from './pages/NoticeManagement';
import ReportCenter from './pages/ReportCenter';
import DataExchange from './pages/DataExchange';
import StaffRegister from './pages/staff/StaffRegister';
import Login from './pages/auth/Login';
import Register from './pages/auth/Register';
import StaffLogin from './pages/staff/StaffLogin';
import StaffHome from './pages/staff/StaffHome';
import StaffWorkOrders from './pages/staff/StaffWorkOrders';
import StaffInspection from './pages/staff/StaffInspection';
import StaffMessages from './pages/staff/StaffMessages';
import StaffProfile from './pages/staff/StaffProfile';
import StaffPersonalInfo from './pages/staff/StaffPersonalInfo';
import StaffChangePassword from './pages/staff/StaffChangePassword';
import StaffSettings from './pages/staff/StaffSettings';
import StaffHelp from './pages/staff/StaffHelp';
import StaffAbout from './pages/staff/StaffAbout';
import OwnerLogin from './pages/owner/OwnerLogin';
import OwnerHome from './pages/owner/OwnerHome';
import OwnerRepair from './pages/owner/OwnerRepair';
import OwnerPayment from './pages/owner/OwnerPayment';
import OwnerNotices from './pages/owner/OwnerNotices';
import OwnerProfile from './pages/owner/OwnerProfile';
import OwnerRenovation from './pages/owner/OwnerRenovation';
import OwnerVisitor from './pages/owner/OwnerVisitor';
import OwnerVote from './pages/owner/OwnerVote';
import OwnerComplaint from './pages/owner/OwnerComplaint';

import OwnerChangePassword from './pages/owner/OwnerChangePassword';
import OwnerProperties from './pages/owner/OwnerProperties';
import OwnerContact from './pages/owner/OwnerContact';
import OwnerSettings from './pages/owner/OwnerSettings';
import OwnerPersonalInfo from './pages/owner/OwnerPersonalInfo';
import OwnerChat from './pages/owner/OwnerChat';
import KnowledgeBase from './pages/KnowledgeBase';

import { useAuthStore } from './stores/authStore';

/** PC端 - 未登录时重定向到登录页 */
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

/** PC端 - 已登录时重定向到首页 */
function GuestRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (isAuthenticated) return <Navigate to="/" replace />;
  return <>{children}</>;
}

/** 移动端 - 未登录时重定向到对应登录页 */
function MobileProtectedRoute({
  children,
  loginPath,
}: {
  children: React.ReactNode;
  loginPath: string;
}) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (!isAuthenticated) return <Navigate to={loginPath} replace />;
  return <>{children}</>;
}

/** 移动端 - 已登录时重定向到对应首页 */
function MobileGuestRoute({
  children,
  homePath,
}: {
  children: React.ReactNode;
  homePath: string;
}) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  if (isAuthenticated) return <Navigate to={homePath} replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <Routes>
      {/* ===== PC端管理后台 ===== */}
      <Route path="/login" element={<GuestRoute><Login /></GuestRoute>} />
      <Route path="/register" element={<GuestRoute><Register /></GuestRoute>} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <MainLayout />
          </ProtectedRoute>
        }
      >
        <Route index element={<AdminDashboard />} />
        <Route path="work-orders" element={<WorkOrders />} />
        <Route path="properties" element={<Properties />} />
        <Route path="ai-chat" element={<AIChat />} />
        <Route path="financial" element={<Financial />} />
        <Route path="inspection" element={<Inspection />} />
        <Route path="staff-management" element={<StaffManagement />} />
        <Route path="communities" element={<CommunityManagement />} />
        <Route path="billing-config" element={<BillingConfig />} />
        <Route path="bill-management" element={<BillManagement />} />
        <Route path="tenant-management" element={<TenantManagement />} />
        <Route path="parking" element={<ParkingManagement />} />
        <Route path="access-control" element={<AccessControlPage />} />
        <Route path="renovation" element={<RenovationManagement />} />
        <Route path="sentiment" element={<SentimentDashboard />} />
        <Route path="cleaning" element={<CleaningManagement />} />
        <Route path="notices" element={<NoticeManagement />} />
        <Route path="reports" element={<ReportCenter />} />
        <Route path="data-exchange" element={<DataExchange />} />
        <Route path="knowledge" element={<KnowledgeBase />} />
      </Route>

      {/* ===== 物业员工移动端 ===== */}
      <Route
        path="/staff/login"
        element={
          <MobileGuestRoute homePath="/staff">
            <StaffLogin />
          </MobileGuestRoute>
        }
      />
      <Route path="/staff/register" element={<StaffRegister />} />
      <Route
        path="/staff"
        element={
          <MobileProtectedRoute loginPath="/staff/login">
            <MobileStaffLayout />
          </MobileProtectedRoute>
        }
      >
        <Route index element={<StaffHome />} />
        <Route path="work-orders" element={<StaffWorkOrders />} />
        <Route path="inspection" element={<StaffInspection />} />
        <Route path="messages" element={<StaffMessages />} />
        <Route path="profile" element={<StaffProfile />} />
      </Route>

      {/* ===== 物业员工 H5 无底部导航的子页面 ===== */}
      <Route
        path="/staff"
        element={
          <MobileProtectedRoute loginPath="/staff/login">
            <Outlet />
          </MobileProtectedRoute>
        }
      >
        <Route path="info" element={<StaffPersonalInfo />} />
        <Route path="password" element={<StaffChangePassword />} />
        <Route path="settings" element={<StaffSettings />} />
        <Route path="help" element={<StaffHelp />} />
        <Route path="about" element={<StaffAbout />} />
      </Route>

      {/* ===== 业主 H5 端 ===== */}
      <Route
        path="/owner/login"
        element={
          <MobileGuestRoute homePath="/owner">
            <OwnerLogin />
          </MobileGuestRoute>
        }
      />
      <Route
        path="/owner"
        element={
          <MobileProtectedRoute loginPath="/owner/login">
            <MobileOwnerLayout />
          </MobileProtectedRoute>
        }
      >
        <Route index element={<OwnerHome />} />
        <Route path="repair" element={<OwnerRepair />} />
        <Route path="payment" element={<OwnerPayment />} />
        <Route path="notices" element={<OwnerNotices />} />
        <Route path="profile" element={<OwnerProfile />} />
        <Route path="renovation" element={<OwnerRenovation />} />
        <Route path="visitor" element={<OwnerVisitor />} />
        <Route path="vote" element={<OwnerVote />} />
        <Route path="complaint" element={<OwnerComplaint />} />
      </Route>

      {/* ===== 业主 H5 无底部导航的子页面 ===== */}
      <Route
        path="/owner"
        element={
          <MobileProtectedRoute loginPath="/owner/login">
            <Outlet />
          </MobileProtectedRoute>
        }
      >
        <Route path="properties" element={<OwnerProperties />} />
        <Route path="info" element={<OwnerPersonalInfo />} />
        <Route path="password" element={<OwnerChangePassword />} />
        <Route path="contact" element={<OwnerContact />} />
        <Route path="settings" element={<OwnerSettings />} />
        <Route path="chat" element={<OwnerChat />} />
      </Route>
    </Routes>
  );
}
