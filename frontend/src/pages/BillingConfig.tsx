import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Select, Tag, Space, Card, Tabs, message } from 'antd';
import { PlusOutlined, DollarOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

export default function BillingConfig() {
  const [chargeItems, setChargeItems] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [ruleModalOpen, setRuleModalOpen] = useState(false);
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null);
  const [rules, setRules] = useState<any[]>([]);
  const [form] = Form.useForm();
  const [ruleForm] = Form.useForm();
  const [page, setPage] = useState(1);

  const fetchChargeItems = async () => {
    setLoading(true);
    try {
      const res = await api.get('/billing/charge-items', { params: { page, size: 20 } });
      setChargeItems(res.data.items);
      setTotal(res.data.total);
    } catch { message.error('加载失败'); }
    finally { setLoading(false); }
  };

  const fetchRules = async (itemId: string) => {
    try {
      const res = await api.get(`/billing/charging-rules/${itemId}`);
      setRules(res.data);
    } catch { setRules([]); }
  };

  useEffect(() => { fetchChargeItems(); }, [page]);

  const handleCreateItem = async () => {
    const values = await form.validateFields();
    try {
      await api.post('/billing/charge-items', values);
      message.success('创建成功');
      setModalOpen(false);
      form.resetFields();
      fetchChargeItems();
    } catch { message.error('创建失败'); }
  };

  const handleCreateRule = async () => {
    const values = await ruleForm.validateFields();
    try {
      await api.post('/billing/charging-rules', { ...values, charge_item_id: selectedItemId });
      message.success('规则创建成功');
      setRuleModalOpen(false);
      ruleForm.resetFields();
      if (selectedItemId) fetchRules(selectedItemId);
    } catch { message.error('创建失败'); }
  };

  const categoryMap: Record<string, { label: string; color: string }> = {
    property_fee: { label: '物业费', color: 'blue' },
    utility: { label: '水电费', color: 'cyan' },
    parking: { label: '停车费', color: 'orange' },
    deposit: { label: '押金', color: 'purple' },
    other: { label: '其他', color: 'default' },
  };

  const columns = [
    { title: '项目编码', dataIndex: 'code', key: 'code', width: 120 },
    { title: '项目名称', dataIndex: 'name', key: 'name', render: (n: string) => <span style={{ fontWeight: 500 }}>{n}</span> },
    { title: '分类', dataIndex: 'category', key: 'category', width: 100,
      render: (c: string) => { const m = categoryMap[c]; return <Tag color={m?.color}>{m?.label || c}</Tag>; } },
    { title: '状态', dataIndex: 'is_active', key: 'is_active', width: 80,
      render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '启用' : '停用'}</Tag> },
    { title: '操作', key: 'action', width: 120,
      render: (_: unknown, record: any) => (
        <Button type="link" onClick={() => { setSelectedItemId(record.id); fetchRules(record.id); setRuleModalOpen(true); }}>
          计费规则
        </Button>
      ),
    },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2 style={{ margin: 0, color: 'var(--text-primary)' }}>
          <DollarOutlined style={{ marginRight: 8 }} />收费配置
        </h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => { form.resetFields(); setModalOpen(true); }}>
          新增收费项目
        </Button>
      </div>

      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Table dataSource={chargeItems} columns={columns} rowKey="id" loading={loading}
          pagination={{ current: page, total, pageSize: 20, onChange: setPage, showTotal: t => `共 ${t} 条` }} />
      </Card>

      {/* 新增收费项目 */}
      <Modal title="新增收费项目" open={modalOpen} onOk={handleCreateItem} onCancel={() => setModalOpen(false)} width={500}>
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="name" label="项目名称" rules={[{ required: true }]}><Input placeholder="如：物业费" /></Form.Item>
          <Form.Item name="code" label="项目编码" rules={[{ required: true }]}><Input placeholder="如：PROPERTY_FEE" /></Form.Item>
          <Form.Item name="category" label="分类" rules={[{ required: true }]}>
            <Select placeholder="选择分类">
              <Select.Option value="property_fee">物业费</Select.Option>
              <Select.Option value="utility">水电费</Select.Option>
              <Select.Option value="parking">停车费</Select.Option>
              <Select.Option value="deposit">押金</Select.Option>
              <Select.Option value="other">其他</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item name="description" label="描述"><Input.TextArea rows={2} /></Form.Item>
        </Form>
      </Modal>

      {/* 计费规则 */}
      <Modal title="计费规则" open={ruleModalOpen} onCancel={() => setRuleModalOpen(false)} width={700}
        footer={[
          <Button key="add" type="primary" icon={<PlusOutlined />} onClick={() => {
            Modal.confirm({
              title: '新增计费规则', width: 500,
              content: (
                <Form form={ruleForm} layout="vertical" style={{ marginTop: 16 }}>
                  <Form.Item name="billing_method" label="计费方式" rules={[{ required: true }]}>
                    <Select>
                      <Select.Option value="by_area">按面积</Select.Option>
                      <Select.Option value="by_unit">按户</Select.Option>
                      <Select.Option value="by_meter">按仪表</Select.Option>
                      <Select.Option value="fixed">固定金额</Select.Option>
                    </Select>
                  </Form.Item>
                  <Form.Item name="unit_price" label="单价" rules={[{ required: true }]}><InputNumber min={0} step={0.01} style={{ width: '100%' }} /></Form.Item>
                  <Form.Item name="billing_cycle" label="计费周期" rules={[{ required: true }]}>
                    <Select>
                      <Select.Option value="monthly">月</Select.Option>
                      <Select.Option value="quarterly">季</Select.Option>
                      <Select.Option value="yearly">年</Select.Option>
                      <Select.Option value="one_time">一次性</Select.Option>
                    </Select>
                  </Form.Item>
                  <Form.Item name="effective_from" label="生效日期" rules={[{ required: true }]}><Input type="date" /></Form.Item>
                </Form>
              ),
              onOk: handleCreateRule,
            });
          }}>新增规则</Button>,
        ]}
      >
        <Table dataSource={rules} rowKey="id" size="small" pagination={false} columns={[
          { title: '计费方式', dataIndex: 'billing_method', render: (m: string) =>
            ({ by_area: '按面积', by_unit: '按户', by_meter: '按仪表', fixed: '固定' }[m] || m) },
          { title: '单价', dataIndex: 'unit_price' },
          { title: '周期', dataIndex: 'billing_cycle', render: (c: string) =>
            ({ monthly: '月', quarterly: '季', yearly: '年', one_time: '一次性' }[c] || c) },
          { title: '生效日期', dataIndex: 'effective_from' },
          { title: '状态', dataIndex: 'is_active', render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '有效' : '失效'}</Tag> },
        ]} />
      </Modal>
    </motion.div>
  );
}
