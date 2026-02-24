import { useState, useEffect } from 'react';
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

export default function Alerts() {
  const [rules, setRules] = useState([]);
  const [firings, setFirings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [checking, setChecking] = useState(false);
  const [checkMsg, setCheckMsg] = useState('');
  const user = decodeUser();

  const load = async () => {
    try {
      const [r, f] = await Promise.all([api.getAlertRules(), api.getAlertFirings()]);
      setRules(r.rules || []);
      setFirings(f.firings || []);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleCheckNow = async () => {
    setChecking(true);
    setCheckMsg('');
    try {
      const res = await api.triggerAlertCheck();
      setCheckMsg(res.fired_count > 0 ? `Triggered ${res.fired_count} alert(s).` : 'No new alerts.');
      await load();
    } catch (e) {
      setCheckMsg(e.message || 'Check failed (Admin only).');
    } finally {
      setChecking(false);
    }
  };

  useEffect(() => {
    load();
    const id = setInterval(load, 10000); // refresh every 10s
    return () => clearInterval(id);
  }, []);

  return (
    <>
      <Nav user={user} />
      <div className="container">
        <h1 className="page-title">Alerts</h1>
        <p style={{ color: '#94a3b8', marginBottom: 24 }}>
          กฎ: ล็อกอินล้มเหลวซ้ำจาก IP เดิมภายใน 5 นาที (ตรวจสอบทุก 60 วินาที)
        </p>
        {user?.role === 'admin' && (
          <p style={{ marginBottom: 16 }}>
            <button type="button" className="btn primary" onClick={handleCheckNow} disabled={loading || checking}>
              {checking ? 'Checking…' : 'Check now'}
            </button>
            {checkMsg && <span style={{ marginLeft: 12, color: '#94a3b8' }}>{checkMsg}</span>}
          </p>
        )}

        <h3>Rules</h3>
        <ul className="alert-list" style={{ marginBottom: 32 }}>
          {rules.map((r) => (
            <li key={r.id} className="alert-item" style={{ borderLeftColor: '#10b981' }}>
              <div className="msg">{r.name}</div>
              <div className="details">type: {r.condition_type} | enabled: {r.enabled ? 'yes' : 'no'}</div>
            </li>
          ))}
          {rules.length === 0 && !loading && <li>No rules</li>}
        </ul>

        <h3>Recent Firings</h3>
        <ul className="alert-list">
          {firings.map((f) => (
            <li key={f.id} className="alert-item">
              <div className="time">{f.created_at ? new Date(f.created_at).toLocaleString() : ''}</div>
              <div className="msg">{f.message}</div>
              {f.details && (
                <div className="details">
                  IP: {f.details.ip} | Count: {f.details.count}
                </div>
              )}
            </li>
          ))}
          {firings.length === 0 && !loading && (
            <li style={{ color: '#94a3b8' }}>
              No firings yet. Send sample logs (e.g. post_logs.py with app_login_failed multiple times from same IP)
              to trigger the rule.
            </li>
          )}
        </ul>
      </div>
    </>
  );
}
