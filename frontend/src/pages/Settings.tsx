import { useAuthStore } from '../store/auth';
import { User, Key, Server } from 'lucide-react';

export default function Settings() {
  const { user } = useAuthStore();
  const systemStatus = [
    { label: 'API Server', status: 'Online', color: 'text-emerald-600', bg: 'bg-emerald-50' },
    { label: 'PostgreSQL', status: 'Connected', color: 'text-emerald-600', bg: 'bg-emerald-50' },
    { label: 'Redis', status: 'Connected', color: 'text-emerald-600', bg: 'bg-emerald-50' },
    { label: 'WebSocket', status: 'Active', color: 'text-emerald-600', bg: 'bg-emerald-50' },
  ];

  return (
    <div className="space-y-5 page-enter">
      <div><h1 className="text-[24px] font-bold text-surface-900">Settings</h1><p className="text-surface-400 text-[13px] mt-0.5">System configuration and account</p></div>
      <div className="card">
        <div className="flex items-center gap-2.5 mb-4"><div className="w-9 h-9 rounded-xl bg-brand-50 flex items-center justify-center"><User className="w-4 h-4 text-brand-600" /></div><h3 className="text-[14px] font-bold text-surface-800">Profile</h3></div>
        <div className="grid grid-cols-2 gap-3">
          {[{ l: 'Username', v: user?.username }, { l: 'Email', v: user?.email }, { l: 'Role', v: user?.role }, { l: 'Display Name', v: user?.display_name || '—' }].map(f => (
            <div key={f.l} className="p-3 bg-surface-50 rounded-xl"><p className="text-[10px] text-surface-400 uppercase tracking-wider font-semibold mb-1">{f.l}</p><p className="text-surface-800 text-[13px] font-medium">{f.v}</p></div>
          ))}
        </div>
      </div>
      <div className="card">
        <div className="flex items-center gap-2.5 mb-4"><div className="w-9 h-9 rounded-xl bg-amber-50 flex items-center justify-center"><Key className="w-4 h-4 text-amber-600" /></div><h3 className="text-[14px] font-bold text-surface-800">API Keys</h3></div>
        <div className="space-y-2">
          {['OpenAI API Key', 'GitHub Token'].map(k => (
            <div key={k} className="flex items-center justify-between p-3 bg-surface-50 rounded-xl"><span className="text-surface-600 text-[13px]">{k}</span><span className="text-surface-400 text-[11px] font-mono">Configure in .env</span></div>
          ))}
        </div>
      </div>
      <div className="card">
        <div className="flex items-center gap-2.5 mb-4"><div className="w-9 h-9 rounded-xl bg-emerald-50 flex items-center justify-center"><Server className="w-4 h-4 text-emerald-600" /></div><h3 className="text-[14px] font-bold text-surface-800">System Status</h3></div>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          {systemStatus.map(s => (
            <div key={s.label} className={`p-3.5 ${s.bg} rounded-xl text-center`}>
              <div className="status-dot status-active mx-auto mb-2" />
              <p className="text-surface-800 font-semibold text-[12px]">{s.label}</p>
              <p className={`text-[10px] ${s.color} mt-0.5`}>{s.status}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
