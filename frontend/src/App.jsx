import React, { useState, useEffect } from 'react';
import axios from 'axios';
import LandingPage from './LandingPage';

const api = axios.create({
    baseURL: 'http://localhost:8000',
});


const MOCK_RECORDS = [];


const KineticTheme = {
    bg: '#131313',
    surfaceLow: '#1c1b1b',
    surfaceHigh: '#2a2a2a',
    surfaceHighest: '#353534',
    primary: '#adc7ff',
    primaryGradient: 'linear-gradient(135deg, #adc7ff 0%, #4a8eff 100%)',
    text: '#e5e2e1',
    textDim: '#c1c6d7',
    warning: '#ffb695',
    fontHeadline: "'Manrope', sans-serif",
    fontBody: "'Inter', sans-serif"
};

function Login({ onLogin }) {
    const [id, setId] = useState('');
    const [protocol, setProtocol] = useState('');

    return (
        <div style={{ 
            backgroundColor: KineticTheme.bg, color: KineticTheme.text, height: '100vh', 
            display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
            fontFamily: KineticTheme.fontBody
        }}>
            <div style={{ width: '400px', textAlign: 'center' }}>
                <div style={{ fontSize: '3rem', marginBottom: '20px', background: KineticTheme.primaryGradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent', fontWeight: 800 }}>REVOPS AI</div>
                <h1 style={{ fontFamily: KineticTheme.fontHeadline, fontSize: '2rem', marginBottom: '40px' }}>Enterprise Gateway</h1>
                
                <input 
                    type="text" placeholder="Enterprise Identity" 
                    value={id} onChange={(e) => setId(e.target.value)}
                    style={{ width: '100%', padding: '15px', marginBottom: '15px', background: KineticTheme.surfaceLow, border: 'none', borderRadius: '8px', color: 'white', outline: 'none' }}
                />
                <input 
                    type="password" placeholder="Security Protocol" 
                    value={protocol} onChange={(e) => setProtocol(e.target.value)}
                    style={{ width: '100%', padding: '15px', marginBottom: '30px', background: KineticTheme.surfaceLow, border: 'none', borderRadius: '8px', color: 'white', outline: 'none' }}
                />

                <button 
                    onClick={() => onLogin(id === 'admin' ? 'admin' : 'biller')}
                    style={{ width: '100%', padding: '15px', background: KineticTheme.primaryGradient, border: 'none', borderRadius: '8px', color: '#002e68', fontWeight: 'bold', cursor: 'pointer', fontSize: '1rem' }}
                >
                    Initialize Session
                </button>
                
                <p style={{ marginTop: '20px', color: KineticTheme.textDim, fontSize: '0.9rem' }}>Or verify with Okta / Google Workspace</p>
            </div>
        </div>
    );
}

function Dashboard({ role, onLogout }) {
    const [syncing, setSyncing] = useState(false);
    const [records, setRecords] = useState([]);
    const [view, setView] = useState('ledger'); // 'ledger' or 'executive'
    const [auditLogs, setAuditLogs] = useState([]);
    const [directive, setDirective] = useState('');
    const [selectedAgent, setSelectedAgent] = useState('ENGINEERING_POD');
    const [podState, setPodState] = useState([
        { name: 'CEO_AND_PM_POD', status: 'Analysis Phase', health: 'Optimal' },
        { name: 'ENGINEERING_POD', status: 'Fixing Bugs', health: 'Busy' },
        { name: 'DATA_ML_POD', status: 'Recalibrating Model', health: 'Critical' },
        { name: 'DEVOPS_QA_POD', status: 'Continuous Deploy', health: 'Optimal' },
        { name: 'MARKETING_SALES_POD', status: 'Generating Strategy', health: 'Idle' }
    ]);

    useEffect(() => {
        fetchRecords();
        fetchPods();
        if (role === 'admin') fetchAuditLogs();
        const interval = setInterval(fetchPods, 5000); // Poll for pod updates
        return () => clearInterval(interval);
    }, [role]);

    const fetchPods = async () => {
        try {
            const response = await api.get('/api/agent/pods');
            setPodState(response.data);
        } catch (error) {
            console.error("Failed to fetch pod state:", error);
        }
    };

    const fetchAuditLogs = async () => {
        try {
            const response = await api.get('/api/founder/audit/logs');
            setAuditLogs(response.data.logs);
        } catch (error) {
            console.error("Failed to fetch audit logs:", error);
        }
    };

    const handleDirective = async () => {
        try {
            const response = await api.post('/api/founder/agent/directives', {
                agent: selectedAgent,
                message: directive
            });
            alert(response.data.acknowledgment);
            setDirective('');
        } catch (error) {
            console.error("Failed to send directive:", error);
        }
    };


    const fetchRecords = async () => {
        try {
            const response = await api.get('/api/records');
            setRecords(response.data);
        } catch (error) {
            console.error("Failed to fetch records:", error);
        }
    };

    const handleSync = async () => {
        setSyncing(true);
        try {
            // Trigger actual ingestion for a placeholder board ID for the MVP
            await api.post('/api/ingest/monday/board-id-12345');
            await fetchRecords();
        } catch (error) {
            console.error("Sync failed:", error);
        } finally {
            setSyncing(false);
        }
    };

    const handleExportPowerBI = async () => {
        try {
            const response = await api.get('/api/export/powerbi');
            const blob = new Blob([JSON.stringify(response.data, null, 2)], { type: 'application/json' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'revops_powerbi_data.json';
            a.click();
        } catch (error) {
            console.error("Power BI export failed:", error);
        }
    };

    const handleCSVUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        const formData = new FormData();
        formData.append('file', file);
        try {
            await api.post('/api/ingest/csv', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            await fetchRecords();
            alert("CSV Data successfully ingested.");
        } catch (error) {
            console.error("CSV Upload failed:", error);
        }
    };

    const renderExecutiveSuite = () => (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '30px' }}>
            <div style={{ backgroundColor: KineticTheme.surfaceLow, padding: '30px', borderRadius: '16px' }}>
                <h2 style={{ fontFamily: KineticTheme.fontHeadline, marginBottom: '20px', color: KineticTheme.primary }}>Agent Communication Pods</h2>
                {podState.map(pod => (
                    <div key={pod.name} style={{ display: 'flex', justifyContent: 'space-between', padding: '15px', backgroundColor: KineticTheme.surfaceHigh, borderRadius: '8px', marginBottom: '10px' }}>
                        <div>
                            <div style={{ fontSize: '0.9rem', fontWeight: 'bold' }}>{pod.name}</div>
                            <div style={{ fontSize: '0.8rem', color: KineticTheme.textDim }}>Status: {pod.status}</div>
                        </div>
                        <div style={{ color: pod.health === 'Optimal' ? '#4ade80' : KineticTheme.warning, fontSize: '0.8rem' }}>• {pod.health}</div>
                    </div>
                ))}
                
                <div style={{ marginTop: '30px' }}>
                    <select 
                        value={selectedAgent} onChange={(e) => setSelectedAgent(e.target.value)}
                        style={{ width: '100%', padding: '12px', backgroundColor: KineticTheme.surfaceHigh, color: 'white', border: 'none', borderRadius: '6px', marginBottom: '10px' }}>
                        {podState.map(pod => <option key={pod.name} value={pod.name}>{pod.name}</option>)}
                    </select>
                    <textarea 
                        value={directive} onChange={(e) => setDirective(e.target.value)}
                        placeholder="Founder Directives..."
                        style={{ width: '100%', height: '100px', padding: '12px', backgroundColor: KineticTheme.surfaceHigh, color: 'white', border: 'none', borderRadius: '6px', marginBottom: '10px', resize: 'none' }}
                    />
                    <button onClick={handleDirective} style={{ width: '100%', padding: '12px', background: KineticTheme.primaryGradient, border: 'none', borderRadius: '6px', color: '#002e68', fontWeight: 'bold', cursor: 'pointer' }}>
                        Transmit Directive
                    </button>
                </div>
            </div>

            <div style={{ backgroundColor: KineticTheme.surfaceLow, padding: '30px', borderRadius: '16px' }}>
                <h2 style={{ fontFamily: KineticTheme.fontHeadline, marginBottom: '20px', color: KineticTheme.primary }}>HIPAA Strategic Audit Trail</h2>
                <div style={{ height: '400px', overflowY: 'auto', backgroundColor: KineticTheme.surfaceHigh, padding: '15px', borderRadius: '8px', fontFamily: "'Courier New', monospace", fontSize: '0.8rem' }}>
                    {auditLogs.length > 0 ? auditLogs.map((log, i) => (
                        <div key={i} style={{ borderBottom: '1px solid #333', padding: '5px 0', color: '#d1d1d1' }}>{log}</div>
                    )) : <div style={{ color: KineticTheme.textDim }}>No audit logs detected.</div>}
                </div>
            </div>
        </div>
    );

    return (
        <div style={{ backgroundColor: KineticTheme.bg, color: KineticTheme.text, minHeight: '100vh', padding: '40px', fontFamily: KineticTheme.fontBody }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '60px' }}>
                <div>
                    <div style={{ color: KineticTheme.primary, fontWeight: 'bold', fontSize: '0.8rem', letterSpacing: '0.1em', marginBottom: '5px' }}>SYSTEM LOGGED AS {role.toUpperCase()}</div>
                    <h1 style={{ fontFamily: KineticTheme.fontHeadline, fontSize: '2.5rem', margin: 0 }}>
                        {view === 'ledger' ? 'Active Ledger' : 'Executive Suite'}
                    </h1>
                </div>
                <div style={{ display: 'flex', gap: '15px' }}>
                    {role === 'admin' && (
                        <>
                            <button 
                                onClick={() => setView(view === 'ledger' ? 'executive' : 'ledger')}
                                style={{ padding: '12px 24px', background: 'transparent', border: `2px solid ${KineticTheme.primary}`, borderRadius: '6px', color: KineticTheme.primary, fontWeight: 'bold', cursor: 'pointer' }}>
                                {view === 'ledger' ? 'Agent Pods' : 'Back to Ledger'}
                            </button>
                            <button 
                                onClick={handleExportPowerBI}
                                style={{ padding: '12px 24px', background: KineticTheme.primaryGradient, border: 'none', borderRadius: '6px', color: '#002e68', fontWeight: 'bold', cursor: 'pointer' }}>
                                Export Power BI
                            </button>
                        </>
                    )}
                    <button onClick={onLogout} style={{ padding: '12px 24px', backgroundColor: KineticTheme.surfaceHigh, border: 'none', borderRadius: '6px', color: 'white', cursor: 'pointer' }}>
                        Terminate Session
                    </button>
                </div>
            </div>

            {view === 'ledger' ? (
                <>
                    <div style={{ backgroundColor: KineticTheme.surfaceLow, padding: '20px', borderRadius: '12px', marginBottom: '30px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
                            <div style={{ width: '12px', height: '12px', borderRadius: '50%', backgroundColor: syncing ? KineticTheme.warning : '#238636' }}></div>
                            <span>Monday.com Pipeline: {syncing ? 'Synchronizing Data...' : 'Connected & Synced'}</span>
                        </div>
                        <div style={{ display: 'flex', gap: '15px', alignItems: 'center' }}>
                            <label style={{ background: 'transparent', border: `1px solid ${KineticTheme.textDim}`, padding: '8px 16px', color: KineticTheme.textDim, borderRadius: '4px', cursor: 'pointer', fontSize: '0.8rem' }}>
                                Upload CSV Ingestion
                                <input type="file" accept=".csv" onChange={handleCSVUpload} style={{ display: 'none' }} />
                            </label>
                            <button onClick={handleSync} disabled={syncing} style={{ background: 'transparent', border: `1px solid ${KineticTheme.primary}`, padding: '8px 16px', color: KineticTheme.primary, borderRadius: '4px', cursor: 'pointer' }}>
                                {syncing ? 'Syncing...' : 'Force Sync'}
                            </button>
                        </div>
                    </div>

                    <div style={{ backgroundColor: KineticTheme.surfaceLow, borderRadius: '12px', overflow: 'hidden' }}>
                        <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
                            <thead>
                                <tr style={{ backgroundColor: KineticTheme.surfaceHigh }}>
                                    <th style={{ padding: '15px 20px', color: KineticTheme.textDim, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Patient ID</th>
                                    <th style={{ padding: '15px 20px', color: KineticTheme.textDim, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Billed Amount</th>
                                    <th style={{ padding: '15px 20px', color: KineticTheme.textDim, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Predicted Payment</th>
                                    <th style={{ padding: '15px 20px', color: KineticTheme.textDim, fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {records.length > 0 ? records.map((r, i) => (
                                    <tr key={i} style={{ borderBottom: i === records.length -1 ? 'none' : `1px solid ${KineticTheme.surfaceHigh}` }}>
                                        <td style={{ padding: '20px', fontWeight: 'bold' }}>{r.patient_id}</td>
                                        <td style={{ padding: '20px' }}>${r.billed_amount.toLocaleString()}</td>
                                        <td style={{ padding: '20px', color: KineticTheme.primary }}>{r.predicted_payment_date}</td>
                                        <td style={{ padding: '20px' }}>
                                            <span style={{ padding: '4px 10px', borderRadius: '4px', fontSize: '0.8rem', backgroundColor: r.audit_status === 'Manual Review' ? '#4c1a00' : '#1a2a1a', color: r.audit_status === 'Manual Review' ? KineticTheme.warning : '#4ade80' }}>
                                                {r.audit_status}
                                            </span>
                                        </td>
                                    </tr>
                                )) : (
                                    <tr>
                                        <td colSpan="4" style={{ padding: '40px', textAlign: 'center', color: KineticTheme.textDim }}>No active records.</td>
                                    </tr>
                                )}
                            </tbody>
                        </table>
                    </div>
                </>
            ) : renderExecutiveSuite()}
        </div>
    );
}

function App() {
    const [user, setUser] = useState(null);
    const [landingOpen, setLandingOpen] = useState(true);

    const handleLogin = (role) => {
        const payload = btoa(JSON.stringify({ role, sub: 'user_123', exp: Math.floor(Date.now() / 1000) + 3600 }));
        const mockJwt = `header.${payload}.signature`;
        localStorage.setItem('token', mockJwt);
        setUser({ role });
        setLandingOpen(false);
    };

    const handleLogout = () => {
        localStorage.removeItem('token');
        setUser(null);
        setLandingOpen(true);
    };

    if (landingOpen && !user) {
        return <LandingPage onEnterApp={() => setLandingOpen(false)} />;
    }

    if (!user) {
        return <Login onLogin={handleLogin} />;
    }

    return <Dashboard role={user.role} onLogout={handleLogout} />;
}


export default App;
