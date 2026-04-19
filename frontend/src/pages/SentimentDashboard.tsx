import { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Table, Tag, List, Button, Space, message } from 'antd';
import { AlertOutlined, SmileOutlined, FrownOutlined, MehOutlined, RobotOutlined } from '@ant-design/icons';
import api from '../services/api';

interface SentimentAlert {
  id: string;
  topic: string;
  negative_count: number;
  avg_sentiment_score: number;
  status: string;
  ai_draft_response?: string;
  created_at: string;
}

export default function SentimentDashboard() {
  const [alerts, setAlerts] = useState<SentimentAlert[]>([]);
  const [stats, setStats] = useState({ positive: 0, neutral: 0, negative: 0, critical: 0 });
  const [loading, setLoading] = useState(false);

  useEffect(() => { fetchData(); }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const res = await api.get('/sentiment/alerts');
      setAlerts(res.data?.items || res.data || []);
    } catch { /* ignore */ }
    setLoading(false);
  };

  const statusColor: Record<string, string> = {
    pending: 'orange', processing: 'blue', resolved: 'green',
  };

  const columns = [
    { title: '话题', dataIndex: 'topic', key: 'topic' },
    { title: '负面数量', dataIndex: 'negative_count', key: 'count' },
    {
      title: '平均情感分', dataIndex: 'avg_sentiment_score', key: 'score',
      render: (v: number) => <span style={{ color: v < -0.5 ? '#f5222d' : v < 0 ? '#fa8c16' : '#52c41a' }}>{v?.toFixed(2)}</span>,
    },
    {
      title: '状态', dataIndex: 'status', key: 'status',
      render: (s: string) => <Tag color={statusColor[s]}>{s === 'pending' ? '待处理' : s === 'processing' ? '处理中' : '已处理'}</Tag>,
    },
    { title: '时间', dataIndex: 'created_at', key: 'time', render: (t: string) => t?.slice(0, 16) },
    {
      title: '操作', key: 'action',
      render: (_: any, record: SentimentAlert) => (
        <Space>
          <Button size="small" type="primary" icon={<RobotOutlined />}>AI起草回应</Button>
        </Space>
      ),
    },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card><Statistic title="正面舆情" value={stats.positive} prefix={<SmileOutlined style={{ color: '#52c41a' }} />} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="中性舆情" value={stats.neutral} prefix={<MehOutlined style={{ color: '#1890ff' }} />} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="负面舆情" value={stats.negative} prefix={<FrownOutlined style={{ color: '#fa8c16' }} />} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="严重预警" value={stats.critical} prefix={<AlertOutlined style={{ color: '#f5222d' }} />} /></Card>
        </Col>
      </Row>

      <Card title="舆情预警列表">
        <Table columns={columns} dataSource={alerts} loading={loading} rowKey="id" />
      </Card>
    </div>
  );
}
