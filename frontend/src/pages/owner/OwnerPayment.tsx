/**
 * 业主端 - 缴费中心。
 */

import { useEffect, useState } from 'react';
import {
  DollarOutlined,
  ClockCircleOutlined,
  CheckCircleOutlined,
  ReloadOutlined,
} from '@ant-design/icons';
import api from '../../services/api';

interface LedgerEntry {
  id: string;
  entry_type: string;
  category: string;
  amount: number;
  description: string;
  transaction_date: string;
  is_verified: boolean;
}

const entryTypeLabels: Record<string, string> = {
  income: '收入',
  expense: '支出',
};

// Using API instead of mock
// const pendingBills = [];

export default function OwnerPayment() {
  const [ledger, setLedger] = useState<LedgerEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [bills, setBills] = useState<any[]>([]);
  const [activeTab, setActiveTab] = useState<'pending' | 'history'>('pending');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      const [ledgerRes, billsRes] = await Promise.allSettled([
        api.get('/financial/ledger', { params: { page: 1, size: 20 } }),
        api.get('/billing/bills', { params: { page: 1, size: 50 } }),
      ]);
      if (ledgerRes.status === 'fulfilled') {
        setLedger(ledgerRes.value.data.items || []);
      }
      if (billsRes.status === 'fulfilled') {
        setBills(billsRes.value.data.items || []);
      }
    } catch {
      // silent
    } finally {
      setLoading(false);
    }
  };

  const handlePay = async (id: string, amount: number) => {
    try {
      await api.post('/billing/payments', {
        bill_id: id,
        payment_method: 'wechat',
        amount: amount,
      });
      await fetchData();
    } catch {
      // payment failed or handled elsewhere
    }
  };

  const unpaidTotal = bills.filter((b) => b.status !== 'paid').reduce((sum, b) => sum + Number(b.total_amount), 0);

  return (
    <div>
      <div className="mobile-topbar">
        <span className="mobile-topbar-title">缴费中心</span>
        <ReloadOutlined
          style={{ fontSize: 18, color: 'var(--text-secondary)', cursor: 'pointer' }}
          onClick={fetchData}
        />
      </div>

      {/* Amount Summary */}
      <div className="mobile-section" style={{ marginTop: 12 }}>
        <div className="mobile-card" style={{ textAlign: 'center', padding: 24 }}>
          <div style={{ fontSize: 13, color: 'var(--text-secondary)', marginBottom: 8 }}>待缴总额</div>
          <div style={{ fontSize: 32, fontWeight: 700, color: 'var(--text-primary)', fontVariantNumeric: 'tabular-nums', letterSpacing: '-0.02em' }}>
            ¥{unpaidTotal.toFixed(2)}
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="mobile-tab-filter">
        <button
          className={`mobile-filter-chip ${activeTab === 'pending' ? 'active' : ''}`}
          onClick={() => setActiveTab('pending')}
        >
          待缴账单
        </button>
        <button
          className={`mobile-filter-chip ${activeTab === 'history' ? 'active' : ''}`}
          onClick={() => setActiveTab('history')}
        >
          缴费记录
        </button>
      </div>

      {/* Pending Bills */}
      {activeTab === 'pending' && (
        <div className="mobile-section">
          {bills.filter(b => b.status !== 'paid').length === 0 ? (
            <div className="mobile-empty">
              <CheckCircleOutlined className="mobile-empty-icon" />
              <span>暂无待缴账单</span>
            </div>
          ) : (
            bills.filter(b => b.status !== 'paid').map((bill) => (
              <div key={bill.id} className="mobile-card" style={{ marginBottom: 10 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 8 }}>
                  <div>
                    <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)', marginBottom: 4 }}>
                      物业账单 - {bill.bill_number}
                    </div>
                    <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                      截止日期: {bill.due_date}
                    </div>
                  </div>
                  <div style={{ fontSize: 18, fontWeight: 700, color: 'var(--text-primary)', fontVariantNumeric: 'tabular-nums' }}>
                    ¥{Number(bill.total_amount).toFixed(2)}
                  </div>
                </div>
                <button
                  className="mobile-btn-primary"
                  style={{ padding: 10, fontSize: 14 }}
                  onClick={() => handlePay(bill.id, Number(bill.total_amount))}
                >
                  立即缴费
                </button>
              </div>
            ))
          )}
        </div>
      )}

      {/* History */}
      {activeTab === 'history' && (
        <div className="mobile-section">
          {/* Show paid bills */}
          {bills.filter(b => b.status === 'paid').map((bill) => (
            <div key={bill.id} className="mobile-card" style={{ marginBottom: 10 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 2 }}>
                    物业账单 - {bill.bill_number}
                  </div>
                  <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                    {bill.due_date}
                  </div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <div style={{ fontSize: 15, fontWeight: 600, color: 'var(--text-primary)' }}>
                    ¥{Number(bill.total_amount).toFixed(2)}
                  </div>
                  <span style={{ fontSize: 11, color: 'var(--success)' }}>
                    <CheckCircleOutlined style={{ marginRight: 2 }} />已缴
                  </span>
                </div>
              </div>
            </div>
          ))}

          {/* Real ledger data */}
          {loading ? (
            [1, 2].map((i) => (
              <div key={i} className="mobile-skeleton" style={{ height: 60, marginBottom: 10, borderRadius: 12 }} />
            ))
          ) : ledger.length > 0 && (
            <>
              <div className="mobile-section-title" style={{ marginTop: 12 }}>财务流水</div>
              {ledger.map((entry) => (
                <div key={entry.id} className="mobile-card" style={{ marginBottom: 10 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <div>
                      <div style={{ fontSize: 14, fontWeight: 500, color: 'var(--text-primary)', marginBottom: 2 }}>
                        {entry.description || entry.category}
                      </div>
                      <div style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
                        {new Date(entry.transaction_date).toLocaleDateString('zh-CN')}
                      </div>
                    </div>
                    <span style={{
                      fontSize: 15,
                      fontWeight: 600,
                      color: entry.entry_type === 'income' ? 'var(--success)' : 'var(--text-primary)',
                    }}>
                      {entry.entry_type === 'income' ? '+' : '-'}¥{Math.abs(entry.amount).toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </>
          )}
        </div>
      )}
    </div>
  );
}
