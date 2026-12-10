import { useEffect, useRef, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { missions as missionsApi } from '../services/api';
import { Play, XCircle, CheckCircle, Clock, Upload, FileText, X, BarChart3, ArrowLeft, UploadCloud, Sparkles } from 'lucide-react';

export default function MissionDetail() {
  const { id } = useParams();
  const queryClient = useQueryClient();
  const wsRef = useRef<WebSocket | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
  const [isDragging, setIsDragging] = useState(false);

  const { data: mission, isLoading } = useQuery({ queryKey: ['mission', id], queryFn: () => missionsApi.get(id!), enabled: !!id, refetchInterval: 5000 });
  const { data: tasks } = useQuery({ queryKey: ['tasks', id], queryFn: () => missionsApi.tasks(id!), enabled: !!id, refetchInterval: 5000 });
  const { data: uploadedFiles } = useQuery({ queryKey: ['mission-files', id], queryFn: () => missionsApi.listFiles(id!), enabled: !!id });

  const startMutation = useMutation({ mutationFn: () => missionsApi.start(id!), onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mission', id] }) });
  const cancelMutation = useMutation({ mutationFn: () => missionsApi.cancel(id!), onSuccess: () => queryClient.invalidateQueries({ queryKey: ['mission', id] }) });
  const uploadMutation = useMutation({ mutationFn: (files: File[]) => missionsApi.uploadFiles(id!, files), onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['mission-files', id] }); setSelectedFiles([]); } });

  useEffect(() => {
    if (!id) return;
    const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${proto}//${window.location.host}/ws/missions/${id}`);
    ws.onmessage = () => { queryClient.invalidateQueries({ queryKey: ['mission', id] }); queryClient.invalidateQueries({ queryKey: ['tasks', id] }); };
    ws.onerror = () => {};
    wsRef.current = ws;
    return () => ws.close();
  }, [id, queryClient]);

  const handleFiles = (files: FileList | File[]) => setSelectedFiles(prev => [...prev, ...Array.from(files)]);
  const handleDrop = (e: React.DragEvent) => { e.preventDefault(); setIsDragging(false); if (e.dataTransfer.files.length > 0) handleFiles(e.dataTransfer.files); };
  const formatSize = (bytes: number) => bytes < 1024 ? `${bytes} B` : bytes < 1048576 ? `${(bytes / 1024).toFixed(1)} KB` : `${(bytes / 1048576).toFixed(1)} MB`;

  if (isLoading || !mission) return <div className="flex items-center justify-center py-20"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin" /></div>;

  const statusColors: Record<string, string> = {
    COMPLETED: 'badge-success', RUNNING: 'badge-warning', FAILED: 'badge-danger',
    PLANNING: 'badge-info', DRAFT: 'badge-neutral', CANCELLED: 'badge-neutral', WAITING_APPROVAL: 'badge-warning', BLOCKED: 'badge-danger',
  };

  return (
    <div className="space-y-5 page-enter">
      <div>
        <Link to="/missions" className="text-surface-400 hover:text-brand-600 text-[12px] flex items-center gap-1 mb-2 transition-colors"><ArrowLeft className="w-3 h-3" /> Back to Missions</Link>
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1">
            <h1 className="text-[22px] font-bold text-surface-900 leading-snug">{mission.objective}</h1>
            <div className="flex items-center gap-3 mt-2">
              <span className={`badge ${statusColors[mission.status] || 'badge-neutral'}`}>{mission.status}</span>
              <span className="text-[12px] text-surface-400">Risk: <span className="font-semibold text-surface-600">{mission.risk_level}</span></span>
              <span className="text-[12px] text-surface-400">{mission.completed_tasks}/{mission.total_tasks} tasks</span>
            </div>
          </div>
          <div className="flex gap-2 flex-shrink-0">
            {mission.status === 'DRAFT' && <button onClick={() => startMutation.mutate()} className="btn-success text-[13px] flex items-center gap-1.5" disabled={startMutation.isPending}><Play className="w-4 h-4" /> Start</button>}
            {['PLANNING', 'RUNNING'].includes(mission.status) && <button onClick={() => cancelMutation.mutate()} className="btn-danger text-[13px] flex items-center gap-1.5"><XCircle className="w-4 h-4" /> Cancel</button>}
          </div>
        </div>
      </div>

      {/* Timeline */}
      <div className="card">
        <h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider mb-4">Task Timeline</h3>
        {tasks && tasks.length > 0 ? (
          <div className="relative pl-6">
            <div className="absolute left-[7px] top-2 bottom-2 w-px bg-surface-200" />
            <div className="space-y-3">
              {tasks.map((task, i) => (
                <div key={task.task_id} className={`relative flex items-start gap-3 animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
                  <div className={`absolute -left-6 top-1.5 w-3 h-3 rounded-full border-2 border-white ${
                    task.status === 'COMPLETED' ? 'bg-emerald-500' : task.status === 'RUNNING' ? 'bg-amber-500' : task.status === 'FAILED' ? 'bg-rose-500' : 'bg-surface-300'
                  }`} style={{ boxShadow: task.status === 'RUNNING' ? '0 0 0 3px rgba(245, 158, 11, 0.2)' : undefined }} />
                  <div className="flex-1 min-w-0 p-3 bg-surface-50 rounded-xl">
                    <div className="flex items-center gap-2">
                      <p className="text-surface-800 text-[13px] font-semibold">{task.name}</p>
                      <span className="text-[10px] text-surface-400">#{task.sequence_order}</span>
                    </div>
                    {task.description && <p className="text-surface-400 text-[11px] mt-0.5">{task.description}</p>}
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    {task.assigned_agent_type && <span className="badge badge-info text-[9px]">{task.assigned_agent_type}</span>}
                    <span className={`badge text-[9px] ${task.status === 'COMPLETED' ? 'badge-success' : task.status === 'RUNNING' ? 'badge-warning' : task.status === 'FAILED' ? 'badge-danger' : 'badge-neutral'}`}>{task.status}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ) : <p className="text-surface-400 text-[13px] text-center py-8">Start the mission to generate tasks</p>}
      </div>

      {/* Files */}
      <div className="card">
        <h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider mb-4">Attached Files</h3>
        <div onDragOver={e => { e.preventDefault(); setIsDragging(true); }} onDragLeave={() => setIsDragging(false)} onDrop={handleDrop} className={`drop-zone mb-3 ${isDragging ? 'active' : ''}`}>
          <input ref={fileInputRef} type="file" multiple onChange={e => { if (e.target.files) handleFiles(e.target.files); }} className="hidden" />
          <UploadCloud className={`w-7 h-7 mx-auto mb-2 ${isDragging ? 'text-brand-500' : 'text-surface-300'}`} />
          <button onClick={() => fileInputRef.current?.click()} className="text-brand-600 text-[13px] font-semibold">Browse files</button>
          <p className="text-surface-400 text-[11px] mt-1">or drag and drop</p>
        </div>
        {selectedFiles.length > 0 && (
          <div className="space-y-1.5 mb-3">
            <div className="flex items-center justify-between"><p className="text-[11px] text-surface-400 font-semibold uppercase tracking-wider">Pending ({selectedFiles.length})</p>
              <button onClick={() => uploadMutation.mutate(selectedFiles)} disabled={uploadMutation.isPending} className="btn-primary text-[10px] py-1 px-3">{uploadMutation.isPending ? 'Uploading...' : 'Upload'}</button>
            </div>
            {selectedFiles.map((f, i) => (
              <div key={i} className="flex items-center gap-2.5 p-2 bg-surface-50 rounded-lg group">
                <FileText className="w-3.5 h-3.5 text-brand-500 flex-shrink-0" />
                <span className="text-surface-700 text-[12px] truncate flex-1">{f.name}</span>
                <span className="text-surface-400 text-[10px]">{formatSize(f.size)}</span>
                <button onClick={() => setSelectedFiles(selectedFiles.filter((_, j) => j !== i))} className="text-surface-300 hover:text-rose-500 opacity-0 group-hover:opacity-100"><X className="w-3 h-3" /></button>
              </div>
            ))}
          </div>
        )}
        {uploadedFiles && uploadedFiles.length > 0 ? (
          <div className="space-y-1.5">
            {uploadedFiles.map((f: any, i: number) => (
              <div key={i} className="flex items-center gap-2.5 p-2 bg-surface-50 rounded-lg">
                <FileText className="w-3.5 h-3.5 text-emerald-500 flex-shrink-0" />
                <span className="text-surface-700 text-[12px] truncate flex-1">{f.filename}</span>
                <span className="text-surface-400 text-[10px]">{formatSize(f.size)}</span>
                <span className="text-emerald-600 text-[10px]"><CheckCircle className="w-3 h-3 inline mr-0.5" />Uploaded</span>
              </div>
            ))}
          </div>
        ) : selectedFiles.length === 0 && <p className="text-surface-300 text-center py-3 text-[12px]">No files attached</p>}
      </div>

      {/* Analysis Link */}
      {mission.status === 'COMPLETED' && (
        <Link to={`/missions/${id}/analysis`} className="card flex items-center gap-4 hover:shadow-card-hover transition-all group">
          <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center"><BarChart3 className="w-5 h-5 text-white" /></div>
          <div className="flex-1"><p className="text-surface-800 font-semibold text-[14px]">View Full Analysis Report</p><p className="text-surface-400 text-[11px]">Line-by-line security scan, code quality, agent execution</p></div>
          <ArrowLeft className="w-4 h-4 text-surface-300 rotate-180 group-hover:text-brand-500 transition-colors" />
        </Link>
      )}

      {mission.final_report && (
        <div className="card">
          <div className="flex items-center gap-2 mb-3"><Sparkles className="w-4 h-4 text-brand-500" /><h3 className="text-[12px] font-bold text-surface-500 uppercase tracking-wider">Mission Summary</h3></div>
          <p className="text-surface-600 text-[13px] whitespace-pre-wrap leading-relaxed bg-surface-50 rounded-xl p-4">{mission.final_report}</p>
        </div>
      )}
    </div>
  );
}
