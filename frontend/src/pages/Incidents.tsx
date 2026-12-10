import { useQuery } from '@tanstack/react-query';
import { incidents as incidentsApi } from '../services/api';
import { AlertTriangle, Clock, ChevronDown, ChevronRight } from 'lucide-react';
import { useState } from 'react';

const sevColors: Record<string, string> = {
  CRITICAL: 'badge-danger', HIGH: 'badge-danger', MEDIUM: 'badge-warning', LOW: 'badge-info', INFO: 'badge-neutral',
};

export default function Incidents() {
  const { data, isLoading } = useQuery({ queryKey: ['incidents'], queryFn: () => incidentsApi.list() });
  const incidents = data || [];
  const [expanded, setExpanded] = useState<string | null>(null);

  return (
    <div className="space-y-5 page-enter">
      <div><h1 className="text-[24px] font-bold text-surface-900">Incidents</h1><p className="text-surface-400 text-[13px] mt-0.5">Incident detection, root cause analysis, and remediation</p></div>
      <div className="card">
        {isLoading ? <div className="text-center py-10"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-3" /></div>
        : incidents.length === 0 ? <div className="text-center py-14"><AlertTriangle className="w-10 h-10 text-surface-300 mx-auto mb-3" /><p className="text-surface-600 font-medium">No incidents detected</p><p className="text-surface-400 text-[12px] mt-1">System operating normally</p></div>
        : <div className="space-y-2">{incidents.map((inc) => (
          <div key={inc.incident_id} className="rounded-xl border border-surface-100 overflow-hidden">
            <button onClick={() => setExpanded(expanded === inc.incident_id ? null : inc.incident_id)} className="w-full p-3.5 flex items-center gap-3 hover:bg-surface-50 transition-colors text-left">
              {expanded === inc.incident_id ? <ChevronDown className="w-4 h-4 text-surface-400 flex-shrink-0" /> : <ChevronRight className="w-4 h-4 text-surface-400 flex-shrink-0" />}
              <div className="flex-1 min-w-0"><p className="text-surface-800 font-semibold text-[13px]">{inc.title}</p>{inc.description && <p className="text-surface-400 text-[11px] mt-0.5 line-clamp-1">{inc.description}</p>}</div>
              <div className="flex items-center gap-2 flex-shrink-0"><span className={`badge text-[9px] ${sevColors[inc.severity] || 'badge-neutral'}`}>{inc.severity}</span><span className="badge badge-neutral text-[9px]">{inc.status}</span></div>
            </button>
            {expanded === inc.incident_id && (
              <div className="px-4 pb-4 pt-1 space-y-2.5 border-t border-surface-100 animate-slide-down">
                {inc.root_cause_analysis && <div className="p-3 bg-surface-50 rounded-xl"><p className="text-[9px] text-surface-400 uppercase tracking-wider font-semibold mb-1">Root Cause</p><p className="text-surface-600 text-[12px]">{inc.root_cause_analysis}</p></div>}
                {inc.remediation && <div className="p-3 bg-emerald-50 rounded-xl border border-emerald-100"><p className="text-[9px] text-emerald-600 uppercase tracking-wider font-semibold mb-1">Remediation</p><p className="text-surface-600 text-[12px]">{inc.remediation}</p></div>}
                <div className="flex items-center gap-3 text-[10px] text-surface-400"><span className="flex items-center gap-1"><Clock className="w-3 h-3" />{new Date(inc.detected_at).toLocaleString()}</span></div>
              </div>
            )}
          </div>
        ))}</div>}
      </div>
    </div>
  );
}
