import { useState } from 'react';
import { Card, Form, Input, Button, DatePicker, message, QRCode, Result, Space, Tag } from 'antd';
import { UserAddOutlined, QrcodeOutlined } from '@ant-design/icons';
import api from '../../services/api';

export default function OwnerVisitor() {
  const [form] = Form.useForm();
  const [pass, setPass] = useState<any>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleCreate = async (values: any) => {
    setSubmitting(true);
    try {
      const data = {
        visitor_name: values.visitor_name,
        visitor_phone: values.visitor_phone,
        visit_date: values.visit_date?.format('YYYY-MM-DD'),
        purpose: values.purpose || '访问',
      };
      const res = await api.post('/access-control/visitor-passes', data);
      setPass(res.data);
      message.success('访客通行证已生成');
    } catch {
      message.error('生成失败');
    }
    setSubmitting(false);
  };

  return (
    <div style={{ padding: 16, maxWidth: 500, margin: '0 auto' }}>
      <Card title="访客授权" extra={<UserAddOutlined />}>
        {!pass ? (
          <Form form={form} layout="vertical" onFinish={handleCreate}>
            <Form.Item name="visitor_name" label="访客姓名" rules={[{ required: true }]}>
              <Input placeholder="请输入访客姓名" />
            </Form.Item>
            <Form.Item name="visitor_phone" label="访客手机号" rules={[{ required: true }]}>
              <Input placeholder="请输入手机号" />
            </Form.Item>
            <Form.Item name="visit_date" label="来访日期" rules={[{ required: true }]}>
              <DatePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="purpose" label="来访事由">
              <Input placeholder="如：家庭聚会、搬家等" />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={submitting} block icon={<QrcodeOutlined />}>
              生成通行证
            </Button>
          </Form>
        ) : (
          <Result
            icon={<QRCode value={pass.qr_code || pass.id || 'VISITOR_PASS'} size={200} />}
            title="通行证已生成"
            subTitle={
              <Space direction="vertical">
                <span>访客: {pass.visitor_name}</span>
                <span>有效期: {pass.visit_date || pass.valid_until}</span>
                <Tag color="green">请出示此二维码通行</Tag>
              </Space>
            }
            extra={<Button onClick={() => setPass(null)}>再次邀请</Button>}
          />
        )}
      </Card>
    </div>
  );
}
