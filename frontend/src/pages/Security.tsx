import { useQuery } from '@tanstack/react-query';
import { security as securityApi } from '../services/api';
import { Shield, AlertTriangle, AlertCircle, Info, Lock } from 'lucide-react';

const sevCfg: Record<string, { icon: any; color: string; bg: string }> = {
  CRITICAL: { icon: AlertTriangle, color: 'text-rose-600', bg: 'bg-rose-50' },
  HIGH: { icon: AlertTriangle, color: 'text-orange-600', bg: 'bg-orange-50' },
  MEDIUM: { icon: AlertCircle, color: 'text-amber-600', bg: 'bg-amber-50' },
  LOW: { icon: Info, color: 'text-blue-600', bg: 'bg-blue-50' },
  INFO: { icon: Info, color: 'text-surface-500', bg: 'bg-surface-50' },
};

export default function Security() {
  const { data, isLoading } = useQuery({ queryKey: ['findings'], queryFn: () => securityApi.findings() });
  const findings = data?.findings || [];
  const counts = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO'].reduce((a, s) => { a[s] = findings.filter(f => f.severity === s).length; return a; }, {} as Record<string, number>);

  return (
    <div className="space-y-5 page-enter">
      <div><h1 className="text-[24px] font-bold text-surface-900">Security Center</h1><p className="text-surface-400 text-[13px] mt-0.5">SAST, secrets scanning, and dependency analysis</p></div>
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
        {['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO'].map(sev => {
          const c = sevCfg[sev]; const I = c.icon;
          return (
            <div key={sev} className="stat-card text-center">
              <div className={`w-10 h-10 rounded-xl ${c.bg} flex items-center justify-center mx-auto mb-2`}><I className={`w-5 h-5 ${c.color}`} /></div>
              <p className={`text-[22px] font-bold ${c.color}`}>{counts[sev]}</p>
              <p className="text-[10px] text-surface-400 uppercase tracking-wider mt-0.5">{sev}</p>
            </div>
          );
        })}
      </div>
      <div className="card">
        <h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider mb-4">Findings ({findings.length})</h3>
        {findings.length === 0 ? (
          <div className="text-center py-12"><Shield className="w-10 h-10 text-surface-300 mx-auto mb-3" /><p className="text-surface-600 font-medium">No security findings</p><p className="text-surface-400 text-[12px] mt-1">Connect a repo and run a scan</p></div>
        ) : (
          <div className="space-y-2">
            {findings.map((f, i) => {
              const c = sevCfg[f.severity] || sevCfg.INFO; const I = c.icon;
              return (
                <div key={f.finding_id} className={`flex items-start gap-3 p-3.5 rounded-xl border border-surface-100 hover:bg-surface-50 transition-colors animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
                  <div className={`w-8 h-8 rounded-lg ${c.bg} flex items-center justify-center flex-shrink-0`}><I className={`w-4 h-4 ${c.color}`} /></div>
                  <div className="flex-1 min-w-0"><p className="text-surface-800 font-semibold text-[13px]">{f.category}</p><p className="text-surface-500 text-[12px] mt-0.5 line-clamp-2">{f.evidence}</p>
                    {f.recommendation && <p className="text-surface-400 text-[11px] mt-1 flex items-center gap-1"><Lock className="w-3 h-3" />{f.recommendation}</p>}
                  </div>
                  <div className="text-right flex-shrink-0">
                    <span className={`badge text-[9px] ${f.severity === 'HIGH' || f.severity === 'CRITICAL' ? 'badge-danger' : f.severity === 'MEDIUM' ? 'badge-warning' : 'badge-info'}`}>{f.severity}</span>
                    {f.file_path && <p className="text-surface-400 text-[9px] mt-1 font-mono">{f.file_path}:{f.line_number}</p>}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
