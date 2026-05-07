import React, { useState, useEffect } from 'react';
import { GitBranch, Database, Clock, Activity, ChevronDown, ChevronUp } from 'lucide-react';
import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { pipelinesAPI } from '../services/api.js';

const statusStyles = {
  healthy: 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20',
  warning: 'bg-amber-500/10 text-amber-400 border-amber-500/20',
  critical: 'bg-red-500/10 text-red-400 border-red-500/20',
  stopped: 'bg-slate-500/10 text-slate-400 border-slate-500/20'
};

export default function PipelinesPage() {
  const [pipelines, setPipelines] = useState([]);
  const [expanded, setExpanded] = useState(null);
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    pipelinesAPI.list().then(res => {
      setPipelines(res.data);
      setLoading(false);
    }).catch(() => setLoading(false));
  }, []);

  const toggleExpand = async (id) => {
    if (expanded === id) { setExpanded(null); setDetail(null); return; }
    setExpanded(id);
    try {
      const res = await pipelinesAPI.get(id);
      setDetail(res.data);
    } catch (err) { console.error(err); }
  };

  if (loading) return <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Data Pipelines</h1>
        <p className="text-slate-500 text-sm mt-1.5">Monitor and manage all registered data pipelines</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-5">
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-500/15 flex items-center justify-center"><Database className="w-5 h-5 text-indigo-400" /></div>
          <div><p className="text-lg font-bold text-white">{pipelines.length}</p><p className="text-xs text-slate-500">Total Pipelines</p></div>
        </div>
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/15 flex items-center justify-center"><Activity className="w-5 h-5 text-emerald-400" /></div>
          <div><p className="text-lg font-bold text-white">{pipelines.filter(p => p.status === 'healthy').length}</p><p className="text-xs text-slate-500">Healthy</p></div>
        </div>
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-amber-500/15 flex items-center justify-center"><Clock className="w-5 h-5 text-amber-400" /></div>
          <div><p className="text-lg font-bold text-white">{pipelines.filter(p => p.status === 'warning').length}</p><p className="text-xs text-slate-500">Warning</p></div>
        </div>
        <div className="glass-card p-5 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-red-500/15 flex items-center justify-center"><GitBranch className="w-5 h-5 text-red-400" /></div>
          <div><p className="text-lg font-bold text-white">{pipelines.filter(p => p.status === 'critical').length}</p><p className="text-xs text-slate-500">Critical</p></div>
        </div>
      </div>

      <div className="space-y-3">
        {pipelines.map(p => (
          <div key={p.id} className="glass-card overflow-hidden">
            <button onClick={() => toggleExpand(p.id)} className="w-full p-6 flex items-center justify-between hover:bg-white/3 transition-all">
              <div className="flex items-center gap-4">
                <div className={`w-3 h-3 rounded-full ${p.status === 'healthy' ? 'bg-emerald-500' : p.status === 'warning' ? 'bg-amber-500' : 'bg-red-500'}`}
                  style={{ boxShadow: `0 0 10px ${p.status === 'healthy' ? 'rgba(16,185,129,0.5)' : p.status === 'warning' ? 'rgba(245,158,11,0.5)' : 'rgba(239,68,68,0.5)'}` }} />
                <div className="text-left">
                  <p className="text-sm font-semibold text-white">{p.name}</p>
                  <p className="text-xs text-slate-500 mt-0.5">{p.description}</p>
                </div>
              </div>
              <div className="flex items-center gap-6">
                <span className={`px-3 py-1 rounded-lg text-xs font-semibold border ${statusStyles[p.status]}`}>{p.status}</span>
                <span className="text-xs text-slate-500">{p.source_type} → {p.destination_type}</span>
                <span className="text-xs text-slate-600">{p.owner}</span>
                {expanded === p.id ? <ChevronUp className="w-4 h-4 text-slate-500" /> : <ChevronDown className="w-4 h-4 text-slate-500" />}
              </div>
            </button>
            
            {expanded === p.id && detail && (
              <div className="border-t border-white/5 p-6 animate-fade-in">
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div>
                    <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Quality Trend</h4>
                    <ResponsiveContainer width="100%" height={200}>
                      <AreaChart data={(detail.quality_trend || []).slice(-20)}>
                        <defs>
                          <linearGradient id="qGrad" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#6366f1" stopOpacity={0.3} />
                            <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
                        <XAxis dataKey="timestamp" tick={{ fontSize: 9, fill: '#64748b' }} tickFormatter={(v) => v?.split('T')[1]?.slice(0,5) || ''} />
                        <YAxis tick={{ fontSize: 9, fill: '#64748b' }} domain={[0, 1]} tickFormatter={v => `${(v*100).toFixed(0)}%`} />
                        <Tooltip />
                        <Area type="monotone" dataKey="overall_score" stroke="#6366f1" fill="url(#qGrad)" strokeWidth={2} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                  <div>
                    <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">Recent Runs</h4>
                    <div className="space-y-2 max-h-[200px] overflow-y-auto">
                      {(detail.recent_runs || []).slice(0, 8).map(run => (
                        <div key={run.id} className="flex items-center justify-between py-2 px-3 rounded-lg bg-white/3">
                          <div className="flex items-center gap-2">
                            <span className={`w-2 h-2 rounded-full ${run.status === 'success' ? 'bg-emerald-400' : run.status === 'warning' ? 'bg-amber-400' : 'bg-red-400'}`} />
                            <span className="text-xs text-slate-400">{new Date(run.start_time).toLocaleString()}</span>
                          </div>
                          <div className="flex items-center gap-4 text-xs">
                            <span className="text-slate-500">{run.records_processed.toLocaleString()} records</span>
                            <span className="text-slate-500">{run.latency_ms.toFixed(0)}ms</span>
                            <span className={`font-semibold ${run.status === 'success' ? 'text-emerald-400' : run.status === 'warning' ? 'text-amber-400' : 'text-red-400'}`}>
                              {run.status}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-4 mt-5 text-xs text-slate-500">
                  <span>⚠️ {detail.anomaly_count} unresolved anomalies</span>
                  <span>🔔 {detail.alert_count} active alerts</span>
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
