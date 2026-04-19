import { useNavigate } from 'react-router-dom';
import { LeftOutlined } from '@ant-design/icons';

export default function StaffAbout() {
  const navigate = useNavigate();

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">关于</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 32, textAlign: 'center' }}>
        <div style={{ width: 80, height: 80, backgroundColor: 'var(--primary)', borderRadius: 16, margin: '0 auto 24px', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#fff', fontSize: 32, fontWeight: 'bold' }}>
          SZY
        </div>
        <h2>SmartEstate 员工端</h2>
        <p style={{ color: '#666', marginTop: 8 }}>版本 1.0.0</p>
        
        <div style={{ marginTop: 48, color: '#999', fontSize: 13, lineHeight: 1.6 }}>
          <p>Copyright © 2026 SmartEstate.</p>
          <p>All Rights Reserved.</p>
        </div>
      </div>
    </div>
  );
}
