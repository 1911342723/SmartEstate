import { useState, type FormEvent } from 'react';
import { useNavigate, Link } from 'react-router-dom';

import api from '../../services/api';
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

const SuccessIcon = () => (
  <svg className="auth-error-icon" viewBox="0 0 16 16" fill="currentColor">
    <path fillRule="evenodd" d="M8 15A7 7 0 108 1a7 7 0 000 14zm3.844-8.791a.75.75 0 00-1.188-.918l-3.7 4.79-1.649-1.833a.75.75 0 10-1.114 1.004l2.25 2.5a.75.75 0 001.15-.043l4.25-5.5z" />
  </svg>
);

/* ---------- 表单字段验证 ---------- */
interface FieldErrors {
  username?: string;
  phone?: string;
  password?: string;
  confirmPassword?: string;
  fullName?: string;
}

function validate(values: {
  username: string;
  phone: string;
  password: string;
  confirmPassword: string;
  fullName: string;
}): FieldErrors {
  const errors: FieldErrors = {};

  if (!values.username.trim()) {
    errors.username = '请输入用户名';
  } else if (values.username.trim().length < 3) {
    errors.username = '用户名至少 3 个字符';
  }

  if (!values.fullName.trim()) {
    errors.fullName = '请输入姓名';
  }

  if (!values.phone.trim()) {
    errors.phone = '请输入手机号';
  } else if (!/^1[3-9]\d{9}$/.test(values.phone.trim())) {
    errors.phone = '请输入有效的手机号';
  }

  if (!values.password) {
    errors.password = '请输入密码';
  } else if (values.password.length < 6) {
    errors.password = '密码至少 6 个字符';
  }

  if (!values.confirmPassword) {
    errors.confirmPassword = '请确认密码';
  } else if (values.password !== values.confirmPassword) {
    errors.confirmPassword = '两次密码不一致';
  }

  return errors;
}

/* ---------- Register 组件 ---------- */
export default function Register() {
  const [formData, setFormData] = useState({
    username: '',
    fullName: '',
    phone: '',
    password: '',
    confirmPassword: '',
  });
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [fieldErrors, setFieldErrors] = useState<FieldErrors>({});
  const navigate = useNavigate();

  const updateField = (field: string, value: string) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    // Clear field error on change
    if (fieldErrors[field as keyof FieldErrors]) {
      setFieldErrors((prev) => ({ ...prev, [field]: undefined }));
    }
    setError('');
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError('');
    setSuccess('');

    const errors = validate(formData);
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }
    setFieldErrors({});

    setLoading(true);
    try {
      await api.post('/auth/register', {
        username: formData.username.trim(),
        phone: formData.phone.trim(),
        password: formData.password,
        full_name: formData.fullName.trim(),
      });
      setSuccess('注册成功！正在跳转到登录页面…');
      setTimeout(() => navigate('/login'), 1500);
    } catch (err: any) {
      const detail = err?.response?.data?.detail;
      if (typeof detail === 'string') {
        if (detail === 'Username already registered') {
          setError('用户名已被注册');
        } else if (detail === 'Phone number already registered') {
          setError('手机号已被注册');
        } else {
          setError(detail);
        }
      } else {
        setError('注册失败，请稍后重试');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card auth-card-enter">
        {/* Logo */}
        <div className="auth-logo">
          <div className="auth-logo-icon" />
          <h1 className="auth-title">创建账户</h1>
          <p className="auth-subtitle">注册 SmartEstate AI 管理平台</p>
        </div>

        {/* Messages */}
        {error && (
          <div className="auth-error" style={{ marginBottom: 16 }}>
            <ErrorIcon />
            <span>{error}</span>
          </div>
        )}
        {success && (
          <div className="auth-success" style={{ marginBottom: 16 }}>
            <SuccessIcon />
            <span>{success}</span>
          </div>
        )}

        {/* Form */}
        <form className="auth-form" onSubmit={handleSubmit} noValidate>
          <div className="auth-form-row">
            <div className="auth-input-group">
              <label className="auth-label" htmlFor="reg-username">
                用户名
              </label>
              <input
                id="reg-username"
                className={`auth-input ${fieldErrors.username ? 'auth-input-error' : ''}`}
                type="text"
                placeholder="用户名"
                value={formData.username}
                onChange={(e) => updateField('username', e.target.value)}
                autoComplete="username"
                autoFocus
              />
              {fieldErrors.username && <span className="auth-field-error">{fieldErrors.username}</span>}
            </div>

            <div className="auth-input-group">
              <label className="auth-label" htmlFor="reg-fullname">
                姓名
              </label>
              <input
                id="reg-fullname"
                className={`auth-input ${fieldErrors.fullName ? 'auth-input-error' : ''}`}
                type="text"
                placeholder="真实姓名"
                value={formData.fullName}
                onChange={(e) => updateField('fullName', e.target.value)}
                autoComplete="name"
              />
              {fieldErrors.fullName && <span className="auth-field-error">{fieldErrors.fullName}</span>}
            </div>
          </div>

          <div className="auth-input-group">
            <label className="auth-label" htmlFor="reg-phone">
              手机号
            </label>
            <input
              id="reg-phone"
              className={`auth-input ${fieldErrors.phone ? 'auth-input-error' : ''}`}
              type="tel"
              placeholder="11 位手机号"
              value={formData.phone}
              onChange={(e) => updateField('phone', e.target.value)}
              autoComplete="tel"
              maxLength={11}
            />
            {fieldErrors.phone && <span className="auth-field-error">{fieldErrors.phone}</span>}
          </div>

          <div className="auth-input-group">
            <label className="auth-label" htmlFor="reg-password">
              密码
            </label>
            <div className="auth-password-wrapper">
              <input
                id="reg-password"
                className={`auth-input ${fieldErrors.password ? 'auth-input-error' : ''}`}
                type={showPassword ? 'text' : 'password'}
                placeholder="至少 6 个字符"
                value={formData.password}
                onChange={(e) => updateField('password', e.target.value)}
                autoComplete="new-password"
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
            {fieldErrors.password && <span className="auth-field-error">{fieldErrors.password}</span>}
          </div>

          <div className="auth-input-group">
            <label className="auth-label" htmlFor="reg-confirm-password">
              确认密码
            </label>
            <div className="auth-password-wrapper">
              <input
                id="reg-confirm-password"
                className={`auth-input ${fieldErrors.confirmPassword ? 'auth-input-error' : ''}`}
                type={showConfirmPassword ? 'text' : 'password'}
                placeholder="再次输入密码"
                value={formData.confirmPassword}
                onChange={(e) => updateField('confirmPassword', e.target.value)}
                autoComplete="new-password"
              />
              <button
                type="button"
                className="auth-password-toggle"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                tabIndex={-1}
                aria-label={showConfirmPassword ? '隐藏密码' : '显示密码'}
              >
                {showConfirmPassword ? <EyeOffIcon /> : <EyeIcon />}
              </button>
            </div>
            {fieldErrors.confirmPassword && (
              <span className="auth-field-error">{fieldErrors.confirmPassword}</span>
            )}
          </div>

          <button type="submit" className="auth-submit-btn" disabled={loading}>
            {loading && <span className="auth-spinner" />}
            {loading ? '注册中…' : '注册'}
          </button>
        </form>

        {/* Footer */}
        <div className="auth-footer">
          已有账户？{' '}
          <Link to="/login" className="auth-footer-link">
            返回登录
          </Link>
        </div>

        <p className="auth-terms">
          注册即表示您同意我们的
          <a href="#terms">服务条款</a> 和 <a href="#privacy">隐私政策</a>
        </p>
      </div>
    </div>
  );
}
