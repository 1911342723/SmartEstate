import { useState, useEffect } from 'react';
import { Card, Table, Tag, Tabs, Button, message, Rate, Descriptions, Modal, Image, Space, Form, Input, InputNumber, DatePicker, Select } from 'antd';
import { PlusOutlined, EyeOutlined, ReloadOutlined } from '@ant-design/icons';
import api from '../services/api';

interface InspectionItem {
  id: string;
  task_type: string;
  title: string;
  description?: string;
  location_name: string;
  worker_id: string;
  scheduled_date: string;
  status: string;
  created_at: string;
  ai_score?: number | null;
  ai_evaluation_summary?: string | null;
  image_url?: string | null;
}

const statusMap: Record<string, { text: string; color: string }> = {
  completed: { text: '已完成', color: 'green' },
  pending: { text: '待执行', color: 'orange' },
  in_progress: { text: '进行中', color: 'blue' },
};

const typeLabels: Record<string, string> = {
  cleaning: '保洁',
  greenery: '绿化',
  security: '安防',
  facility: '设施',
};

export default function CleaningManagement() {
  const [activeTab, setActiveTab] = useState('cleaning');
  const [data, setData] = useState<InspectionItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [detailVisible, setDetailVisible] = useState(false);
  const [createVisible, setCreateVisible] = useState(false);
  const [selected, setSelected] = useState<InspectionItem | null>(null);
  const [page, setPage] = useState(1);
  const [workers, setWorkers] = useState<{id: string; full_name: string; role: string}[]>([]);
  const [form] = Form.useForm();

  useEffect(() => { setPage(1); fetchData(1); }, [activeTab]);

  // 加载可指派的员工列表
  useEffect(() => {
    (async () => {
      try {
        const res = await api.get('/auth/users', { params: { role: 'maintenance', size: 100 } });
        const list = res.data?.items || res.data || [];
        // 也获取 admin/staff 角色的用户作为备选
        const res2 = await api.get('/auth/users', { params: { role: 'staff', size: 100 } });
        const list2 = res2.data?.items || res2.data || [];
        setWorkers([...list, ...list2]);
      } catch {
        // 如果获取失败，至少允许手动输入
      }
    })();
  }, []);

  const fetchData = async (p?: number) => {
    setLoading(true);
    try {
      const res = await api.get('/inspection', { params: { type: activeTab, page: p || page, page_size: 20 } });
      setData(res.data?.items || []);
      setTotal(res.data?.total || 0);
    } catch { setData([]); setTotal(0); }
    setLoading(false);
  };

  const handleCreate = async (values: any) => {
    try {
      await api.post('/inspection/tasks', {
        ...values,
        task_type: activeTab,
        scheduled_date: values.scheduled_date?.toISOString(),
      });
      message.success('任务创建成功');
      setCreateVisible(false);
      form.resetFields();
      fetchData();
    } catch {
      message.error('创建失败');
    }
  };

  const columns = [
    { title: '任务名称', dataIndex: 'title', key: 'title', ellipsis: true },
    { title: '地点', dataIndex: 'location_name', key: 'location', width: 120 },
    {
      title: '状态', dataIndex: 'status', key: 'status', width: 100,
      render: (s: string) => {
        const info = statusMap[s] || { text: s, color: 'default' };
        return <Tag color={info.color}>{info.text}</Tag>;
      },
    },
    {
      title: 'AI评分', dataIndex: 'ai_score', key: 'score', width: 160,
      render: (s: number | null) => s != null
        ? <span><Rate disabled value={Math.round(s / 20)} count={5} style={{ fontSize: 14 }} /> <span style={{ color: '#888', marginLeft: 4 }}>{s}分</span></span>
        : <Tag>待评估</Tag>,
    },
    {
      title: '执行时间', dataIndex: 'scheduled_date', key: 'date', width: 120,
      render: (t: string) => t?.slice(0, 10),
    },
    {
      title: '操作', key: 'action', width: 80,
      render: (_: any, record: InspectionItem) => (
        <Button size="small" type="link" icon={<EyeOutlined />} onClick={() => { setSelected(record); setDetailVisible(true); }}>详情</Button>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Card
        title="保洁/绿化管理"
        extra={
          <Space>
            <Button icon={<ReloadOutlined />} onClick={() => fetchData()}>刷新</Button>
            <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateVisible(true)}>创建任务</Button>
          </Space>
        }
      >
        <Tabs activeKey={activeTab} onChange={setActiveTab} items={[
          { key: 'cleaning', label: '保洁任务' },
          { key: 'greenery', label: '绿化养护' },
          { key: 'security', label: '安防巡检' },
          { key: 'facility', label: '设施巡检' },
        ]} />
        <Table
          columns={columns}
          dataSource={data}
          loading={loading}
          rowKey="id"
          pagination={{
            current: page,
            pageSize: 20,
            total,
            onChange: (p) => { setPage(p); fetchData(p); },
            showTotal: (t) => `共 ${t} 条`,
          }}
        />
      </Card>

      {/* 详情弹窗 */}
      <Modal title="任务详情" open={detailVisible} onCancel={() => setDetailVisible(false)} footer={null} width={700}>
        {selected && (
          <Descriptions column={2} bordered size="small">
            <Descriptions.Item label="任务名称">{selected.title}</Descriptions.Item>
            <Descriptions.Item label="任务类型"><Tag>{typeLabels[selected.task_type] || selected.task_type}</Tag></Descriptions.Item>
            <Descriptions.Item label="地点">{selected.location_name}</Descriptions.Item>
            <Descriptions.Item label="状态">
              <Tag color={statusMap[selected.status]?.color}>{statusMap[selected.status]?.text || selected.status}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="AI评分">
              {selected.ai_score != null ? (
                <span><Rate disabled value={Math.round(selected.ai_score / 20)} /> <span style={{ marginLeft: 8 }}>{selected.ai_score}分</span></span>
              ) : '待评估'}
            </Descriptions.Item>
            <Descriptions.Item label="执行时间">{selected.scheduled_date?.slice(0, 10)}</Descriptions.Item>
            <Descriptions.Item label="AI评价" span={2}>{selected.ai_evaluation_summary || '无'}</Descriptions.Item>
            {selected.description && <Descriptions.Item label="描述" span={2}>{selected.description}</Descriptions.Item>}
            {selected.image_url && (
              <Descriptions.Item label="巡检图片" span={2}>
                <Image src={selected.image_url} width={200} />
              </Descriptions.Item>
            )}
          </Descriptions>
        )}
      </Modal>

      {/* 创建任务弹窗 */}
      <Modal
        title={`创建${typeLabels[activeTab] || ''}任务`}
        open={createVisible}
        onCancel={() => { setCreateVisible(false); form.resetFields(); }}
        onOk={() => form.submit()}
        okText="创建"
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="title" label="任务名称" rules={[{ required: true, message: '请输入任务名称' }]}>
            <Input placeholder="如: 楼道清扫" />
          </Form.Item>
          <Form.Item name="description" label="任务描述">
            <Input.TextArea placeholder="任务详细描述" rows={2} />
          </Form.Item>
          <Form.Item name="location_name" label="地点名称" rules={[{ required: true }]}>
            <Input placeholder="如: A栋1单元" />
          </Form.Item>
          <Form.Item label="指定坐标" required>
            <Space>
              <Form.Item name="longitude" noStyle rules={[{ required: true, message: '经度' }]}>
                <InputNumber placeholder="经度" style={{ width: 150 }} />
              </Form.Item>
              <Form.Item name="latitude" noStyle rules={[{ required: true, message: '纬度' }]}>
                <InputNumber placeholder="纬度" style={{ width: 150 }} />
              </Form.Item>
            </Space>
          </Form.Item>
          <Form.Item name="allowed_radius" label="允许偏差半径(米)" initialValue={50}>
            <InputNumber min={1} max={500} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="worker_id" label="指派工人" rules={[{ required: true, message: '请选择指派工人' }]}>
            <Select
              placeholder="选择工人"
              showSearch
              optionFilterProp="label"
              options={workers.map(w => ({ value: w.id, label: `${w.full_name} (${w.role})` }))}
            />
          </Form.Item>
          <Form.Item name="scheduled_date" label="计划执行时间" rules={[{ required: true }]}>
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
