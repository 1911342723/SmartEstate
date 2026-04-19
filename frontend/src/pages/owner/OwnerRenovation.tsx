import { useState } from 'react';
import { Card, Form, Input, Button, DatePicker, Steps, message, Result, Tag } from 'antd';
import { SendOutlined } from '@ant-design/icons';
import api from '../../services/api';

const { TextArea } = Input;
const { RangePicker } = DatePicker;

export default function OwnerRenovation() {
  const [step, setStep] = useState(0);
  const [form] = Form.useForm();
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleSubmit = async (values: any) => {
    setSubmitting(true);
    try {
      const data = {
        ...values,
        planned_start_date: values.dates?.[0]?.format('YYYY-MM-DD'),
        planned_end_date: values.dates?.[1]?.format('YYYY-MM-DD'),
      };
      delete data.dates;
      const res = await api.post('/renovation/applications', data);
      setResult(res.data);
      setStep(2);
      message.success('装修申请已提交');
    } catch {
      message.error('提交失败');
    }
    setSubmitting(false);
  };

  return (
    <div style={{ padding: 16, maxWidth: 500, margin: '0 auto' }}>
      <Card title="装修申请">
        <Steps current={step} size="small" items={[
          { title: '填写信息' },
          { title: '上传图纸' },
          { title: '提交成功' },
        ]} style={{ marginBottom: 24 }} />

        {step < 2 && (
          <Form form={form} layout="vertical" onFinish={handleSubmit}>
            <Form.Item name="renovation_description" label="装修描述" rules={[{ required: true, message: '请描述装修内容' }]}>
              <TextArea rows={4} placeholder="请描述装修方案（如：拆除卧室隔断墙，厨房改开放式…）" />
            </Form.Item>
            <Form.Item name="dates" label="计划工期" rules={[{ required: true, message: '请选择工期' }]}>
              <RangePicker style={{ width: '100%' }} />
            </Form.Item>
            <Form.Item name="contractor_name" label="施工方名称">
              <Input placeholder="施工公司/团队名称" />
            </Form.Item>
            <Form.Item name="contractor_phone" label="施工方电话">
              <Input placeholder="联系电话" />
            </Form.Item>
            <Button type="primary" htmlType="submit" loading={submitting} block icon={<SendOutlined />}>
              提交申请
            </Button>
          </Form>
        )}

        {step === 2 && result && (
          <Result
            status="success"
            title="装修申请已提交"
            subTitle={`申请编号: ${result.application_number || result.id}`}
            extra={<Tag color="blue">等待AI审图...</Tag>}
          />
        )}
      </Card>
    </div>
  );
}
