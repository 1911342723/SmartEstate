import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, InputNumber, Select, Tag, Card, Tabs, Space, message } from 'antd';
import { PlusOutlined, SafetyCertificateOutlined, DeleteOutlined } from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

export default function AccessControlPage() {
  const [activeTab, setActiveTab] = useState('points');
  const [points, setPoints] = useState<any[]>([]);
  const [totalPoints, setTotalPoints] = useState(0);
  const [permissions, setPermissions] = useState<any[]>([]);
  const [logs, setLogs] = useState<any[]>([]);
  const [totalLogs, setTotalLogs] = useState(0);
  const [visitors, setVisitors] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [pointModal, setPointModal] = useState(false);
  const [permModal, setPermModal] = useState(false);
  const [visitorModal, setVisitorModal] = useState(false);
  const [pointForm] = Form.useForm();
  const [permForm] = Form.useForm();
  const [visitorForm] = Form.useForm();
  const [page, setPage] = useState(1);

  const fetchPoints = async () => {
    setLoading(true);
    try { const res = await api.get('/access-control/points', { params: { page, size: 20 } }); setPoints(res.data.items); setTotalPoints(res.data.total); }
    catch { message.error('加载门禁点位失败'); }
    finally { setLoading(false); }
  };

  const fetchPermissions = async () => {
    setLoading(true);
    try { const res = await api.get('/access-control/permissions'); setPermissions(res.data); }
    catch { setPermissions([]); }
    finally { setLoading(false); }
  };

  const fetchLogs = async () => {
    setLoading(true);
    try { const res = await api.get('/access-control/logs', { params: { page, size: 50 } }); setLogs(res.data.items); setTotalLogs(res.data.total); }
    catch { setLogs([]); }
    finally { setLoading(false); }
  };

  const fetchVisitors = async () => {
    try { const res = await api.get('/access-control/visitors'); setVisitors(res.data); }
    catch { setVisitors([]); }
  };

  useEffect(() => {
    if (activeTab === 'points') fetchPoints();
    else if (activeTab === 'permissions') fetchPermissions();
    else if (activeTab === 'logs') fetchLogs();
    else if (activeTab === 'visitors') fetchVisitors();
  }, [activeTab, page]);

  const handleCreatePoint = async () => {
    const values = await pointForm.validateFields();
    try { await api.post('/access-control/points', values); message.success('创建成功'); setPointModal(false); pointForm.resetFields(); fetchPoints(); }
    catch { message.error('创建失败'); }
  };

  const handleCreatePerm = async () => {
    const values = await permForm.validateFields();
    try { await api.post('/access-control/permissions', values); message.success('授权成功'); setPermModal(false); permForm.resetFields(); fetchPermissions(); }
    catch { message.error('授权失败'); }
  };

  const handleCreateVisitor = async () => {
    const values = await visitorForm.validateFields();
    try { await api.post('/access-control/visitors', values); message.success('通行证已生成'); setVisitorModal(false); visitorForm.resetFields(); fetchVisitors(); }
    catch { message.error('创建失败'); }
  };

  const handleRevoke = async (id: string) => {
    try { await api.delete(`/access-control/permissions/${id}`); message.success('已撤销'); fetchPermissions(); }
    catch { message.error('撤销失败'); }
  };

  const pointColumns = [
    { title: '名称', dataIndex: 'name', render: (n: string) => <span style={{ fontWeight: 500 }}>{n}</span> },
    { title: '位置', dataIndex: 'location_description' },
    { title: '设备ID', dataIndex: 'device_id' },
    { title: '设备类型', dataIndex: 'device_type', render: (t: string | null) => t || '-' },
    { title: '在线', dataIndex: 'is_online', width: 80, render: (v: boolean) => <Tag color={v ? 'green' : 'red'}>{v ? '在线' : '离线'}</Tag> },
  ];

  const permColumns = [
    { title: '用户ID', dataIndex: 'user_id', ellipsis: true, width: 120 },
    { title: '门禁点ID', dataIndex: 'access_point_id', ellipsis: true, width: 120 },
    { title: '类型', dataIndex: 'permission_type', render: (t: string) => <Tag color={t === 'permanent' ? 'blue' : 'orange'}>{t === 'permanent' ? '永久' : '临时'}</Tag> },
    { title: '开门方式', dataIndex: 'access_method' },
    { title: '操作', key: 'action', width: 80,
      render: (_: unknown, r: any) => <Button type="link" danger icon={<DeleteOutlined />} onClick={() => handleRevoke(r.id)}>撤销</Button> },
  ];

  const logColumns = [
    { title: '门禁点ID', dataIndex: 'access_point_id', ellipsis: true, width: 120 },
    { title: '用户ID', dataIndex: 'user_id', ellipsis: true, width: 120 },
    { title: '方式', dataIndex: 'access_method', width: 80 },
    { title: '异常', dataIndex: 'is_anomaly', width: 60, render: (v: boolean) => v ? <Tag color="red">是</Tag> : <Tag>否</Tag> },
    { title: '时间', dataIndex: 'created_at', render: (t: string) => t?.slice(0, 19).replace('T', ' ') },
  ];

  const visitorColumns = [
    { title: '访客姓名', dataIndex: 'visitor_name' },
    { title: '通行码', dataIndex: 'pass_code', width: 200 },
    { title: '有效至', dataIndex: 'valid_until', render: (t: string) => t?.slice(0, 16).replace('T', ' ') },
    { title: '可用次数', dataIndex: 'max_uses', render: (v: number | null) => v || '不限' },
    { title: '已用', dataIndex: 'used_count', width: 60 },
    { title: '状态', dataIndex: 'is_active', width: 60, render: (v: boolean) => <Tag color={v ? 'green' : 'default'}>{v ? '有效' : '失效'}</Tag> },
  ];

  const tabExtra = activeTab === 'points' ? <Button type="primary" icon={<PlusOutlined />} onClick={() => { pointForm.resetFields(); setPointModal(true); }}>新增门禁</Button>
    : activeTab === 'permissions' ? <Button type="primary" icon={<PlusOutlined />} onClick={() => { permForm.resetFields(); setPermModal(true); }}>新增授权</Button>
    : activeTab === 'visitors' ? <Button type="primary" icon={<PlusOutlined />} onClick={() => { visitorForm.resetFields(); setVisitorModal(true); }}>访客通行证</Button>
    : null;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }}>
      <h2 style={{ margin: '0 0 16px', color: 'var(--text-primary)' }}>
        <SafetyCertificateOutlined style={{ marginRight: 8 }} />门禁管理
      </h2>
      <Card style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border)' }}>
        <Tabs activeKey={activeTab} onChange={k => { setActiveTab(k); setPage(1); }} tabBarExtraContent={tabExtra} items={[
          { key: 'points', label: '门禁点位', children: <Table dataSource={points} columns={pointColumns} rowKey="id" loading={loading}
            pagination={{ current: page, total: totalPoints, pageSize: 20, onChange: setPage }} /> },
          { key: 'permissions', label: '权限管理', children: <Table dataSource={permissions} columns={permColumns} rowKey="id" loading={loading} pagination={false} /> },
          { key: 'logs', label: '开门记录', children: <Table dataSource={logs} columns={logColumns} rowKey="id" loading={loading}
            pagination={{ current: page, total: totalLogs, pageSize: 50, onChange: setPage }} /> },
          { key: 'visitors', label: '访客通行', children: <Table dataSource={visitors} columns={visitorColumns} rowKey="id" pagination={false} /> },
        ]} />
      </Card>

      <Modal title="新增门禁点位" open={pointModal} onOk={handleCreatePoint} onCancel={() => setPointModal(false)}>
        <Form form={pointForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="name" label="名称" rules={[{ required: true }]}><Input placeholder="如：1号楼大门" /></Form.Item>
          <Form.Item name="location_description" label="位置描述"><Input /></Form.Item>
          <Space style={{ width: '100%' }}>
            <Form.Item name="device_id" label="设备ID"><Input /></Form.Item>
            <Form.Item name="device_type" label="设备类型">
              <Select allowClear>
                <Select.Option value="face">人脸</Select.Option>
                <Select.Option value="card">刷卡</Select.Option>
                <Select.Option value="qr">二维码</Select.Option>
                <Select.Option value="mixed">混合</Select.Option>
              </Select>
            </Form.Item>
          </Space>
        </Form>
      </Modal>

      <Modal title="新增授权" open={permModal} onOk={handleCreatePerm} onCancel={() => setPermModal(false)}>
        <Form form={permForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="user_id" label="用户ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="access_point_id" label="门禁点位ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="permission_type" label="权限类型" rules={[{ required: true }]}>
            <Select><Select.Option value="permanent">永久</Select.Option><Select.Option value="temporary">临时</Select.Option></Select>
          </Form.Item>
          <Form.Item name="valid_from" label="生效时间" rules={[{ required: true }]}><Input type="datetime-local" /></Form.Item>
          <Form.Item name="valid_until" label="失效时间"><Input type="datetime-local" /></Form.Item>
        </Form>
      </Modal>

      <Modal title="生成访客通行证" open={visitorModal} onOk={handleCreateVisitor} onCancel={() => setVisitorModal(false)}>
        <Form form={visitorForm} layout="vertical" style={{ marginTop: 16 }}>
          <Form.Item name="visitor_name" label="访客姓名" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="visitor_phone" label="访客电话"><Input /></Form.Item>
          <Form.Item name="access_point_id" label="门禁点位ID" rules={[{ required: true }]}><Input /></Form.Item>
          <Form.Item name="valid_from" label="开始时间" rules={[{ required: true }]}><Input type="datetime-local" /></Form.Item>
          <Form.Item name="valid_until" label="结束时间" rules={[{ required: true }]}><Input type="datetime-local" /></Form.Item>
          <Form.Item name="max_uses" label="最大使用次数"><InputNumber min={1} style={{ width: '100%' }} placeholder="留空不限" /></Form.Item>
        </Form>
      </Modal>
    </motion.div>
  );
}
