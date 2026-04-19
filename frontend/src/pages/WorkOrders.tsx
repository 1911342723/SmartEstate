import { useState, useEffect } from 'react';
import { Table, Tag, Button, Space, Input, Select, Modal, Form, message, Drawer, Descriptions } from 'antd';
import { PlusOutlined, ReloadOutlined, EyeOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

const statusLabels: Record<string, string> = {
  pending: '待处理',
  assigned: '已分配',
  in_progress: '处理中',
  completed: '已完成',
  reviewed: '已评价',
  cancelled: '已取消',
};

const severityLabels: Record<string, string> = {
  minor: '轻微',
  moderate: '中等',
  severe: '较高',
  critical: '严重',
};

const categoryLabels: Record<string, string> = {
  plumbing: '水管维修',
  electrical: '电气维修',
  structural: '房屋结构',
  hvac: '暖通空调',
  elevator: '电梯维修',
  other: '其他',
};

interface WorkOrder {
  id: string;
  order_number: string;
  title: string;
  description: string;
  fault_category: string;
  severity: string;
  priority: string;
  status: string;
  image_urls: string[] | null;
  ai_diagnosis: Record<string, unknown> | null;
  reporter_id: string;
  assignee_id: string | null;
  property_id: string;
  created_at: string;
  assigned_at: string | null;
  completed_at: string | null;
  rating: number | null;
}

export default function WorkOrders() {
  const [orders, setOrders] = useState<WorkOrder[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const [categoryFilter, setCategoryFilter] = useState<string | undefined>();
  const [createOpen, setCreateOpen] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [currentOrder, setCurrentOrder] = useState<WorkOrder | null>(null);
  const [propertyOptions, setPropertyOptions] = useState<{value: string; label: string}[]>([]);
  const [form] = Form.useForm();

  const fetchPropertyOptions = async () => {
    try {
      const { data } = await api.get('/properties', { params: { page: 1, size: 100 } });
      setPropertyOptions(
        data.items.map((p: { id: string; building: string; unit: string; room_number: string }) => ({
          value: p.id,
          label: `${p.building} ${p.unit} ${p.room_number}`,
        })),
      );
    } catch {
      // 静默失败
    }
  };

  const fetchOrders = async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page, size: 20 };
      if (statusFilter) params.status = statusFilter;
      if (categoryFilter) params.fault_category = categoryFilter;
      const { data } = await api.get('/work-orders', { params });
      setOrders(data.items);
      setTotal(data.total);
    } catch {
      message.error('加载工单列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, [page, statusFilter, categoryFilter]);

  const handleCreate = async (values: Record<string, unknown>) => {
    try {
      await api.post('/work-orders', values);
      message.success('工单创建成功');
      setCreateOpen(false);
      form.resetFields();
      fetchOrders();
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      message.error(detail || '创建工单失败，请检查所填信息');
    }
  };

  const openCreateModal = () => {
    fetchPropertyOptions();
    setCreateOpen(true);
  };

  const handleViewDetail = async (id: string) => {
    try {
      const { data } = await api.get(`/work-orders/${id}`);
      setCurrentOrder(data);
      setDetailOpen(true);
    } catch {
      message.error('获取工单详情失败');
    }
  };

  const handleUpdateStatus = async (orderId: string, newStatus: string) => {
    try {
      await api.patch(`/work-orders/${orderId}`, { status: newStatus });
      message.success('状态更新成功');
      fetchOrders();
      // 如果详情弹窗仍开着则刷新
      if (currentOrder?.id === orderId) {
        const { data } = await api.get(`/work-orders/${orderId}`);
        setCurrentOrder(data);
      }
    } catch {
      message.error('更新状态失败');
    }
  };

  const columns = [
    { title: '工单号', dataIndex: 'order_number', key: 'order_number', width: 130 },
    { title: '标题', dataIndex: 'title', key: 'title', ellipsis: true },
    {
      title: '类别',
      dataIndex: 'fault_category',
      key: 'fault_category',
      width: 110,
      render: (v: string) => categoryLabels[v] || v,
    },
    {
      title: '严重程度',
      dataIndex: 'severity',
      key: 'severity',
      width: 90,
      render: (v: string) => <Tag bordered={false}>{severityLabels[v] || v}</Tag>,
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (v: string) => <Tag bordered={false}>{statusLabels[v] || v}</Tag>,
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      render: (v: string) => new Date(v).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'action',
      width: 80,
      render: (_: unknown, record: WorkOrder) => (
        <Button type="link" size="small" icon={<EyeOutlined />} onClick={() => handleViewDetail(record.id)}>
          详情
        </Button>
      ),
    },
  ];

  return (
    <div>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}
      >
        <h2 style={{ fontSize: 24, fontWeight: 600, margin: 0, color: 'var(--text-primary)' }}>工单管理</h2>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={openCreateModal}
          style={{ background: 'var(--text-primary)', color: 'var(--bg-primary)' }}
        >
          新建工单
        </Button>
      </motion.div>

      <motion.div className="glass-card" style={{ padding: 20 }} initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
        <Space style={{ marginBottom: 16 }} wrap>
          <Select
            placeholder="按状态筛选"
            allowClear
            style={{ width: 140 }}
            onChange={setStatusFilter}
            options={Object.entries(statusLabels).map(([k, v]) => ({ value: k, label: v }))}
          />
          <Select
            placeholder="按类别筛选"
            allowClear
            style={{ width: 140 }}
            onChange={setCategoryFilter}
            options={Object.entries(categoryLabels).map(([k, v]) => ({ value: k, label: v }))}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchOrders}>刷新</Button>
        </Space>

        <Table
          columns={columns}
          dataSource={orders}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            total,
            pageSize: 20,
            onChange: setPage,
            showTotal: (t) => `共 ${t} 条记录`,
          }}
          size="middle"
        />
      </motion.div>

      {/* 创建工单弹窗 */}
      <Modal
        title="新建工单"
        open={createOpen}
        onCancel={() => setCreateOpen(false)}
        onOk={() => form.submit()}
        width={600}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="title" label="标题" rules={[{ required: true, message: '请输入标题' }]}>
            <Input placeholder="简要描述问题" />
          </Form.Item>
          <Form.Item name="description" label="描述" rules={[{ required: true, message: '请输入详情' }]}>
            <Input.TextArea rows={3} placeholder="详细描述问题情况" />
          </Form.Item>
          <Space>
            <Form.Item name="fault_category" label="分类" rules={[{ required: true, message: '请选择分类' }]}>
              <Select style={{ width: 160 }} options={Object.entries(categoryLabels).map(([k, v]) => ({ value: k, label: v }))} />
            </Form.Item>
            <Form.Item name="severity" label="严重程度" initialValue="moderate">
              <Select style={{ width: 120 }} options={Object.entries(severityLabels).map(([k, v]) => ({ value: k, label: v }))} />
            </Form.Item>
          </Space>
          <Form.Item name="property_id" label="关联房产" rules={[{ required: true, message: '请选择关联房产' }]}>
            <Select
              showSearch
              placeholder="选择关联房产"
              optionFilterProp="label"
              options={propertyOptions}
              style={{ width: '100%' }}
              notFoundContent={propertyOptions.length === 0 ? '暂无房产数据，请先创建房产' : '未找到匹配项'}
            />
          </Form.Item>
        </Form>
      </Modal>

      {/* 工单详情抽屉 */}
      <Drawer
        title={`工单详情 - ${currentOrder?.order_number || ''}`}
        open={detailOpen}
        onClose={() => setDetailOpen(false)}
        width={520}
      >
        {currentOrder && (
          <>
            <Descriptions column={1} bordered size="small" style={{ marginBottom: 16 }}>
              <Descriptions.Item label="标题">{currentOrder.title}</Descriptions.Item>
              <Descriptions.Item label="描述">{currentOrder.description}</Descriptions.Item>
              <Descriptions.Item label="类别">{categoryLabels[currentOrder.fault_category] || currentOrder.fault_category}</Descriptions.Item>
              <Descriptions.Item label="严重程度">{severityLabels[currentOrder.severity] || currentOrder.severity}</Descriptions.Item>
              <Descriptions.Item label="状态">
                <Tag bordered={false}>{statusLabels[currentOrder.status] || currentOrder.status}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="报修人 ID">{currentOrder.reporter_id}</Descriptions.Item>
              <Descriptions.Item label="处理人 ID">{currentOrder.assignee_id || '未分配'}</Descriptions.Item>
              <Descriptions.Item label="房产 ID">{currentOrder.property_id}</Descriptions.Item>
              <Descriptions.Item label="创建时间">{new Date(currentOrder.created_at).toLocaleString('zh-CN')}</Descriptions.Item>
              {currentOrder.assigned_at && (
                <Descriptions.Item label="分配时间">{new Date(currentOrder.assigned_at).toLocaleString('zh-CN')}</Descriptions.Item>
              )}
              {currentOrder.completed_at && (
                <Descriptions.Item label="完成时间">{new Date(currentOrder.completed_at).toLocaleString('zh-CN')}</Descriptions.Item>
              )}
              {currentOrder.rating && (
                <Descriptions.Item label="评分">{currentOrder.rating} / 5</Descriptions.Item>
              )}
            </Descriptions>

            {currentOrder.ai_diagnosis && (
              <div style={{ marginBottom: 16 }}>
                <h4 style={{ marginBottom: 8 }}>AI 诊断</h4>
                <pre style={{ fontSize: 12, background: 'var(--bg-secondary)', padding: 12, borderRadius: 6, overflow: 'auto' }}>
                  {JSON.stringify(currentOrder.ai_diagnosis, null, 2)}
                </pre>
              </div>
            )}

            {/* 状态操作按钮 */}
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              {currentOrder.status === 'pending' && (
                <Button size="small" onClick={() => handleUpdateStatus(currentOrder.id, 'assigned')}>分配</Button>
              )}
              {currentOrder.status === 'assigned' && (
                <Button size="small" onClick={() => handleUpdateStatus(currentOrder.id, 'in_progress')}>开始处理</Button>
              )}
              {currentOrder.status === 'in_progress' && (
                <Button size="small" onClick={() => handleUpdateStatus(currentOrder.id, 'completed')}>标记完成</Button>
              )}
            </div>
          </>
        )}
      </Drawer>
    </div>
  );
}
