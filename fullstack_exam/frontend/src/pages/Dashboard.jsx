import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { api, getToken } from '../api';
import Nav from '../components/Nav';

function decodeUser() {
  try {
    const t = getToken();
    if (!t) return null;
    const payload = JSON.parse(atob(t.split('.')[1]));
    return { username: payload.sub, tenant: payload.tenant, role: payload.role };
  } catch {
    return null;
  }
}

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [logs, setLogs] = useState([]);
  const [total, setTotal] = useState(0);
  const [filters, setFilters] = useState({ limit: 50, offset: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const user = decodeUser();

  const loadStats = async () => {
    try {
      const s = await api.getStats();
      setStats(s);
    } catch (e) {
      setError(e.message);
    }
  };

  const loadLogs = async () => {
    try {
      const r = await api.getLogs(filters);
      setLogs(r.logs);
      setTotal(r.total);
    } catch (e) {
      setError(e.message);
    }
  };

  useEffect(() => {
    loadStats();
  }, []);

  useEffect(() => {
    loadLogs();
  }, [filters]);

  useEffect(() => {
    setLoading(false);
  }, [stats, logs]);

  // แปลง ISO เป็นรูปแบบที่ input type="datetime-local" ใช้ (local time)
  const toInputDateTime = (isoStr) => {
    if (!isoStr) return '';
    const d = new Date(isoStr);
    const pad = (n) => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  };

  const handleFilter = (e) => {
    const { name, value } = e.target;
    let v = value;
    if ((name === 'start_time' || name === 'end_time') && value) {
      v = new Date(value).toISOString();
    }
    setFilters((prev) => ({ ...prev, [name]: v || undefined, offset: 0 }));
  };

  const topIpData = (stats?.top_ip || []).slice(0, 8);
  const topEventData = (stats?.top_event || []).slice(0, 8);

  return (
    <>
      <Nav user={user} />
      <div className="container">
        <h1 className="page-title">Dashboard</h1>
        {error && <div className="error">{error}</div>}

        <div className="stats-grid">
          <div className="stat-card">
            <h3>Top IP</h3>
            <ul className="stat-list">
              {(stats?.top_ip || []).slice(0, 10).map((x, i) => (
                <li key={i}>
                  <span>{x.ip}</span>
                  <span>{x.count}</span>
                </li>
              ))}
              {(!stats?.top_ip || stats.top_ip.length === 0) && <li>No data</li>}
            </ul>
          </div>
          <div className="stat-card">
            <h3>Top User</h3>
            <ul className="stat-list">
              {(stats?.top_user || []).slice(0, 10).map((x, i) => (
                <li key={i}>
                  <span>{x.user}</span>
                  <span>{x.count}</span>
                </li>
              ))}
              {(!stats?.top_user || stats.top_user.length === 0) && <li>No data</li>}
            </ul>
          </div>
          <div className="stat-card">
            <h3>Top Event Type</h3>
            <ul className="stat-list">
              {(stats?.top_event || []).slice(0, 10).map((x, i) => (
                <li key={i}>
                  <span>{x.event_type}</span>
                  <span>{x.count}</span>
                </li>
              ))}
              {(!stats?.top_event || stats.top_event.length === 0) && <li>No data</li>}
            </ul>
          </div>
        </div>

        {topIpData.length > 0 && (
          <div className="chart-box">
            <h3 style={{ margin: '0 0 16px' }}>Top IP (Chart)</h3>
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={topIpData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="ip" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip contentStyle={{ background: '#1e293b', border: '1px solid #334155' }} />
                <Bar dataKey="count" fill="#60a5fa" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        )}

        <div className="filters">
          <label>Source:</label>
          <select name="source" value={filters.source || ''} onChange={handleFilter}>
            <option value="">All</option>
            <option value="firewall">firewall</option>
            <option value="api">api</option>
            <option value="crowdstrike">crowdstrike</option>
            <option value="aws">aws</option>
            <option value="m365">m365</option>
            <option value="ad">ad</option>
            <option value="network">network</option>
          </select>
          <label>Start:</label>
          <input
            type="datetime-local"
            name="start_time"
            value={toInputDateTime(filters.start_time)}
            onChange={handleFilter}
          />
          <label>End:</label>
          <input
            type="datetime-local"
            name="end_time"
            value={toInputDateTime(filters.end_time)}
            onChange={handleFilter}
          />
          <label>Limit:</label>
          <select name="limit" value={filters.limit} onChange={handleFilter}>
            <option value="20">20</option>
            <option value="50">50</option>
            <option value="100">100</option>
          </select>
        </div>

        <h3>Timeline (Recent Logs) - Total: {total}</h3>
        <table className="logs-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Tenant</th>
              <th>Source</th>
              <th>Event</th>
              <th>IP/User</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((l) => {
              const d = typeof l.data === 'string' ? (() => { try { return JSON.parse(l.data); } catch { return {}; } })() : (l.data || {});
              return (
                <tr key={l.id}>
                  <td>{l.timestamp ? new Date(l.timestamp).toLocaleString() : '-'}</td>
                  <td>{l.tenant}</td>
                  <td>{d.source ?? '-'}</td>
                  <td>{d.event_type ?? '-'}</td>
                  <td>{d.src_ip || d.ip || d.user || '-'}</td>
                </tr>
              );
            })}
            {logs.length === 0 && (
              <tr>
                <td colSpan="5" style={{ textAlign: 'center', padding: 24 }}>
                  No logs. <Link to="/alerts">Send sample logs</Link> via post_logs.py or send_syslog.py
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
