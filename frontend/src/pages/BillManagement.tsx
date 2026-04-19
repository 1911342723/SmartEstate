import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Tag, DatePicker, Select, Card, Space, message, Statistic } from 'antd';
import { PlusOutlined, FileTextOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

export default function BillManagement() {
  const [bills, setBills] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<string | undefined>();
  const [generateModalOpen, setGenerateModalOpen] = useState(false);
  const [genForm] = Form.useForm();

  const fetchBills = async () => {
    setLoading(true);
    try {
      const params: any = { page, size: 20 };
      if (statusFilter) params.status = statusFilter;
      const res = await api.get('/billing/bills', { params });
      setBills(res.data.items);
      setTotal(res.data.total);
    } catch { message.error('加载账单失败'); }
    finally { setLoading(false); }
  };

  useEffect(() => { fetchBills(); }, [page, statusFilter]);

  const handleGenerate = async () => {
    const values = await genForm.validateFields();
    try {
      const res = await api.post('/billing/bills/generate', values);
      message.success(`生成完成：新建 ${res.data.created} 条，跳过 ${res.data.skipped} 条`);
      setGenerateModalOpen(false);
      genForm.resetFields();
      fetchBills();
    } catch { message.error('生成失败'); }
  };

  const statusMap: Record<string, { label: string; color: string }> = {
    pending: { label: '待缴', color: 'orange' },
    partial_paid: { label: '部分缴', color: 'blue' },
    paid: { label: '已缴', color: 'green' },
    overdue: { label: '逾期', color: 'red' },
    void: { label: '作废', color: 'default' },
  };

  const columns = [
    { title: '账单号', dataIndex: 'bill_number', key: 'bill_number', width: 160 },
    { title: '房产ID', dataIndex: 'property_id', key: 'property_id', width: 120, ellipsis: true },
    { title: '账期', key: 'period', width: 200,
      render: (_: unknown, r: any) => `${r.billing_period_start} ~ ${r.billing_period_end}` },
    { title: '应付(元)', dataIndex: 'total_amount', key: 'total_amount', width: 100,
      render: (v: number) => <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>¥{v}</span> },
    { title: '已付(元)', dataIndex: 'paid_amount', key: 'paid_amount', width: 100,
      render: (v: number) => <span>¥{v}</span> },
    { title: '到期日', dataIndex: 'due_date', key: 'due_date', width: 110 },
    { title: '状态', dataIndex: 'status', key: 'status', width: 80,
      render: (s: string) => { const m = statusMap[s]; return <Tag color={m?.color}>{m?.label || s}</Tag>; } },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 16 }}>
        <h2 style={{ margin: 0, color: 'var(--text-primary)' }}>
          <FileTextOutlined style={{ marginRight: 8 }} />账单管理
        </h2>
        <Space>
          <Select placeholder="筛选状态" allowClear style={{ width: 120 }}
            onChange={v => { setStatusFilter(v); setPage(1); }}>
            {Object.entries(statusMap).map(([k, v]) => <Select.Option key={k} value={k}>{v.label}</Select.Option>)}
          </Select>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => { genForm.resetFields(); setGenerateModalOpen(true); }}>
            批量生成
          </Button>
        </Space>
      </div>

      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Table dataSource={bills} columns={columns} rowKey="id" loading={loading}
          pagination={{ current: page, total, pageSize: 20, onChange: setPage, showTotal: t => `共 ${t} 条` }} />
      </Card>

      <Modal title="批量生成账单" open={generateModalOpen} onOk={handleGenerate}
        onCancel={() => setGenerateModalOpen(false)} width={500}>
        <Form form={genForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="billing_period_start" label="账期开始" rules={[{ required: true }]}>
            <Input type="date" />
          </Form.Item>
          <Form.Item name="billing_period_end" label="账期结束" rules={[{ required: true }]}>
            <Input type="date" />
          </Form.Item>
          <Form.Item name="due_date" label="到期日" rules={[{ required: true }]}>
            <Input type="date" />
          </Form.Item>
          <Form.Item name="property_id" label="指定房产(可选)">
            <Input placeholder="留空则批量生成所有房产" />
          </Form.Item>
        </Form>
      </Modal>
    </motion.div>
  );
}
