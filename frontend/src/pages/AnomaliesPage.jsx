import React, { useState, useEffect } from 'react';
import { AlertTriangle, Filter, CheckCircle, XCircle } from 'lucide-react';
import { anomaliesAPI } from '../services/api.js';

const severityStyles = {
  warning: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
  critical: 'bg-red-500/10 text-red-400 border-red-500/20',
  info: 'bg-blue-500/10 text-blue-400 border-blue-500/20'
};

const typeIcons = {
  spike: '📈', drop: '📉', drift: '🔄', latency: '⏱️',
  missing_data: '❓', duplicate: '♻️', schema_change: '🔧'
};

export default function AnomaliesPage() {
  const [anomalies, setAnomalies] = useState([]);
  const [filter, setFilter] = useState('all');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const params = {};
    if (filter === 'unresolved') params.resolved = false;
    if (filter === 'resolved') params.resolved = true;
    anomaliesAPI.list(params).then(res => { setAnomalies(res.data); setLoading(false); }).catch(() => setLoading(false));
  }, [filter]);

  if (loading) return <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Anomaly Detection</h1>
          <p className="text-slate-500 text-sm mt-1.5">ML-detected anomalies across all pipelines</p>
        </div>
        <div className="flex items-center gap-2">
          {['all', 'unresolved', 'resolved'].map(f => (
            <button key={f} onClick={() => setFilter(f)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all ${filter === f ? 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30' : 'text-slate-500 hover:text-slate-300 hover:bg-white/5 border border-transparent'}`}>
              {f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-amber-500/15 flex items-center justify-center"><AlertTriangle className="w-5 h-5 text-amber-400" /></div>
          <div><p className="text-lg font-bold text-white">{anomalies.length}</p><p className="text-xs text-slate-500">Total Anomalies</p></div>
        </div>
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-red-500/15 flex items-center justify-center"><XCircle className="w-5 h-5 text-red-400" /></div>
          <div><p className="text-lg font-bold text-white">{anomalies.filter(a => !a.is_resolved).length}</p><p className="text-xs text-slate-500">Unresolved</p></div>
        </div>
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/15 flex items-center justify-center"><CheckCircle className="w-5 h-5 text-emerald-400" /></div>
          <div><p className="text-lg font-bold text-white">{anomalies.filter(a => a.is_resolved).length}</p><p className="text-xs text-slate-500">Resolved</p></div>
        </div>
      </div>

      <div className="space-y-3">
        {anomalies.map(a => (
          <div key={a.id} className="glass-card p-6 animate-fade-in">
            <div className="flex items-start justify-between">
              <div className="flex items-start gap-3">
                <span className="text-2xl">{typeIcons[a.anomaly_type] || '⚠️'}</span>
                <div>
                  <div className="flex items-center gap-3">
                    <p className="text-sm font-semibold text-white">{a.description}</p>
                    <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold uppercase border ${severityStyles[a.severity]}`}>{a.severity}</span>
                  </div>
                  <div className="flex items-center gap-4 mt-2.5 text-xs text-slate-500">
                    <span>Pipeline: <span className="text-slate-400">{a.pipeline_name}</span></span>
                    <span>Type: <span className="text-slate-400">{a.anomaly_type?.replace('_', ' ')}</span></span>
                    <span>Model: <span className="text-cyan-400">{a.model_used}</span></span>
                    <span>Deviation: <span className="text-amber-400">{a.deviation_score?.toFixed(1)}σ</span></span>
                  </div>
                  {a.expected_value && (
                    <div className="flex items-center gap-4 mt-1 text-xs text-slate-600">
                      <span>Expected: {a.expected_value?.toFixed(1)}</span>
                      <span>Actual: <span className="text-red-400">{a.actual_value?.toFixed(1)}</span></span>
                    </div>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-3">
                {a.is_resolved ? (
                  <span className="px-3 py-1 rounded-lg text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">Resolved</span>
                ) : (
                  <span className="px-3 py-1 rounded-lg text-xs font-semibold bg-red-500/10 text-red-400 border border-red-500/20 animate-pulse-glow">Active</span>
                )}
                <span className="text-xs text-slate-600">{new Date(a.detected_at).toLocaleString()}</span>
              </div>
            </div>
          </div>
        ))}
        {anomalies.length === 0 && (
          <div className="text-center py-16 text-slate-500">
            <AlertTriangle className="w-12 h-12 mx-auto mb-3 opacity-30" />
            <p>No anomalies found</p>
          </div>
        )}
      </div>
    </div>
  );
}
