/**
 * 业主端 - 智能客服聊天页面 (简约黑白风)。
 * IM 风格, SSE 流式输出, 禁止 Emoji, 极简设计。
 */

import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  LeftOutlined,
  SendOutlined,
  UserOutlined,
} from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import { fetchEventSource } from '@microsoft/fetch-event-source';
import { useAuthStore } from '../../stores/authStore';

interface KnowledgeSource {
  id: string;
  title: string;
  content: string;
  category: string;
}

interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  sources?: KnowledgeSource[];
}

const QUICK_QUESTIONS = [
  { text: '物业报修流程', sub: '查看报修步骤与时效' },
  { text: '物业费缴纳', sub: '查询缴费渠道与标准' },
  { text: '装修管理规定', sub: '了解装修申请与违规处理' },
  { text: '停车位申请', sub: '空余车位查询与办理' },
  { text: '通行证办理', sub: '包括业主卡与访客授权' },
  { text: '紧急联系电话', sub: '物业前台与安保中心' },
];

export default function OwnerChat() {
  const navigate = useNavigate();
  const token = useAuthStore((s) => s.token);

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [statusText, setStatusText] = useState<string>('');
  const [sourcesExpanded, setSourcesExpanded] = useState<Record<number, boolean>>({});

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'auto' });
  }, [messages, statusText]);

  const sendMessage = async (query: string) => {
    if (!query.trim() || loading) return;

    const userMessage: ChatMessage = { role: 'user', content: query.trim() };
    setMessages((prev) => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setIsStreaming(true);
    setStatusText('连接中');

    const assistantIdx = messages.length + 1;
    setMessages((prev) => [...prev, { role: 'assistant', content: '' }]);

    let accumulatedContent = '';
    let sources: KnowledgeSource[] = [];

    try {
      await fetchEventSource('/api/v1/chatbot/chat/stream', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
          Accept: 'text/event-stream',
        },
        body: JSON.stringify({
          query: query.trim(),
          session_id: sessionId,
          top_k: 5,
        }),
        onopen(response: Response) {
          if (
            response.ok &&
            response.headers.get('content-type')?.includes('text/event-stream')
          ) {
            return Promise.resolve();
          }
          return Promise.reject(new Error(`HTTP Error: ${response.status}`));
        },
        onmessage(ev: any) {
          if (!ev.data) return;
          try {
            const parsed = JSON.parse(ev.data);

            if (parsed.type === 'session') {
              setSessionId(parsed.data);
            } else if (parsed.type === 'status') {
              setStatusText(parsed.data);
            } else if (parsed.type === 'sources') {
              sources = parsed.data;
              setMessages((prev) => {
                const updated = [...prev];
                updated[assistantIdx] = {
                  role: 'assistant',
                  content: accumulatedContent,
                  sources,
                };
                return updated;
              });
            } else if (parsed.type === 'content') {
              setLoading(false);
              setStatusText('');
              accumulatedContent += parsed.data;
              setMessages((prev) => {
                const updated = [...prev];
                updated[assistantIdx] = {
                  role: 'assistant',
                  content: accumulatedContent,
                  sources: sources.length > 0 ? sources : undefined,
                };
                return updated;
              });
            } else if (parsed.type === 'done') {
              setIsStreaming(false);
              setStatusText('');
            } else if (parsed.type === 'error') {
              accumulatedContent = parsed.data;
              setMessages((prev) => {
                const updated = [...prev];
                updated[assistantIdx] = { role: 'assistant', content: accumulatedContent };
                return updated;
              });
              setIsStreaming(false);
              setStatusText('');
            }
          } catch (e) {
            console.error('SSE data error:', e);
          }
        },
        onerror(err: any) {
          console.error('Connection error:', err);
          throw err;
        },
      });

      if (!accumulatedContent) {
        setMessages((prev) => {
          const updated = [...prev];
          updated[assistantIdx] = {
            role: 'assistant',
            content: '未找到相关信息。如有疑问，请咨询物业前台：010-88889999。',
          };
          return updated;
        });
      }
    } catch {
      setMessages((prev) => {
        const updated = [...prev];
        updated[assistantIdx] = {
          role: 'assistant',
          content: '连接超时。紧急事宜请拨打：010-88889999。',
        };
        return updated;
      });
    } finally {
      setLoading(false);
      setIsStreaming(false);
      setStatusText('');
    }
  };

  const handleSend = () => sendMessage(input);
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const toggleSources = (idx: number) => {
    setSourcesExpanded((prev) => ({ ...prev, [idx]: !prev[idx] }));
  };

  return (
    <div style={{
      display: 'flex', flexDirection: 'column', height: '100vh',
      background: '#fff', color: '#000', fontFamily: 'Inter, -apple-system, sans-serif',
    }}>
      {/* Header */}
      <div style={{
        flexShrink: 0, height: 50, display: 'flex', alignItems: 'center',
        padding: '0 16px', borderBottom: '1px solid #eee',
      }}>
        <span onClick={() => navigate(-1)} style={{
          fontSize: 14, color: '#000', cursor: 'pointer', fontWeight: 500,
        }}>
          <LeftOutlined /> 返回
        </span>
        <div style={{ flex: 1, textAlign: 'center', fontWeight: 600, fontSize: 16 }}>
          智能客服
        </div>
        <div style={{ width: 45 }} />
      </div>

      {/* Main Container */}
      <div style={{
        flex: 1, overflowY: 'auto', padding: '20px 16px',
        scrollBehavior: 'smooth',
      }}>
        {/* Welcome Area */}
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', marginTop: 40, marginBottom: 40 }}>
            <div style={{
              width: 50, height: 50, border: '2px solid #000', borderRadius: '50%',
              margin: '0 auto 16px', display: 'flex', alignItems: 'center', justifyContent: 'center',
            }}>
              <div style={{ width: 24, height: 2, background: '#000' }} />
            </div>
            <h1 style={{ fontSize: 20, fontWeight: 700, margin: '0 0 8px' }}>智驭社区系统助手</h1>
            <p style={{ fontSize: 13, color: '#666', margin: 0 }}>
              请在下方输入您的问题。
            </p>

            <div style={{ marginTop: 40, textAlign: 'left' }}>
              <div style={{ fontSize: 12, fontWeight: 600, color: '#999', marginBottom: 12, letterSpacing: 1 }}>
                常见咨询
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: 10 }}>
                {QUICK_QUESTIONS.map((q) => (
                  <div
                    key={q.text}
                    onClick={() => sendMessage(q.text)}
                    style={{
                      padding: '16px', border: '1px solid #eee', borderRadius: 8,
                      cursor: 'pointer', display: 'flex', flexDirection: 'column',
                    }}
                  >
                    <span style={{ fontSize: 14, fontWeight: 600, color: '#000' }}>{q.text}</span>
                    <span style={{ fontSize: 12, color: '#999', marginTop: 2 }}>{q.sub}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Message List */}
        {messages.map((msg, i) => (
          <div
            key={i}
            style={{
              display: 'flex',
              flexDirection: msg.role === 'user' ? 'row-reverse' : 'row',
              gap: 12, marginBottom: 24,
            }}
          >
            {/* Minimal Avatar */}
            <div style={{
              width: 32, height: 32, borderRadius: 2, flexShrink: 0,
              background: msg.role === 'user' ? '#000' : '#f0f0f0',
              display: 'flex', alignItems: 'center', justifyContent: 'center',
              border: '1px solid #eee',
            }}>
              {msg.role === 'user' ? (
                <UserOutlined style={{ fontSize: 14, color: '#fff' }} />
              ) : (
                <span style={{ fontSize: 10, fontWeight: 700 }}>AI</span>
              )}
            </div>

            {/* Message Body */}
            <div style={{ maxWidth: '85%' }}>
              <div style={{
                fontSize: 14, color: msg.role === 'user' ? '#000' : '#333',
                lineHeight: 1.6, background: msg.role === 'user' ? '#f9f9f9' : '#fff',
                padding: '12px 14px', borderRadius: 0, border: '1px solid #eee',
              }}>
                {msg.role === 'assistant' && msg.content === '' && loading ? (
                  <div style={{ color: '#999', fontSize: 13, fontStyle: 'italic' }}>
                    {statusText || '正在检索内容'}...
                  </div>
                ) : (
                  <div className={msg.role === 'assistant' ? 'minimal-markdown' : ''} style={{ margin: 0 }}>
                    {msg.role === 'assistant' ? (
                      <ReactMarkdown>{msg.content}</ReactMarkdown>
                    ) : (
                      msg.content
                    )}
                  </div>
                )}
              </div>

              {/* Status indicator for streaming */}
              {i === messages.length - 1 && isStreaming && !loading && statusText && (
                <div style={{ fontSize: 11, color: '#999', marginTop: 6, display: 'flex', alignItems: 'center', gap: 4 }}>
                  <span style={{ width: 4, height: 4, background: '#999', borderRadius: '50%', display: 'inline-block' }} />
                  {statusText}
                </div>
              )}

              {/* References */}
              {msg.sources && msg.sources.length > 0 && (
                <div style={{ marginTop: 8 }}>
                  <button
                    onClick={() => toggleSources(i)}
                    style={{
                      background: 'none', border: 'none', padding: 0, color: '#000',
                      fontSize: 12, fontWeight: 600, cursor: 'pointer',
                      display: 'flex', alignItems: 'center', gap: 4,
                      textDecoration: 'underline',
                    }}
                  >
                    参考资料 ({msg.sources.length})
                  </button>
                  {sourcesExpanded[i] && (
                    <div style={{
                      marginTop: 10, padding: '12px', background: '#fafafa',
                      border: '1px solid #eee', fontSize: 12,
                    }}>
                      {msg.sources.map((src, j) => (
                        <div key={j} style={{
                          marginBottom: j < msg.sources!.length - 1 ? 12 : 0,
                        }}>
                          <div style={{ fontWeight: 700, color: '#000' }}>{src.title}</div>
                          <div style={{ color: '#666', marginTop: 4, fontSize: 11, lineHeight: 1.5 }}>
                            {src.content}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        ))}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Overlay for status when loading */}
      {loading && statusText && (
        <div style={{
          padding: '8px 16px', background: '#fcfcfc', borderTop: '1px solid #eee',
          fontSize: 12, color: '#000', fontWeight: 500,
        }}>
          {statusText}
        </div>
      )}

      {/* Input Section */}
      <div style={{
        flexShrink: 0, padding: '12px 16px 24px', borderTop: '1px solid #eee',
        display: 'flex', gap: 12, alignItems: 'end',
      }}>
        <textarea
          ref={inputRef}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="请输入您的问题..."
          disabled={loading}
          rows={1}
          style={{
            flex: 1, minHeight: 40, maxHeight: 120, border: '1px solid #000',
            borderRadius: 0, padding: '10px 12px', fontSize: 14, outline: 'none',
            background: '#fff', color: '#000', resize: 'none',
          }}
        />
        <button
          onClick={handleSend}
          disabled={loading || !input.trim()}
          style={{
            height: 40, padding: '0 20px', background: '#000', color: '#fff',
            border: 'none', fontWeight: 600, fontSize: 14, cursor: 'pointer',
            opacity: (loading || !input.trim()) ? 0.3 : 1,
          }}
        >
          发送
        </button>
      </div>

      <style>{`
        .minimal-markdown p { margin: 0 0 10px 0; }
        .minimal-markdown p:last-child { margin-bottom: 0; }
        .minimal-markdown ul, .minimal-markdown ol { padding-left: 20px; margin: 8px 0; }
        .minimal-markdown li { margin-bottom: 4px; }
        .minimal-markdown strong { font-weight: 700; }
        .minimal-markdown code { background: #eee; padding: 2px 4px; font-size: 13px; }
      `}</style>
    </div>
  );
}
