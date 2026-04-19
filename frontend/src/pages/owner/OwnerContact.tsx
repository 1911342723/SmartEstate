import { useNavigate } from 'react-router-dom';
import { LeftOutlined, PhoneOutlined, SafetyCertificateOutlined } from '@ant-design/icons';

export default function OwnerContact() {
  const navigate = useNavigate();

  const contacts = [
    { name: '物业服务前台', desc: '处理日常报修、缴费咨询', phone: '010-88889999' },
    { name: '24小时安保室', desc: '处理紧急安全事件', phone: '010-88889998' },
    { name: '社区居委会', desc: '社区事务协调', phone: '010-88887777' },
  ];

  const handleCall = (phone: string) => {
    window.location.href = `tel:${phone}`;
  };

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">联系我们</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 16 }}>
        {/* 简约黑白 AI 客服入口 */}
        <div
          onClick={() => navigate('/owner/chat')}
          style={{
            padding: '18px 20px',
            borderRadius: 0,
            background: '#fff',
            border: '1.5px solid #000',
            color: '#000',
            cursor: 'pointer',
            marginBottom: 24,
            display: 'flex',
            alignItems: 'center',
            gap: 16,
          }}
        >
          <div
            style={{
              width: 42,
              height: 42,
              borderRadius: 0,
              border: '1px solid #000',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              flexShrink: 0,
              fontSize: 12,
              fontWeight: 800,
            }}
          >
            AI
          </div>
          <div>
            <div style={{ fontSize: 16, fontWeight: 700, marginBottom: 2 }}>智能客服助手</div>
            <div style={{ fontSize: 12, color: '#666' }}>系统自动解答物业相关咨询</div>
          </div>
          <div style={{ marginLeft: 'auto', fontSize: 18, fontWeight: 300 }}>→</div>
        </div>

        <div style={{ textAlign: 'center', padding: '20px 0' }}>
          <SafetyCertificateOutlined style={{ fontSize: 64, color: 'var(--primary-color)' }} />
          <div style={{ marginTop: 16, fontSize: 18, fontWeight: 'bold' }}>智驭社区服务中心</div>
          <div style={{ marginTop: 8, color: 'var(--text-secondary)' }}>全心全意为您服务</div>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {contacts.map((c, i) => (
            <div key={i} className="mobile-card" style={{ padding: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <div>
                <div style={{ fontSize: 16, fontWeight: 500, marginBottom: 4 }}>{c.name}</div>
                <div style={{ fontSize: 13, color: 'var(--text-secondary)' }}>{c.desc}</div>
              </div>
              <div 
                onClick={() => handleCall(c.phone)}
                style={{
                  width: 40, 
                  height: 40, 
                  borderRadius: 20, 
                  background: 'rgba(24, 144, 255, 0.1)', 
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center',
                  color: 'var(--primary-color)'
                }}
              >
                <PhoneOutlined style={{ fontSize: 20 }} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

