import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { message } from 'antd';
import api from '../../services/api';
import { useAuthStore } from '../../stores/authStore';
import './auth.css';

/* ---------- 图标组件 ---------- */
const EyeIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

const EyeOffIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
    <path d="M17.94 17.94A10.07 10.07 0 0112 20c-7 0-11-8-11-8a18.45 18.45 0 015.06-5.94M9.9 4.24A9.12 9.12 0 0112 4c7 0 11 8 11 8a18.5 18.5 0 01-2.16 3.19m-6.72-1.07a3 3 0 11-4.24-4.24" />
    <line x1="1" y1="1" x2="23" y2="23" />
  </svg>
);

const ErrorIcon = () => (
  <svg className="auth-error-icon" viewBox="0 0 16 16" fill="currentColor">
    <path fillRule="evenodd" d="M8 15A7 7 0 108 1a7 7 0 000 14zM8 4a.75.75 0 01.75.75v3.5a.75.75 0 01-1.5 0v-3.5A.75.75 0 018 4zm0 8a1 1 0 100-2 1 1 0 000 2z" />
  </svg>
);

/* ---------- Login 组件 ---------- */
export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const login = useAuthStore((s) => s.login);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    await doLogin(username.trim(), password);
  };

  const doLogin = async (usr: string, pwd: string) => {
    setError('');

    if (!usr) {
      setError('请输入用户名或手机号');
      return;
    }
    if (!pwd) {
      setError('请输入密码');
      return;
    }

    setLoading(true);
    try {
      const { data } = await api.post('/auth/login', { username: usr, password: pwd });
      login(data);
      message.success('登录成功');
      // 使用 location 跳转确保页面完全刷新，避免 zustand persist 时序问题
      window.location.href = '/';
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      let errorMsg = '用户名或密码错误';
      if (typeof detail === 'string') {
        if (detail === 'Invalid credentials') {
          errorMsg = '用户名或密码错误';
        } else if (detail === 'Account is disabled') {
          errorMsg = '账号已被禁用';
        } else {
          errorMsg = detail;
        }
      }
      setError(errorMsg);
      setLoading(false);
    }
  };

  // 演示专用：通过按钮一键快速登录
  const handleQuickLogin = (usr: string, pwd: string) => {
    setUsername(usr);
    setPassword(pwd);
    doLogin(usr, pwd);
  };

  return (
    <div className="auth-page">
      <div className="auth-card auth-card-enter">
        {/* Logo */}
        <div className="auth-logo">
          <div className="auth-logo-icon" />
          <h1 className="auth-title">欢迎回来</h1>
          <p className="auth-subtitle">登录到物业管理平台</p>
        </div>

        {/* Error */}
        {error && (
          <div className="auth-error" style={{ marginBottom: 16 }}>
            <ErrorIcon />
            <span>{error}</span>
          </div>
        )}

        {/* Form */}
        <form className="auth-form" onSubmit={handleSubmit} noValidate>
          <div className="auth-input-group">
            <label className="auth-label" htmlFor="login-username">
              用户名 / 手机号
            </label>
            <input
              id="login-username"
              className="auth-input"
              type="text"
              placeholder="请输入用户名或手机号"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="username"
              autoFocus
            />
          </div>

          <div className="auth-input-group">
            <label className="auth-label" htmlFor="login-password">
              密码
            </label>
            <div className="auth-password-wrapper">
              <input
                id="login-password"
                className="auth-input"
                type={showPassword ? 'text' : 'password'}
                placeholder="请输入密码"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                autoComplete="current-password"
              />
              <button
                type="button"
                className="auth-password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                tabIndex={-1}
                aria-label={showPassword ? '隐藏密码' : '显示密码'}
              >
                {showPassword ? <EyeOffIcon /> : <EyeIcon />}
              </button>
            </div>
          </div>

          <button type="submit" className="auth-submit-btn" disabled={loading}>
            {loading && <span className="auth-spinner" />}
            {loading ? '登录中…' : '登录'}
          </button>
        </form>

        {/* 演示账号 一键登录 */}
        <div style={{ marginTop: '24px' }}>
          <div style={{ fontSize: '12px', color: 'var(--text-secondary)', marginBottom: '12px', textAlign: 'center' }}>
            演示账号 一键登录
          </div>
          <div style={{ display: 'flex', gap: '8px', justifyContent: 'center' }}>
            <button 
              type="button" 
              onClick={() => handleQuickLogin('admin', '123456')}
              style={{ padding: '6px 12px', borderRadius: '4px', border: '1px solid var(--border)', background: 'var(--bg-secondary)', cursor: 'pointer', flex: 1, color: 'var(--text-primary)' }}
            >
              超管账号
            </button>
            <button 
              type="button" 
              onClick={() => handleQuickLogin('manager', '123456')}
              style={{ padding: '6px 12px', borderRadius: '4px', border: '1px solid var(--border)', background: 'var(--bg-secondary)', cursor: 'pointer', flex: 1, color: 'var(--text-primary)' }}
            >
              经理账号
            </button>
            <button 
              type="button" 
              onClick={() => handleQuickLogin('staff', '123456')}
              style={{ padding: '6px 12px', borderRadius: '4px', border: '1px solid var(--border)', background: 'var(--bg-secondary)', cursor: 'pointer', flex: 1, color: 'var(--text-primary)' }}
            >
              员工账号
            </button>
          </div>
        </div>

        {/* Footer */}
        <div className="auth-footer">
          还没有账户？{' '}
          <Link to="/register" className="auth-footer-link">
            立即注册
          </Link>
        </div>

        <p className="auth-terms">
          登录即表示您同意我们的
          <a href="#terms">服务条款</a> 和 <a href="#privacy">隐私政策</a>
        </p>
      </div>
    </div>
  );
}
