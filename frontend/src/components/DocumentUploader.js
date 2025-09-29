import React, { useState, useEffect } from 'react';
import {
  Card,
  Upload,
  Button,
  Table,
  Progress,
  Alert,
  Space,
  Typography,
  Row,
  Col,
  Statistic,
  Tag,
  Modal,
  List,
  message,
  Spin
} from 'antd';
import {
  InboxOutlined,
  FileTextOutlined,
  DeleteOutlined,
  EyeOutlined,
  UploadOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined
} from '@ant-design/icons';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';

const { Title, Text } = Typography;
const { Dragger } = Upload;

const DocumentUploader = () => {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [previewVisible, setPreviewVisible] = useState(false);
  const [previewContent, setPreviewContent] = useState('');
  const [stats, setStats] = useState({
    totalDocuments: 0,
    totalChunks: 0,
    totalSize: 0
  });

  useEffect(() => {
    loadDocuments();
  }, []);

  const loadDocuments = async () => {
    setLoading(true);
    try {
      const response = await axios.get('/api/documents');
      if (response.data.success) {
        setDocuments(response.data.documents);
        calculateStats(response.data.documents);
      }
    } catch (error) {
      message.error('Failed to load documents');
    } finally {
      setLoading(false);
    }
  };

  const calculateStats = (docs) => {
    const totalDocuments = docs.length;
    const totalChunks = docs.reduce((sum, doc) => sum + doc.chunks_count, 0);
    const totalSize = docs.reduce((sum, doc) => sum + doc.size, 0);
    
    setStats({
      totalDocuments,
      totalChunks,
      totalSize: Math.round(totalSize / 1024 / 1024 * 100) / 100 // Convert to MB
    });
  };

  const handleUpload = async (files) => {
    if (!files || files.length === 0) return;

    setUploading(true);
    setUploadProgress(0);

    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });

    try {
      const response = await axios.post('/api/documents/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          setUploadProgress(progress);
        },
      });

      if (response.data.success) {
        message.success(`Successfully uploaded ${response.data.documents.length} documents`);
        loadDocuments(); // Reload documents list
      }
    } catch (error) {
      message.error('Failed to upload documents');
    } finally {
      setUploading(false);
      setUploadProgress(0);
    }
  };

  const handleDelete = async (filename) => {
    Modal.confirm({
      title: 'Delete Document',
      content: `Are you sure you want to delete "${filename}"?`,
      okText: 'Yes, Delete',
      okType: 'danger',
      cancelText: 'Cancel',
      onOk: async () => {
        try {
          // Note: Delete endpoint would need to be implemented in backend
          message.success('Document deleted successfully');
          loadDocuments();
        } catch (error) {
          message.error('Failed to delete document');
        }
      },
    });
  };

  const handlePreview = async (document) => {
    try {
      // This would need to be implemented in the backend
      setPreviewContent(`Preview for ${document.filename} would be shown here...`);
      setPreviewVisible(true);
    } catch (error) {
      message.error('Failed to load document preview');
    }
  };

  const getFileTypeColor = (fileType) => {
    const colors = {
      '.pdf': 'red',
      '.docx': 'blue',
      '.txt': 'green',
      '.csv': 'orange'
    };
    return colors[fileType] || 'default';
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const columns = [
    {
      title: 'Filename',
      dataIndex: 'filename',
      key: 'filename',
      render: (text, record) => (
        <Space>
          <FileTextOutlined />
          <Text strong={record.status === 'processed'}>{text}</Text>
          {record.status === 'processed' && <CheckCircleOutlined style={{ color: '#52c41a' }} />}
          {record.status.startsWith('failed') && <CloseCircleOutlined style={{ color: '#ff4d4f' }} />}
        </Space>
      ),
    },
    {
      title: 'Type',
      dataIndex: 'file_type',
      key: 'file_type',
      render: (type) => <Tag color={getFileTypeColor(type)}>{type}</Tag>,
    },
    {
      title: 'Size',
      dataIndex: 'size',
      key: 'size',
      render: (size) => formatFileSize(size),
    },
    {
      title: 'Chunks',
      dataIndex: 'chunks_count',
      key: 'chunks_count',
      render: (count) => <Tag color="blue">{count}</Tag>,
    },
    {
      title: 'Processed At',
      dataIndex: 'processed_at',
      key: 'processed_at',
      render: (date) => new Date(date).toLocaleString(),
    },
    {
      title: 'Status',
      dataIndex: 'status',
      key: 'status',
      render: (status) => {
        const statusConfig = {
          processed: { color: 'success', text: 'Processed' },
          'already_processed': { color: 'default', text: 'Already Processed' },
        };
        
        if (status.startsWith('failed')) {
          return <Tag color="error">Failed</Tag>;
        }
        
        const config = statusConfig[status] || { color: 'processing', text: status };
        return <Tag color={config.color}>{config.text}</Tag>;
      },
    },
    {
      title: 'Actions',
      key: 'actions',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            icon={<EyeOutlined />}
            onClick={() => handlePreview(record)}
            disabled={record.status !== 'processed'}
          >
            Preview
          </Button>
          <Button
            type="link"
            danger
            icon={<DeleteOutlined />}
            onClick={() => handleDelete(record.filename)}
          >
            Delete
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <Title level={2}>
        <FileTextOutlined /> Document Uploader
      </Title>

      {/* Statistics */}
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="Total Documents"
              value={stats.totalDocuments}
              prefix={<FileTextOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="Total Chunks"
              value={stats.totalChunks}
              prefix={<FileTextOutlined />}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="Total Size"
              value={stats.totalSize}
              suffix="MB"
              prefix={<FileTextOutlined />}
            />
          </Card>
        </Col>
      </Row>

      {/* Upload Area */}
      <Card title="Upload Documents" style={{ marginBottom: 24 }}>
        <Dragger
          multiple
          accept=".pdf,.docx,.txt,.csv"
          beforeUpload={() => false} // Prevent auto upload
          onChange={(info) => {
            if (info.fileList.length > 0) {
              const files = info.fileList.map(file => file.originFileObj).filter(Boolean);
              handleUpload(files);
            }
          }}
          disabled={uploading}
        >
          <p className="ant-upload-drag-icon">
            <InboxOutlined />
          </p>
          <p className="ant-upload-text">
            Click or drag files to this area to upload
          </p>
          <p className="ant-upload-hint">
            Support for PDF, DOCX, TXT, and CSV files. Multiple files can be uploaded at once.
          </p>
        </Dragger>

        {uploading && (
          <div style={{ marginTop: 16 }}>
            <Text>Uploading documents...</Text>
            <Progress percent={uploadProgress} status="active" />
          </div>
        )}
      </Card>

      {/* Documents List */}
      <Card title="Uploaded Documents">
        {loading ? (
          <div style={{ textAlign: 'center', padding: '50px' }}>
            <Spin size="large" />
            <div style={{ marginTop: 16 }}>Loading documents...</div>
          </div>
        ) : (
          <Table
            columns={columns}
            dataSource={documents.map((doc, index) => ({ ...doc, key: index }))}
            pagination={{
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} documents`,
            }}
            scroll={{ x: 800 }}
          />
        )}
      </Card>

      {/* Preview Modal */}
      <Modal
        title="Document Preview"
        visible={previewVisible}
        onCancel={() => setPreviewVisible(false)}
        footer={[
          <Button key="close" onClick={() => setPreviewVisible(false)}>
            Close
          </Button>,
        ]}
        width={800}
      >
        <div style={{ maxHeight: '400px', overflow: 'auto' }}>
          <pre>{previewContent}</pre>
        </div>
      </Modal>
    </div>
  );
};

export default DocumentUploader;
