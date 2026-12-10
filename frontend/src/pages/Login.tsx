import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/auth';
import { Zap, Eye, EyeOff, ArrowRight } from 'lucide-react';
import axios from 'axios';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export default function Login() {
  const [isRegister, setIsRegister] = useState(false);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [error, setError] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const { login, isLoading } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      if (isRegister) {
        await axios.post(`${API}/api/auth/register`, { username, email, password, display_name: displayName || username });
        await login(username, password);
      } else {
        await login(username, password);
      }
      navigate('/');
    } catch (err: any) {
      const msg = err?.response?.data?.detail;
      setError(msg === 'Username or email already exists' ? 'Username or email already exists' : isRegister ? 'Registration failed' : 'Invalid credentials');
    }
  };

  return (
    <div className="min-h-screen bg-surface-100 flex items-center justify-center relative overflow-hidden">
      {/* Subtle background pattern */}
      <div className="absolute inset-0" style={{
        backgroundImage: 'radial-gradient(circle at 25% 25%, rgba(99, 102, 241, 0.05) 0%, transparent 50%), radial-gradient(circle at 75% 75%, rgba(139, 92, 246, 0.04) 0%, transparent 50%)',
      }} />

      <div className="relative z-10 w-full max-w-[420px] mx-4 animate-scale-in">
        <div className="bg-white rounded-3xl border border-surface-200/60 p-8 shadow-card">
          {/* Logo */}
          <div className="text-center mb-8">
            <div className="w-14 h-14 rounded-2xl bg-brand-600 flex items-center justify-center mx-auto mb-4 shadow-glow">
              <Zap className="w-7 h-7 text-white" strokeWidth={2.5} />
            </div>
            <h1 className="text-[22px] font-bold text-surface-900">NEXUS OS</h1>
            <p className="text-surface-400 text-[13px] mt-1">Autonomous AI Engineering Platform</p>
          </div>

          {/* Tabs */}
          <div className="tab-group mb-6">
            <button onClick={() => { setIsRegister(false); setError(''); }} className={`tab-item ${!isRegister ? 'active' : ''}`}>Sign In</button>
            <button onClick={() => { setIsRegister(true); setError(''); }} className={`tab-item ${isRegister ? 'active' : ''}`}>Register</button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-[12px] font-semibold text-surface-500 mb-1.5 uppercase tracking-wider">Username</label>
              <input type="text" value={username} onChange={e => setUsername(e.target.value)} className="input" placeholder="Enter your username" required />
            </div>

            {isRegister && (
              <>
                <div>
                  <label className="block text-[12px] font-semibold text-surface-500 mb-1.5 uppercase tracking-wider">Email</label>
                  <input type="email" value={email} onChange={e => setEmail(e.target.value)} className="input" placeholder="you@example.com" required />
                </div>
                <div>
                  <label className="block text-[12px] font-semibold text-surface-500 mb-1.5 uppercase tracking-wider">Display Name</label>
                  <input type="text" value={displayName} onChange={e => setDisplayName(e.target.value)} className="input" placeholder="Optional" />
                </div>
              </>
            )}

            <div>
              <label className="block text-[12px] font-semibold text-surface-500 mb-1.5 uppercase tracking-wider">Password</label>
              <div className="relative">
                <input type={showPassword ? 'text' : 'password'} value={password} onChange={e => setPassword(e.target.value)} className="input pr-10" placeholder="Enter password" required />
                <button type="button" onClick={() => setShowPassword(!showPassword)} className="absolute right-3 top-1/2 -translate-y-1/2 text-surface-400 hover:text-surface-600">
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-600 text-[13px] animate-slide-down">{error}</div>
            )}

            <button type="submit" disabled={isLoading} className="btn-primary w-full flex items-center justify-center gap-2 py-3 disabled:opacity-50">
              {isLoading ? <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : <>{isRegister ? 'Create Account' : 'Sign In'} <ArrowRight className="w-4 h-4" /></>}
            </button>
          </form>

          <div className="mt-5 pt-4 border-t border-surface-100 text-center">
            <p className="text-[11px] text-surface-400">Default: <code className="text-brand-600 font-semibold">admin</code> / <code className="text-brand-600 font-semibold">admin123</code></p>
          </div>
        </div>
      </div>
    </div>
  );
}
