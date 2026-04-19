import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Select, Tag, Card, Space, message } from 'antd';
import { PlusOutlined, CarOutlined, EditOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

export default function ParkingManagement() {
  const [spaces, setSpaces] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form] = Form.useForm();
  const [page, setPage] = useState(1);
  const [typeFilter, setTypeFilter] = useState<string | undefined>();

  const fetchSpaces = async () => {
    setLoading(true);
    try {
      const params: any = { page, size: 20 };
      if (typeFilter) params.space_type = typeFilter;
      const res = await api.get('/parking/spaces', { params });
      setSpaces(res.data.items); setTotal(res.data.total);
    } catch { message.error('加载车位失败'); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchSpaces(); }, [page, typeFilter]);

  const handleSubmit = async () => {
    const values = await form.validateFields();
    try {
      if (editingId) {
        await api.patch(`/parking/spaces/${editingId}`, values);
        message.success('更新成功');
      } else {
        await api.post('/parking/spaces', values);
        message.success('创建成功');
      }
      setModalOpen(false); form.resetFields(); setEditingId(null); fetchSpaces();
    } catch { message.error('操作失败'); }
  };

  const typeMap: Record<string, { l: string; c: string }> = {
    fixed: { l: '固定', c: 'blue' }, temporary: { l: '临时', c: 'orange' },
    shared: { l: '共享', c: 'cyan' }, monthly: { l: '月租', c: 'purple' },
  };
  const statusMap: Record<string, { l: string; c: string }> = {
    available: { l: '空闲', c: 'green' }, occupied: { l: '占用', c: 'red' },
    reserved: { l: '预留', c: 'blue' }, maintenance: { l: '维护', c: 'default' },
  };

  const columns = [
    { title: '车位编号', dataIndex: 'space_number', render: (n: string) => <span style={{ fontWeight: 600 }}>{n}</span> },
    { title: '区域', dataIndex: 'area' },
    { title: '楼层', dataIndex: 'floor' },
    { title: '类型', dataIndex: 'space_type', render: (t: string) => { const m = typeMap[t]; return <Tag color={m?.c}>{m?.l || t}</Tag>; } },
    { title: '车牌号', dataIndex: 'plate_number' },
    { title: '月费(元)', dataIndex: 'monthly_fee', render: (v: number | null) => v ? `¥${v}` : '-' },
    { title: '状态', dataIndex: 'status', render: (s: string) => { const m = statusMap[s]; return <Tag color={m?.c}>{m?.l || s}</Tag>; } },
    { title: '操作', key: 'action', width: 80,
      render: (_: unknown, record: any) => (
        <Button type="link" icon={<EditOutlined />} onClick={() => {
          setEditingId(record.id); form.setFieldsValue(record); setModalOpen(true);
        }}>编辑</Button>
      ),
    },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2 style={{ margin: 0, color: 'var(--text-primary)' }}><CarOutlined style={{ marginRight: 8 }} />停车管理</h2>
        <Space>
          <Select placeholder="类型筛选" allowClear style={{ width: 120 }} onChange={v => { setTypeFilter(v); setPage(1); }}>
            {Object.entries(typeMap).map(([k, v]) => <Select.Option key={k} value={k}>{v.l}</Select.Option>)}
          </Select>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingId(null); form.resetFields(); setModalOpen(true); }}>新增车位</Button>
        </Space>
      </div>

      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Table dataSource={spaces} columns={columns} rowKey="id" loading={loading}
          pagination={{ current: page, total, pageSize: 20, onChange: setPage, showTotal: t => `共 ${t} 条` }} />
      </Card>

      <Modal title={editingId ? '编辑车位' : '新增车位'} open={modalOpen} onOk={handleSubmit}
        onCancel={() => { setModalOpen(false); setEditingId(null); }} width={500}>
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="space_number" label="车位编号" rules={[{ required: !editingId }]}><Input placeholder="如：A-B1-001" disabled={!!editingId} /></Form.Item>
          <Space style={{ width: '100%' }}>
            <Form.Item name="area" label="区域"><Input placeholder="如：A区" /></Form.Item>
            <Form.Item name="floor" label="楼层"><Input placeholder="如：B1" /></Form.Item>
          </Space>
          <Form.Item name="space_type" label="类型" rules={[{ required: !editingId }]}>
            <Select>
              {Object.entries(typeMap).map(([k, v]) => <Select.Option key={k} value={k}>{v.l}</Select.Option>)}
            </Select>
          </Form.Item>
          <Form.Item name="plate_number" label="绑定车牌"><Input placeholder="如：京A12345" /></Form.Item>
          <Form.Item name="monthly_fee" label="月租费(元)"><InputNumber min={0} style={{ width: '100%' }} /></Form.Item>
        </Form>
      </Modal>
    </motion.div>
  );
}
