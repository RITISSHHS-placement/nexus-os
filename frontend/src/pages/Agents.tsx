import { useQuery } from '@tanstack/react-query';
import { agents as agentsApi } from '../services/api';

const agentConfig: Record<string, { gradient: string; emoji: string; desc: string }> = {
  PLANNER: { gradient: 'from-violet-500 to-purple-600', emoji: '🧠', desc: 'Decomposes objectives into tasks' },
  RESEARCH: { gradient: 'from-blue-500 to-indigo-600', emoji: '🔍', desc: 'Context retrieval and knowledge synthesis' },
  CODE: { gradient: 'from-emerald-500 to-teal-600', emoji: '💻', desc: 'Code generation and implementation' },
  SECURITY: { gradient: 'from-rose-500 to-red-600', emoji: '🛡️', desc: 'SAST scanning and vulnerability analysis' },
  TESTING: { gradient: 'from-amber-500 to-orange-600', emoji: '🧪', desc: 'Test generation and coverage analysis' },
  DEVOPS: { gradient: 'from-orange-500 to-red-500', emoji: '🚀', desc: 'Docker, K8s, CI/CD pipelines' },
  MONITORING: { gradient: 'from-cyan-500 to-blue-500', emoji: '📊', desc: 'Metrics, alerting, health checks' },
};

export default function Agents() {
  const { data, isLoading } = useQuery({ queryKey: ['agents'], queryFn: () => agentsApi.list() });
  const agents = data?.agents || [];

  return (
    <div className="space-y-5 page-enter">
      <div><h1 className="text-[24px] font-bold text-surface-900">Agent Registry</h1><p className="text-surface-400 text-[13px] mt-0.5">Specialized AI agents for autonomous engineering</p></div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {isLoading ? <div className="card text-center py-10 col-span-3"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-3" /><p className="text-surface-400 text-[13px]">Loading...</p></div>
        : agents.map((agent, i) => {
          const conf = agentConfig[agent.type] || agentConfig.PLANNER;
          const rate = agent.total_runs > 0 ? Math.round((agent.successful_runs / agent.total_runs) * 100) : 0;
          return (
            <div key={agent.agent_id} className={`card animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
              <div className="flex items-start gap-3 mb-3">
                <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${conf.gradient} flex items-center justify-center text-lg`}>{conf.emoji}</div>
                <div className="flex-1">
                  <h3 className="text-surface-800 font-semibold text-[14px]">{agent.name}</h3>
                  <p className="text-[10px] text-surface-400 uppercase tracking-wider font-medium">{agent.type}</p>
                </div>
                <div className={`status-dot ${agent.enabled ? 'status-active' : 'status-danger'}`} />
              </div>
              <p className="text-surface-400 text-[12px] mb-4">{conf.desc}</p>
              <div className="flex items-center justify-between text-[11px] mb-1.5"><span className="text-surface-400">Success Rate</span><span className="text-surface-700 font-semibold">{rate}%</span></div>
              <div className="progress-bar mb-3"><div className="progress-fill" style={{ width: `${rate}%` }} /></div>
              <div className="grid grid-cols-3 gap-2">
                {[{ l: 'Total', v: agent.total_runs, c: 'text-surface-700' }, { l: 'Success', v: agent.successful_runs, c: 'text-emerald-600' }, { l: 'Failed', v: agent.failed_runs, c: 'text-rose-600' }].map(s => (
                  <div key={s.l} className="text-center p-2 bg-surface-50 rounded-lg"><p className={`font-bold text-[15px] ${s.c}`}>{s.v}</p><p className="text-surface-400 text-[9px] uppercase tracking-wider">{s.l}</p></div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
