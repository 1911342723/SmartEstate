import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { LeftOutlined } from '@ant-design/icons';
import { message, Form, Input, Button } from 'antd';
import api from '../../services/api';

export default function OwnerChangePassword() {
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [saving, setSaving] = useState(false);

  const onFinish = async (values: any) => {
    if (values.new_password !== values.confirm_password) {
      message.error('两次输入的新密码不一致');
      return;
    }
    
    try {
      setSaving(true);
      await api.patch('/auth/me/password', {
        old_password: values.old_password,
        new_password: values.new_password
      });
      message.success('密码修改成功，请重新登录');
      navigate('/owner/login', { replace: true });
    } catch (error: any) {
      console.error('Password change failed', error);
      message.error(error.response?.data?.detail || '修改失败');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="mobile-page">
      <div className="mobile-topbar">
        <span className="mobile-topbar-left" onClick={() => navigate(-1)}>
          <LeftOutlined />返回
        </span>
        <span className="mobile-topbar-title">修改密码</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 16 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={onFinish}
          className="mobile-form"
        >
          <Form.Item 
            name="old_password" 
            label="原密码" 
            rules={[{ required: true, message: '请输入原密码' }]}
          >
            <Input.Password size="large" placeholder="请输入当前密码" />
          </Form.Item>

          <Form.Item 
            name="new_password" 
            label="新密码" 
            rules={[
              { required: true, message: '请输入新密码' },
              { min: 6, message: '密码长度不能少于6位' }
            ]}
          >
            <Input.Password size="large" placeholder="请输入新密码（至少6位）" />
          </Form.Item>
          
          <Form.Item 
            name="confirm_password" 
            label="确认新密码" 
            rules={[
              { required: true, message: '请确认新密码' }
            ]}
          >
            <Input.Password size="large" placeholder="请再次输入新密码" />
          </Form.Item>

          <div style={{ marginTop: 32 }}>
            <Button type="primary" htmlType="submit" block size="large" loading={saving}>
              确认修改
            </Button>
          </div>
        </Form>
      </div>
    </div>
  );
}
