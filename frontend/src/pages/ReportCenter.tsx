import { useState } from 'react';
import { Card, Row, Col, Statistic, Tabs, Button, Table, Select, DatePicker, Space, message } from 'antd';
import { DownloadOutlined, BarChartOutlined } from '@ant-design/icons';
import api from '../services/api';

export default function ReportCenter() {
  const [reportType, setReportType] = useState('monthly');
  const [reportData, setReportData] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const fetchReport = async () => {
    setLoading(true);
    try {
      const res = await api.get(`/financial/reports/${reportType}`);
      setReportData(res.data);
    } catch { message.error('加载报表失败'); }
    setLoading(false);
  };

  const handleExport = async () => {
    try {
      const res = await api.get('/data-exchange/export/bills', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'financial_report.xlsx');
      document.body.appendChild(link);
      link.click();
      link.remove();
      message.success('导出成功');
    } catch { message.error('导出失败'); }
  };

  return (
    <div style={{ padding: 24 }}>
      <Card title="报表中心" extra={
        <Space>
          <Select value={reportType} onChange={setReportType} style={{ width: 120 }} options={[
            { label: '日报', value: 'daily' },
            { label: '月报', value: 'monthly' },
            { label: '年报', value: 'annual' },
          ]} />
          <Button type="primary" icon={<BarChartOutlined />} onClick={fetchReport} loading={loading}>生成报表</Button>
          <Button icon={<DownloadOutlined />} onClick={handleExport}>导出Excel</Button>
        </Space>
      }>
        {reportData ? (
          <>
            <Row gutter={16} style={{ marginBottom: 24 }}>
              <Col span={4}><Statistic title="应收总额" value={reportData.summary?.total_receivable} prefix="¥" /></Col>
              <Col span={4}><Statistic title="实收总额" value={reportData.summary?.total_received} prefix="¥" /></Col>
              <Col span={4}><Statistic title="欠费总额" value={reportData.summary?.total_overdue} prefix="¥" valueStyle={{ color: '#cf1322' }} /></Col>
              <Col span={4}><Statistic title="收费率" value={reportData.summary?.collection_rate} suffix="%" /></Col>
              <Col span={4}><Statistic title="总账单数" value={reportData.summary?.total_bills} /></Col>
              <Col span={4}><Statistic title="已缴账单" value={reportData.summary?.paid_bills} /></Col>
            </Row>
            <Card size="small" title={`报表周期: ${reportData.period}`}>
              <p>报表类型: {reportType === 'daily' ? '日报' : reportType === 'monthly' ? '月报' : '年报'}</p>
              <p>生成时间: {reportData.generated_at?.slice(0, 19)}</p>
            </Card>
          </>
        ) : (
          <div style={{ textAlign: 'center', padding: 60, color: '#999' }}>
            <BarChartOutlined style={{ fontSize: 48, marginBottom: 16 }} />
            <p>请选择报表类型并点击"生成报表"</p>
          </div>
        )}
      </Card>
    </div>
  );
}
