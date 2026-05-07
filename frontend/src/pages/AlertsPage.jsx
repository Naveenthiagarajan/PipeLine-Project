import React, { useState, useEffect } from 'react';
import { Bell, CheckCircle, XCircle, Clock } from 'lucide-react';
import { alertsAPI } from '../services/api.js';

const severityColors = {
  info: { bg: 'bg-blue-500/10', text: 'text-blue-400', border: 'border-blue-500/20', dot: 'bg-blue-400' },
  warning: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/20', dot: 'bg-amber-400' },
  critical: { bg: 'bg-red-500/10', text: 'text-red-400', border: 'border-red-500/20', dot: 'bg-red-400' },
  fatal: { bg: 'bg-purple-500/10', text: 'text-purple-400', border: 'border-purple-500/20', dot: 'bg-purple-400' }
};

export default function AlertsPage() {
  const [alerts, setAlerts] = useState([]);
  const [filter, setFilter] = useState('active');
  const [loading, setLoading] = useState(true);

  const fetchAlerts = () => {
    const params = {};
    if (filter === 'active') params.acknowledged = false;
    if (filter === 'acknowledged') params.acknowledged = true;
    alertsAPI.list(params).then(res => { setAlerts(res.data); setLoading(false); }).catch(() => setLoading(false));
  };

  useEffect(() => { fetchAlerts(); }, [filter]);

  const handleAcknowledge = async (id) => {
    try {
      await alertsAPI.acknowledge(id);
      fetchAlerts();
    } catch (err) { console.error(err); }
  };

  if (loading) return <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Alert Center</h1>
          <p className="text-slate-500 text-sm mt-1.5">Pipeline failure alerts and quality warnings</p>
        </div>
        <div className="flex items-center gap-2">
          {['active', 'acknowledged', 'all'].map(f => (
            <button key={f} onClick={() => setFilter(f)}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition-all ${filter === f ? 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30' : 'text-slate-500 hover:text-slate-300 hover:bg-white/5 border border-transparent'}`}>
              {f.charAt(0).toUpperCase() + f.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="space-y-3">
        {alerts.map(alert => {
          const colors = severityColors[alert.severity] || severityColors.info;
          return (
            <div key={alert.id} className={`glass-card p-6 border-l-4 ${colors.border} animate-fade-in`}>
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3 flex-1">
                  <div className={`w-3 h-3 rounded-full mt-1 ${colors.dot} shrink-0`}
                    style={{ boxShadow: `0 0 8px ${alert.severity === 'critical' ? 'rgba(239,68,68,0.6)' : alert.severity === 'warning' ? 'rgba(245,158,11,0.6)' : 'rgba(59,130,246,0.6)'}` }} />
                  <div>
                    <p className="text-sm font-semibold text-white">{alert.title}</p>
                    <p className="text-xs text-slate-400 mt-1">{alert.message}</p>
                    <div className="flex items-center gap-4 mt-2.5 text-xs text-slate-500">
                      <span>Pipeline: <span className="text-slate-400">{alert.pipeline_name}</span></span>
                      <span>Category: <span className="text-slate-400">{alert.category}</span></span>
                      <span className="flex items-center gap-1"><Clock className="w-3 h-3" />{new Date(alert.created_at).toLocaleString()}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-3 ml-4">
                  <span className={`px-2.5 py-1 rounded-lg text-[10px] font-bold uppercase ${colors.bg} ${colors.text} border ${colors.border}`}>{alert.severity}</span>
                  {!alert.is_acknowledged ? (
                    <button onClick={() => handleAcknowledge(alert.id)}
                      className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 hover:bg-indigo-500/20 transition-all">
                      Acknowledge
                    </button>
                  ) : (
                    <span className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center gap-1">
                      <CheckCircle className="w-3 h-3" /> Ack'd
                    </span>
                  )}
                </div>
              </div>
            </div>
          );
        })}
        {alerts.length === 0 && (
          <div className="text-center py-16 text-slate-500">
            <Bell className="w-12 h-12 mx-auto mb-3 opacity-30" />
            <p>No alerts found</p>
          </div>
        )}
      </div>
    </div>
  );
}
