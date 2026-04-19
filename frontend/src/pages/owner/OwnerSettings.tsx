import { useNavigate } from 'react-router-dom';
import { LeftOutlined, RightOutlined } from '@ant-design/icons';
import { Switch, message, Modal } from 'antd';

export default function OwnerSettings() {
  const navigate = useNavigate();

  const handleClearCache = () => {
    Modal.confirm({
      title: '清除缓存',
      content: '确定要清除应用缓存吗？清除后下次加载可能较慢。',
      okText: '确定',
      cancelText: '取消',
      onOk() {
        message.success('缓存已清除');
      }
    });
  };

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">设置</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content">
        <div className="mobile-menu-group" style={{ marginTop: 16 }}>
          <div className="mobile-menu-item">
            <span className="mobile-menu-item-left">消息通知</span>
            <Switch defaultChecked />
          </div>
          <div className="mobile-menu-item" onClick={handleClearCache}>
            <span className="mobile-menu-item-left">清除缓存</span>
            <span style={{ color: 'var(--text-secondary)' }}>12.5 MB <RightOutlined className="menu-arrow" /></span>
          </div>
        </div>

        <div className="mobile-menu-group">
          <div className="mobile-menu-item" onClick={() => message.info('当前已是最新版本')}>
            <span className="mobile-menu-item-left">检查更新</span>
            <span style={{ color: 'var(--text-secondary)' }}>V1.0.0 <RightOutlined className="menu-arrow" /></span>
          </div>
          <div className="mobile-menu-item">
            <span className="mobile-menu-item-left">关于我们</span>
            <RightOutlined className="menu-arrow" />
          </div>
        </div>
      </div>
    </div>
  );
}
