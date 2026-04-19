/**
 * 管理端 - 知识库管理页面。
 * 支持知识条目的 CRUD、分类筛选、关键词搜索。
 */

import { useState, useEffect, useCallback } from 'react';
import {
  Table, Button, Input, Select, Modal, Form, message,
  Space, Tag, Popconfirm, Card, Statistic, Row, Col,
} from 'antd';
import {
  PlusOutlined, SearchOutlined, DeleteOutlined,
  EditOutlined, BookOutlined, AppstoreOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

interface KnowledgeItem {
  id: string;
  title: string;
  content: string;
  category: string;
  created_at: string;
}

const CATEGORY_COLORS: Record<string, string> = {
  '物业费': 'blue',
  '报修': 'orange',
  '装修': 'purple',
  '停车': 'green',
  '门禁': 'cyan',
  '安全': 'red',
  '公告': 'gold',
  '缴费': 'geekblue',
};

export default function KnowledgeBase() {
  const [items, setItems] = useState<KnowledgeItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(10);
  const [keyword, setKeyword] = useState('');
  const [category, setCategory] = useState<string | undefined>(undefined);
  const [categories, setCategories] = useState<string[]>([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState<KnowledgeItem | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [form] = Form.useForm();

  const fetchData = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, any> = { page, size: pageSize };
      if (keyword) params.keyword = keyword;
      if (category) params.category = category;
      const res = await api.get('/properties/knowledge', { params });
      setItems(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch {
      message.error('加载知识库数据失败');
    } finally {
      setLoading(false);
    }
  }, [page, pageSize, keyword, category]);

  const fetchCategories = async () => {
    try {
      const res = await api.get('/properties/knowledge/categories');
      setCategories(res.data || []);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  useEffect(() => {
    fetchCategories();
  }, []);

  const handleSearch = () => {
    setPage(1);
    fetchData();
  };

  const handleCreate = () => {
    setEditingItem(null);
    form.resetFields();
    setModalOpen(true);
  };

  const handleEdit = (record: KnowledgeItem) => {
    setEditingItem(record);
    form.setFieldsValue(record);
    setModalOpen(true);
  };

  const handleDelete = async (id: string) => {
    try {
      await api.delete(`/properties/knowledge/${id}`);
      message.success('删除成功');
      fetchData();
      fetchCategories();
    } catch {
      message.error('删除失败');
    }
  };

  const handleSubmit = async () => {
    try {
      const values = await form.validateFields();
      setSubmitting(true);

      if (editingItem) {
        await api.put(`/properties/knowledge/${editingItem.id}`, values);
        message.success('更新成功');
      } else {
        await api.post('/properties/knowledge', values);
        message.success('创建成功');
      }

      setModalOpen(false);
      form.resetFields();
      fetchData();
      fetchCategories();
    } catch (err: any) {
      if (err?.errorFields) return; // form validation
      message.error('操作失败');
    } finally {
      setSubmitting(false);
    }
  };

  const columns = [
    {
      title: '标题',
      dataIndex: 'title',
      key: 'title',
      width: 240,
      ellipsis: true,
      render: (text: string) => (
        <span style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{text}</span>
      ),
    },
    {
      title: '分类',
      dataIndex: 'category',
      key: 'category',
      width: 120,
      render: (cat: string) => (
        <Tag color={CATEGORY_COLORS[cat] || 'default'}>{cat}</Tag>
      ),
    },
    {
      title: '内容摘要',
      dataIndex: 'content',
      key: 'content',
      ellipsis: true,
      render: (text: string) => (
        <span style={{ color: 'var(--text-secondary)', fontSize: 13 }}>
          {text.slice(0, 80)}{text.length > 80 ? '...' : ''}
        </span>
      ),
    },
    {
      title: '更新时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (text: string) => (
        <span style={{ color: 'var(--text-secondary)', fontSize: 13 }}>
          {new Date(text).toLocaleString('zh-CN')}
        </span>
      ),
    },
    {
      title: '操作',
      key: 'actions',
      width: 150,
      render: (_: any, record: KnowledgeItem) => (
        <Space>
          <Button
            type="text"
            icon={<EditOutlined />}
            size="small"
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确认删除这条知识？"
            onConfirm={() => handleDelete(record.id)}
            okText="删除"
            cancelText="取消"
          >
            <Button type="text" danger icon={<DeleteOutlined />} size="small">
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <motion.h2
        style={{ fontSize: 24, fontWeight: 600, marginBottom: 24, color: 'var(--text-primary)' }}
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
      >
        知识库管理
      </motion.h2>

      {/* Stat Cards */}
      <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.05 }}>
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={8}>
            <Card className="glass-card" style={{ background: 'var(--bg-card)' }}>
              <Statistic
                title={<span style={{ color: 'var(--text-secondary)' }}>知识总量</span>}
                value={total}
                prefix={<BookOutlined style={{ color: '#667eea' }} />}
                valueStyle={{ color: 'var(--text-primary)' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card className="glass-card" style={{ background: 'var(--bg-card)' }}>
              <Statistic
                title={<span style={{ color: 'var(--text-secondary)' }}>分类数</span>}
                value={categories.length}
                prefix={<AppstoreOutlined style={{ color: '#764ba2' }} />}
                valueStyle={{ color: 'var(--text-primary)' }}
              />
            </Card>
          </Col>
          <Col span={8}>
            <Card className="glass-card" style={{ background: 'var(--bg-card)' }}>
              <Statistic
                title={<span style={{ color: 'var(--text-secondary)' }}>本页条目</span>}
                value={items.length}
                prefix={<BookOutlined style={{ color: '#10a37f' }} />}
                valueStyle={{ color: 'var(--text-primary)' }}
              />
            </Card>
          </Col>
        </Row>
      </motion.div>

      {/* Toolbar */}
      <motion.div
        className="glass-card"
        style={{
          padding: 16,
          marginBottom: 16,
          background: 'var(--bg-card)',
          display: 'flex',
          gap: 12,
          alignItems: 'center',
          flexWrap: 'wrap',
        }}
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <Input
          placeholder="搜索标题或内容..."
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onPressEnter={handleSearch}
          prefix={<SearchOutlined />}
          style={{ width: 260, borderRadius: 8 }}
          allowClear
        />
        <Select
          placeholder="筛选分类"
          value={category}
          onChange={(val) => { setCategory(val); setPage(1); }}
          allowClear
          style={{ width: 160, borderRadius: 8 }}
        >
          {categories.map((c) => (
            <Select.Option key={c} value={c}>
              {c}
            </Select.Option>
          ))}
        </Select>
        <Button icon={<ReloadOutlined />} onClick={() => { setKeyword(''); setCategory(undefined); setPage(1); }}>
          重置
        </Button>
        <div style={{ flex: 1 }} />
        <Button
          type="primary"
          icon={<PlusOutlined />}
          onClick={handleCreate}
          style={{
            borderRadius: 8,
            background: 'var(--text-primary)',
            color: 'var(--bg-primary)',
            border: 'none',
          }}
        >
          新增知识
        </Button>
      </motion.div>

      {/* Table */}
      <motion.div
        className="glass-card"
        style={{ background: 'var(--bg-card)' }}
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.15 }}
      >
        <Table
          dataSource={items}
          columns={columns}
          rowKey="id"
          loading={loading}
          pagination={{
            current: page,
            pageSize: pageSize,
            total: total,
            showSizeChanger: true,
            showTotal: (t) => `共 ${t} 条`,
            onChange: (p, s) => { setPage(p); setPageSize(s); },
          }}
          style={{ background: 'transparent' }}
        />
      </motion.div>

      {/* Create/Edit Modal */}
      <Modal
        title={editingItem ? '编辑知识' : '新增知识'}
        open={modalOpen}
        onCancel={() => { setModalOpen(false); form.resetFields(); }}
        onOk={handleSubmit}
        confirmLoading={submitting}
        okText={editingItem ? '更新' : '创建'}
        cancelText="取消"
        width={640}
      >
        <Form form={form} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item
            name="title"
            label="标题"
            rules={[{ required: true, message: '请输入标题' }]}
          >
            <Input placeholder="知识条目标题" maxLength={256} />
          </Form.Item>
          <Form.Item
            name="category"
            label="分类"
            rules={[{ required: true, message: '请输入分类' }]}
          >
            <Input placeholder="如：物业费、报修、装修等" maxLength={64} />
          </Form.Item>
          <Form.Item
            name="content"
            label="内容"
            rules={[{ required: true, message: '请输入知识内容' }]}
          >
            <Input.TextArea
              rows={8}
              placeholder="详细的知识内容（将自动生成向量嵌入用于智能检索）"
              showCount
            />
          </Form.Item>
          <Form.Item name="source_url" label="来源链接">
            <Input placeholder="可选，知识来源的URL" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
