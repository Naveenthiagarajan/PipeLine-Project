import React, { useState, useEffect, useCallback } from 'react';
import { Activity, Database, AlertTriangle, Shield, TrendingUp, Clock, Zap, RefreshCw, ChevronRight } from 'lucide-react';
import { AreaChart, Area, BarChart, Bar, PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { dashboardAPI, simulateAPI } from '../services/api.js';

const COLORS = ['#6366f1', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#14b8a6'];

function StatCard({ icon: Icon, title, value, subtitle, color, delay = 0 }) {
  const colorMap = {
    indigo: { bg: 'from-indigo-500/20 to-indigo-600/5', border: 'border-indigo-500/20', icon: 'text-indigo-400', glow: 'shadow-indigo-500/10' },
    cyan: { bg: 'from-cyan-500/20 to-cyan-600/5', border: 'border-cyan-500/20', icon: 'text-cyan-400', glow: 'shadow-cyan-500/10' },
    green: { bg: 'from-emerald-500/20 to-emerald-600/5', border: 'border-emerald-500/20', icon: 'text-emerald-400', glow: 'shadow-emerald-500/10' },
    red: { bg: 'from-red-500/20 to-red-600/5', border: 'border-red-500/20', icon: 'text-red-400', glow: 'shadow-red-500/10' },
    amber: { bg: 'from-amber-500/20 to-amber-600/5', border: 'border-amber-500/20', icon: 'text-amber-400', glow: 'shadow-amber-500/10' },
    purple: { bg: 'from-purple-500/20 to-purple-600/5', border: 'border-purple-500/20', icon: 'text-purple-400', glow: 'shadow-purple-500/10' },
  };
  const c = colorMap[color] || colorMap.indigo;
  return (
    <div className={`glass-card p-6 bg-gradient-to-br ${c.bg} ${c.border} shadow-lg ${c.glow} animate-slide-up`}
      style={{ animationDelay: `${delay}ms` }}>
      <div className="flex items-start justify-between mb-4">
        <div className={`w-11 h-11 rounded-xl bg-gradient-to-br ${c.bg} flex items-center justify-center`}>
          <Icon className={`w-5 h-5 ${c.icon}`} />
        </div>
      </div>
      <p className="text-2xl font-bold text-white">{value}</p>
      <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mt-1.5">{title}</p>
      {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
    </div>
  );
}

function PipelineHealthCard({ pipeline }) {
  const statusColors = {
    healthy: 'bg-emerald-500',
    warning: 'bg-amber-500',
    critical: 'bg-red-500',
    stopped: 'bg-slate-500'
  };
  return (
    <div className="flex items-center justify-between py-3.5 px-4 rounded-xl hover:bg-white/5 transition-all group cursor-pointer">
      <div className="flex items-center gap-3">
        <div className={`w-2.5 h-2.5 rounded-full ${statusColors[pipeline.status] || 'bg-slate-500'}`}
          style={{ boxShadow: pipeline.status === 'healthy' ? '0 0 8px rgba(16,185,129,0.6)' : pipeline.status === 'critical' ? '0 0 8px rgba(239,68,68,0.6)' : '0 0 8px rgba(245,158,11,0.6)' }} />
        <div>
          <p className="text-sm font-medium text-white">{pipeline.name}</p>
          <p className="text-xs text-slate-500 mt-0.5">{pipeline.source_type}</p>
        </div>
      </div>
      <div className="flex items-center gap-4">
        <span className={`text-sm font-bold ${pipeline.quality_score >= 90 ? 'text-emerald-400' : pipeline.quality_score >= 75 ? 'text-amber-400' : 'text-red-400'}`}>
          {pipeline.quality_score}%
        </span>
        <ChevronRight className="w-4 h-4 text-slate-600 group-hover:text-slate-400 transition-colors" />
      </div>
    </div>
  );
}

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="glass-card p-3 !border-indigo-500/30 text-xs">
      <p className="text-slate-400 mb-1.5">{label}</p>
      {payload.map((p, i) => (
        <p key={i} style={{ color: p.color }} className="font-semibold leading-relaxed">{p.name}: {typeof p.value === 'number' ? p.value.toFixed(1) : p.value}</p>
      ))}
    </div>
  );
};

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [simulating, setSimulating] = useState(false);

  const fetchData = useCallback(async () => {
    try {
      const res = await dashboardAPI.getSummary();
      setData(res.data);
    } catch (err) {
      console.error('Failed to fetch dashboard data:', err);
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 15000);
    return () => clearInterval(interval);
  }, [fetchData]);

  const handleSimulate = async () => {
    setSimulating(true);
    try {
      await simulateAPI.ingest();
      setTimeout(fetchData, 1000);
    } catch (err) { console.error(err); }
    setSimulating(false);
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="w-12 h-12 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" />
      </div>
    );
  }

  if (!data) return <div className="text-slate-400 text-center py-20">Failed to load dashboard data</div>;

  const qualityTrend = (data.quality_trend || []).slice(-24);

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Command Center</h1>
          <p className="text-slate-500 text-sm mt-1.5">Real-time pipeline health & data quality overview</p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={handleSimulate} disabled={simulating}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 text-sm font-medium hover:bg-indigo-500/20 transition-all disabled:opacity-50">
            <Zap className={`w-4 h-4 ${simulating ? 'animate-spin' : ''}`} />
            Simulate Ingestion
          </button>
          <button onClick={fetchData}
            className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/5 border border-white/10 text-slate-400 text-sm font-medium hover:bg-white/10 transition-all">
            <RefreshCw className="w-4 h-4" />
            Refresh
          </button>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-5">
        <StatCard icon={Database} title="Total Pipelines" value={data.total_pipelines} subtitle={`${data.healthy_pipelines} healthy`} color="indigo" delay={0} />
        <StatCard icon={Activity} title="Runs Today" value={data.total_runs_today} subtitle={`${data.success_rate}% success`} color="cyan" delay={50} />
        <StatCard icon={Shield} title="Quality Score" value={`${data.avg_quality_score}%`} color="green" delay={100} />
        <StatCard icon={AlertTriangle} title="Anomalies" value={data.total_anomalies} subtitle={`${data.unresolved_anomalies} unresolved`} color="amber" delay={150} />
        <StatCard icon={TrendingUp} title="Active Alerts" value={data.active_alerts} color="red" delay={200} />
        <StatCard icon={Clock} title="Uptime" value="99.7%" subtitle="Last 30 days" color="purple" delay={250} />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Quality Trend */}
        <div className="lg:col-span-2 glass-card p-7">
          <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">Data Quality Trend (24h)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <AreaChart data={qualityTrend}>
              <defs>
                <linearGradient id="qualityGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.3} />
                  <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="minGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#06b6d4" stopOpacity={0.2} />
                  <stop offset="100%" stopColor="#06b6d4" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
              <XAxis dataKey="timestamp" tick={{ fontSize: 10, fill: '#64748b' }} tickFormatter={(v) => v?.split(' ')[1] || v} />
              <YAxis tick={{ fontSize: 10, fill: '#64748b' }} domain={[60, 100]} />
              <Tooltip content={<CustomTooltip />} />
              <Area type="monotone" dataKey="avg_score" stroke="#6366f1" fill="url(#qualityGrad)" strokeWidth={2} name="Avg Score" />
              <Area type="monotone" dataKey="min_score" stroke="#06b6d4" fill="url(#minGrad)" strokeWidth={1.5} strokeDasharray="4 4" name="Min Score" />
            </AreaChart>
          </ResponsiveContainer>
        </div>

        {/* Anomaly Distribution */}
        <div className="glass-card p-7">
          <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">Anomaly Distribution</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={data.anomaly_distribution || []} cx="50%" cy="50%" innerRadius={60} outerRadius={95}
                dataKey="count" nameKey="type" paddingAngle={4} strokeWidth={0}>
                {(data.anomaly_distribution || []).map((_, i) => (
                  <Cell key={i} fill={COLORS[i % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
              <Legend iconType="circle" wrapperStyle={{ fontSize: '11px', color: '#94a3b8' }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Pipeline Health */}
        <div className="glass-card p-7">
          <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">Pipeline Health Status</h3>
          <div className="space-y-1 max-h-[340px] overflow-y-auto pr-1">
            {(data.pipeline_health || []).map((p) => (
              <PipelineHealthCard key={p.id} pipeline={p} />
            ))}
          </div>
        </div>

        {/* Recent Events */}
        <div className="glass-card p-7">
          <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">Event Timeline</h3>
          <div className="space-y-3 max-h-[340px] overflow-y-auto pr-1">
            {(data.recent_events || []).slice(0, 10).map((event) => {
              const severityColors = { info: 'border-blue-500/40 bg-blue-500/5', warning: 'border-amber-500/40 bg-amber-500/5', critical: 'border-red-500/40 bg-red-500/5' };
              const dotColors = { info: 'bg-blue-400', warning: 'bg-amber-400', critical: 'bg-red-400' };
              return (
                <div key={event.id} className={`flex items-start gap-3 p-3.5 rounded-lg border-l-2 ${severityColors[event.severity] || severityColors.info}`}>
                  <div className={`w-2 h-2 rounded-full mt-1.5 shrink-0 ${dotColors[event.severity] || dotColors.info}`} />
                  <div className="flex-1 min-w-0">
                    <p className="text-xs text-white leading-relaxed">{event.message}</p>
                    <p className="text-[10px] text-slate-500 mt-1">{new Date(event.created_at).toLocaleString()}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
