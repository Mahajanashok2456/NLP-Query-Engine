import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { ConfigProvider, Layout, Menu, theme } from 'antd';
import {
  DatabaseOutlined,
  FileTextOutlined,
  SearchOutlined,
  DashboardOutlined,
  SettingOutlined
} from '@ant-design/icons';
import { QueryClient, QueryClientProvider } from 'react-query';

// Components
import DatabaseConnector from './components/DatabaseConnector';
import DocumentUploader from './components/DocumentUploader';
import QueryInterface from './components/QueryInterface';
import PerformanceDashboard from './components/PerformanceDashboard';
import Settings from './components/Settings';

// Styles
import './App.css';

const { Header, Sider, Content } = Layout;

// Create a client
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});

function App() {
  const [collapsed, setCollapsed] = useState(false);
  const [currentPage, setCurrentPage] = useState('database');
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken();

  const menuItems = [
    {
      key: 'database',
      icon: <DatabaseOutlined />,
      label: 'Database Connector',
    },
    {
      key: 'documents',
      icon: <FileTextOutlined />,
      label: 'Document Uploader',
    },
    {
      key: 'query',
      icon: <SearchOutlined />,
      label: 'Query Interface',
    },
    {
      key: 'dashboard',
      icon: <DashboardOutlined />,
      label: 'Performance Dashboard',
    },
    {
      key: 'settings',
      icon: <SettingOutlined />,
      label: 'Settings',
    },
  ];

  const renderContent = () => {
    switch (currentPage) {
      case 'database':
        return <DatabaseConnector />;
      case 'documents':
        return <DocumentUploader />;
      case 'query':
        return <QueryInterface />;
      case 'dashboard':
        return <PerformanceDashboard />;
      case 'settings':
        return <Settings />;
      default:
        return <DatabaseConnector />;
    }
  };

  return (
    <QueryClientProvider client={queryClient}>
      <ConfigProvider
        theme={{
          algorithm: theme.defaultAlgorithm,
          token: {
            colorPrimary: '#1890ff',
            borderRadius: 6,
          },
        }}
      >
        <Router>
          <Layout style={{ minHeight: '100vh' }}>
            <Sider
              trigger={null}
              collapsible
              collapsed={collapsed}
              style={{
                background: colorBgContainer,
                boxShadow: '2px 0 6px rgba(0,21,41,.35)',
              }}
            >
              <div className="logo" style={{ 
                height: 64, 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                fontSize: collapsed ? '16px' : '18px',
                fontWeight: 'bold',
                color: '#1890ff'
              }}>
                {collapsed ? 'NLP' : 'NLP Query Engine'}
              </div>
              <Menu
                theme="light"
                mode="inline"
                selectedKeys={[currentPage]}
                items={menuItems}
                onClick={({ key }) => setCurrentPage(key)}
              />
            </Sider>
            <Layout>
              <Header
                style={{
                  padding: 0,
                  background: colorBgContainer,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  boxShadow: '0 2px 6px rgba(0,21,41,.35)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center' }}>
                  <button
                    className="trigger"
                    onClick={() => setCollapsed(!collapsed)}
                    style={{
                      fontSize: '18px',
                      width: 64,
                      height: 64,
                      background: 'none',
                      border: 'none',
                      cursor: 'pointer',
                    }}
                  >
                    {collapsed ? '☰' : '✕'}
                  </button>
                  <h2 style={{ margin: 0, marginLeft: 16 }}>
                    {menuItems.find(item => item.key === currentPage)?.label}
                  </h2>
                </div>
                <div style={{ marginRight: 24, fontSize: '14px', color: '#666' }}>
                  NLP Query Engine v1.0.0
                </div>
              </Header>
              <Content
                style={{
                  margin: '24px 16px',
                  padding: 24,
                  minHeight: 280,
                  background: colorBgContainer,
                  borderRadius: borderRadiusLG,
                }}
              >
                {renderContent()}
              </Content>
            </Layout>
          </Layout>
        </Router>
      </ConfigProvider>
    </QueryClientProvider>
  );
}

export default App;
