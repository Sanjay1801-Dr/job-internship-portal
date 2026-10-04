import React from 'react';
import { useApiHealth } from '../hooks/useApiHealth';
import { Activity, CheckCircle, AlertCircle, RefreshCw } from 'lucide-react';

export default function HealthBadge() {
  const { health, loading, error, refetch } = useApiHealth();

  if (loading) {
    return (
      <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-slate-800/80 text-slate-400 border border-slate-700/50">
        <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-400" />
        <span>Connecting API...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div 
        onClick={refetch}
        title={`Error: ${error}. Click to retry.`}
        className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-rose-500/10 text-rose-300 border border-rose-500/30 cursor-pointer hover:bg-rose-500/20 transition-colors"
      >
        <AlertCircle className="w-3.5 h-3.5 text-rose-400" />
        <span>Backend Offline (Click to retry)</span>
      </div>
    );
  }

  return (
    <div 
      onClick={refetch}
      title={`FastAPI ${health?.version || '1.0.0'} (${health?.environment || 'dev'}) - Click to recheck`}
      className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium bg-emerald-500/10 text-emerald-300 border border-emerald-500/30 cursor-pointer hover:bg-emerald-500/20 transition-all shadow-sm shadow-emerald-500/5"
    >
      <span className="relative flex h-2 w-2">
        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
        <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
      </span>
      <span className="font-semibold">API Online</span>
      <span className="text-emerald-400/60 text-[10px]">v{health?.version || '1.0'}</span>
    </div>
  );
}
