import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { LeftOutlined } from '@ant-design/icons';
import { Spin, message, Form, Input, Button } from 'antd';
import api from '../../services/api';
import { useAuthStore } from '../../stores/authStore';

export default function OwnerPersonalInfo() {
  const navigate = useNavigate();
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  
  // Use simple refresh trigger if needed, but normally global state handles simple sync
  const { setUsername } = useAuthStore();

  useEffect(() => {
    fetchProfile();
  }, []);

  const fetchProfile = async () => {
    try {
      setLoading(true);
      const res = await api.get('/auth/me');
      form.setFieldsValue({
        full_name: res.data.full_name,
        phone: res.data.phone,
        username: res.data.username
      });
    } catch (error) {
      console.error('Failed to fetch profile', error);
      message.error('加载信息失败');
    } finally {
      setLoading(false);
    }
  };

  const onFinish = async (values: any) => {
    try {
      setSaving(true);
      const res = await api.patch('/auth/me/info', {
        full_name: values.full_name
      });
      message.success('保存成功');
      // Update global store if needed (username is stored there, maybe full_name too eventually)
      setUsername(res.data.full_name || res.data.username);
      navigate(-1);
    } catch (error) {
      console.error('Save failed', error);
      message.error('保存失败');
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
        <span className="mobile-topbar-title">个人信息</span>
        <span className="mobile-topbar-right" />
      </div>

      <div className="mobile-content" style={{ padding: 16 }}>
        {loading ? (
          <div style={{ textAlign: 'center', padding: '50px 0' }}><Spin /></div>
        ) : (
          <Form
            form={form}
            layout="vertical"
            onFinish={onFinish}
            className="mobile-form"
          >
            <Form.Item name="username" label="当前账号" rules={[{ required: true }]}>
              <Input disabled size="large" />
            </Form.Item>
            
            <Form.Item name="phone" label="联系电话" rules={[{ required: true }]}>
              <Input disabled size="large" />
            </Form.Item>

            <Form.Item name="full_name" label="真实姓名" rules={[{ required: true, message: '请输入真实姓名' }]}>
              <Input size="large" placeholder="请输入您的真实姓名" />
            </Form.Item>

            <div style={{ marginTop: 32 }}>
              <Button type="primary" htmlType="submit" block size="large" loading={saving}>
                保存修改
              </Button>
            </div>
          </Form>
        )}
      </div>
    </div>
  );
}
