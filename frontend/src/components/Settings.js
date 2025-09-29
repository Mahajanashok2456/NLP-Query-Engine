import React, { useState } from 'react';
import {
  Card,
  Form,
  Input,
  Switch,
  Button,
  Select,
  Typography,
  Divider,
  Space,
  Alert,
  message,
  Row,
  Col,
  InputNumber
} from 'antd';
import {
  SettingOutlined,
  SaveOutlined,
  ReloadOutlined,
  ClearOutlined,
  DatabaseOutlined
} from '@ant-design/icons';

const { Title, Text } = Typography;
const { Option } = Select;

const Settings = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  const handleSave = async (values) => {
    setLoading(true);
    try {
      // Here you would typically save settings to the backend
      console.log('Saving settings:', values);
      message.success('Settings saved successfully!');
    } catch (error) {
      message.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    form.resetFields();
    message.info('Settings reset to defaults');
  };

  const handleClearCache = async () => {
    try {
      // Here you would call the backend to clear cache
      console.log('Clearing cache...');
      message.success('Cache cleared successfully!');
    } catch (error) {
      message.error('Failed to clear cache');
    }
  };

  return (
    <div>
      <Title level={2}>
        <SettingOutlined /> Settings
      </Title>

      <Row gutter={[24, 24]}>
        <Col span={16}>
          <Form
            form={form}
            layout="vertical"
            onFinish={handleSave}
            initialValues={{
              query_timeout: 30,
              max_results: 1000,
              cache_ttl: 3600,
              auto_refresh: true,
              theme: 'light',
              language: 'en'
            }}
          >
            {/* Query Settings */}
            <Card title="Query Settings" style={{ marginBottom: 24 }}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item
                    label="Query Timeout (seconds)"
                    name="query_timeout"
                    tooltip="Maximum time allowed for query execution"
                  >
                    <InputNumber
                      min={5}
                      max={300}
                      style={{ width: '100%' }}
                      addonAfter="seconds"
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item
                    label="Maximum Results"
                    name="max_results"
                    tooltip="Maximum number of results to return per query"
                  >
                    <InputNumber
                      min={10}
                      max={10000}
                      style={{ width: '100%' }}
                      addonAfter="rows"
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                label="Cache TTL (seconds)"
                name="cache_ttl"
                tooltip="Time to live for cached query results"
              >
                <InputNumber
                  min={60}
                  max={86400}
                  style={{ width: '100%' }}
                  addonAfter="seconds"
                />
              </Form.Item>

              <Form.Item
                label="Auto-detect Query Type"
                name="auto_detect_query_type"
                valuePropName="checked"
                tooltip="Automatically detect whether query is SQL, document, or hybrid"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="Enable Query Suggestions"
                name="enable_suggestions"
                valuePropName="checked"
                tooltip="Show query suggestions based on schema and history"
              >
                <Switch />
              </Form.Item>
            </Card>

            {/* Document Processing Settings */}
            <Card title="Document Processing" style={{ marginBottom: 24 }}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item
                    label="Chunk Size"
                    name="chunk_size"
                    tooltip="Size of text chunks for document processing"
                  >
                    <InputNumber
                      min={100}
                      max={2000}
                      style={{ width: '100%' }}
                      addonAfter="characters"
                    />
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item
                    label="Chunk Overlap"
                    name="chunk_overlap"
                    tooltip="Overlap between consecutive chunks"
                  >
                    <InputNumber
                      min={10}
                      max={200}
                      style={{ width: '100%' }}
                      addonAfter="characters"
                    />
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                label="Supported File Types"
                name="supported_file_types"
                tooltip="File types supported for document processing"
              >
                <Select
                  mode="multiple"
                  placeholder="Select file types"
                  style={{ width: '100%' }}
                >
                  <Option value="pdf">PDF</Option>
                  <Option value="docx">DOCX</Option>
                  <Option value="txt">TXT</Option>
                  <Option value="csv">CSV</Option>
                </Select>
              </Form.Item>

              <Form.Item
                label="Auto-process Uploads"
                name="auto_process_uploads"
                valuePropName="checked"
                tooltip="Automatically process documents upon upload"
              >
                <Switch />
              </Form.Item>
            </Card>

            {/* Performance Settings */}
            <Card title="Performance Settings" style={{ marginBottom: 24 }}>
              <Form.Item
                label="Enable Query Caching"
                name="enable_caching"
                valuePropName="checked"
                tooltip="Cache query results for better performance"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="Enable Performance Monitoring"
                name="enable_monitoring"
                valuePropName="checked"
                tooltip="Monitor and track performance metrics"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="Database Connection Pool Size"
                name="connection_pool_size"
                tooltip="Number of database connections to maintain"
              >
                <InputNumber
                  min={1}
                  max={20}
                  style={{ width: '100%' }}
                  addonAfter="connections"
                />
              </Form.Item>
            </Card>

            {/* UI Settings */}
            <Card title="User Interface" style={{ marginBottom: 24 }}>
              <Row gutter={16}>
                <Col span={12}>
                  <Form.Item
                    label="Theme"
                    name="theme"
                    tooltip="Application theme"
                  >
                    <Select style={{ width: '100%' }}>
                      <Option value="light">Light</Option>
                      <Option value="dark">Dark</Option>
                      <Option value="auto">Auto</Option>
                    </Select>
                  </Form.Item>
                </Col>
                <Col span={12}>
                  <Form.Item
                    label="Language"
                    name="language"
                    tooltip="Application language"
                  >
                    <Select style={{ width: '100%' }}>
                      <Option value="en">English</Option>
                      <Option value="es">Spanish</Option>
                      <Option value="fr">French</Option>
                      <Option value="de">German</Option>
                    </Select>
                  </Form.Item>
                </Col>
              </Row>

              <Form.Item
                label="Auto-refresh Dashboard"
                name="auto_refresh"
                valuePropName="checked"
                tooltip="Automatically refresh performance dashboard"
              >
                <Switch />
              </Form.Item>

              <Form.Item
                label="Show Query History"
                name="show_query_history"
                valuePropName="checked"
                tooltip="Show query history in the interface"
              >
                <Switch />
              </Form.Item>
            </Card>

            <Form.Item>
              <Space>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  icon={<SaveOutlined />}
                  size="large"
                >
                  Save Settings
                </Button>
                <Button
                  onClick={handleReset}
                  icon={<ReloadOutlined />}
                  size="large"
                >
                  Reset to Defaults
                </Button>
              </Space>
            </Form.Item>
          </Form>
        </Col>

        <Col span={8}>
          {/* System Actions */}
          <Card title="System Actions" style={{ marginBottom: 24 }}>
            <Space direction="vertical" style={{ width: '100%' }}>
              <Button
                type="default"
                icon={<ClearOutlined />}
                onClick={handleClearCache}
                block
                size="large"
              >
                Clear Query Cache
              </Button>
              
              <Button
                type="default"
                icon={<DatabaseOutlined />}
                block
                size="large"
              >
                Refresh Schema
              </Button>
              
              <Button
                type="default"
                icon={<ReloadOutlined />}
                block
                size="large"
              >
                Restart Services
              </Button>
            </Space>
          </Card>

          {/* System Information */}
          <Card title="System Information">
            <Space direction="vertical" style={{ width: '100%' }}>
              <div>
                <Text strong>Version:</Text>
                <br />
                <Text type="secondary">1.0.0</Text>
              </div>
              
              <div>
                <Text strong>Build Date:</Text>
                <br />
                <Text type="secondary">{new Date().toLocaleDateString()}</Text>
              </div>
              
              <div>
                <Text strong>Environment:</Text>
                <br />
                <Text type="secondary">Development</Text>
              </div>
              
              <div>
                <Text strong>API Endpoint:</Text>
                <br />
                <Text type="secondary">http://localhost:8000</Text>
              </div>
            </Space>
          </Card>

          {/* Help */}
          <Card title="Help & Support" style={{ marginTop: 24 }}>
            <Alert
              message="Need Help?"
              description="Check the documentation or contact support for assistance with configuration."
              type="info"
              showIcon
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Settings;
