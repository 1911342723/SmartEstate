import { useState, useEffect } from 'react';
import { Table, Button, Space, Select, Modal, Form, Input, DatePicker, InputNumber, Tag, message } from 'antd';
import { PlusOutlined, ReloadOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

interface InspectionTask {
  id: string;
  task_type: string;
  title: string;
  location_name: string;
  worker_id: string;
  scheduled_date: string;
  status: string;
  created_at: string;
}

const statusLabels: Record<string, string> = {
  pending: '待巡检',
  completed: '已完成',
  expired: '已过期',
};

const typeLabels: Record<string, string> = {
  daily: '日常巡检',
  fire_safety: '消防安全',
  equipment: '设备检查',
  cleanliness: '环境卫生',
  security: '安保巡查',
};

export default function Inspection() {
  const [tasks, setTasks] = useState<InspectionTask[]>([]);
  const [loading, setLoading] = useState(false);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const [typeFilter, setTypeFilter] = useState<string | undefined>();
  const [createOpen, setCreateOpen] = useState(false);
  const [form] = Form.useForm();

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = {};
      if (statusFilter) params.status = statusFilter;
      if (typeFilter) params.task_type = typeFilter;
      const { data } = await api.get('/inspection/tasks', { params });
      setTasks(data);
    } catch {
      message.error('加载巡检任务列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, [statusFilter, typeFilter]);

  const handleCreate = async (values: Record<string, unknown>) => {
    try {
      const payload = {
        ...values,
        scheduled_date: (values.scheduled_date as any)?.toISOString(),
        latitude: Number(values.latitude) || 0,
        longitude: Number(values.longitude) || 0,
      };
      await api.post('/inspection/tasks', payload);
      message.success('巡检任务创建成功');
      setCreateOpen(false);
      form.resetFields();
      fetchTasks();
    } catch {
      message.error('创建巡检任务失败');
    }
  };

  const columns = [
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '类型',
      dataIndex: 'task_type',
      key: 'task_type',
      width: 110,
      render: (v: string) => <Tag bordered={false}>{typeLabels[v] || v}</Tag>,
    },
    { title: '巡检地点', dataIndex: 'location_name', key: 'location_name', width: 140 },
    { title: '负责人 ID', dataIndex: 'worker_id', key: 'worker_id', width: 120, ellipsis: true },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 90,
      render: (v: string) => <Tag bordered={false}>{statusLabels[v] || v}</Tag>,
    },
    {
      title: '计划日期',
      dataIndex: 'scheduled_date',
      key: 'scheduled_date',
      width: 120,
      render: (v: string) => new Date(v).toLocaleDateString('zh-CN'),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      render: (v: string) => new Date(v).toLocaleString('zh-CN'),
    },
  ];

  return (
    <div>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}
      >
        <h2 style={{ fontSize: 24, fontWeight: 600, margin: 0, color: 'var(--text-primary)' }}>质量巡检</h2>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setCreateOpen(true)}
          style={{ background: 'var(--text-primary)', color: 'var(--bg-primary)' }}
        >
          新建任务
        </Button>
      </motion.div>

      <motion.div className="glass-card" style={{ padding: 20 }} initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
        <Space style={{ marginBottom: 16 }} wrap>
          <Select
            placeholder="按状态筛选"
            allowClear
            style={{ width: 130 }}
            onChange={setStatusFilter}
            options={Object.entries(statusLabels).map(([k, v]) => ({ value: k, label: v }))}
          />
          <Select
            placeholder="按类型筛选"
            allowClear
            style={{ width: 130 }}
            onChange={setTypeFilter}
            options={Object.entries(typeLabels).map(([k, v]) => ({ value: k, label: v }))}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchTasks}>刷新</Button>
        </Space>

        <Table
          columns={columns}
          dataSource={tasks}
          rowKey="id"
          loading={loading}
          pagination={{ pageSize: 20, showTotal: (t) => `共 ${t} 条记录` }}
          size="middle"
        />
      </motion.div>

      {/* 创建巡检任务 */}
      <Modal
        title="新建巡检任务"
        open={createOpen}
        onCancel={() => setCreateOpen(false)}
        onOk={() => form.submit()}
        width={520}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="title" label="任务标题" rules={[{ required: true, message: '请输入标题' }]}>
            <Input placeholder="如: A栋消防通道巡检" />
          </Form.Item>
          <Form.Item name="description" label="任务描述">
            <Input.TextArea rows={2} placeholder="可选的备注描述" />
          </Form.Item>
          <Space>
            <Form.Item name="task_type" label="类型" rules={[{ required: true, message: '请选择类型' }]}>
              <Select style={{ width: 140 }} options={Object.entries(typeLabels).map(([k, v]) => ({ value: k, label: v }))} />
            </Form.Item>
            <Form.Item name="scheduled_date" label="计划日期" rules={[{ required: true, message: '请选择日期' }]}>
              <DatePicker />
            </Form.Item>
          </Space>
          <Form.Item name="location_name" label="巡检地点" rules={[{ required: true, message: '请输入地点' }]}>
            <Input placeholder="如: A栋1层消防通道" />
          </Form.Item>
          <Space>
            <Form.Item name="latitude" label="纬度" rules={[{ required: true, message: '请输入' }]}>
              <InputNumber placeholder="30.0" style={{ width: 130 }} />
            </Form.Item>
            <Form.Item name="longitude" label="经度" rules={[{ required: true, message: '请输入' }]}>
              <InputNumber placeholder="120.0" style={{ width: 130 }} />
            </Form.Item>
          </Space>
          <Form.Item name="worker_id" label="负责人 ID" rules={[{ required: true, message: '请输入负责人 ID' }]}>
            <Input placeholder="员工系统 ID" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
