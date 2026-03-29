import React, { useState, useEffect } from 'react';
import api from './api';
import { useNavigate } from 'react-router-dom';
import './index.css';

// Simple JWT decoder utility
function parseJwt(token) {
  try {
    return JSON.parse(atob(token.split('.')[1]));
  } catch (e) {
    return null;
  }
}

export default function Dashboard() {
  const [boardId, setBoardId] = useState('');
  const [status, setStatus] = useState('');
  const [isSyncing, setIsSyncing] = useState(false);
  const [userRole, setUserRole] = useState('biller');
  const navigate = useNavigate();

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (token) {
      const decoded = parseJwt(token);
      if (decoded && decoded.role) {
        setUserRole(decoded.role);
      }
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    navigate('/');
  };

  const handleFetchMonday = async () => {
    if (isSyncing || !boardId) return;
    setIsSyncing(true);
    setStatus('Fetching Monday.com Data...');
    try {
      const response = await api.post(`/api/ingest/monday/${boardId}`);
      setStatus(response.data.message + ' ' + response.data.auditor_status);
    } catch (err) {
      setStatus('Error: ' + (err.response?.data?.detail || err.message));
    } finally {
      setIsSyncing(false);
    }
  };

  const handleExportPowerBI = async () => {
    setStatus('Generating Power BI Export...');
    try {
      const response = await api.get(`/api/export/powerbi`);
      setStatus('Export Ready: ' + response.data.data.length + ' records exported.');
    } catch (err) {
      setStatus('Error exporting: ' + (err.response?.data?.detail || err.message));
    }
  };

  return (
    <div className="dashboard-container">
      <nav className="navbar">
        <h2>RevOps AI Dashboard</h2>
        <button onClick={handleLogout} className="logout-btn">Logout</button>
      </nav>
      <main className="main-content">
        <div className="card">
          <h3>Monday.com Data Ingestion</h3>
          <p>Sync new operational records and trigger auto-auditing.</p>
          <input 
            type="text" 
            placeholder="Enter Board ID" 
            value={boardId} 
            onChange={(e) => setBoardId(e.target.value)}
            className="input-field"
            disabled={isSyncing}
          />
          <button 
            onClick={handleFetchMonday} 
            className="action-btn" 
            disabled={isSyncing}
            style={{ opacity: isSyncing ? 0.6 : 1 }}
          >
            {isSyncing ? 'Syncing...' : 'Sync Data'}
          </button>
          
          {userRole === 'admin' && (
            <div style={{ marginTop: '20px', borderTop: '1px solid #ccc', paddingTop: '20px' }}>
              <h3>Power BI Export (Admin Only)</h3>
              <p>Generate OData/JSON payload for financial reporting.</p>
              <button 
                onClick={handleExportPowerBI} 
                className="action-btn" 
                style={{ backgroundColor: '#107c41' }}
              >
                Export to Power BI
              </button>
            </div>
          )}
          
          {status && <p className="status-message">{status}</p>}
        </div>
      </main>
    </div>
  );
}
