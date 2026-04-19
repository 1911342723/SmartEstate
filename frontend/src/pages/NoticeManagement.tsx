import { useState, useEffect } from 'react';
import { Card, Table, Tag, Button, Space, Modal, Form, Input, Select, message, Badge } from 'antd';
import { PlusOutlined, SendOutlined, EyeOutlined, DeleteOutlined } from '@ant-design/icons';
import api from '../services/api';

const { TextArea } = Input;

const typeMap: Record<string, { color: string; text: string }> = {
  announcement: { color: 'blue', text: '公告' },
  maintenance: { color: 'orange', text: '停水停电' },
  emergency: { color: 'red', text: '紧急通知' },
  activity: { color: 'green', text: '活动' },
};

const statusMap: Record<string, { color: string; text: string }> = {
  draft: { color: 'default', text: '草稿' },
  published: { color: 'green', text: '已发布' },
  withdrawn: { color: 'red', text: '已撤回' },
};

export default function NoticeManagement() {
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [createVisible, setCreateVisible] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => { fetchList(); }, []);

  const fetchList = async () => {
    setLoading(true);
    try {
      const res = await api.get('/notices');
      setData(res.data?.items || res.data || []);
    } catch { message.error('加载公告失败'); }
    setLoading(false);
  };

  const handleCreate = async (values: any) => {
    try {
      await api.post('/notices', values);
      message.success('创建成功');
      setCreateVisible(false);
      form.resetFields();
      fetchList();
    } catch { message.error('创建失败'); }
  };

  const handlePublish = async (id: string) => {
    try {
      await api.post(`/notices/${id}/publish`);
      message.success('发布成功');
      fetchList();
    } catch { message.error('发布失败'); }
  };

  const handleWithdraw = async (id: string) => {
    try {
      await api.post(`/notices/${id}/withdraw`);
      message.success('已撤回');
      fetchList();
    } catch { message.error('撤回失败'); }
  };

  const columns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '类型', dataIndex: 'notice_type', key: 'type',
      render: (t: string) => <Tag color={typeMap[t]?.color}>{typeMap[t]?.text || t}</Tag>,
    },
    {
      title: '优先级', dataIndex: 'priority', key: 'priority',
      render: (p: string) => p === 'urgent' ? <Badge status="error" text="紧急" /> : p === 'high' ? <Badge status="warning" text="高" /> : <Badge status="default" text="普通" />,
    },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string) => <Tag color={statusMap[s]?.color}>{statusMap[s]?.text || s}</Tag>,
    },
    { title: '创建时间', dataIndex: 'created_at', key: 'time', render: (t: string) => t?.slice(0, 16) },
    {
      title: '操作', key: 'action',
      render: (_: any, record: any) => (
        <Space>
          {record.status === 'draft' && <Button size="small" type="primary" icon={<SendOutlined />} onClick={() => handlePublish(record.id)}>发布</Button>}
          {record.status === 'published' && <Button size="small" danger onClick={() => handleWithdraw(record.id)}>撤回</Button>}
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Card title="公告管理" extra={<Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateVisible(true)}>创建公告</Button>}>
        <Table columns={columns} dataSource={data} loading={loading} rowKey="id" />
      </Card>

      <Modal title="创建公告" open={createVisible} onCancel={() => setCreateVisible(false)} onOk={() => form.submit()} width={600}>
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="title" label="标题" rules={[{ required: true }]}>
            <Input placeholder="请输入公告标题" />
          </Form.Item>
          <Form.Item name="content" label="内容" rules={[{ required: true }]}>
            <TextArea rows={4} placeholder="请输入公告内容" />
          </Form.Item>
          <Space>
            <Form.Item name="notice_type" label="类型" initialValue="announcement">
              <Select style={{ width: 140 }} options={Object.entries(typeMap).map(([k, v]) => ({ label: v.text, value: k }))} />
            </Form.Item>
            <Form.Item name="priority" label="优先级" initialValue="normal">
              <Select style={{ width: 120 }} options={[
                { label: '普通', value: 'normal' },
                { label: '高', value: 'high' },
                { label: '紧急', value: 'urgent' },
              ]} />
            </Form.Item>
          </Space>
        </Form>
      </Modal>
    </div>
  );
}
