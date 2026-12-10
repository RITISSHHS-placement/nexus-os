import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { repositories as reposApi } from '../services/api';
import { GitBranch, Plus, FolderOpen, Link, ExternalLink, CheckCircle } from 'lucide-react';

export default function Repositories() {
  const [showConnect, setShowConnect] = useState(false);
  const [name, setName] = useState('');
  const [url, setUrl] = useState('');
  const queryClient = useQueryClient();
  const { data, isLoading } = useQuery({ queryKey: ['repos'], queryFn: () => reposApi.list() });
  const connectMutation = useMutation({ mutationFn: () => reposApi.connect({ name, url }), onSuccess: () => { queryClient.invalidateQueries({ queryKey: ['repos'] }); setShowConnect(false); setName(''); setUrl(''); } });
  const repos = data?.repositories || [];

  return (
    <div className="space-y-5 page-enter">
      <div className="flex items-end justify-between">
        <div><h1 className="text-[24px] font-bold text-surface-900">Repositories</h1><p className="text-surface-400 text-[13px] mt-0.5">Connect and manage project repositories</p></div>
        <button onClick={() => setShowConnect(!showConnect)} className="btn-primary text-[13px] py-2 px-5 flex items-center gap-1.5"><Plus className="w-4 h-4" /> Connect</button>
      </div>
      {showConnect && (
        <div className="card animate-slide-down space-y-3">
          <h3 className="text-[14px] font-bold text-surface-800">Connect Repository</h3>
          <input value={name} onChange={e => setName(e.target.value)} placeholder="Repository name" className="input" />
          <input value={url} onChange={e => setUrl(e.target.value)} placeholder="Repository URL" className="input" />
          <div className="flex gap-3">
            <button onClick={() => connectMutation.mutate()} disabled={!name || !url || connectMutation.isPending} className="btn-primary text-[13px] disabled:opacity-40">Connect</button>
            <button onClick={() => setShowConnect(false)} className="btn-ghost text-[13px]">Cancel</button>
          </div>
        </div>
      )}
      <div className="space-y-2.5">
        {isLoading ? <div className="card text-center py-10"><div className="w-7 h-7 border-2 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto mb-3" /></div>
        : repos.length === 0 ? <div className="card text-center py-14"><FolderOpen className="w-10 h-10 text-surface-300 mx-auto mb-3" /><p className="text-surface-600 font-medium">No repositories connected</p></div>
        : repos.map((repo, i) => (
          <div key={repo.repository_id} className={`card flex items-center gap-4 animate-slide-up stagger-${Math.min(i + 1, 6)} opacity-0 [animation-fill-mode:forwards]`}>
            <div className="w-10 h-10 rounded-xl bg-brand-50 flex items-center justify-center"><GitBranch className="w-5 h-5 text-brand-600" /></div>
            <div className="flex-1 min-w-0"><p className="text-surface-800 font-semibold text-[14px]">{repo.name}</p><p className="text-surface-400 text-[11px] truncate mt-0.5">{repo.url} · {repo.branch}</p></div>
            {repo.indexed && <span className="badge badge-success text-[10px]"><CheckCircle className="w-3 h-3 mr-1" /> Indexed</span>}
            <ExternalLink className="w-4 h-4 text-surface-300 hover:text-brand-500 cursor-pointer" />
          </div>
        ))}
      </div>
    </div>
  );
}
