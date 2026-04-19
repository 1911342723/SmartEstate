/**
 * 物业端 - 消息通知页。
 */

import { useState } from 'react';
import {
  BellOutlined,
  ToolOutlined,
  SafetyCertificateOutlined,
  AlertOutlined,
  NotificationOutlined,
} from '@ant-design/icons';

interface Message {
  id: string;
  type: 'work_order' | 'inspection' | 'alert' | 'system';
  title: string;
  content: string;
  time: string;
  read: boolean;
}

const iconMap = {
  work_order: <ToolOutlined style={{ color: 'var(--text-primary)' }} />,
  inspection: <SafetyCertificateOutlined style={{ color: 'var(--text-primary)' }} />,
  alert: <AlertOutlined style={{ color: 'var(--text-primary)' }} />,
  system: <NotificationOutlined style={{ color: 'var(--text-primary)' }} />,
};

const mockMessages: Message[] = [
  {
    id: '1',
    type: 'work_order',
    title: '新工单分配',
    content: 'A栋1502室水管漏水报修工单已分配给您',
    time: '10分钟前',
    read: false,
  },
  {
    id: '2',
    type: 'alert',
    title: '安全预警',
    content: 'B栋电梯摄像头检测到异常行为',
    time: '30分钟前',
    read: false,
  },
  {
    id: '3',
    type: 'inspection',
    title: '巡检提醒',
    content: '您有3项今日巡检任务尚未完成',
    time: '1小时前',
    read: true,
  },
  {
    id: '4',
    type: 'system',
    title: '系统通知',
    content: '3月份工作排班表已更新，请查看',
    time: '2小时前',
    read: true,
  },
  {
    id: '5',
    type: 'work_order',
    title: '工单已完成',
    content: 'C栋大厅照明维修工单已标记完成',
    time: '3小时前',
    read: true,
  },
  {
    id: '6',
    type: 'system',
    title: '培训通知',
    content: '消防安全培训将于下周一9:00在会议室举行',
    time: '昨天',
    read: true,
  },
];

export default function StaffMessages() {
  const [messages, setMessages] = useState<Message[]>(mockMessages);

  const handleRead = (id: string) => {
    setMessages((prev) =>
      prev.map((m) => (m.id === id ? { ...m, read: true } : m)),
    );
  };

  const unreadCount = messages.filter((m) => !m.read).length;

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">消息通知</span>
        {unreadCount > 0 && (
          <span style={{ fontSize: 12, color: 'var(--mobile-accent)', fontWeight: 500 }}>
            {unreadCount} 条未读
          </span>
        )}
      </div>

      <div style={{ padding: '0 0 24px' }}>
        {messages.map((msg) => (
          <div
            key={msg.id}
            className="mobile-list-item"
            onClick={() => handleRead(msg.id)}
            style={{ gap: 12, padding: '16px', alignItems: 'flex-start' }}
          >
            {/* Icon */}
            <div
              style={{
                width: 40,
                height: 40,
                borderRadius: 10,
                background: 'var(--bg-secondary)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 18,
                flexShrink: 0,
              }}
            >
              {iconMap[msg.type]}
            </div>

            {/* Content */}
            <div style={{ flex: 1, minWidth: 0 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 4 }}>
                <span
                  style={{
                    fontSize: 14,
                    fontWeight: msg.read ? 400 : 600,
                    color: 'var(--text-primary)',
                  }}
                >
                  {msg.title}
                </span>
                {!msg.read && (
                  <span
                    style={{
                      width: 8,
                      height: 8,
                      borderRadius: '50%',
                      background: 'var(--mobile-accent)',
                      flexShrink: 0,
                    }}
                  />
                )}
              </div>
              <div
                style={{
                  fontSize: 13,
                  color: 'var(--text-secondary)',
                  overflow: 'hidden',
                  textOverflow: 'ellipsis',
                  whiteSpace: 'nowrap',
                  marginBottom: 4,
                }}
              >
                {msg.content}
              </div>
              <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{msg.time}</div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
