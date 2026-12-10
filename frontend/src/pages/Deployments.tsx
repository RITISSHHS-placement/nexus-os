import { useQuery } from '@tanstack/react-query';
import { deployments as deploymentsApi } from '../services/api';
import { Rocket, CheckCircle, XCircle, Clock, Server } from 'lucide-react';

export default function Deployments() {
  const { data, isLoading } = useQuery({ queryKey: ['deployments'], queryFn: () => deploymentsApi.list() });
  const deployments = data || [];

  return (
    <div className="space-y-5 page-enter">
      <div><h1 className="text-[24px] font-bold text-surface-900">Deployments</h1><p className="text-surface-400 text-[13px] mt-0.5">Docker, Kubernetes, and Helm deployment history</p></div>
      <div className="card">
        {isLoading ? <div className="text-center py-10"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-3" /></div>
        : deployments.length === 0 ? <div className="text-center py-14"><Rocket className="w-10 h-10 text-surface-300 mx-auto mb-3" /><p className="text-surface-600 font-medium">No deployments yet</p></div>
        : <div className="space-y-2">{deployments.map((d, i) => (
          <div key={d.deployment_id} className={`flex items-center gap-4 p-3.5 rounded-xl border border-surface-100 hover:bg-surface-50 transition-colors animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
            <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${d.status === 'COMPLETED' ? 'bg-emerald-50' : d.status === 'FAILED' ? 'bg-rose-50' : 'bg-amber-50'}`}>
              {d.status === 'COMPLETED' ? <CheckCircle className="w-5 h-5 text-emerald-500" /> : d.status === 'FAILED' ? <XCircle className="w-5 h-5 text-rose-500" /> : <Clock className="w-5 h-5 text-amber-500" />}
            </div>
            <div className="flex-1 min-w-0"><p className="text-surface-800 font-semibold text-[13px] truncate">{d.deployment_id}</p><p className="text-surface-400 text-[11px] mt-0.5"><Server className="w-3 h-3 inline mr-1" />{d.environment} · {d.image_tag || 'N/A'}</p></div>
            <span className={`badge text-[10px] ${d.status === 'COMPLETED' ? 'badge-success' : d.status === 'FAILED' ? 'badge-danger' : 'badge-warning'}`}>{d.status}</span>
          </div>
        ))}</div>}
      </div>
    </div>
  );
}
