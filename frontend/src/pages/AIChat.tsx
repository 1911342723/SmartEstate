import { useState, useRef, useEffect } from 'react';
import { Input, Button, Spin, message } from 'antd';
import { SendOutlined, RobotOutlined, UserOutlined } from '@ant-design/icons';
import { motion, AnimatePresence } from 'framer-motion';
import ReactMarkdown from 'react-markdown';
import { fetchEventSource } from '@microsoft/fetch-event-source';
import { ChatIcon, BookIcon } from '../components/icons/SvgIcons';
import { useAuthStore } from '../stores/authStore';

interface KnowledgeResult {
  id: string;
  title: string;
  content: string;
  category: string;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  sources?: KnowledgeResult[];
}

export default function AIChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const token = useAuthStore((state) => state.token);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const query = input.trim();
    const userMessage: Message = { role: 'user', content: query };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setIsStreaming(true);

    // 添加一个空的助手消息用于流式更新
    const assistantMsgIndex = messages.length + 1;
    setMessages((prev) => [...prev, { role: 'assistant', content: '' }]);

    try {

      let accumulatedContent = '';
      let sources: KnowledgeResult[] = [];

      await fetchEventSource('/api/v1/properties/knowledge/query-stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
          'Accept': 'text/event-stream',
        },
        body: JSON.stringify({
          query,
          top_k: 5,
        }),
        onopen(response: Response) {
          if (response.ok && response.headers.get('content-type')?.includes('text/event-stream')) {
            return Promise.resolve();
          }
          return Promise.reject(new Error(`Failed with status: ${response.status}`));
        },
        onmessage(ev: any) {
          if (ev.data) {
            console.log('Received data:', ev.data);
            
            try {
              const parsed = JSON.parse(ev.data);
              
              setLoading(false);

              if (parsed.type === 'sources') {
                sources = parsed.data;
                setMessages((prev) => {
                  const newMessages = [...prev];
                  newMessages[assistantMsgIndex] = {
                    role: 'assistant',
                    content: accumulatedContent,
                    sources: sources,
                  };
                  return newMessages;
                });
              } else if (parsed.type === 'content') {
                accumulatedContent += parsed.data;
                setMessages((prev) => {
                  const newMessages = [...prev];
                  newMessages[assistantMsgIndex] = {
                    role: 'assistant',
                    content: accumulatedContent,
                    sources: sources.length > 0 ? sources : undefined,
                  };
                  return newMessages;
                });
              } else if (parsed.type === 'done') {
                setIsStreaming(false);
              } else if (parsed.type === 'error') {
                accumulatedContent = parsed.data;
                setMessages((prev) => {
                  const newMessages = [...prev];
                  newMessages[assistantMsgIndex] = {
                    role: 'assistant',
                    content: accumulatedContent,
                  };
                  return newMessages;
                });
                setIsStreaming(false);
              }
            } catch (e) {
              console.error('Failed to parse SSE data:', ev.data, e);
            }
          }
        },
        onerror(err: any) {
          console.error('fetchEventSource err', err);
          throw err;
        }
      });

      if (!accumulatedContent) {
        setMessages((prev) => {
          const newMessages = [...prev];
          newMessages[assistantMsgIndex] = {
            role: 'assistant',
            content: '未能找到相关信息，请尝试更换关键词。',
          };
          return newMessages;
        });
      }
    } catch (error) {
      console.error('Stream error:', error);
      message.error('查询失败，请稍后重试');
      setMessages((prev) => {
        const newMessages = [...prev];
        newMessages[assistantMsgIndex] = {
          role: 'assistant',
          content: '抱歉，查询时发生了错误。请稍后重试。',
        };
        return newMessages;
      });
    } finally {
      setLoading(false);
      setIsStreaming(false);
    }
  };

  return (
    <div>
      <motion.h2
        style={{ fontSize: 24, fontWeight: 600, marginBottom: 24, color: 'var(--text-primary)' }}
        initial={{ opacity: 0, x: -10 }}
        animate={{ opacity: 1, x: 0 }}
      >
        AI 助手
      </motion.h2>

      <motion.div
        className="glass-card"
        style={{
          height: 'calc(100vh - 200px)',
          display: 'flex',
          flexDirection: 'column',
          background: 'var(--bg-card)',
        }}
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
      >
        {/* Messages */}
        <div style={{ flex: 1, overflowY: 'auto', padding: 24 }}>
          {messages.length === 0 && (
            <div style={{ textAlign: 'center', paddingTop: 80, color: 'var(--text-secondary)' }}>
              <div style={{ display: 'flex', justifyContent: 'center', marginBottom: 16 }}>
                <ChatIcon size={48} color="var(--text-secondary)" />
              </div>
              <p style={{ fontSize: 16, marginBottom: 8 }}>欢迎使用 AI 物业知识助手</p>
              <p style={{ fontSize: 14 }}>您可以询问有关物业管理规范、费用标准、维修流程等问题</p>
            </div>
          )}

          <AnimatePresence>
            {messages.map((msg, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                style={{
                  display: 'flex',
                  gap: 16,
                  marginBottom: 24,
                  flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
                }}
              >
                {/* Avatar */}
                <div
                  style={{
                    width: 32,
                    height: 32,
                    borderRadius: 4,
                    background: msg.role === 'assistant' ? '#10a37f' : 'var(--bg-hover)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    flexShrink: 0,
                    color: msg.role === 'assistant' ? '#fff' : 'var(--text-primary)',
                    border: msg.role === 'assistant' ? 'none' : '1px solid var(--border)',
                  }}
                >
                  {msg.role === 'assistant' ? <RobotOutlined /> : <UserOutlined />}
                </div>

                <div
                  style={{
                    maxWidth: '85%',
                    padding: '12px 16px',
                    borderRadius: 8,
                    background: msg.role === 'user' ? 'var(--bg-hover)' : 'var(--bg-secondary)',
                    color: 'var(--text-primary)',
                    fontSize: 15,
                    lineHeight: 1.7,
                    wordBreak: 'break-word',
                  }}
                >
                  {msg.role === 'assistant' && msg.content === '' && loading ? (
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--text-secondary)' }}>
                      <Spin size="small" />
                      <span style={{ fontSize: 14 }}>正在查询知识库...</span>
                    </div>
                  ) : (
                    <div style={{ whiteSpace: msg.role === 'user' ? 'pre-wrap' : 'normal', margin: 0 }} className={msg.role === 'assistant' ? 'markdown-report text-sm' : ''}>
                      {msg.role === 'assistant' ? (
                        <ReactMarkdown>
                          {msg.content + (i === messages.length - 1 && isStreaming && !loading ? ' ▋' : '')}
                        </ReactMarkdown>
                      ) : (
                        msg.content
                      )}
                    </div>
                  )}

                  {/* 显示知识来源 */}
                  {msg.sources && msg.sources.length > 0 && (
                    <div
                      style={{
                        marginTop: 16,
                        padding: 12,
                        background: 'var(--bg-secondary)',
                        borderRadius: 6,
                        fontSize: 13,
                      }}
                    >
                      <div style={{ color: 'var(--text-secondary)', marginBottom: 8, fontWeight: 500, display: 'flex', alignItems: 'center', gap: 6 }}>
                        <BookIcon size={16} />
                        相关参考（{msg.sources.length} 条）
                      </div>
                      {msg.sources.map((src, j) => (
                        <div
                          key={j}
                          style={{
                            padding: '8px 0',
                            borderBottom: j < msg.sources!.length - 1 ? '1px solid var(--border)' : 'none',
                          }}
                        >
                          <div style={{ fontWeight: 500, color: 'var(--text-primary)' }}>{src.title}</div>
                          <div style={{ color: 'var(--text-secondary)', marginTop: 2, fontSize: 12 }}>
                            [{src.category}] {src.content.slice(0, 120)}...
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            ))}
          </AnimatePresence>

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div
          style={{
            padding: '20px 24px',
            borderTop: '1px solid var(--border)',
            display: 'flex',
            gap: 12,
            background: 'var(--bg-card)',
            borderBottomLeftRadius: 8,
            borderBottomRightRadius: 8,
          }}
        >
          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onPressEnter={handleSend}
            placeholder="询问有关物业管理、缴费规则、报修流程等问题..."
            size="large"
            style={{ borderRadius: 8 }}
            disabled={loading}
          />
          <Button
            type="primary"
            icon={<SendOutlined />}
            onClick={handleSend}
            loading={loading}
            size="large"
            style={{
              borderRadius: 8,
              background: 'var(--text-primary)',
              color: 'var(--bg-primary)',
              border: 'none',
            }}
          />
        </div>
      </motion.div>
    </div>
  );
}
