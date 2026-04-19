/**
 * 业主端 - 移动端登录页。
 */

import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { HomeOutlined } from '@ant-design/icons';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';

export default function OwnerLogin() {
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
      navigate('/owner', { replace: true });
    } catch (err: any) {
      const msg = err?.response?.data?.detail || '登录失败，请检查账号密码';
      setError(typeof msg === 'string' ? msg : '登录失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mobile-login-container mobile-owner">
      <div className="mobile-login-logo" style={{ background: 'linear-gradient(135deg, #064e3b, #10a37f)' }}>
        <HomeOutlined />
      </div>
      <h1 className="mobile-login-title">智驭社区</h1>
      <p className="mobile-login-subtitle">业主服务平台</p>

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
          onClick={() => { setUsername('owner_demo'); setPassword('123456'); }}
        >
          一键填入测试账号
        </button>
      </form>

      <div style={{ marginTop: 24, fontSize: 13, color: 'var(--text-secondary)' }}>
        SmartEstate v1.0
      </div>
    </div>
  );
}
