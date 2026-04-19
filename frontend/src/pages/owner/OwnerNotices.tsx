/**
 * 业主端 - 通知公告页。
 */

import { useState } from 'react';
import {
  NotificationOutlined,
  AlertOutlined,
  InfoCircleOutlined,
  CalendarOutlined,
  RightOutlined,
} from '@ant-design/icons';

interface Notice {
  id: string;
  type: 'important' | 'normal' | 'activity';
  title: string;
  content: string;
  date: string;
  read: boolean;
}

const typeConfig = {
  important: { icon: <AlertOutlined style={{ color: 'var(--text-primary)' }} />, label: '重要通知' },
  normal: { icon: <InfoCircleOutlined style={{ color: 'var(--text-primary)' }} />, label: '日常通知' },
  activity: { icon: <CalendarOutlined style={{ color: 'var(--text-primary)' }} />, label: '社区活动' },
};

const mockNotices: Notice[] = [
  {
    id: '1',
    type: 'important',
    title: '关于A区道路施工的通知',
    content: '因市政管网改造，A区主干道将于3月18日至3月25日进行施工，届时车辆请绕行B区出入口。给您带来不便，敬请谅解。',
    date: '2026-03-15',
    read: false,
  },
  {
    id: '2',
    type: 'normal',
    title: '2026年3月物业费缴纳提醒',
    content: '尊敬的业主，2026年3月物业管理费已生成，请于3月31日前完成缴纳。可通过业主App在线缴费，感谢您的配合。',
    date: '2026-03-10',
    read: false,
  },
  {
    id: '3',
    type: 'activity',
    title: '春季社区植树活动',
    content: '为美化社区环境，物业将于3月22日（周日）9:00-11:30组织社区植树活动。活动地点：中央花园东侧。欢迎广大业主携家人参加!',
    date: '2026-03-08',
    read: true,
  },
  {
    id: '4',
    type: 'normal',
    title: '春季绿化养护安排',
    content: '物业将于本周开展春季绿化补种和修剪工作，施工时间为每日8:00-17:00，请注意避让施工区域。',
    date: '2026-03-05',
    read: true,
  },
  {
    id: '5',
    type: 'important',
    title: '电梯年检通知',
    content: 'B栋2号电梯将于3月20日进行年度检修维保，预计维保时间为当日9:00-18:00，期间该电梯暂停使用，请提前安排出行。',
    date: '2026-03-01',
    read: true,
  },
  {
    id: '6',
    type: 'activity',
    title: '元宵节社区猜灯谜活动',
    content: '物业将于元宵佳节举办猜灯谜活动，现场设有奖品兑换区。时间：2月12日18:30，地点：中央广场。',
    date: '2026-02-10',
    read: true,
  },
];

export default function OwnerNotices() {
  const [notices, setNotices] = useState<Notice[]>(mockNotices);
  const [expandedId, setExpandedId] = useState<string | null>(null);

  const handleRead = (id: string) => {
    setNotices((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
    setExpandedId(expandedId === id ? null : id);
  };

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">通知公告</span>
        <span />
      </div>

      <div style={{ padding: '0 0 24px' }}>
        {notices.map((notice) => {
          const cfg = typeConfig[notice.type];
          const isExpanded = expandedId === notice.id;

          return (
            <div
              key={notice.id}
              className="mobile-list-item"
              onClick={() => handleRead(notice.id)}
              style={{
                flexDirection: 'column',
                alignItems: 'stretch',
                gap: 0,
                padding: '14px 16px',
              }}
            >
              <div style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
                <div
                  style={{
                    width: 36,
                    height: 36,
                    borderRadius: 8,
                    background: 'var(--bg-secondary)',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    fontSize: 16,
                    flexShrink: 0,
                  }}
                >
                  {cfg.icon}
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginBottom: 4 }}>
                    <span
                      style={{
                        fontSize: 14,
                        fontWeight: notice.read ? 400 : 600,
                        color: 'var(--text-primary)',
                        flex: 1,
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {notice.title}
                    </span>
                    {!notice.read && (
                      <span
                        style={{
                          width: 6,
                          height: 6,
                          borderRadius: '50%',
                          background: 'var(--mobile-accent)',
                          flexShrink: 0,
                        }}
                      />
                    )}
                  </div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{notice.date}</span>
                    <RightOutlined
                      style={{
                        fontSize: 10,
                        color: 'var(--text-secondary)',
                        transform: isExpanded ? 'rotate(90deg)' : 'rotate(0deg)',
                        transition: 'transform 0.15s ease',
                      }}
                    />
                  </div>
                </div>
              </div>

              {isExpanded && (
                <div style={{
                  marginTop: 12,
                  paddingTop: 12,
                  borderTop: '1px solid var(--border)',
                  fontSize: 13,
                  color: 'var(--text-secondary)',
                  lineHeight: 1.8,
                }}>
                  {notice.content}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
