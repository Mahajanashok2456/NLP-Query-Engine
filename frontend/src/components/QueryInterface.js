import React, { useState, useEffect } from 'react';
import {
  Card,
  Input,
  Button,
  Space,
  Typography,
  Alert,
  Table,
  Tag,
  Tabs,
  List,
  Avatar,
  Row,
  Col,
  Statistic,
  message,
  Spin,
  Empty,
  Tooltip
} from 'antd';
import {
  SearchOutlined,
  HistoryOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  ClockCircleOutlined,
  ThunderboltOutlined,
  ReloadOutlined
} from '@ant-design/icons';
import axios from 'axios';

const { Title, Text } = Typography;
const { TextArea } = Input;
const { TabPane } = Tabs;

const QueryInterface = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);
  const [queryHistory, setQueryHistory] = useState([]);
  const [queryStats, setQueryStats] = useState({
    totalQueries: 0,
    avgResponseTime: 0,
    successRate: 0
  });

  useEffect(() => {
    loadQueryHistory();
  }, []);

  const loadQueryHistory = async () => {
    try {
      const response = await axios.get('/api/query/history');
      if (response.data.success) {
        setQueryHistory(response.data.history);
        calculateStats(response.data.history);
      }
    } catch (error) {
      console.error('Failed to load query history:', error);
    }
  };

  const calculateStats = (history) => {
    if (history.length === 0) return;

    const totalQueries = history.length;
    const avgResponseTime = history.reduce((sum, q) => sum + q.response_time, 0) / totalQueries;
    const successfulQueries = history.filter(q => q.response_time < 10).length; // Assuming <10s is success
    const successRate = (successfulQueries / totalQueries) * 100;

    setQueryStats({
      totalQueries,
      avgResponseTime: Math.round(avgResponseTime * 1000) / 1000,
      successRate: Math.round(successRate * 100) / 100
    });
  };

  const handleQuery = async () => {
    if (!query.trim()) {
      message.warning('Please enter a query');
      return;
    }

    setLoading(true);
    setResults(null);

    try {
      const response = await axios.post('/api/query', {
        query: query.trim(),
        query_type: null // Let the system auto-detect
      });

      if (response.data.success) {
        setResults(response.data);
        loadQueryHistory(); // Reload history to include the new query
        message.success('Query executed successfully!');
      }
    } catch (error) {
      message.error(error.response?.data?.detail || 'Query execution failed');
      setResults({
        success: false,
        error: error.response?.data?.detail || 'Query execution failed',
        query: query,
        response_time: 0
      });
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && e.ctrlKey) {
      handleQuery();
    }
  };

  const getQueryTypeColor = (type) => {
    const colors = {
      'sql': 'blue',
      'document': 'green',
      'hybrid': 'orange'
    };
    return colors[type] || 'default';
  };

  const renderResults = () => {
    if (!results) return null;

    if (!results.success) {
      return (
        <Alert
          message="Query Failed"
          description={results.error}
          type="error"
          showIcon
        />
      );
    }

    const { query_type, sql_query, results: data, cached, response_time } = results;

    return (
      <div>
        {/* Query Info */}
        <Card size="small" style={{ marginBottom: 16 }}>
          <Row gutter={16}>
            <Col span={6}>
              <Statistic
                title="Query Type"
                value={query_type.toUpperCase()}
                prefix={<DatabaseOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="Response Time"
                value={response_time}
                suffix="s"
                prefix={<ClockCircleOutlined />}
                valueStyle={{ color: '#52c41a' }}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="Results"
                value={Array.isArray(data) ? data.length : 1}
                prefix={<FileTextOutlined />}
                valueStyle={{ color: '#722ed1' }}
              />
            </Col>
            <Col span={6}>
              <Statistic
                title="Cache"
                value={cached ? 'HIT' : 'MISS'}
                prefix={<ThunderboltOutlined />}
                valueStyle={{ color: cached ? '#52c41a' : '#faad14' }}
              />
            </Col>
          </Row>
        </Card>

        {/* SQL Query (if available) */}
        {sql_query && (
          <Card title="Generated SQL" size="small" style={{ marginBottom: 16 }}>
            <pre style={{ 
              background: '#f5f5f5', 
              padding: '12px', 
              borderRadius: '4px',
              overflow: 'auto',
              fontSize: '12px'
            }}>
              {sql_query}
            </pre>
          </Card>
        )}

        {/* Results */}
        {query_type === 'sql' && Array.isArray(data) ? (
          <Card title="Query Results">
            <Table
              dataSource={data.map((row, index) => ({ ...row, key: index }))}
              columns={Object.keys(data[0] || {}).map(key => ({
                title: key,
                dataIndex: key,
                key: key,
                ellipsis: true,
                render: (text) => {
                  if (typeof text === 'object') {
                    return JSON.stringify(text);
                  }
                  return String(text);
                }
              }))}
              pagination={{
                pageSize: 10,
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total, range) => `${range[0]}-${range[1]} of ${total} results`,
              }}
              scroll={{ x: 'max-content' }}
            />
          </Card>
        ) : query_type === 'document' && Array.isArray(data) ? (
          <Card title="Document Search Results">
            {data.length === 0 ? (
              <Empty description="No documents found matching your query" />
            ) : (
              <List
                dataSource={data}
                renderItem={(item, index) => (
                  <List.Item key={index}>
                    <List.Item.Meta
                      avatar={<Avatar icon={<FileTextOutlined />} />}
                      title={
                        <Space>
                          {item.document}
                          <Tag color="blue">Chunk {item.chunk_index}</Tag>
                          <Tag color="green">{Math.round(item.similarity_score * 100)}% match</Tag>
                        </Space>
                      }
                      description={
                        <div>
                          <Text ellipsis={{ rows: 3 }}>
                            {item.chunk_text}
                          </Text>
                        </div>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        ) : query_type === 'hybrid' && typeof data === 'object' ? (
          <Tabs>
            <TabPane tab="Database Results" key="database">
              {data.database && Array.isArray(data.database) ? (
                <Table
                  dataSource={data.database.map((row, index) => ({ ...row, key: index }))}
                  columns={Object.keys(data.database[0] || {}).map(key => ({
                    title: key,
                    dataIndex: key,
                    key: key,
                    ellipsis: true,
                  }))}
                  pagination={{ pageSize: 5 }}
                  size="small"
                />
              ) : (
                <Empty description="No database results" />
              )}
            </TabPane>
            <TabPane tab="Document Results" key="documents">
              {data.documents && Array.isArray(data.documents) ? (
                <List
                  dataSource={data.documents}
                  renderItem={(item, index) => (
                    <List.Item key={index}>
                      <List.Item.Meta
                        avatar={<Avatar icon={<FileTextOutlined />} />}
                        title={
                          <Space>
                            {item.document}
                            <Tag color="green">{Math.round(item.similarity_score * 100)}% match</Tag>
                          </Space>
                        }
                        description={
                          <Text ellipsis={{ rows: 2 }}>
                            {item.chunk_text}
                          </Text>
                        }
                      />
                    </List.Item>
                  )}
                />
              ) : (
                <Empty description="No document results" />
              )}
            </TabPane>
          </Tabs>
        ) : (
          <Card title="Results">
            <pre style={{ 
              background: '#f5f5f5', 
              padding: '12px', 
              borderRadius: '4px',
              overflow: 'auto'
            }}>
              {JSON.stringify(data, null, 2)}
            </pre>
          </Card>
        )}
      </div>
    );
  };

  return (
    <div>
      <Title level={2}>
        <SearchOutlined /> Query Interface
      </Title>

      <Row gutter={16}>
        <Col span={16}>
          {/* Query Input */}
          <Card title="Natural Language Query">
            <Space direction="vertical" style={{ width: '100%' }}>
              <TextArea
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={handleKeyPress}
                placeholder="Ask a question in plain English... (e.g., 'How many employees are in the IT department?', 'Show me all documents about salary policies')"
                rows={4}
                style={{ fontSize: '14px' }}
              />
              <div style={{ textAlign: 'right' }}>
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  Press Ctrl+Enter to execute
                </Text>
              </div>
              <Button
                type="primary"
                onClick={handleQuery}
                loading={loading}
                icon={<SearchOutlined />}
                size="large"
                block
              >
                Execute Query
              </Button>
            </Space>
          </Card>

          {/* Results */}
          {loading && (
            <Card>
              <div style={{ textAlign: 'center', padding: '50px' }}>
                <Spin size="large" />
                <div style={{ marginTop: 16 }}>Processing your query...</div>
              </div>
            </Card>
          )}

          {renderResults()}
        </Col>

        <Col span={8}>
          {/* Query Statistics */}
          <Card title="Query Statistics" style={{ marginBottom: 16 }}>
            <Row gutter={[16, 16]}>
              <Col span={12}>
                <Statistic
                  title="Total Queries"
                  value={queryStats.totalQueries}
                  prefix={<HistoryOutlined />}
                />
              </Col>
              <Col span={12}>
                <Statistic
                  title="Avg Response Time"
                  value={queryStats.avgResponseTime}
                  suffix="s"
                  prefix={<ClockCircleOutlined />}
                />
              </Col>
              <Col span={24}>
                <Statistic
                  title="Success Rate"
                  value={queryStats.successRate}
                  suffix="%"
                  prefix={<ThunderboltOutlined />}
                  valueStyle={{ color: queryStats.successRate > 90 ? '#52c41a' : '#faad14' }}
                />
              </Col>
            </Row>
          </Card>

          {/* Query History */}
          <Card 
            title="Recent Queries" 
            extra={
              <Tooltip title="Refresh">
                <Button 
                  type="text" 
                  icon={<ReloadOutlined />} 
                  onClick={loadQueryHistory}
                  size="small"
                />
              </Tooltip>
            }
          >
            {queryHistory.length === 0 ? (
              <Empty description="No query history" size="small" />
            ) : (
              <List
                dataSource={queryHistory.slice(-10)} // Show last 10 queries
                renderItem={(item) => (
                  <List.Item
                    style={{ cursor: 'pointer' }}
                    onClick={() => setQuery(item.query)}
                  >
                    <List.Item.Meta
                      title={
                        <Space>
                          <Text ellipsis={{ rows: 1 }} style={{ fontSize: '12px' }}>
                            {item.query}
                          </Text>
                          <Tag color={getQueryTypeColor(item.query_type)} size="small">
                            {item.query_type}
                          </Tag>
                        </Space>
                      }
                      description={
                        <Space>
                          <Text type="secondary" style={{ fontSize: '11px' }}>
                            {new Date(item.timestamp).toLocaleString()}
                          </Text>
                          <Text type="secondary" style={{ fontSize: '11px' }}>
                            {item.response_time}s
                          </Text>
                        </Space>
                      }
                    />
                  </List.Item>
                )}
              />
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default QueryInterface;
