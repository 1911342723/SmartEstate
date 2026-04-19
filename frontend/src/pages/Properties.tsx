import { useState, useEffect } from 'react';
import { Table, Button, Space, Input, Select, Modal, Form, message, Tag } from 'antd';
import { PlusOutlined, ReloadOutlined, EyeOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

interface Property {
  id: string;
  building: string;
  unit: string;
  room_number: string;
  property_type: string;
  area: number;
  floor: number;
  floor_plan_url: string | null;
  created_at: string;
}

const typeLabels: Record<string, string> = {
  residential: '住宅',
  commercial: '商业',
  parking: '车位',
  storage: '储藏间',
};

export default function Properties() {
  const [properties, setProperties] = useState<Property[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [buildingFilter, setBuildingFilter] = useState<string>('');
  const [createOpen, setCreateOpen] = useState(false);
  const [detailOpen, setDetailOpen] = useState(false);
  const [currentProperty, setCurrentProperty] = useState<Property | null>(null);
  const [form] = Form.useForm();

  const fetchProperties = async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page, size: 20 };
      if (buildingFilter) params.building = buildingFilter;
      const { data } = await api.get('/properties', { params });
      setProperties(data.items);
      setTotal(data.total);
    } catch {
      message.error('加载房产列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProperties();
  }, [page]);

  const handleCreate = async (values: Record<string, unknown>) => {
    try {
      await api.post('/properties', values);
      message.success('房产创建成功');
      setCreateOpen(false);
      form.resetFields();
      fetchProperties();
    } catch {
      message.error('创建房产失败');
    }
  };

  const handleViewDetail = async (id: string) => {
    try {
      const { data } = await api.get(`/properties/${id}`);
      setCurrentProperty(data);
      setDetailOpen(true);
    } catch {
      message.error('获取房产详情失败');
    }
  };

  const columns = [
    { title: '楼栋', dataIndex: 'building', key: 'building', width: 100 },
    { title: '单元', dataIndex: 'unit', key: 'unit', width: 80 },
    { title: '房号', dataIndex: 'room_number', key: 'room_number', width: 80 },
    {
      title: '类型',
      dataIndex: 'property_type',
      key: 'property_type',
      width: 80,
      render: (v: string) => <Tag bordered={false}>{typeLabels[v] || v}</Tag>,
    },
    {
      title: '面积(㎡)',
      dataIndex: 'area',
      key: 'area',
      width: 100,
      render: (v: number) => v.toFixed(2),
    },
    { title: '楼层', dataIndex: 'floor', key: 'floor', width: 70 },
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
      render: (_: unknown, record: Property) => (
        <Button type="link" icon={<EyeOutlined />} onClick={() => handleViewDetail(record.id)}>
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
        <h2 style={{ fontSize: 24, fontWeight: 600, margin: 0, color: 'var(--text-primary)' }}>房产管理</h2>
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={() => setCreateOpen(true)}
          style={{ background: 'var(--text-primary)', color: 'var(--bg-primary)' }}
        >
          新增房产
        </Button>
      </motion.div>

      <motion.div className="glass-card" style={{ padding: 20 }} initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
        <Space style={{ marginBottom: 16 }}>
          <Input
            placeholder="按楼栋搜索"
            value={buildingFilter}
            onChange={(e) => setBuildingFilter(e.target.value)}
            onPressEnter={fetchProperties}
            style={{ width: 160 }}
            allowClear
          />
          <Button icon={<ReloadOutlined />} onClick={fetchProperties}>刷新</Button>
        </Space>

        <Table
          columns={columns}
          dataSource={properties}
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

      {/* 新增房产弹窗 */}
      <Modal
        title="新增房产"
        open={createOpen}
        onCancel={() => setCreateOpen(false)}
        onOk={() => form.submit()}
        width={520}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Space style={{ width: '100%' }} direction="vertical" size={0}>
            <Space>
              <Form.Item name="building" label="楼栋" rules={[{ required: true, message: '请输入楼栋' }]}>
                <Input placeholder="如: A栋" />
              </Form.Item>
              <Form.Item name="unit" label="单元" rules={[{ required: true, message: '请输入单元' }]}>
                <Input placeholder="如: 1单元" />
              </Form.Item>
              <Form.Item name="room_number" label="房号" rules={[{ required: true, message: '请输入房号' }]}>
                <Input placeholder="如: 1201" />
              </Form.Item>
            </Space>
            <Space>
              <Form.Item name="property_type" label="类型" initialValue="residential">
                <Select style={{ width: 120 }} options={[
                  { value: 'residential', label: '住宅' },
                  { value: 'commercial', label: '商业' },
                  { value: 'parking', label: '车位' },
                  { value: 'storage', label: '储藏间' },
                ]} />
              </Form.Item>
              <Form.Item name="area" label="面积(㎡)" rules={[{ required: true, message: '请输入面积' }]}>
                <Input type="number" placeholder="89.5" />
              </Form.Item>
              <Form.Item name="floor" label="楼层" rules={[{ required: true, message: '请输入楼层' }]}>
                <Input type="number" placeholder="12" />
              </Form.Item>
            </Space>
          </Space>
        </Form>
      </Modal>

      {/* 房产详情弹窗 */}
      <Modal
        title="房产详情"
        open={detailOpen}
        onCancel={() => setDetailOpen(false)}
        footer={null}
        width={480}
      >
        {currentProperty && (
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div><strong>楼栋：</strong>{currentProperty.building}</div>
            <div><strong>单元：</strong>{currentProperty.unit}</div>
            <div><strong>房号：</strong>{currentProperty.room_number}</div>
            <div><strong>类型：</strong>{typeLabels[currentProperty.property_type] || currentProperty.property_type}</div>
            <div><strong>面积：</strong>{currentProperty.area} ㎡</div>
            <div><strong>楼层：</strong>{currentProperty.floor}</div>
            <div style={{ gridColumn: '1 / -1' }}>
              <strong>创建时间：</strong>{new Date(currentProperty.created_at).toLocaleString('zh-CN')}
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
