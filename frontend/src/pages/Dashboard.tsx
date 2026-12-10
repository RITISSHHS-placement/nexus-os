import { useQuery } from '@tanstack/react-query';
import { Target, Bot, Flame, CheckCircle, TrendingUp, ArrowUpRight, Layers } from 'lucide-react';import { missions as missionsApi, agents as agentsApi } from '../services/api';
import { useNavigate } from 'react-router-dom';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, RadialBarChart, RadialBar } from 'recharts';

export default function Dashboard() {
  const navigate = useNavigate();
  const { data: missionData, isLoading } = useQuery({ queryKey: ['missions'], queryFn: () => missionsApi.list() });
  const { data: agentData } = useQuery({ queryKey: ['agents'], queryFn: () => agentsApi.list() });

  const missions = missionData?.missions || [];
  const activeMissions = missions.filter(m => ['PLANNING', 'RUNNING'].includes(m.status)).length;
  const completedMissions = missions.filter(m => m.status === 'COMPLETED').length;
  const failedMissions = missions.filter(m => m.status === 'FAILED').length;
  const agents = agentData?.agents || [];

  // Donut chart data — mission status breakdown
  const statusData = [
    { name: 'Completed', value: completedMissions, color: '#10b981' },
    { name: 'Active', value: activeMissions, color: '#f59e0b' },
    { name: 'Failed', value: failedMissions, color: '#f43f5e' },
    { name: 'Draft', value: missions.filter(m => m.status === 'DRAFT').length, color: '#94a3b8' },
  ].filter(d => d.value > 0);

  // Bar chart data — missions by risk
  const riskData = [
    { name: 'Low', count: missions.filter(m => m.risk_level === 'LOW').length, fill: '#10b981' },
    { name: 'Medium', count: missions.filter(m => m.risk_level === 'MEDIUM').length, fill: '#f59e0b' },
    { name: 'High', count: missions.filter(m => m.risk_level === 'HIGH').length, fill: '#f97316' },
    { name: 'Critical', count: missions.filter(m => m.risk_level === 'CRITICAL').length, fill: '#f43f5e' },
  ];

  // Gauge data
  const completionRate = missions.length > 0 ? Math.round((completedMissions / missions.length) * 100) : 0;
  const gaugeData = [
    { name: 'Completion', value: completionRate, fill: 'url(#gaugeGradient)' },
  ];

  const stats = [
    { label: 'Total Missions', value: missions.length, icon: Target, grad: 'grad-indigo', trend: '+100%', trendUp: true },
    { label: 'Active Now', value: activeMissions, icon: Flame, grad: 'grad-amber', trend: activeMissions > 0 ? 'In Progress' : 'Idle', trendUp: activeMissions > 0 },
    { label: 'Completed', value: completedMissions, icon: CheckCircle, grad: 'grad-emerald', trend: `${completionRate}% success`, trendUp: true },
    { label: 'Agents Online', value: agents.length || 7, icon: Bot, grad: 'grad-violet', trend: 'All systems go', trendUp: true },
  ];

  const agentColors: Record<string, string> = {
    PLANNER: 'bg-violet-100 text-violet-700', RESEARCH: 'bg-blue-100 text-blue-700',
    CODE: 'bg-emerald-100 text-emerald-700', SECURITY: 'bg-rose-100 text-rose-700',
    TESTING: 'bg-amber-100 text-amber-700', DEVOPS: 'bg-orange-100 text-orange-700',
    MONITORING: 'bg-cyan-100 text-cyan-700',
  };

  return (
    <div className="space-y-5">
      {/* ═══ HEADER ROW ═══ */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-[26px] font-black text-gray-900 tracking-tight">Mission Control</h1>
          <p className="text-[13px] font-medium text-surface-500 mt-0.5">Live overview of your AI operations</p>
        </div>
        <button onClick={() => navigate('/missions')} className="btn-primary text-[13px] py-2.5 px-5">
          + New Mission
        </button>
      </div>

      {/* ═══ 4 GRADIENT STAT CARDS ═══ */}
      <div className="grid grid-cols-4 gap-4">
        {stats.map((stat, i) => (
          <div key={stat.label} className={`stat-grad ${stat.grad} animate-slide-up stagger-${i + 1} opacity-0 [animation-fill-mode:forwards]`}>
            <div className="flex items-center justify-between mb-4 relative z-10">
              <div className="stat-grad-icon">
                <stat.icon className="w-5 h-5 text-white" />
              </div>
              {stat.trendUp && (
                <span className="flex items-center gap-1 text-[11px] font-bold bg-white/20 px-2 py-1 rounded-full">
                  <TrendingUp className="w-3 h-3" /> {stat.trend}
                </span>
              )}
            </div>
            <p className="text-[36px] font-black leading-none tracking-tight relative z-10">{stat.value}</p>
            <p className="text-[12px] font-bold text-white/85 uppercase tracking-wider mt-2 relative z-10">
              {stat.label}
            </p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-3 gap-4">
        {/* ═══ GAUGE CHART ═══ */}
        <div className="card">
          <h3 className="section-title mb-4">
            <span className="title-chip bg-gradient-to-b from-indigo-500 to-violet-500" />
            Completion Target
          </h3>
          <div className="flex justify-center">
            <ResponsiveContainer width={220} height={160}>
              <RadialBarChart
                cx="50%" cy="100%" innerRadius="70%" outerRadius="100%"
                startAngle={180} endAngle={0}
                data={gaugeData}
              >
                <defs>
                  <linearGradient id="gaugeGradient" x1="0" y1="0" x2="1" y2="0">
                    <stop offset="0%" stopColor="#6366f1" />
                    <stop offset="50%" stopColor="#8b5cf6" />
                    <stop offset="100%" stopColor="#d946ef" />
                  </linearGradient>
                </defs>
                <RadialBar dataKey="value" cornerRadius={12} background={{ fill: '#eef2ff' }} />
              </RadialBarChart>
            </ResponsiveContainer>
          </div>
          <div className="text-center -mt-3">
            <p className="text-[30px] font-black text-gray-900">{completionRate}%</p>
            <p className="text-[11px] font-semibold text-surface-400">Remaining: {missions.length - completedMissions} · Target: {missions.length}</p>
          </div>
        </div>

        {/* ═══ BAR CHART — by risk ═══ */}
        <div className="card">
          <h3 className="section-title mb-4">
            <span className="title-chip bg-gradient-to-b from-emerald-500 to-rose-500" />
            Missions by Risk
          </h3>
          <ResponsiveContainer width="100%" height={210}>
            <BarChart data={riskData} layout="vertical" margin={{ left: 8, right: 20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
              <XAxis type="number" tick={{ fontSize: 11, fill: '#94a3b8' }} allowDecimals={false} />
              <YAxis type="category" dataKey="name" tick={{ fontSize: 12, fill: '#475569', fontWeight: 600 }} width={64} />
              <Tooltip
                cursor={{ fill: 'rgba(99,102,241,0.05)' }}
                contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px', fontSize: '12px', fontWeight: 600 }}
              />
              <Bar dataKey="count" radius={[0, 8, 8, 0]} barSize={22}>
                {riskData.map((entry, idx) => (
                  <Cell key={idx} fill={entry.fill} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* ═══ DONUT CHART — by status ═══ */}
        <div className="card">
          <h3 className="section-title mb-4">
            <span className="title-chip bg-gradient-to-b from-fuchsia-500 to-amber-500" />
            Missions by Status
          </h3>
          <div className="flex items-center justify-center gap-6">
            <ResponsiveContainer width={170} height={170}>
              <PieChart>
                <Pie
                  data={statusData.length ? statusData : [{ name: 'None', value: 1, color: '#e2e8f0' }]}
                  cx="50%" cy="50%"
                  innerRadius={52} outerRadius={78}
                  paddingAngle={4}
                  dataKey="value"
                  strokeWidth={0}
                >
                  {(statusData.length ? statusData : [{ color: '#e2e8f0' }]).map((entry, idx) => (
                    <Cell key={idx} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: '12px', fontSize: '12px', fontWeight: 600 }}
                />
              </PieChart>
            </ResponsiveContainer>
            <div className="space-y-2.5">
              {(statusData.length ? statusData : [{ name: 'No data', value: 0, color: '#e2e8f0' }]).map(d => (
                <div key={d.name} className="flex items-center gap-2 text-[13px]">
                  <div className="w-3 h-3 rounded-full ring-2 ring-white shadow-sm" style={{ backgroundColor: d.color }} />
                  <span className="font-semibold text-surface-600">{d.name}</span>
                  <span className="font-black text-gray-900 ml-auto pl-3">{d.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {/* ═══ PERFORMANCE TABLE ═══ */}
        <div className="card">
          <h3 className="section-title mb-3">
            <span className="title-chip bg-gradient-to-b from-sky-500 to-blue-600" />
            Performance Monitor
          </h3>
          <div>
            {[
              { label: 'Missions Created', value: missions.length, color: 'text-indigo-600' },
              { label: 'Missions Completed', value: completedMissions, color: 'text-emerald-600' },
              { label: 'Missions Active', value: activeMissions, color: 'text-amber-600' },
              { label: 'Missions Failed', value: failedMissions, color: 'text-rose-600' },
              { label: 'Total Tasks', value: missions.reduce((sum, m) => sum + (m.total_tasks || 0), 0), color: 'text-violet-600' },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between py-3 border-b border-surface-100 last:border-0 row-hover px-2 -mx-2 rounded-lg">
                <span className="text-[13px] font-semibold text-surface-600">{row.label}</span>
                <span className={`text-[16px] font-black ${row.color}`}>{row.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* ═══ AGENT REGISTRY ═══ */}
        <div className="card !px-0 !py-0 overflow-hidden">
          <div className="px-6 pt-5 pb-3">
            <h3 className="section-title">
              <span className="title-chip bg-gradient-to-b from-violet-500 to-fuchsia-500" />
              Agent Registry
            </h3>
          </div>
          <div className="table-header">
            <span className="flex-1">Agent</span>
            <span className="w-16 text-center">Runs</span>
            <span className="w-20 text-center">Success</span>
          </div>
          {['PLANNER', 'RESEARCH', 'CODE', 'SECURITY', 'TESTING', 'DEVOPS', 'MONITORING'].map((type) => {
            const agent = agents.find(a => a.type === type);
            const total = agent?.total_runs || 0;
            const ok = agent?.successful_runs || 0;
            const pct = total > 0 ? Math.round((ok / total) * 100) : 0;
            return (
              <div key={type} className="flex items-center justify-between px-6 py-[9px] border-b border-surface-50 last:border-0 row-hover">
                <span className={`text-[10px] px-2.5 py-1 rounded-md font-bold ${agentColors[type] || ''}`}>{type}</span>
                <span className="w-16 text-center text-[13px] font-bold text-surface-700">{total}</span>
                <span className="w-20 text-center">
                  <span className="text-[12px] font-black text-emerald-600">{pct}%</span>
                </span>
              </div>
            );
          })}
        </div>

        {/* ═══ RECENT MISSIONS ═══ */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h3 className="section-title">
              <span className="title-chip bg-gradient-to-b from-orange-500 to-rose-500" />
              Recent Missions
            </h3>
            <Layers className="w-4 h-4 text-surface-300" />
          </div>
          <div className="space-y-1">
            {isLoading ? (
              <p className="text-surface-400 text-[13px] text-center py-6">Loading…</p>
            ) : missions.length === 0 ? (
              <p className="text-surface-400 text-[13px] text-center py-6">No missions yet</p>
            ) : missions.slice(0, 5).map((m) => (
              <div
                key={m.mission_id}
                onClick={() => navigate(`/missions/${m.mission_id}`)}
                className="flex items-center gap-3 p-2.5 rounded-xl hover:bg-surface-50 cursor-pointer transition-colors row-hover"
              >
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center text-white text-[12px] font-black flex-shrink-0 shadow-md ${
                  m.status === 'COMPLETED' ? 'bg-gradient-to-br from-emerald-400 to-emerald-600' :
                  m.status === 'RUNNING' ? 'bg-gradient-to-br from-amber-400 to-orange-500' :
                  m.status === 'FAILED' ? 'bg-gradient-to-br from-rose-400 to-rose-600' :
                  'bg-gradient-to-br from-slate-300 to-slate-400'
                }`}>
                  {(m.objective || 'M')[0].toUpperCase()}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-[13px] font-bold text-surface-800 truncate">{m.objective}</p>
                  <p className="text-[11px] font-semibold text-surface-400 mt-0.5">
                    {m.completed_tasks}/{m.total_tasks} tasks · {m.risk_level}
                  </p>
                </div>
                <ArrowUpRight className="w-4 h-4 text-surface-300 flex-shrink-0" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
