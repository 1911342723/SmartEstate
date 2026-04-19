import { useNavigate } from 'react-router-dom';
import { LeftOutlined, RightOutlined } from '@ant-design/icons';
import { Switch, message } from 'antd';

export default function StaffSettings() {
  const navigate = useNavigate();

  const handleClearCache = () => {
    message.success('缓存清理成功');
  };

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">系统设置</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: '16px 0' }}>
        <div className="mobile-menu-group">
          <div className="mobile-menu-item">
            <span className="mobile-menu-item-left">消息通知</span>
            <Switch defaultChecked onChange={() => message.success('设置已保存')} />
          </div>
          <div className="mobile-menu-item">
            <span className="mobile-menu-item-left">工单提醒音</span>
            <Switch defaultChecked onChange={() => message.success('设置已保存')} />
          </div>
        </div>

        <div className="mobile-menu-group">
          <div className="mobile-menu-item" onClick={handleClearCache}>
            <span className="mobile-menu-item-left">清理缓存</span>
            <span className="menu-arrow" style={{ fontSize: 13, color: '#999' }}>23.5MB <RightOutlined /></span>
          </div>
        </div>
      </div>
    </div>
  );
}
