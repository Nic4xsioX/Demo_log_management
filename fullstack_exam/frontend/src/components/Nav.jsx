import { Link, useNavigate } from 'react-router-dom';
import { api } from '../api';

export default function Nav({ user }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    api.logout();
    navigate('/login', { replace: true });
  };

  return (
    <nav className="nav">
      <Link to="/dashboard">Dashboard</Link>
      <Link to="/alerts">Alerts</Link>
      <span className="user">
        {user?.username} ({user?.role})
      </span>
      <button className="btn" onClick={handleLogout} style={{ background: '#475569', color: '#e2e8f0' }}>
        Logout
      </button>
    </nav>
  );
}
