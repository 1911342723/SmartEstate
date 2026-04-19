import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Tag, Space, Card, message, Switch } from 'antd';
import { PlusOutlined, EditOutlined, HomeOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

interface Community {
  id: string;
  name: string;
  address: string;
  contact_phone: string | null;
  contact_person: string | null;
  total_buildings: number;
  total_units: number;
  total_area: number | null;
  description: string | null;
  is_active: boolean;
  created_at: string;
}

export default function CommunityManagement() {
  const [communities, setCommunities] = useState<Community[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form] = Form.useForm();
  const [page, setPage] = useState(1);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await api.get('/communities', { params: { page, size: 20 } });
      setCommunities(res.data.items);
      setTotal(res.data.total);
    } catch { message.error('加载小区列表失败'); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchData(); }, [page]);

  const handleSubmit = async () => {
    const values = await form.validateFields();
    try {
      if (editingId) {
        await api.patch(`/communities/${editingId}`, values);
        message.success('更新成功');
      } else {
        await api.post('/communities', values);
        message.success('创建成功');
      }
      setModalOpen(false);
      form.resetFields();
      setEditingId(null);
      fetchData();
    } catch { message.error('操作失败'); }
  };

  const columns = [
    { title: '小区名称', dataIndex: 'name', key: 'name',
      render: (name: string) => <span style={{ fontWeight: 500 }}>{name}</span> },
    { title: '地址', dataIndex: 'address', key: 'address', ellipsis: true },
    { title: '联系人', dataIndex: 'contact_person', key: 'contact_person' },
    { title: '联系电话', dataIndex: 'contact_phone', key: 'contact_phone' },
    { title: '楼栋数', dataIndex: 'total_buildings', key: 'total_buildings', width: 80 },
    { title: '总户数', dataIndex: 'total_units', key: 'total_units', width: 80 },
    { title: '状态', dataIndex: 'is_active', key: 'is_active', width: 80,
      render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '启用' : '停用'}</Tag> },
    { title: '操作', key: 'action', width: 100,
      render: (_: unknown, record: Community) => (
        <Button type="link" icon={<EditOutlined />} onClick={() => {
          setEditingId(record.id);
          form.setFieldsValue(record);
          setModalOpen(true);
        }}>编辑</Button>
      ),
    },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2 style={{ margin: 0, color: 'var(--text-primary)' }}>
          <HomeOutlined style={{ marginRight: 8 }} />小区管理
        </h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => {
          setEditingId(null); form.resetFields(); setModalOpen(true);
        }}>新增小区</Button>
      </div>

      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Table
          dataSource={communities} columns={columns} rowKey="id" loading={loading}
          pagination={{ current: page, total, pageSize: 20, onChange: setPage, showTotal: t => `共 ${t} 条` }}
        />
      </Card>

      <Modal
        title={editingId ? '编辑小区' : '新增小区'} open={modalOpen}
        onOk={handleSubmit} onCancel={() => { setModalOpen(false); setEditingId(null); }}
        width={600}
      >
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="name" label="小区名称" rules={[{ required: true }]}>
            <Input placeholder="请输入小区名称" />
          </Form.Item>
          <Form.Item name="address" label="地址" rules={[{ required: true }]}>
            <Input placeholder="请输入小区地址" />
          </Form.Item>
          <Space style={{ width: '100%' }} size={16}>
            <Form.Item name="contact_person" label="联系人">
              <Input placeholder="联系人" />
            </Form.Item>
            <Form.Item name="contact_phone" label="联系电话">
              <Input placeholder="联系电话" />
            </Form.Item>
          </Space>
          <Space style={{ width: '100%' }} size={16}>
            <Form.Item name="total_buildings" label="楼栋数">
              <InputNumber min={0} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="total_units" label="总户数">
              <InputNumber min={0} style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="total_area" label="总面积(㎡)">
              <InputNumber min={0} style={{ width: '100%' }} />
            </Form.Item>
          </Space>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="小区描述" />
          </Form.Item>
        </Form>
      </Modal>
    </motion.div>
  );
}
