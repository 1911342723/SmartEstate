import { useState, useEffect } from 'react';
import { Button, Table, Tag, Space, Select, Modal, Form, Input, InputNumber, DatePicker, message } from 'antd';
import { BarChartOutlined, RobotOutlined, PlusOutlined, ReloadOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import { useSSE } from '../hooks/useSSE';
import api from '../services/api';

interface LedgerEntry {
  id: string;
  entry_number: string;
  sequence: number;
  transaction_date: string;
  debit_account: string;
  credit_account: string;
  amount: string;
  building: string | null;
  description: string;
  category: string;
  hash_value: string;
  created_at: string;
}

const categoryLabels: Record<string, string> = {
  property_fee: '物业费',
  parking_fee: '停车费',
  maintenance: '维修费',
  water: '水费',
  electricity: '电费',
  salary: '工资',
  equipment: '设备购置',
  other: '其他',
};

export default function Financial() {
  const [entries, setEntries] = useState<LedgerEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [categoryFilter, setCategoryFilter] = useState<string | undefined>();
  const [createOpen, setCreateOpen] = useState(false);
  const [form] = Form.useForm();
  const [chartConfig, setChartConfig] = useState<unknown>(null);

  const { isStreaming, streamText, agentSteps, startStream } = useSSE({
    onChartConfig: (config) => setChartConfig(config),
  });

  const fetchEntries = async () => {
    setLoading(true);
    try {
      const params: Record<string, unknown> = { page, size: 20 };
      if (categoryFilter) params.category = categoryFilter;
      const { data } = await api.get('/financial/ledger', { params });
      setEntries(data.items);
      setTotal(data.total);
    } catch {
      message.error('加载财务流水失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEntries();
  }, [page, categoryFilter]);

  const handleCreate = async (values: Record<string, unknown>) => {
    try {
      // 转换日期
      const payload = {
        ...values,
        transaction_date: (values.transaction_date as any)?.toISOString(),
      };
      await api.post('/financial/ledger', payload);
      message.success('流水记录创建成功');
      setCreateOpen(false);
      form.resetFields();
      fetchEntries();
    } catch {
      message.error('创建流水记录失败');
    }
  };

  const handleAnalyze = () => {
    startStream('/api/v1/financial/analysis/stream', {
      analysis_type: 'monthly_summary',
    });
  };

  const columns = [
    { title: '编号', dataIndex: 'entry_number', key: 'entry_number', width: 130 },
    { title: '描述', dataIndex: 'description', key: 'description', ellipsis: true },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      width: 100,
      render: (v: string) => <Tag bordered={false}>{categoryLabels[v] || v}</Tag>,
    },
    { title: '借方科目', dataIndex: 'debit_account', key: 'debit_account', width: 120 },
    { title: '贷方科目', dataIndex: 'credit_account', key: 'credit_account', width: 120 },
    {
      title: '金额',
      dataIndex: 'amount',
      key: 'amount',
      width: 110,
      render: (v: string) => `¥ ${Number(v).toFixed(2)}`,
    },
    { title: '楼栋', dataIndex: 'building', key: 'building', width: 80 },
    {
      title: '交易日期',
      dataIndex: 'transaction_date',
      key: 'transaction_date',
      width: 120,
      render: (v: string) => new Date(v).toLocaleDateString('zh-CN'),
    },
  ];

  return (
    <div>
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}
      >
        <h2 style={{ fontSize: 24, fontWeight: 600, margin: 0, color: 'var(--text-primary)' }}>财务看板</h2>
        <Space>
          <Button
            icon={<RobotOutlined />}
            onClick={handleAnalyze}
            loading={isStreaming}
          >
            AI 分析
          </Button>
          <Button
            type="primary"
            icon={<PlusOutlined />}
            onClick={() => setCreateOpen(true)}
            style={{ background: 'var(--text-primary)', color: 'var(--bg-primary)' }}
          >
            新增流水
          </Button>
        </Space>
      </motion.div>

      {/* Agent Steps */}
      {agentSteps.length > 0 && (
        <motion.div
          className="glass-card"
          style={{ padding: 16, marginBottom: 16 }}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h4 style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 8 }}>AI 助手进度</h4>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {agentSteps.map((step, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8, fontSize: 13, color: 'var(--text-primary)' }}>
                <div style={{ width: 5, height: 5, borderRadius: '50%', background: 'var(--text-secondary)' }} />
                {step}
              </div>
            ))}
          </div>
        </motion.div>
      )}

      {/* AI Report Text - Markdown */}
      {streamText && (
        <motion.div
          className="glass-card"
          style={{ padding: 20, marginBottom: 16 }}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
        >
          <h4 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12, color: 'var(--text-primary)' }}>AI 分析报告</h4>
          <div
            className={`markdown-report ${isStreaming ? 'stream-cursor' : ''}`}
            style={{ fontSize: 14, lineHeight: 1.8, color: 'var(--text-primary)' }}
          >
            <ReactMarkdown>{streamText}</ReactMarkdown>
          </div>
        </motion.div>
      )}

      {/* 财务流水列表 */}
      <motion.div className="glass-card" style={{ padding: 20 }} initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }}>
        <Space style={{ marginBottom: 16 }}>
          <Select
            placeholder="按分类筛选"
            allowClear
            style={{ width: 140 }}
            onChange={setCategoryFilter}
            options={Object.entries(categoryLabels).map(([k, v]) => ({ value: k, label: v }))}
          />
          <Button icon={<ReloadOutlined />} onClick={fetchEntries}>刷新</Button>
        </Space>

        <Table
          columns={columns}
          dataSource={entries}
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
          scroll={{ x: 900 }}
        />
      </motion.div>

      {/* 创建流水弹窗 */}
      <Modal
        title="新增财务流水"
        open={createOpen}
        onCancel={() => setCreateOpen(false)}
        onOk={() => form.submit()}
        width={520}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item name="description" label="描述" rules={[{ required: true, message: '请输入描述' }]}>
            <Input placeholder="如: 3月份A栋物业费收入" />
          </Form.Item>
          <Space>
            <Form.Item name="category" label="分类" rules={[{ required: true, message: '请选择分类' }]}>
              <Select style={{ width: 140 }} options={Object.entries(categoryLabels).map(([k, v]) => ({ value: k, label: v }))} />
            </Form.Item>
            <Form.Item name="amount" label="金额(元)" rules={[{ required: true, message: '请输入金额' }]}>
              <InputNumber min={0.01} step={0.01} style={{ width: 140 }} placeholder="1000.00" />
            </Form.Item>
          </Space>
          <Space>
            <Form.Item name="debit_account" label="借方科目" rules={[{ required: true, message: '请输入' }]}>
              <Input placeholder="银行存款" style={{ width: 160 }} />
            </Form.Item>
            <Form.Item name="credit_account" label="贷方科目" rules={[{ required: true, message: '请输入' }]}>
              <Input placeholder="物业费收入" style={{ width: 160 }} />
            </Form.Item>
          </Space>
          <Space>
            <Form.Item name="transaction_date" label="交易日期" rules={[{ required: true, message: '请选择日期' }]}>
              <DatePicker />
            </Form.Item>
            <Form.Item name="building" label="楼栋">
              <Input placeholder="可选" style={{ width: 100 }} />
            </Form.Item>
          </Space>
        </Form>
      </Modal>
    </div>
  );
}
