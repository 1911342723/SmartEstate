/**
 * 物业端 - 员工注册页 (移动端)。
 * 注册后需要管理员审核才能登录。
 */

import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { SafetyCertificateOutlined, ArrowLeftOutlined } from '@ant-design/icons';
import api from '../../services/api';

const roleOptions = [
  { value: 'security', label: '保安' },
  { value: 'maintenance', label: '维修工程师' },
  { value: 'inspector', label: '巡检员' },
  { value: 'customer_service', label: '客服专员' },
];

export default function StaffRegister() {
  const [username, setUsername] = useState('');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [role, setRole] = useState('security');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!username.trim() || !phone.trim() || !password.trim() || !fullName.trim()) {
      setError('请填写所有必填项');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/auth/register', {
        username,
        phone,
        password,
        full_name: fullName,
        role,
      });
      if (res.data.message?.includes('pending')) {
        setSuccess(true);
      } else {
        setSuccess(true);
      }
    } catch (err: any) {
      const msg = err?.response?.data?.detail || '注册失败';
      setError(typeof msg === 'string' ? msg : '注册失败');
    } finally {
      setLoading(false);
    }
  };

  if (success) {
    return (
      <div className="mobile-login-container mobile-staff">
        <div className="mobile-login-logo" style={{ background: 'linear-gradient(135deg, #1e3a5f, #2563eb)' }}>
          <SafetyCertificateOutlined />
        </div>
        <h1 className="mobile-login-title" style={{ fontSize: 20 }}>注册成功</h1>
        <p className="mobile-login-subtitle" style={{ textAlign: 'center', lineHeight: 1.6 }}>
          您的账号已提交，请等待管理员审核。
          <br />
          审核通过后即可登录使用。
        </p>
        <div className="mobile-login-form">
          <button
            className="mobile-btn-primary"
            onClick={() => navigate('/staff/login')}
          >
            返回登录
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mobile-login-container mobile-staff" style={{ justifyContent: 'flex-start', paddingTop: 48 }}>
      {/* Back button */}
      <div style={{ width: '100%', maxWidth: 360, marginBottom: 24 }}>
        <ArrowLeftOutlined
          onClick={() => navigate('/staff/login')}
          style={{ fontSize: 18, color: 'var(--text-primary)', cursor: 'pointer' }}
        />
      </div>

      <div className="mobile-login-logo" style={{ background: 'linear-gradient(135deg, #1e3a5f, #2563eb)' }}>
        <SafetyCertificateOutlined />
      </div>
      <h1 className="mobile-login-title">员工注册</h1>
      <p className="mobile-login-subtitle">注册后需管理员审核</p>

      <form className="mobile-login-form" onSubmit={handleSubmit}>
        <input
          className="mobile-input"
          type="text"
          placeholder="用户名 (3位以上)"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
          required
          minLength={3}
        />
        <input
          className="mobile-input"
          type="text"
          placeholder="真实姓名"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          required
        />
        <input
          className="mobile-input"
          type="tel"
          placeholder="手机号"
          value={phone}
          onChange={(e) => setPhone(e.target.value)}
          required
          pattern="^1[3-9]\d{9}$"
        />
        <input
          className="mobile-input"
          type="password"
          placeholder="密码 (6位以上)"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={6}
        />

        {/* Role Selection */}
        <div>
          <label style={{ fontSize: 13, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 8, display: 'block' }}>
            岗位
          </label>
          <div className="mobile-tab-filter" style={{ padding: 0, flexWrap: 'wrap' }}>
            {roleOptions.map((opt) => (
              <button
                key={opt.value}
                type="button"
                className={`mobile-filter-chip ${role === opt.value ? 'active' : ''}`}
                onClick={() => setRole(opt.value)}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>

        {error && (
          <div style={{ color: 'var(--danger)', fontSize: 13, textAlign: 'center' }}>
            {error}
          </div>
        )}

        <button className="mobile-btn-primary" type="submit" disabled={loading} style={{ marginTop: 4 }}>
          {loading ? '提交中...' : '提交注册'}
        </button>
      </form>

      <div
        style={{ marginTop: 16, fontSize: 13, color: 'var(--mobile-accent)', cursor: 'pointer' }}
        onClick={() => navigate('/staff/login')}
      >
        已有账号? 返回登录
      </div>
    </div>
  );
}
