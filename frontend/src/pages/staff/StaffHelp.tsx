import { useNavigate } from 'react-router-dom';
import { LeftOutlined } from '@ant-design/icons';
import { Collapse } from 'antd';

export default function StaffHelp() {
  const navigate = useNavigate();

  const items = [
    {
      key: '1',
      label: '如何处理工单？',
      children: <p>在“工单”页面查看分配给您的工单，点击进入详情后可以进行接单、处理、转交或完成等操作。</p>,
    },
    {
      key: '2',
      label: '巡检任务怎么打卡？',
      children: <p>进入“巡检”页面，点击对应的巡检点，扫描二维码或上传现场照片即可完成打卡。</p>,
    },
    {
      key: '3',
      label: '忘记密码怎么办？',
      children: <p>请联系物业系统管理员进行密码重置。</p>,
    },
  ];

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">帮助与反馈</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 16 }}>
        <h3 style={{ marginBottom: 16 }}>常见问题</h3>
        <Collapse accordion items={items} />
        
        <div style={{ marginTop: 32, textAlign: 'center', color: '#666' }}>
          <p>遇到其他问题？</p>
          <p>请联系技术支持：support@smartestate.com</p>
        </div>
      </div>
    </div>
  );
}
