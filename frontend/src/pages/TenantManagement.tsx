import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Tag, Select, Card, Tabs, Space, message } from 'antd';
import { PlusOutlined, UserSwitchOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

export default function TenantManagement() {
  const [activeTab, setActiveTab] = useState('tenants');
  const [tenants, setTenants] = useState<any[]>([]);
  const [leases, setLeases] = useState<any[]>([]);
  const [blacklist, setBlacklist] = useState<any[]>([]);
  const [totalTenants, setTotalTenants] = useState(0);
  const [totalLeases, setTotalLeases] = useState(0);
  const [loading, setLoading] = useState(false);
  const [tenantModal, setTenantModal] = useState(false);
  const [leaseModal, setLeaseModal] = useState(false);
  const [tenantForm] = Form.useForm();
  const [leaseForm] = Form.useForm();
  const [page, setPage] = useState(1);

  const fetchTenants = async () => {
    setLoading(true);
    try {
      const res = await api.get('/tenant/tenants', { params: { page, size: 20 } });
      setTenants(res.data.items); setTotalTenants(res.data.total);
    } catch { message.error('加载租客失败'); }
    finally { setLoading(false); }
  };

  const fetchLeases = async () => {
    setLoading(true);
    try {
      const res = await api.get('/tenant/leases', { params: { page, size: 20 } });
      setLeases(res.data.items); setTotalLeases(res.data.total);
    } catch { message.error('加载租约失败'); }
    finally { setLoading(false); }
  };

  const fetchBlacklist = async () => {
    try {
      const res = await api.get('/tenant/blacklist');
      setBlacklist(res.data);
    } catch { setBlacklist([]); }
  };

  useEffect(() => {
    if (activeTab === 'tenants') fetchTenants();
    else if (activeTab === 'leases') fetchLeases();
    else if (activeTab === 'blacklist') fetchBlacklist();
  }, [activeTab, page]);

  const handleCreateTenant = async () => {
    const values = await tenantForm.validateFields();
    try {
      await api.post('/tenant/tenants', values);
      message.success('创建成功');
      setTenantModal(false); tenantForm.resetFields(); fetchTenants();
    } catch { message.error('创建失败'); }
  };

  const handleCreateLease = async () => {
    const values = await leaseForm.validateFields();
    try {
      await api.post('/tenant/leases', values);
      message.success('创建成功');
      setLeaseModal(false); leaseForm.resetFields(); fetchLeases();
    } catch { message.error('创建失败'); }
  };

  const tenantColumns = [
    { title: '姓名', dataIndex: 'name', key: 'name', render: (n: string) => <span style={{ fontWeight: 500 }}>{n}</span> },
    { title: '电话', dataIndex: 'phone', key: 'phone' },
    { title: '紧急联系人', dataIndex: 'emergency_contact', key: 'ec' },
    { title: '紧急电话', dataIndex: 'emergency_phone', key: 'ep' },
    { title: '创建时间', dataIndex: 'created_at', key: 'created_at', render: (t: string) => t?.slice(0, 10) },
  ];

  const leaseColumns = [
    { title: '租客ID', dataIndex: 'tenant_id', key: 'tenant_id', ellipsis: true, width: 120 },
    { title: '房产ID', dataIndex: 'property_id', key: 'property_id', ellipsis: true, width: 120 },
    { title: '租期', key: 'period', render: (_: unknown, r: any) => `${r.start_date} ~ ${r.end_date}` },
    { title: '月租(元)', dataIndex: 'monthly_rent', render: (v: number) => `¥${v}` },
    { title: '状态', dataIndex: 'status', render: (s: string) => {
      const m: Record<string, { l: string; c: string }> = { active: { l: '生效', c: 'green' }, expired: { l: '到期', c: 'orange' }, terminated: { l: '终止', c: 'red' } };
      const v = m[s]; return <Tag color={v?.c}>{v?.l || s}</Tag>;
    }},
  ];

  const blColumns = [
    { title: '业主ID', dataIndex: 'owner_id', ellipsis: true, width: 120 },
    { title: '类型', dataIndex: 'blacklist_type', render: (t: string) =>
      ({ arrears: '欠费', violation: '违规', other: '其他' }[t] || t) },
    { title: '原因', dataIndex: 'reason', ellipsis: true },
    { title: '状态', dataIndex: 'status', render: (s: string) =>
      <Tag color={s === 'active' ? 'red' : 'default'}>{s === 'active' ? '生效' : '已解除'}</Tag> },
  ];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <h2 style={{ margin: '0 0 16px', color: 'var(--text-primary)' }}>
        <UserSwitchOutlined style={{ marginRight: 8 }} />租客管理
      </h2>

      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Tabs activeKey={activeTab} onChange={k => { setActiveTab(k); setPage(1); }}
          tabBarExtraContent={
            activeTab === 'tenants' ? <Button type="primary" icon={<PlusOutlined />} onClick={() => { tenantForm.resetFields(); setTenantModal(true); }}>新增租客</Button> :
            activeTab === 'leases' ? <Button type="primary" icon={<PlusOutlined />} onClick={() => { leaseForm.resetFields(); setLeaseModal(true); }}>新增租约</Button> : null
          }
          items={[
            { key: 'tenants', label: '租客列表', children: <Table dataSource={tenants} columns={tenantColumns} rowKey="id" loading={loading}
              pagination={{ current: page, total: totalTenants, pageSize: 20, onChange: setPage }} /> },
            { key: 'leases', label: '租约管理', children: <Table dataSource={leases} columns={leaseColumns} rowKey="id" loading={loading}
              pagination={{ current: page, total: totalLeases, pageSize: 20, onChange: setPage }} /> },
            { key: 'blacklist', label: '业主黑名单', children: <Table dataSource={blacklist} columns={blColumns} rowKey="id" pagination={false} /> },
          ]}
        />
      </Card>

      <Modal title="新增租客" open={tenantModal} onOk={handleCreateTenant} onCancel={() => setTenantModal(false)}>
        <Form form={tenantForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="name" label="姓名" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="phone" label="手机号" rules={[{ required: true, pattern: /^1[3-9]\d{9}$/, message: '请输入正确手机号' }]}><Input /></Form.Item>
          <Form.Item name="emergency_contact" label="紧急联系人"><Input /></Form.Item>
          <Form.Item name="emergency_phone" label="紧急联系电话"><Input /></Form.Item>
        </Form>
      </Modal>

      <Modal title="新增租约" open={leaseModal} onOk={handleCreateLease} onCancel={() => setLeaseModal(false)} width={500}>
        <Form form={leaseForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="tenant_id" label="租客ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="property_id" label="房产ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="owner_id" label="业主ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Space style={{ width: '100%' }}>
            <Form.Item name="start_date" label="开始日期" rules={[{ required: true }]}><Input type="date" /></Form.Item>
            <Form.Item name="end_date" label="结束日期" rules={[{ required: true }]}><Input type="date" /></Form.Item>
          </Space>
          <Form.Item name="monthly_rent" label="月租金(元)" rules={[{ required: true }]}><InputNumber min={0} style={{ width: '100%' }} /></Form.Item>
          <Form.Item name="deposit" label="押金(元)"><InputNumber min={0} style={{ width: '100%' }} /></Form.Item>
        </Form>
      </Modal>
    </motion.div>
  );
}
