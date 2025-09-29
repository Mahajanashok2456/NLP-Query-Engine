import React, { useState, useEffect } from 'react';
import {
  Card,
  Form,
  Input,
  Select,
  Button,
  Space,
  Alert,
  Table,
  Typography,
  Divider,
  Tag,
  Row,
  Col,
  Statistic,
  Spin,
  message
} from 'antd';
import {
  DatabaseOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  InfoCircleOutlined
} from '@ant-design/icons';
import axios from 'axios';

const { Title, Text } = Typography;
const { Option } = Select;

const DatabaseConnector = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [connected, setConnected] = useState(false);
  const [schema, setSchema] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    checkConnectionStatus();
  }, []);

  const checkConnectionStatus = async () => {
    try {
      const response = await axios.get('/api/database/schema');
      if (response.data.success) {
        setConnected(true);
        setSchema(response.data.schema);
        setConnectionStatus({
          connected: true,
          message: 'Database connected successfully'
        });
      }
    } catch (error) {
      setConnected(false);
      setSchema(null);
      setConnectionStatus({
        connected: false,
        message: 'No database connected'
      });
    }
  };

  const handleConnect = async (values) => {
    setLoading(true);
    setError(null);
    
    try {
      const response = await axios.post('/api/database/connect', values);
      
      if (response.data.success) {
        setConnected(true);
        setSchema(response.data.schema);
        setConnectionStatus({
          connected: true,
          message: response.data.message,
          responseTime: response.data.response_time
        });
        message.success('Database connected successfully!');
      }
    } catch (error) {
      setError(error.response?.data?.detail || 'Connection failed');
      setConnected(false);
      setSchema(null);
      message.error('Failed to connect to database');
    } finally {
      setLoading(false);
    }
  };

  const handleDisconnect = async () => {
    setLoading(true);
    
    try {
      await axios.post('/api/database/disconnect');
      setConnected(false);
      setSchema(null);
      setConnectionStatus({
        connected: false,
        message: 'Database disconnected successfully'
      });
      form.resetFields();
      message.success('Database disconnected successfully!');
    } catch (error) {
      message.error('Failed to disconnect from database');
    } finally {
      setLoading(false);
    }
  };

  const getTableColumns = (columns) => {
    return [
      {
        title: 'Column Name',
        dataIndex: 'name',
        key: 'name',
        render: (text, record) => (
          <Space>
            <Text strong={record.primary_key}>{text}</Text>
            {record.primary_key && <Tag color="green">PK</Tag>}
            {record.foreign_key && <Tag color="orange">FK</Tag>}
          </Space>
        ),
      },
      {
        title: 'Type',
        dataIndex: 'type',
        key: 'type',
        render: (text) => <Tag>{text}</Tag>,
      },
      {
        title: 'Nullable',
        dataIndex: 'nullable',
        key: 'nullable',
        render: (nullable) => (
          nullable ? 
            <CheckCircleOutlined style={{ color: '#52c41a' }} /> : 
            <CloseCircleOutlined style={{ color: '#ff4d4f' }} />
        ),
      },
    ];
  };

  const renderSchemaInfo = () => {
    if (!schema) return null;

    const { tables, relationships } = schema;
    const totalColumns = tables.reduce((sum, table) => sum + table.columns.length, 0);
    const totalRows = tables.reduce((sum, table) => sum + (table.row_count || 0), 0);

    return (
      <div>
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Statistic
              title="Tables"
              value={tables.length}
              prefix={<DatabaseOutlined />}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="Total Columns"
              value={totalColumns}
              prefix={<InfoCircleOutlined />}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="Relationships"
              value={relationships.length}
              prefix={<DatabaseOutlined />}
            />
          </Col>
          <Col span={6}>
            <Statistic
              title="Total Rows"
              value={totalRows}
              prefix={<InfoCircleOutlined />}
            />
          </Col>
        </Row>

        <Title level={4}>Database Schema</Title>
        
        {tables.map((table, index) => (
          <Card
            key={index}
            title={
              <Space>
                <DatabaseOutlined />
                {table.name}
                <Tag color="blue">{table.columns.length} columns</Tag>
                {table.row_count && <Tag color="green">{table.row_count.toLocaleString()} rows</Tag>}
              </Space>
            }
            style={{ marginBottom: 16 }}
            size="small"
          >
            <Table
              columns={getTableColumns(table.columns)}
              dataSource={table.columns.map((col, idx) => ({ ...col, key: idx }))}
              pagination={false}
              size="small"
            />
          </Card>
        ))}

        {relationships.length > 0 && (
          <Card title="Relationships" size="small">
            {relationships.map((rel, index) => (
              <div key={index} style={{ marginBottom: 8 }}>
                <Text>
                  <Tag color="blue">{rel.from_table}.{rel.from_column}</Tag>
                  →
                  <Tag color="green">{rel.to_table}.{rel.to_column}</Tag>
                </Text>
              </div>
            ))}
          </Card>
        )}
      </div>
    );
  };

  return (
    <div>
      <Title level={2}>
        <DatabaseOutlined /> Database Connector
      </Title>
      
      <Card title="Connection Status" style={{ marginBottom: 24 }}>
        {connectionStatus && (
          <Alert
            message={connectionStatus.message}
            type={connectionStatus.connected ? 'success' : 'info'}
            icon={connectionStatus.connected ? <CheckCircleOutlined /> : <InfoCircleOutlined />}
            showIcon
            description={
              connectionStatus.responseTime && 
              `Response time: ${connectionStatus.responseTime.toFixed(3)}s`
            }
          />
        )}
      </Card>

      {!connected ? (
        <Card title="Connect to Database">
          <Form
            form={form}
            layout="vertical"
            onFinish={handleConnect}
            initialValues={{
              db_type: 'postgresql',
              port: 5432
            }}
          >
            <Row gutter={16}>
              <Col span={8}>
                <Form.Item
                  label="Database Type"
                  name="db_type"
                  rules={[{ required: true, message: 'Please select database type!' }]}
                >
                  <Select>
                    <Option value="postgresql">PostgreSQL</Option>
                    <Option value="mysql">MySQL</Option>
                    <Option value="sqlite">SQLite</Option>
                  </Select>
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  label="Host"
                  name="host"
                  rules={[{ required: true, message: 'Please input host!' }]}
                >
                  <Input placeholder="localhost" />
                </Form.Item>
              </Col>
              <Col span={8}>
                <Form.Item
                  label="Port"
                  name="port"
                  rules={[{ required: true, message: 'Please input port!' }]}
                >
                  <Input type="number" />
                </Form.Item>
              </Col>
            </Row>

            <Row gutter={16}>
              <Col span={12}>
                <Form.Item
                  label="Database Name"
                  name="database"
                  rules={[{ required: true, message: 'Please input database name!' }]}
                >
                  <Input placeholder="employee_db" />
                </Form.Item>
              </Col>
              <Col span={12}>
                <Form.Item
                  label="Username"
                  name="username"
                  rules={[{ required: true, message: 'Please input username!' }]}
                >
                  <Input placeholder="username" />
                </Form.Item>
              </Col>
            </Row>

            <Form.Item
              label="Password"
              name="password"
              rules={[{ required: true, message: 'Please input password!' }]}
            >
              <Input.Password placeholder="password" />
            </Form.Item>

            {error && (
              <Alert
                message="Connection Error"
                description={error}
                type="error"
                style={{ marginBottom: 16 }}
                showIcon
              />
            )}

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                loading={loading}
                icon={<DatabaseOutlined />}
                size="large"
              >
                Connect to Database
              </Button>
            </Form.Item>
          </Form>
        </Card>
      ) : (
        <Card
          title="Database Connection"
          extra={
            <Button
              danger
              onClick={handleDisconnect}
              loading={loading}
              icon={<CloseCircleOutlined />}
            >
              Disconnect
            </Button>
          }
        >
          {loading ? (
            <div style={{ textAlign: 'center', padding: '50px' }}>
              <Spin size="large" />
              <div style={{ marginTop: 16 }}>Loading schema...</div>
            </div>
          ) : (
            renderSchemaInfo()
          )}
        </Card>
      )}
    </div>
  );
};

export default DatabaseConnector;
