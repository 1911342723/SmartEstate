import { useState } from 'react';
import { Card, Upload, Button, Table, Tag, Select, message, Space, Progress, Alert } from 'antd';
import { UploadOutlined, DownloadOutlined, InboxOutlined } from '@ant-design/icons';
import api from '../services/api';

const { Dragger } = Upload;

const RESOURCES = [
  { label: '业主数据', value: 'owners' },
  { label: '房产数据', value: 'properties' },
  { label: '账单数据', value: 'bills' },
  { label: '租客数据', value: 'tenants' },
];

export default function DataExchange() {
  const [resourceType, setResourceType] = useState('owners');
  const [importResult, setImportResult] = useState<any>(null);
  const [uploading, setUploading] = useState(false);

  const handleUpload = async (file: File) => {
    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post(`/data-exchange/import/${resourceType}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setImportResult(res.data);
      if (res.data.success) {
        message.success(`成功导入 ${res.data.imported} 条数据`);
      } else {
        message.error(res.data.error || '导入失败');
      }
    } catch {
      message.error('上传失败');
    }
    setUploading(false);
  };

  const handleExport = async () => {
    try {
      const res = await api.get(`/data-exchange/export/${resourceType}`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${resourceType}_export.xlsx`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      message.success('导出成功');
    } catch { message.error('导出失败'); }
  };

  const errorColumns = [
    { title: '行号', dataIndex: 'row', key: 'row' },
    { title: '错误信息', dataIndex: 'error', key: 'error' },
  ];

  return (
    <div style={{ padding: 24 }}>
      <Space direction="vertical" size={16} style={{ width: '100%' }}>
        <Card title="数据导入导出" extra={
          <Select value={resourceType} onChange={setResourceType} style={{ width: 140 }} options={RESOURCES} />
        }>
          <div style={{ display: 'flex', gap: 24 }}>
            <Card title="导入数据" style={{ flex: 1 }} size="small">
              <Dragger
                accept=".xlsx,.xls"
                showUploadList={false}
                customRequest={({ file }) => handleUpload(file as File)}
                disabled={uploading}
              >
                <p className="ant-upload-drag-icon"><InboxOutlined /></p>
                <p>点击或拖拽 Excel 文件到此处上传</p>
                <p style={{ color: '#999', fontSize: 12 }}>支持 .xlsx / .xls 格式</p>
              </Dragger>

              {importResult && (
                <div style={{ marginTop: 16 }}>
                  {importResult.success ? (
                    <Alert type="success" message={`成功导入 ${importResult.imported}/${importResult.total_rows} 条`} />
                  ) : (
                    <Alert type="error" message={importResult.error} />
                  )}
                  {importResult.errors?.length > 0 && (
                    <Table columns={errorColumns} dataSource={importResult.errors} size="small" rowKey="row" style={{ marginTop: 8 }} pagination={false} />
                  )}
                </div>
              )}
            </Card>

            <Card title="导出数据" style={{ flex: 1 }} size="small">
              <div style={{ textAlign: 'center', padding: 40 }}>
                <DownloadOutlined style={{ fontSize: 48, color: '#1890ff', marginBottom: 16 }} />
                <p>导出当前选中类型的全部数据为 Excel 文件</p>
                <Button type="primary" icon={<DownloadOutlined />} onClick={handleExport}>
                  导出 {RESOURCES.find(r => r.value === resourceType)?.label}
                </Button>
              </div>
            </Card>
          </div>
        </Card>
      </Space>
    </div>
  );
}
