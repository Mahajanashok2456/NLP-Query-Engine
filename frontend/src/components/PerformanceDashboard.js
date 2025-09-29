import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Statistic,
  Typography,
  Alert,
  Table,
  Tag,
  Progress,
  Timeline,
  Spin,
  Button,
  Space,
  message
} from 'antd';
import {
  DashboardOutlined,
  ClockCircleOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined,
  CloseCircleOutlined,
  DatabaseOutlined,
  FileTextOutlined,
  ReloadOutlined,
  AlertOutlined
} from '@ant-design/icons';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell
} from 'recharts';
import axios from 'axios';

const { Title, Text } = Typography;

const PerformanceDashboard = () => {
  const [dashboardData, setDashboardData] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadDashboardData();
    loadMetrics();
    
    // Refresh data every 30 seconds
    const interval = setInterval(() => {
      loadDashboardData();
      loadMetrics();
    }, 30000);

    return () => clearInterval(interval);
  }, []);

  const loadDashboardData = async () => {
    try {
      const response = await axios.get('/api/performance/dashboard');
      if (response.data.success) {
        setDashboardData(response.data.dashboard);
      }
    } catch (error) {
      setError('Failed to load dashboard data');
    }
  };

  const loadMetrics = async () => {
    try {
      const response = await axios.get('/api/performance/metrics');
      if (response.data.success) {
        setMetrics(response.data.metrics);
      }
    } catch (error) {
      setError('Failed to load performance metrics');
    }
  };

  const refreshData = async () => {
    setLoading(true);
    try {
      await Promise.all([loadDashboardData(), loadMetrics()]);
      message.success('Data refreshed successfully');
    } catch (error) {
      message.error('Failed to refresh data');
    } finally {
      setLoading(false);
    }
  };

  const getAlertType = (type) => {
    const types = {
      'warning': 'warning',
      'error': 'error',
      'critical': 'error'
    };
    return types[type] || 'info';
  };

  const getAlertIcon = (type) => {
    const icons = {
      'warning': <AlertOutlined />,
      'error': <CloseCircleOutlined />,
      'critical': <CloseCircleOutlined />
    };
    return icons[type] || <AlertOutlined />;
  };

  const formatUptime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    return `${hours}h ${minutes}m`;
  };

  const formatMemoryUsage = (bytes) => {
    return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
  };

  if (loading && !dashboardData) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <div style={{ marginTop: 16 }}>Loading performance dashboard...</div>
      </div>
    );
  }

  if (error) {
    return (
      <Alert
        message="Error"
        description={error}
        type="error"
        showIcon
        action={
          <Button size="small" danger onClick={refreshData}>
            Retry
          </Button>
        }
      />
    );
  }

  const { metrics: dashboardMetrics, system_status, cache_stats, performance_trends, alerts } = dashboardData || {};

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <Title level={2}>
          <DashboardOutlined /> Performance Dashboard
        </Title>
        <Button 
          type="primary" 
          icon={<ReloadOutlined />} 
          onClick={refreshData}
          loading={loading}
        >
          Refresh
        </Button>
      </div>

      {/* Alerts */}
      {alerts && alerts.length > 0 && (
        <Card title="System Alerts" style={{ marginBottom: 24 }}>
          <Timeline>
            {alerts.map((alert, index) => (
              <Timeline.Item
                key={index}
                color={alert.type === 'critical' ? 'red' : alert.type === 'error' ? 'red' : 'orange'}
                dot={getAlertIcon(alert.type)}
              >
                <Alert
                  message={alert.message}
                  type={getAlertType(alert.type)}
                  showIcon
                  style={{ marginBottom: 8 }}
                />
                <Text type="secondary" style={{ fontSize: '12px' }}>
                  {new Date(alert.timestamp).toLocaleString()}
                </Text>
              </Timeline.Item>
            ))}
          </Timeline>
        </Card>
      )}

      {/* System Overview */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="System Status"
              value={system_status?.status || 'Unknown'}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ 
                color: system_status?.status === 'healthy' ? '#52c41a' : '#ff4d4f' 
              }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Uptime"
              value={system_status?.uptime ? formatUptime(system_status.uptime) : '0h 0m'}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Active Connections"
              value={system_status?.active_connections || 0}
              prefix={<DatabaseOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="Memory Usage"
              value={system_status?.memory_usage?.percent || 0}
              suffix="%"
              prefix={<ThunderboltOutlined />}
              valueStyle={{ 
                color: (system_status?.memory_usage?.percent || 0) > 80 ? '#ff4d4f' : '#52c41a' 
              }}
            />
          </Card>
        </Col>
      </Row>

      {/* Performance Metrics */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card title="Query Performance">
            <Statistic
              title="Average Response Time"
              value={dashboardMetrics?.query_processing?.avg_response_time || 0}
              suffix="s"
              prefix={<ClockCircleOutlined />}
              valueStyle={{ 
                color: (dashboardMetrics?.query_processing?.avg_response_time || 0) < 2 ? '#52c41a' : '#faad14' 
              }}
            />
            <Progress
              percent={Math.min((dashboardMetrics?.query_processing?.avg_response_time || 0) * 50, 100)}
              size="small"
              strokeColor={(dashboardMetrics?.query_processing?.avg_response_time || 0) < 2 ? '#52c41a' : '#faad14'}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Success Rate">
            <Statistic
              title="Overall Success Rate"
              value={dashboardMetrics?.overall?.success_rate || 0}
              suffix="%"
              prefix={<CheckCircleOutlined />}
              valueStyle={{ 
                color: (dashboardMetrics?.overall?.success_rate || 0) > 95 ? '#52c41a' : '#faad14' 
              }}
            />
            <Progress
              percent={dashboardMetrics?.overall?.success_rate || 0}
              size="small"
              strokeColor={(dashboardMetrics?.overall?.success_rate || 0) > 95 ? '#52c41a' : '#faad14'}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card title="Cache Performance">
            <Statistic
              title="Cache Hit Rate"
              value={cache_stats?.hits && cache_stats?.total_requests ? 
                (cache_stats.hits / cache_stats.total_requests * 100).toFixed(1) : 0}
              suffix="%"
              prefix={<ThunderboltOutlined />}
              valueStyle={{ 
                color: cache_stats?.hits && cache_stats?.total_requests && 
                (cache_stats.hits / cache_stats.total_requests * 100) > 50 ? '#52c41a' : '#faad14' 
              }}
            />
            <Progress
              percent={cache_stats?.hits && cache_stats?.total_requests ? 
                (cache_stats.hits / cache_stats.total_requests * 100) : 0}
              size="small"
              strokeColor={cache_stats?.hits && cache_stats?.total_requests && 
                (cache_stats.hits / cache_stats.total_requests * 100) > 50 ? '#52c41a' : '#faad14'}
            />
          </Card>
        </Col>
      </Row>

      {/* Performance Trends */}
      {performance_trends && performance_trends.length > 0 && (
        <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
          <Col span={12}>
            <Card title="Response Time Trends (24h)">
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={performance_trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="hour" />
                  <YAxis />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="avg_response_time" 
                    stroke="#1890ff" 
                    strokeWidth={2}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </Col>
          <Col span={12}>
            <Card title="Success Rate Trends (24h)">
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={performance_trends}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="hour" />
                  <YAxis domain={[0, 100]} />
                  <Tooltip />
                  <Line 
                    type="monotone" 
                    dataKey="success_rate" 
                    stroke="#52c41a" 
                    strokeWidth={2}
                  />
                </LineChart>
              </ResponsiveContainer>
            </Card>
          </Col>
        </Row>
      )}

      {/* Operation Statistics */}
      <Row gutter={[16, 16]}>
        <Col span={12}>
          <Card title="Operation Statistics">
            <Table
              dataSource={Object.entries(dashboardMetrics || {}).map(([key, value]) => ({
                key,
                operation: key.replace('_', ' ').toUpperCase(),
                ...value
              }))}
              columns={[
                {
                  title: 'Operation',
                  dataIndex: 'operation',
                  key: 'operation',
                },
                {
                  title: 'Total Requests',
                  dataIndex: 'total_requests',
                  key: 'total_requests',
                },
                {
                  title: 'Success Rate',
                  dataIndex: 'success_rate',
                  key: 'success_rate',
                  render: (value) => (
                    <Space>
                      <Text>{value?.toFixed(1)}%</Text>
                      <Progress 
                        percent={value} 
                        size="small" 
                        strokeColor={value > 95 ? '#52c41a' : '#faad14'}
                        style={{ width: 60 }}
                      />
                    </Space>
                  ),
                },
                {
                  title: 'Avg Response Time',
                  dataIndex: 'avg_response_time',
                  key: 'avg_response_time',
                  render: (value) => `${value?.toFixed(3)}s`,
                },
              ]}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>
        <Col span={12}>
          <Card title="Recent Operations">
            {dashboardData?.recent_operations?.length > 0 ? (
              <Timeline>
                {dashboardData.recent_operations.slice(0, 10).map((op, index) => (
                  <Timeline.Item
                    key={index}
                    color={op.success ? 'green' : 'red'}
                    dot={op.success ? <CheckCircleOutlined /> : <CloseCircleOutlined />}
                  >
                    <Space direction="vertical" size={0}>
                      <Text strong>{op.operation}</Text>
                      <Space>
                        <Tag color={op.success ? 'green' : 'red'}>
                          {op.success ? 'Success' : 'Failed'}
                        </Tag>
                        <Text type="secondary">
                          {op.response_time.toFixed(3)}s
                        </Text>
                      </Space>
                      <Text type="secondary" style={{ fontSize: '12px' }}>
                        {new Date(op.timestamp).toLocaleString()}
                      </Text>
                    </Space>
                  </Timeline.Item>
                ))}
              </Timeline>
            ) : (
              <div style={{ textAlign: 'center', padding: '20px' }}>
                <Text type="secondary">No recent operations</Text>
              </div>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default PerformanceDashboard;
