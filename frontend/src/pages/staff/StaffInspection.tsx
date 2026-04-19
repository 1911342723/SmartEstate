/**
 * 物业端 - 巡检任务页。
 */

import { useEffect, useState, useRef } from 'react';
import {
  SafetyCertificateOutlined,
  CameraOutlined,
  EnvironmentOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import { message } from 'antd';
import api from '../../services/api';

interface Inspection {
  id: string;
  task_type: string;
  title: string;
  location_name: string;
  worker_id: string;
  scheduled_date: string;
  status: string;
  created_at: string;
}

const statusLabels: Record<string, string> = {
  pending: '待巡检',
  in_progress: '巡检中',
  completed: '已完成',
  abnormal: '异常',
};

export default function StaffInspection() {
  const [tasks, setTasks] = useState<Inspection[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTasks();
  }, []);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [activeTaskId, setActiveTaskId] = useState<string | null>(null);

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const res = await api.get('/inspection/tasks');
      setTasks(Array.isArray(res.data) ? res.data : []);
    } catch {
      setTasks([]);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckinClick = (taskId: string) => {
    setActiveTaskId(taskId);
    fileInputRef.current?.click();
  };

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file || !activeTaskId) return;

    // 清除 value，方便多次上传同一个文件
    e.target.value = '';

    const hideLoading = message.loading('正在智能分析打卡照片...', 0);
    const reader = new FileReader();
    reader.onload = async (event) => {
      const base64Url = event.target?.result as string;
      try {
        await api.post('/inspection/evaluate/stream', {
          task_id: activeTaskId,
          image_url: base64Url,
          latitude: 31.2304,
          longitude: 121.4737,
        });
        message.success('打卡成功');
        await fetchTasks();
      } catch {
        message.error('打卡失败，请重试');
      } finally {
        hideLoading();
        setActiveTaskId(null);
      }
    };
    reader.onerror = () => {
      hideLoading();
      message.error('读取图片失败');
      setActiveTaskId(null);
    };
    reader.readAsDataURL(file);
  };

  const completedCount = tasks.filter((t) => t.status === 'completed').length;
  const pendingCount = tasks.filter((t) => t.status === 'pending' || t.status === 'in_progress').length;

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">巡检任务</span>
        <ReloadOutlined
          style={{ fontSize: 18, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={fetchTasks}
        />
      </div>

      <input 
        type="file" 
        accept="image/*" 
        capture="environment"
        ref={fileInputRef} 
        style={{ display: 'none' }} 
        onChange={handleFileChange}
      />

      {/* Summary */}
      <div className="mobile-section" style={{ marginTop: 12 }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
          <div className="mobile-stat-card">
            <span className="stat-value">{loading ? '-' : pendingCount}</span>
            <span className="stat-label">待巡检</span>
          </div>
          <div className="mobile-stat-card">
            <span className="stat-value">{loading ? '-' : completedCount}</span>
            <span className="stat-label">已完成</span>
          </div>
        </div>
      </div>

      {/* Task List */}
      <div className="mobile-section">
        <div className="mobile-section-title">今日任务</div>

        {loading ? (
          [1, 2, 3].map((i) => (
            <div key={i} className="mobile-skeleton" style={{ height: 80, marginBottom: 10, borderRadius: 12 }} />
          ))
        ) : tasks.length === 0 ? (
          <div className="mobile-empty">
            <SafetyCertificateOutlined className="mobile-empty-icon" />
            <span>暂无巡检任务</span>
          </div>
        ) : (
          tasks.map((task) => (
            <div key={task.id} className="mobile-card" style={{ marginBottom: 10 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                <div>
                  <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>
                    {task.title || '巡检任务'}
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)', display: 'flex', alignItems: 'center', gap: 4 }}>
                    <EnvironmentOutlined />
                    {task.location_name || '巡检点位'}
                  </div>
                </div>
                <span className={`mobile-tag ${task.status}`}>
                  {statusLabels[task.status] || task.status}
                </span>
              </div>

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 12 }}>
                <span style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                  <ClockCircleOutlined style={{ marginRight: 4 }} />
                  {new Date(task.scheduled_date).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
                </span>

                {(task.status === 'pending' || task.status === 'in_progress') && (
                  <button
                    className="mobile-btn-primary"
                    style={{ width: 'auto', padding: '8px 20px', fontSize: 13 }}
                    onClick={() => handleCheckinClick(task.id)}
                  >
                    <CameraOutlined style={{ marginRight: 4 }} />
                    打卡
                  </button>
                )}

                {task.status === 'completed' && (
                  <span style={{ fontSize: 13, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: 4 }}>
                    <CheckCircleOutlined /> 已完成
                  </span>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
