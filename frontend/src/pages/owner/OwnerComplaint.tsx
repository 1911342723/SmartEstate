import { useState, useEffect } from 'react';
import { Card, Form, Input, Select, Button, List, Tag, message, Steps, Divider } from 'antd';
import { SendOutlined, MessageOutlined } from '@ant-design/icons';
import api from '../../services/api';

const { TextArea } = Input;

interface Complaint {
  id: string;
  title: string;
  content: string;
  category: string;
  status: string;
  reply?: string;
  created_at: string;
}

const categoryMap: Record<string, string> = {
  service: '服务态度',
  facility: '设施维护',
  environment: '环境卫生',
  safety: '安全隐患',
  noise: '噪音扰民',
  suggestion: '建议反馈',
  other: '其他',
};

const statusMap: Record<string, { color: string; text: string }> = {
  pending: { color: 'orange', text: '待处理' },
  processing: { color: 'blue', text: '处理中' },
  resolved: { color: 'green', text: '已处理' },
  closed: { color: 'default', text: '已关闭' },
};

export default function OwnerComplaint() {
  const [form] = Form.useForm();
  const [complaints, setComplaints] = useState<Complaint[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => { fetchList(); }, []);

  const fetchList = async () => {
    try {
      const res = await api.get('/sentiment/complaints');
      setComplaints(res.data?.items || res.data || []);
    } catch { /* ignore */ }
  };

  const handleSubmit = async (values: any) => {
    setSubmitting(true);
    try {
      await api.post('/sentiment/complaints', values);
      message.success('提交成功');
      form.resetFields();
      setShowForm(false);
      fetchList();
    } catch { message.error('提交失败'); }
    setSubmitting(false);
  };

  return (
    <div style={{ padding: 16, maxWidth: 500, margin: '0 auto' }}>
      <Card
        title="投诉建议"
        extra={<Button type="primary" size="small" icon={<SendOutlined />} onClick={() => setShowForm(!showForm)}>
          {showForm ? '查看列表' : '提交反馈'}
        </Button>}
      >
        {showForm ? (
          <Form form={form} layout="vertical" onFinish={handleSubmit}>
            <Form.Item name="category" label="类别" rules={[{ required: true }]}>
              <Select placeholder="请选择类别" options={Object.entries(categoryMap).map(([k, v]) => ({ label: v, value: k }))} />
            </Form.Item>
            <Form.Item name="title" label="标题" rules={[{ required: true }]}>
              <Input placeholder="请简要描述问题" />
            </Form.Item>
            <Form.Item name="content" label="详细描述" rules={[{ required: true }]}>
              <TextArea rows={4} placeholder="请详细描述情况..." />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={submitting} block>提交</Button>
          </Form>
        ) : (
          <List
            dataSource={complaints}
            renderItem={(item) => (
              <Card size="small" style={{ marginBottom: 8 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                  <strong>{item.title}</strong>
                  <Tag color={statusMap[item.status]?.color}>{statusMap[item.status]?.text || item.status}</Tag>
                </div>
                <Tag>{categoryMap[item.category] || item.category}</Tag>
                <p style={{ color: '#666', fontSize: 13, margin: '8px 0' }}>{item.content}</p>
                {item.reply && (
                  <div style={{ background: '#f6ffed', padding: 8, borderRadius: 4, fontSize: 13 }}>
                    <MessageOutlined /> 物业回复: {item.reply}
                  </div>
                )}
                <div style={{ fontSize: 12, color: '#999', marginTop: 4 }}>{item.created_at?.slice(0, 16)}</div>
              </Card>
            )}
            locale={{ emptyText: '暂无投诉记录' }}
          />
        )}
      </Card>
    </div>
  );
}
