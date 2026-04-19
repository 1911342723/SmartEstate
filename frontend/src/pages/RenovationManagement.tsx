import { useState, useEffect } from 'react';
import { Table, Card, Tag, Button, Space, Modal, Form, Input, Select, Upload, message, Descriptions, Timeline } from 'antd';
import { PlusOutlined, EyeOutlined, RobotOutlined, CheckOutlined, CloseOutlined, UploadOutlined } from '@ant-design/icons';
import api from '../services/api';

const { TextArea } = Input;

interface RenovationApp {
  id: string;
  application_number: string;
  property_id: string;
  renovation_description: string;
  planned_start_date: string;
  planned_end_date: string;
  review_status: string;
  ai_compliance_report?: any;
  ai_risk_highlights?: string[];
  reviewer_comment?: string;
  created_at: string;
}

const statusMap: Record<string, { color: string; text: string }> = {
  submitted: { color: 'blue', text: '已提交' },
  ai_reviewing: { color: 'processing', text: 'AI审核中' },
  ai_approved: { color: 'cyan', text: 'AI初审通过' },
  ai_rejected: { color: 'orange', text: 'AI初审拒绝' },
  manual_review: { color: 'gold', text: '人工复审' },
  approved: { color: 'green', text: '审核通过' },
  rejected: { color: 'red', text: '审核拒绝' },
};

export default function RenovationManagement() {
  const [data, setData] = useState<RenovationApp[]>([]);
  const [loading, setLoading] = useState(false);
  const [detailVisible, setDetailVisible] = useState(false);
  const [selectedApp, setSelectedApp] = useState<RenovationApp | null>(null);
  const [reviewComment, setReviewComment] = useState('');

  useEffect(() => { fetchList(); }, []);

  const fetchList = async () => {
    setLoading(true);
    try {
      const res = await api.get('/renovation/applications');
      setData(res.data?.items || res.data || []);
    } catch { message.error('加载装修申请列表失败'); }
    setLoading(false);
  };

  const handleAIReview = async (id: string) => {
    message.info('正在启动AI审图...');
    try {
      const response = await fetch(`/api/v1/renovation/review/stream/${id}`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${localStorage.getItem('token')}` },
      });
      if (!response.ok) throw new Error('AI审图请求失败');
      message.success('AI审图已完成，请查看详情');
      fetchList();
    } catch {
      message.error('AI审图失败');
    }
  };

  const handleApprove = async (id: string) => {
    try {
      await api.post(`/renovation/applications/${id}/approve`, { comment: reviewComment });
      message.success('已通过');
      setDetailVisible(false);
      fetchList();
    } catch { message.error('操作失败'); }
  };

  const handleReject = async (id: string) => {
    try {
      await api.post(`/renovation/applications/${id}/reject`, { comment: reviewComment });
      message.success('已驳回');
      setDetailVisible(false);
      fetchList();
    } catch { message.error('操作失败'); }
  };

  const columns = [
    { title: '申请编号', dataIndex: 'application_number', key: 'application_number' },
    { title: '装修描述', dataIndex: 'renovation_description', key: 'desc', ellipsis: true },
    { title: '计划开始', dataIndex: 'planned_start_date', key: 'start' },
    { title: '计划结束', dataIndex: 'planned_end_date', key: 'end' },
    {
      title: '审核状态', dataIndex: 'review_status', key: 'status',
      render: (s: string) => <Tag color={statusMap[s]?.color}>{statusMap[s]?.text || s}</Tag>,
    },
    {
      title: '操作', key: 'action',
      render: (_: any, record: RenovationApp) => (
        <Space>
          <Button size="small" icon={<EyeOutlined />} onClick={() => { setSelectedApp(record); setDetailVisible(true); }}>详情</Button>
          {record.review_status === 'submitted' && (
            <Button size="small" type="primary" icon={<RobotOutlined />} onClick={() => handleAIReview(record.id)}>AI审图</Button>
          )}
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Card title="装修管理" extra={<Button type="primary" icon={<PlusOutlined />}>新增申请</Button>}>
        <Table columns={columns} dataSource={data} loading={loading} rowKey="id" />
      </Card>

      <Modal
        title="装修申请详情"
        open={detailVisible}
        onCancel={() => setDetailVisible(false)}
        width={800}
        footer={selectedApp && ['submitted', 'ai_approved', 'manual_review'].includes(selectedApp.review_status) ? [
          <TextArea key="comment" placeholder="审批意见" rows={2} value={reviewComment} onChange={e => setReviewComment(e.target.value)} style={{ marginBottom: 12 }} />,
          <Button key="reject" danger icon={<CloseOutlined />} onClick={() => handleReject(selectedApp.id)}>驳回</Button>,
          <Button key="approve" type="primary" icon={<CheckOutlined />} onClick={() => handleApprove(selectedApp.id)}>通过</Button>,
        ] : null}
      >
        {selectedApp && (
          <Descriptions column={2} bordered size="small">
            <Descriptions.Item label="申请编号">{selectedApp.application_number}</Descriptions.Item>
            <Descriptions.Item label="状态"><Tag color={statusMap[selectedApp.review_status]?.color}>{statusMap[selectedApp.review_status]?.text}</Tag></Descriptions.Item>
            <Descriptions.Item label="装修描述" span={2}>{selectedApp.renovation_description}</Descriptions.Item>
            <Descriptions.Item label="计划开始">{selectedApp.planned_start_date}</Descriptions.Item>
            <Descriptions.Item label="计划结束">{selectedApp.planned_end_date}</Descriptions.Item>
            {selectedApp.ai_risk_highlights && (
              <Descriptions.Item label="AI风险提示" span={2}>
                {selectedApp.ai_risk_highlights.map((h, i) => <Tag key={i} color="orange">{h}</Tag>)}
              </Descriptions.Item>
            )}
            {selectedApp.reviewer_comment && (
              <Descriptions.Item label="审批意见" span={2}>{selectedApp.reviewer_comment}</Descriptions.Item>
            )}
          </Descriptions>
        )}
      </Modal>
    </div>
  );
}
