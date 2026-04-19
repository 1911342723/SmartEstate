/**
 * 物业端 - 移动端登录页。
 */

import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { SafetyCertificateOutlined } from '@ant-design/icons';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';

export default function StaffLogin() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!username.trim() || !password.trim()) return;
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/auth/login', { username, password });
      login(res.data);
      navigate('/staff', { replace: true });
    } catch (err: any) {
      const detail = err?.response?.data?.detail || '';
      if (detail === 'Account pending approval') {
        setError('账号待管理员审核，请耐心等待');
      } else if (detail === 'Account is disabled') {
        setError('账号已被禁用');
      } else if (detail === 'Invalid credentials') {
        setError('用户名或密码错误');
      } else {
        setError(typeof detail === 'string' && detail ? detail : '登录失败');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mobile-login-container mobile-staff">
      <div className="mobile-login-logo" style={{ background: 'linear-gradient(135deg, #1e3a5f, #2563eb)' }}>
        <SafetyCertificateOutlined />
      </div>
      <h1 className="mobile-login-title">智驭物业</h1>
      <p className="mobile-login-subtitle">员工工作台</p>

      <form className="mobile-login-form" onSubmit={handleSubmit}>
        <input
          className="mobile-input"
          type="text"
          placeholder="用户名"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          autoComplete="username"
        />
        <input
          className="mobile-input"
          type="password"
          placeholder="密码"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          autoComplete="current-password"
        />

        {error && (
          <div style={{ color: 'var(--danger)', fontSize: 13, textAlign: 'center' }}>{error}</div>
        )}

        <button className="mobile-btn-primary" type="submit" disabled={loading}>
          {loading ? '登录中...' : '登录'}
        </button>
        <button 
          className="mobile-btn-primary" 
          type="button" 
          style={{ background: 'var(--bg-secondary)', color: 'var(--text-primary)', border: '1px solid var(--border)' }}
          onClick={() => { setUsername('staff_demo'); setPassword('123456'); }}
        >
          一键填入测试账号
        </button>
      </form>

      <div
        style={{ marginTop: 16, fontSize: 13, color: 'var(--mobile-accent)', cursor: 'pointer' }}
        onClick={() => navigate('/staff/register')}
      >
        没有账号? 申请注册
      </div>

      <div style={{ marginTop: 12, fontSize: 13, color: 'var(--text-secondary)' }}>
        SmartEstate v1.0
      </div>
    </div>
  );
}
