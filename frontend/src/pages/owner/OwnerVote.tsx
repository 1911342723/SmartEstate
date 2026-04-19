import { useState, useEffect } from 'react';
import { Card, List, Tag, Button, Progress, Radio, message, Result, Space, Divider } from 'antd';
import { CheckCircleOutlined, LikeOutlined, DislikeOutlined } from '@ant-design/icons';
import api from '../../services/api';

interface VoteTopic {
  id: string;
  title: string;
  description: string;
  options: string[];
  deadline: string;
  status: string;
  results?: Record<string, number>;
  my_vote?: string;
}

export default function OwnerVote() {
  const [topics, setTopics] = useState<VoteTopic[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => { fetchTopics(); }, []);

  const fetchTopics = async () => {
    setLoading(true);
    try {
      const res = await api.get('/tenant/vote-topics');
      setTopics(res.data?.items || res.data || []);
    } catch { /* ignore */ }
    setLoading(false);
  };

  const handleVote = async (topicId: string, option: string) => {
    try {
      await api.post(`/tenant/vote-topics/${topicId}/vote`, { option });
      message.success('投票成功');
      fetchTopics();
    } catch { message.error('投票失败'); }
  };

  return (
    <div style={{ padding: 16, maxWidth: 500, margin: '0 auto' }}>
      <Card title="投票表决">
        <List
          loading={loading}
          dataSource={topics}
          renderItem={(topic) => (
            <Card size="small" style={{ marginBottom: 12 }}>
              <div style={{ marginBottom: 8 }}>
                <strong>{topic.title}</strong>
                <Tag style={{ marginLeft: 8 }} color={topic.status === 'active' ? 'green' : 'default'}>
                  {topic.status === 'active' ? '投票中' : '已结束'}
                </Tag>
              </div>
              <p style={{ color: '#666', fontSize: 13 }}>{topic.description}</p>

              {topic.status === 'active' && !topic.my_vote && (
                <Space direction="vertical" style={{ width: '100%' }}>
                  {topic.options?.map((opt, i) => (
                    <Button key={i} block onClick={() => handleVote(topic.id, opt)}>{opt}</Button>
                  ))}
                </Space>
              )}

              {topic.my_vote && (
                <Result
                  status="success"
                  title="已投票"
                  subTitle={`您选择了: ${topic.my_vote}`}
                  style={{ padding: '12px 0' }}
                />
              )}

              {topic.results && (
                <div style={{ marginTop: 8 }}>
                  <Divider plain style={{ fontSize: 12 }}>当前结果</Divider>
                  {Object.entries(topic.results).map(([opt, count]) => (
                    <div key={opt} style={{ marginBottom: 4 }}>
                      <span>{opt}</span>
                      <Progress percent={Math.round((count as number) * 100 / Math.max(1, Object.values(topic.results!).reduce((a, b) => (a as number) + (b as number), 0) as number))} size="small" />
                    </div>
                  ))}
                </div>
              )}

              <div style={{ fontSize: 12, color: '#999', marginTop: 8 }}>
                截止: {topic.deadline?.slice(0, 10)}
              </div>
            </Card>
          )}
          locale={{ emptyText: '暂无投票议题' }}
        />
      </Card>
    </div>
  );
}
