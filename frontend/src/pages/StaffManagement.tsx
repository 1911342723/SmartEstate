/**
 * 管理端 - 员工管理页面。
 * 支持查看所有员工/业主, 审核待审核账号, 启用/禁用用户。
 */

import { useEffect, useState, useCallback } from 'react';
import { Table, Tag, Button, message, Select, Space, Modal } from 'antd';
import {
  CheckCircleOutlined,
  CloseCircleOutlined,
  StopOutlined,
  UserOutlined,
  ReloadOutlined,
  ExclamationCircleOutlined,
} from '@ant-design/icons';
import { motion } from 'framer-motion';
import api from '../services/api';

interface UserItem {
  id: string;
  username: string;
  phone: string;
  full_name: string;
  role: string;
  is_active: boolean;
  is_approved: boolean;
  created_at: string;
  updated_at: string;
}

const roleLabels: Record<string, string> = {
  admin: '管理员',
  security: '保安',
  maintenance: '维修工程师',
  inspector: '巡检员',
  customer_service: '客服专员',
  owner: '业主',
};

const roleColors: Record<string, string> = {
  admin: 'red',
  security: 'blue',
  maintenance: 'orange',
  inspector: 'green',
  customer_service: 'purple',
  owner: 'default',
};

export default function StaffManagement() {
  const [users, setUsers] = useState<UserItem[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [roleFilter, setRoleFilter] = useState<string | undefined>();
  const [approvedFilter, setApprovedFilter] = useState<boolean | undefined>();

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, any> = { page, size: 20 };
      if (roleFilter) params.role = roleFilter;
      if (approvedFilter !== undefined) params.is_approved = approvedFilter;
      const res = await api.get('/auth/users', { params });
      setUsers(res.data.items || []);
      setTotal(res.data.total || 0);
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      if (detail === 'Admin only') {
        message.error('需要管理员权限');
      } else {
        message.error('获取用户列表失败');
      }
    } finally {
      setLoading(false);
    }
  }, [page, roleFilter, approvedFilter]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const handleApprove = async (userId: string, approve: boolean) => {
    try {
      await api.patch(`/auth/users/${userId}/approve`, { is_approved: approve });
      message.success(approve ? '已通过审核' : '已驳回');
      await fetchUsers();
    } catch {
      message.error('操作失败');
    }
  };

  const handleToggleActive = async (userId: string, active: boolean) => {
    Modal.confirm({
      title: active ? '确认启用该用户?' : '确认禁用该用户?',
      icon: <ExclamationCircleOutlined />,
      content: active ? '启用后该用户将可以正常登录。' : '禁用后该用户将无法登录。',
      okText: '确认',
      cancelText: '取消',
      onOk: async () => {
        try {
          await api.patch(`/auth/users/${userId}/toggle-active?is_active=${active}`);
          message.success(active ? '已启用' : '已禁用');
          await fetchUsers();
        } catch {
          message.error('操作失败');
        }
      },
    });
  };

  const columns = [
    {
      title: '姓名',
      dataIndex: 'full_name',
      key: 'full_name',
      width: 120,
      render: (v: string) => <span style={{ fontWeight: 500 }}>{v}</span>,
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      width: 120,
    },
    {
      title: '手机号',
      dataIndex: 'phone',
      key: 'phone',
      width: 130,
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 110,
      render: (v: string) => (
        <Tag color={roleColors[v] || 'default'} bordered={false}>
          {roleLabels[v] || v}
        </Tag>
      ),
    },
    {
      title: '审核状态',
      dataIndex: 'is_approved',
      key: 'is_approved',
      width: 100,
      render: (v: boolean) =>
        v ? (
          <Tag icon={<CheckCircleOutlined />} color="success" bordered={false}>
            已通过
          </Tag>
        ) : (
          <Tag icon={<CloseCircleOutlined />} color="warning" bordered={false}>
            待审核
          </Tag>
        ),
    },
    {
      title: '账号状态',
      dataIndex: 'is_active',
      key: 'is_active',
      width: 90,
      render: (v: boolean) =>
        v ? (
          <Tag color="success" bordered={false}>启用</Tag>
        ) : (
          <Tag color="error" bordered={false}>禁用</Tag>
        ),
    },
    {
      title: '注册时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 170,
      render: (v: string) => new Date(v).toLocaleString('zh-CN'),
    },
    {
      title: '操作',
      key: 'actions',
      width: 180,
      render: (_: any, record: UserItem) => (
        <Space size={4}>
          {!record.is_approved && (
            <Button
              type="primary"
              size="small"
              icon={<CheckCircleOutlined />}
              onClick={() => handleApprove(record.id, true)}
            >
              通过
            </Button>
          )}
          {record.is_approved && record.role !== 'owner' && (
            <Button
              size="small"
              danger
              icon={<CloseCircleOutlined />}
              onClick={() => handleApprove(record.id, false)}
            >
              驳回
            </Button>
          )}
          {record.is_active ? (
            <Button
              size="small"
              icon={<StopOutlined />}
              onClick={() => handleToggleActive(record.id, false)}
            >
              禁用
            </Button>
          ) : (
            <Button
              size="small"
              type="default"
              onClick={() => handleToggleActive(record.id, true)}
            >
              启用
            </Button>
          )}
        </Space>
      ),
    },
  ];

  const pendingCount = users.filter((u) => !u.is_approved).length;

  return (
    <div>
      <motion.h2
        style={{ fontSize: 24, fontWeight: 600, marginBottom: 24, color: 'var(--text-primary)' }}
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
      >
        员工管理
        {pendingCount > 0 && (
          <Tag
            color="warning"
            bordered={false}
            style={{ marginLeft: 12, fontSize: 12, verticalAlign: 'middle' }}
          >
            {pendingCount} 人待审核
          </Tag>
        )}
      </motion.h2>

      {/* Filters */}
      <motion.div
        className="glass-card"
        style={{ padding: '16px 20px', marginBottom: 16, display: 'flex', gap: 12, alignItems: 'center', flexWrap: 'wrap' }}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
      >
        <Select
          placeholder="角色筛选"
          allowClear
          style={{ width: 150 }}
          value={roleFilter}
          onChange={(v) => { setRoleFilter(v); setPage(1); }}
          options={[
            { value: 'admin', label: '管理员' },
            { value: 'security', label: '保安' },
            { value: 'maintenance', label: '维修工程师' },
            { value: 'inspector', label: '巡检员' },
            { value: 'customer_service', label: '客服专员' },
            { value: 'owner', label: '业主' },
          ]}
        />
        <Select
          placeholder="审核状态"
          allowClear
          style={{ width: 140 }}
          value={approvedFilter}
          onChange={(v) => { setApprovedFilter(v); setPage(1); }}
          options={[
            { value: true, label: '已通过' },
            { value: false, label: '待审核' },
          ]}
        />
        <Button icon={<ReloadOutlined />} onClick={fetchUsers}>
          刷新
        </Button>
      </motion.div>

      {/* Table */}
      <motion.div
        className="glass-card"
        style={{ padding: 20 }}
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2 }}
      >
        <Table
          columns={columns}
          dataSource={users}
          rowKey="id"
          loading={loading}
          size="small"
          style={{ background: 'transparent' }}
          pagination={{
            current: page,
            total,
            pageSize: 20,
            onChange: setPage,
            showTotal: (t) => `共 ${t} 人`,
            showSizeChanger: false,
          }}
          rowClassName={(record) => (!record.is_approved ? 'pending-row' : '')}
        />
      </motion.div>
    </div>
  );
}
