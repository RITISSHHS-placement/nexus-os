import { useParams, Link } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { missions as missionsApi } from '../services/api';
import { ArrowLeft, AlertTriangle, CheckCircle, Bot, ChevronDown, ChevronRight, FileCode, Globe, Hash, Layers, Sparkles } from 'lucide-react';
import { useState } from 'react';

interface Finding { line_number: number; line_content: string; category: string; type: string; severity: string; confidence: string; evidence: string; recommendation: string; }
interface FileAnalysis { file_path: string; filename: string; language: string; file_size: number; line_count: number; findings: Finding[]; code_metrics: Record<string, number>; functions: { name: string; line: number }[]; classes: { name: string; line: number; methods: number }[]; imports: string[]; summary: string; }
interface AnalysisReport { analysis_id: string; timestamp: string; summary: string; total_files: number; total_lines: number; total_findings: number; language_stats: Record<string, number>; severity_stats: Record<string, number>; files: FileAnalysis[]; all_findings: Finding[]; agents_used: { agent: string; status: string; findings: number; note?: string }[]; }

const sevCfg: Record<string, { bg: string; text: string; border: string }> = {
  CRITICAL: { bg: 'bg-rose-50', text: 'text-rose-600', border: 'border-rose-200' },
  HIGH: { bg: 'bg-orange-50', text: 'text-orange-600', border: 'border-orange-200' },
  MEDIUM: { bg: 'bg-amber-50', text: 'text-amber-600', border: 'border-amber-200' },
  LOW: { bg: 'bg-blue-50', text: 'text-blue-600', border: 'border-blue-200' },
  INFO: { bg: 'bg-surface-50', text: 'text-surface-500', border: 'border-surface-200' },
};

function FileCard({ file, index }: { file: FileAnalysis; index: number }) {
  const [expanded, setExpanded] = useState(false);
  const counts = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW'].reduce((a, s) => { a[s] = file.findings.filter(f => f.severity === s).length; return a; }, {} as Record<string, number>);

  return (
    <div className={`rounded-xl border border-surface-200 overflow-hidden bg-white animate-slide-up stagger-${Math.min(index + 1, 6)} opacity-0 [animation-fill-mode:forwards] ${counts.CRITICAL > 0 ? 'border-rose-200' : ''}`}>
      <button onClick={() => setExpanded(!expanded)} className="w-full p-4 flex items-center gap-3 hover:bg-surface-50 transition-colors text-left">
        {expanded ? <ChevronDown className="w-4 h-4 text-surface-400 flex-shrink-0" /> : <ChevronRight className="w-4 h-4 text-surface-400 flex-shrink-0" />}
        <div className="w-9 h-9 rounded-lg bg-brand-50 flex items-center justify-center flex-shrink-0"><FileCode className="w-4 h-4 text-brand-600" /></div>
        <div className="flex-1 min-w-0"><p className="text-surface-800 font-semibold text-[13px]">{file.filename}</p><p className="text-surface-400 text-[10px]">{file.language} · {file.line_count} lines · {file.file_size} bytes</p></div>
        <div className="flex items-center gap-1.5 flex-shrink-0">
          {counts.CRITICAL > 0 && <span className="badge badge-danger text-[8px]">{counts.CRITICAL} CRIT</span>}
          {counts.HIGH > 0 && <span className="badge badge-warning text-[8px]">{counts.HIGH} HIGH</span>}
          {counts.MEDIUM > 0 && <span className="text-[8px] bg-amber-50 text-amber-600 px-1.5 py-0.5 rounded-full">{counts.MEDIUM} MED</span>}
          {file.findings.length === 0 && <span className="badge badge-success text-[8px]">✓ CLEAN</span>}
        </div>
      </button>
      {expanded && (
        <div className="border-t border-surface-100 p-4 space-y-4 bg-surface-50/50">
          {/* Metrics */}
          <div className="grid grid-cols-4 md:grid-cols-8 gap-2">
            {Object.entries(file.code_metrics).map(([k, v]) => (
              <div key={k} className="text-center p-2 bg-white rounded-lg border border-surface-100"><p className="text-surface-800 font-bold text-[13px]">{String(v)}</p><p className="text-surface-400 text-[8px] uppercase tracking-wider">{k.replace(/_/g, ' ')}</p></div>
            ))}
          </div>
          {/* Functions */}
          {file.functions.length > 0 && <div><p className="text-[10px] text-surface-400 uppercase tracking-wider font-semibold mb-1.5">Functions ({file.functions.length})</p><div className="flex flex-wrap gap-1">{file.functions.map((fn, i) => <span key={i} className="bg-violet-50 text-violet-600 text-[10px] px-2 py-0.5 rounded-md font-mono">{fn.name}() <span className="text-surface-400">L{fn.line}</span></span>)}</div></div>}
          {/* Classes */}
          {file.classes.length > 0 && <div><p className="text-[10px] text-surface-400 uppercase tracking-wider font-semibold mb-1.5">Classes ({file.classes.length})</p><div className="flex flex-wrap gap-1">{file.classes.map((c, i) => <span key={i} className="bg-cyan-50 text-cyan-600 text-[10px] px-2 py-0.5 rounded-md font-mono">{c.name} ({c.methods} methods)</span>)}</div></div>}
          {/* Findings */}
          {file.findings.length > 0 && (
            <div><p className="text-[10px] text-surface-400 uppercase tracking-wider font-semibold mb-2">Findings ({file.findings.length})</p>
              <div className="space-y-1.5">{file.findings.map((f, i) => {
                const s = sevCfg[f.severity] || sevCfg.INFO;
                return (
                  <div key={i} className={`rounded-lg border ${s.border} ${s.bg} p-3`}>
                    <div className="flex items-start gap-3">
                      <div className="w-10 text-center flex-shrink-0"><span className="text-[10px] text-surface-400 font-mono">L{f.line_number}</span></div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1"><span className={`font-semibold text-[11px] ${s.text}`}>{f.type}</span><span className="text-[8px] text-surface-400 uppercase bg-white/60 px-1.5 py-0.5 rounded">{f.category}</span></div>
                        {f.line_content && <div className="bg-white rounded-md px-2.5 py-1.5 font-mono text-[11px] mb-1 border border-surface-100"><span className="text-surface-300 mr-2 select-none">{f.line_number}</span><span className="text-surface-700">{f.line_content}</span></div>}
                        {f.recommendation && <p className="text-surface-500 text-[10px] mt-1 flex items-center gap-1"><Sparkles className="w-3 h-3 text-brand-400" />{f.recommendation}</p>}
                      </div>
                      <span className={`text-[8px] px-1.5 py-0.5 rounded-full font-bold uppercase ${s.bg} ${s.text} flex-shrink-0`}>{f.severity}</span>
                    </div>
                  </div>
                );
              })}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export default function AnalysisReport() {
  const { id } = useParams();
  const { data: analysis, isLoading, error } = useQuery({ queryKey: ['analysis', id], queryFn: () => missionsApi.analysis(id!), enabled: !!id });
  const { data: mission } = useQuery({ queryKey: ['mission', id], queryFn: () => missionsApi.get(id!), enabled: !!id });

  if (isLoading) return <div className="flex items-center justify-center py-20"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin" /></div>;
  if (error || !analysis) return (
    <div className="text-center py-20 page-enter">
      <AlertTriangle className="w-10 h-10 text-amber-400 mx-auto mb-3" /><p className="text-surface-600 font-medium">No analysis report available</p><p className="text-surface-400 text-[12px] mt-1 mb-4">Upload files and start the mission</p>
      <Link to={`/missions/${id}`} className="btn-primary text-[13px] inline-flex items-center gap-1.5"><ArrowLeft className="w-4 h-4" /> Back to Mission</Link>
    </div>
  );

  const report = analysis as AnalysisReport;

  return (
    <div className="space-y-5 page-enter">
      <div>
        <Link to={`/missions/${id}`} className="text-surface-400 hover:text-brand-600 text-[12px] flex items-center gap-1 mb-2 transition-colors"><ArrowLeft className="w-3 h-3" /> Back to Mission</Link>
        <h1 className="text-[24px] font-bold text-surface-900">Analysis Report</h1>
        <p className="text-surface-400 text-[13px] mt-0.5">{report.summary}</p>
      </div>

      {/* Severity Overview */}
      <div className="grid grid-cols-5 gap-3">
        {['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO'].map(sev => {
          const c = sevCfg[sev]; const count = report.severity_stats[sev] || 0;
          return (
            <div key={sev} className={`stat-card text-center ${count > 0 ? c.border + ' border' : ''}`}>
              <p className={`text-[20px] font-bold ${count > 0 ? c.text : 'text-surface-300'}`}>{count}</p>
              <p className="text-[9px] text-surface-400 uppercase tracking-wider mt-0.5">{sev}</p>
            </div>
          );
        })}
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[
          { l: 'Files Analyzed', v: report.total_files, ic: Layers },
          { l: 'Lines of Code', v: report.total_lines.toLocaleString(), ic: Hash },
          { l: 'Total Findings', v: report.total_findings, ic: AlertTriangle },
          { l: 'Languages', v: Object.keys(report.language_stats).length, ic: Globe },
        ].map(s => (
          <div key={s.l} className="card text-center"><s.ic className="w-4 h-4 text-surface-300 mx-auto mb-2" /><p className="text-[20px] font-bold text-surface-800">{s.v}</p><p className="text-[10px] text-surface-400">{s.l}</p></div>
        ))}
      </div>

      {/* Languages */}
      <div className="card">
        <h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider mb-3">Languages</h3>
        <div className="flex flex-wrap gap-2">{Object.entries(report.language_stats).map(([l, c]) => <span key={l} className="bg-brand-50 text-brand-600 border border-brand-100 px-3 py-1 rounded-full text-[11px] font-medium">{l} ({c})</span>)}</div>
      </div>

      {/* Agent Execution */}
      <div className="card">
        <div className="flex items-center gap-2 mb-3"><Bot className="w-4 h-4 text-surface-400" /><h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider">Agent Execution</h3></div>
        <div className="space-y-1.5">{report.agents_used.map((a, i) => (
          <div key={i} className="flex items-center justify-between p-3 bg-surface-50 rounded-lg">
            <div className="flex items-center gap-2.5"><CheckCircle className="w-4 h-4 text-emerald-500" /><span className="text-surface-800 text-[12px] font-semibold">{a.agent}</span></div>
            <div className="flex items-center gap-2">
              {a.note && <span className="text-surface-400 text-[10px]">{a.note}</span>}
              {a.findings > 0 && <span className="badge badge-warning text-[9px]">{a.findings} findings</span>}
              <span className="badge badge-success text-[9px]">✓ {a.status}</span>
            </div>
          </div>
        ))}</div>
      </div>

      {/* Per-File */}
      <div>
        <h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider mb-3">Per-File Analysis ({report.files.length} files)</h3>
        <div className="space-y-2.5">{report.files.map((f, i) => <FileCard key={i} file={f} index={i} />)}</div>
      </div>
    </div>
  );
}
