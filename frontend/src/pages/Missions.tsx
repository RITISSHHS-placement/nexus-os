import { useState, useRef } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import { missions as missionsApi } from '../services/api';
import {
  Target, Plus, ArrowRight, Upload, X, FileText, Layers, Calendar,
  Sparkles, HelpCircle, Microscope, AlertTriangle, ChevronDown, Loader2,
} from 'lucide-react';

interface SuggestionPayload {
  generated_by: string;
  summary: {
    files_received: number;
    topics_detected: string[];
    key_entities: string[];
    extracted_chars: number;
    pdf_image_only: boolean;
    flags: { secrets: number; risks: number };
    per_file: { filename: string; kind: string; extracted_chars: number }[];
  };
  questions: { priority: string; question: string; why: string }[];
  analyses: { analysis: string; description: string; agents: string[]; eta: string }[];
  detected_secrets: { type: string; severity: string; recommendation: string }[];
  detected_risks: { type: string; severity: string }[];
}

const priorityStyles: Record<string, string> = {
  CRITICAL: 'bg-rose-100 text-rose-700 border-rose-200',
  HIGH: 'bg-amber-100 text-amber-700 border-amber-200',
  MEDIUM: 'bg-indigo-100 text-indigo-700 border-indigo-200',
  LOW: 'bg-slate-100 text-slate-600 border-slate-200',
};

export default function Missions() {
  const [objective, setObjective] = useState('');
  const [showCreate, setShowCreate] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [suggestions, setSuggestions] = useState<SuggestionPayload | null>(null);
  const [showQuestions, setShowQuestions] = useState(true);
  const [showAnalyses, setShowAnalyses] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  const { data, isLoading } = useQuery({ queryKey: ['missions'], queryFn: () => missionsApi.list() });

  const createMutation = useMutation({
    mutationFn: async (obj: string) => {
      const mission = await missionsApi.create(obj);
      if (selectedFiles.length > 0) await missionsApi.uploadFiles(mission.mission_id, selectedFiles);
      return mission;
    },
    onSuccess: (mission) => {
      setError(null);
      queryClient.invalidateQueries({ queryKey: ['missions'] });
      navigate(`/missions/${mission.mission_id}`);
    },
    onError: (e: any) => {
      const detail = e?.response?.data?.detail || e?.message || 'Unknown error';
      setError(`Failed to create mission: ${detail}`);
    },
  });

  // ── AI Suggestions mutation ──
  const suggestMutation = useMutation({
    mutationFn: () => missionsApi.suggest(selectedFiles, objective),
    onSuccess: (data: SuggestionPayload) => { setSuggestions(data); setError(null); },
    onError: (e: any) => setError(`Could not generate suggestions: ${e?.response?.data?.detail || e?.message}`),
  });

  const handleFiles = (files: FileList | File[]) => {
    setSelectedFiles(prev => [...prev, ...Array.from(files)]);
    setSuggestions(null); // stale once files change
  };
  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => { if (e.target.files) handleFiles(e.target.files); };
  const handleDrop = (e: React.DragEvent) => { e.preventDefault(); setIsDragging(false); if (e.dataTransfer.files.length > 0) handleFiles(e.dataTransfer.files); };
  const removeFile = (index: number) => { setSelectedFiles(selectedFiles.filter((_, i) => i !== index)); setSuggestions(null); };
  const resetForm = () => { setShowCreate(false); setSelectedFiles([]); setSuggestions(null); setError(null); setObjective(''); };
  const formatSize = (bytes: number) => bytes < 1024 ? `${bytes} B` : bytes < 1048576 ? `${(bytes / 1024).toFixed(1)} KB` : `${(bytes / 1048576).toFixed(1)} MB`;

  const missions = data?.missions || [];
  const statusColors: Record<string, string> = {
    COMPLETED: 'badge-success', RUNNING: 'badge-warning', FAILED: 'badge-danger',
    PLANNING: 'badge-info', DRAFT: 'badge-neutral', CANCELLED: 'badge-neutral',
    WAITING_APPROVAL: 'badge-warning', BLOCKED: 'badge-danger',
  };

  return (
    <div className="space-y-5 page-enter">
      <div className="flex items-end justify-between">
        <div>
          <h1 className="text-[24px] font-black text-gray-900">Missions</h1>
          <p className="text-surface-500 text-[13px] font-medium mt-0.5">Create, manage, and track engineering missions</p>
        </div>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary text-[13px] py-2 px-5 flex items-center gap-1.5">
          <Plus className="w-4 h-4" /> New Mission
        </button>
      </div>

      {showCreate && (
        <div className="card animate-slide-down space-y-4">
          <h3 className="text-[15px] font-black text-gray-900 flex items-center gap-2">
            <Target className="w-4 h-4 text-indigo-500" /> Create New Mission
          </h3>

          {/* Error banner */}
          {error && (
            <div className="flex items-start gap-2.5 p-3 rounded-xl bg-rose-50 border border-rose-200">
              <AlertTriangle className="w-4 h-4 text-rose-500 mt-0.5 flex-shrink-0" />
              <p className="text-[13px] font-semibold text-rose-700">{error}</p>
              <button onClick={() => setError(null)} className="ml-auto text-rose-400 hover:text-rose-600"><X className="w-4 h-4" /></button>
            </div>
          )}

          <textarea value={objective} onChange={e => { setObjective(e.target.value); setSuggestions(null); }} placeholder="Describe your engineering objective..." className="input h-24 text-[14px]" />

          <div
            onDragOver={e => { e.preventDefault(); setIsDragging(true); }}
            onDragLeave={() => setIsDragging(false)}
            onDrop={handleDrop}
            className={`drop-zone ${isDragging ? 'active' : ''}`}
          >
            <input ref={fileInputRef} type="file" multiple onChange={handleFileChange} className="hidden" />
            <Upload className={`w-7 h-7 mx-auto mb-2 ${isDragging ? 'text-indigo-500' : 'text-surface-300'}`} />
            <button onClick={() => fileInputRef.current?.click()} className="text-indigo-600 text-[13px] font-bold hover:text-indigo-700">Browse files</button>
            <p className="text-surface-400 text-[11px] mt-1">or drag and drop — PDFs, code, configs, docs</p>
          </div>

          {selectedFiles.length > 0 && (
            <div className="space-y-1.5">
              <p className="text-[11px] text-surface-500 font-bold uppercase tracking-wider">Attached ({selectedFiles.length})</p>
              <div className="max-h-40 overflow-y-auto space-y-1">
                {selectedFiles.map((file, i) => (
                  <div key={i} className="flex items-center gap-2.5 p-2 bg-surface-50 rounded-lg group">
                    <FileText className="w-3.5 h-3.5 text-indigo-500 flex-shrink-0" />
                    <span className="text-surface-800 text-[12px] font-semibold truncate flex-1">{file.name}</span>
                    <span className="text-surface-400 text-[10px]">{formatSize(file.size)}</span>
                    <button onClick={() => removeFile(i)} className="text-surface-300 hover:text-rose-500"><X className="w-3 h-3" /></button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* ═══ AI SUGGESTIONS PANEL ═══ */}
          {(selectedFiles.length > 0 || objective.trim().length > 10) && !suggestions && (
            <button
              onClick={() => suggestMutation.mutate()}
              disabled={suggestMutation.isPending}
              className="w-full py-3 rounded-xl font-bold text-[13px] text-white transition-all flex items-center justify-center gap-2 disabled:opacity-60"
              style={{ background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #d946ef 100%)', boxShadow: '0 4px 14px rgba(99, 102, 241, 0.35)' }}
            >
              {suggestMutation.isPending
                ? <><Loader2 className="w-4 h-4 animate-spin" /> Analyzing files…</>
                : <><Sparkles className="w-4 h-4" /> Get AI Suggestions</>}
            </button>
          )}

          {suggestMutation.isPending && (
            <div className="flex items-center gap-3 p-4 rounded-xl bg-indigo-50/60 border border-indigo-100">
              <Loader2 className="w-5 h-5 text-indigo-500 animate-spin" />
              <div>
                <p className="text-[13px] font-bold text-indigo-700">Reading your files…</p>
                <p className="text-[11px] text-indigo-400 font-medium">Extracting text, detecting topics, scanning for secrets & risks</p>
              </div>
            </div>
          )}

          {suggestions && (
            <div className="space-y-4 animate-slide-up">
              {/* Understanding summary */}
              <div className="p-4 rounded-xl bg-gradient-to-br from-indigo-50 via-violet-50 to-fuchsia-50 border border-indigo-100">
                <p className="text-[12px] font-black uppercase tracking-wider text-indigo-500 mb-2 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5" /> What the AI understood
                  <span className="ml-auto normal-case font-semibold text-[10px] bg-white/70 px-2 py-0.5 rounded-full border border-indigo-100">
                    {suggestions.generated_by === 'llm' ? 'LLM-generated' : 'Heuristic engine'}
                  </span>
                </p>
                <div className="flex flex-wrap gap-1.5 mb-2.5">
                  {suggestions.summary.topics_detected.length > 0 ? suggestions.summary.topics_detected.map(t => (
                    <span key={t} className="text-[11px] font-bold px-2.5 py-1 rounded-full bg-white text-indigo-700 border border-indigo-200">{t}</span>
                  )) : <span className="text-[12px] text-indigo-400 font-medium">No strong topics detected — add more content files</span>}
                </div>
                {suggestions.summary.key_entities.length > 0 && (
                  <p className="text-[12px] text-surface-600 font-medium">
                    <span className="font-bold text-surface-700">Key terms:</span> {suggestions.summary.key_entities.slice(0, 8).join(' · ')}
                  </p>
                )}
                <p className="text-[11px] text-surface-500 font-medium mt-1.5">
                  {suggestions.summary.files_received} file(s) · {suggestions.summary.extracted_chars.toLocaleString()} characters extracted
                  {suggestions.summary.pdf_image_only && ' · ⚠️ some PDFs appear to be image-only (no extractable text)'}
                </p>
              </div>

              {/* Critical warnings */}
              {suggestions.detected_secrets.length > 0 && (
                <div className="p-4 rounded-xl bg-rose-50 border border-rose-200">
                  <p className="text-[12px] font-black uppercase tracking-wider text-rose-600 mb-2 flex items-center gap-1.5">
                    <AlertTriangle className="w-3.5 h-3.5" /> Potential secrets detected — {suggestions.detected_secrets.length}
                  </p>
                  {suggestions.detected_secrets.slice(0, 3).map((s, i) => (
                    <p key={i} className="text-[12px] font-semibold text-rose-700">
                      <span className="badge badge-danger mr-2">{s.severity}</span>{s.type} — {s.recommendation}
                    </p>
                  ))}
                </div>
              )}

              {/* Questions */}
              <div className="border border-surface-200 rounded-xl overflow-hidden">
                <button onClick={() => setShowQuestions(!showQuestions)} className="w-full flex items-center gap-2 px-4 py-3 bg-surface-50 hover:bg-surface-100 transition-colors">
                  <HelpCircle className="w-4 h-4 text-amber-500" />
                  <span className="text-[13px] font-black text-gray-800">Questions to Raise</span>
                  <span className="text-[11px] font-bold text-surface-400">({suggestions.questions.length})</span>
                  <ChevronDown className={`w-4 h-4 ml-auto text-surface-400 transition-transform ${showQuestions ? 'rotate-180' : ''}`} />
                </button>
                {showQuestions && (
                  <div className="divide-y divide-surface-100">
                    {suggestions.questions.map((q, i) => (
                      <div key={i} className="px-4 py-3 hover:bg-surface-50/60">
                        <div className="flex items-start gap-2.5">
                          <span className={`text-[9px] font-black px-2 py-0.5 rounded-full border flex-shrink-0 mt-0.5 ${priorityStyles[q.priority] || priorityStyles.MEDIUM}`}>
                            {q.priority}
                          </span>
                          <div>
                            <p className="text-[13px] font-semibold text-gray-800">{q.question}</p>
                            {q.why && <p className="text-[11px] text-surface-400 font-medium mt-0.5">💡 {q.why}</p>}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {/* Possible analyses */}
              <div className="border border-surface-200 rounded-xl overflow-hidden">
                <button onClick={() => setShowAnalyses(!showAnalyses)} className="w-full flex items-center gap-2 px-4 py-3 bg-surface-50 hover:bg-surface-100 transition-colors">
                  <Microscope className="w-4 h-4 text-emerald-500" />
                  <span className="text-[13px] font-black text-gray-800">Possible Analyses</span>
                  <span className="text-[11px] font-bold text-surface-400">({suggestions.analyses.length})</span>
                  <ChevronDown className={`w-4 h-4 ml-auto text-surface-400 transition-transform ${showAnalyses ? 'rotate-180' : ''}`} />
                </button>
                {showAnalyses && (
                  <div className="divide-y divide-surface-100">
                    {suggestions.analyses.map((a, i) => (
                      <div key={i} className="px-4 py-3 hover:bg-surface-50/60">
                        <div className="flex items-start gap-3">
                          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-emerald-400 to-teal-500 flex items-center justify-center text-white text-[10px] font-black flex-shrink-0">
                            {i + 1}
                          </div>
                          <div className="flex-1">
                            <div className="flex items-center gap-2 flex-wrap">
                              <p className="text-[13px] font-bold text-gray-800">{a.analysis}</p>
                              <span className="text-[10px] font-bold text-surface-400 bg-surface-100 px-2 py-0.5 rounded-full">{a.eta}</span>
                            </div>
                            <p className="text-[12px] text-surface-500 font-medium mt-0.5">{a.description}</p>
                            <div className="flex gap-1.5 mt-1.5 flex-wrap">
                              {a.agents.map(ag => (
                                <span key={ag} className="text-[10px] font-bold px-2 py-0.5 rounded-md bg-violet-100 text-violet-700">{ag}</span>
                              ))}
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          <div className="flex gap-3 pt-1">
            <button onClick={() => createMutation.mutate(objective)} disabled={!objective.trim() || createMutation.isPending} className="btn-primary text-[13px] disabled:opacity-40">
              {createMutation.isPending ? 'Creating...' : 'Create Mission'}
            </button>
            <button onClick={resetForm} className="btn-ghost text-[13px]">Cancel</button>
          </div>
        </div>
      )}

      <div className="space-y-2.5">
        {isLoading ? (
          <div className="card text-center py-10"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-3" /><p className="text-surface-400 text-[13px]">Loading...</p></div>
        ) : missions.length === 0 ? (
          <div className="card text-center py-14">
            <Target className="w-10 h-10 text-surface-300 mx-auto mb-3" />
            <p className="text-surface-600 font-medium">No missions yet</p>
            <p className="text-surface-400 text-[13px] mt-1 mb-4">Create your first mission to begin</p>
            <button onClick={() => setShowCreate(true)} className="btn-primary text-[13px]"><Plus className="w-4 h-4 inline mr-1" />Create First Mission</button>
          </div>
        ) : (
          missions.map((m, i) => (
            <div key={m.mission_id} onClick={() => navigate(`/missions/${m.mission_id}`)}
              className={`card flex items-center gap-4 cursor-pointer hover:shadow-card-hover animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
              <div className={`w-10 h-10 rounded-xl flex items-center justify-center flex-shrink-0 ${
                m.status === 'COMPLETED' ? 'bg-emerald-50 text-emerald-600' : m.status === 'RUNNING' ? 'bg-amber-50 text-amber-600' : m.status === 'FAILED' ? 'bg-rose-50 text-rose-600' : 'bg-surface-50 text-surface-400'
              }`}>
                <Target className="w-5 h-5" />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-gray-900 font-bold text-[14px] truncate">{m.objective}</p>
                <div className="flex items-center gap-3 mt-1 text-[11px] text-surface-400 font-semibold">
                  <span className="flex items-center gap-1"><Layers className="w-3 h-3" />{m.total_tasks} tasks</span>
                  <span>{m.risk_level}</span>
                  <span className="flex items-center gap-1"><Calendar className="w-3 h-3" />{new Date(m.created_at).toLocaleDateString()}</span>
                </div>
              </div>
              <span className={`badge ${statusColors[m.status] || 'badge-neutral'}`}>{m.status}</span>
              <ArrowRight className="w-4 h-4 text-surface-300 flex-shrink-0" />
            </div>
          ))
        )}
      </div>
    </div>
  );
}
