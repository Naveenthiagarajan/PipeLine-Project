import React, { useState, useEffect } from 'react';
import { TrendingUp, AlertTriangle, Shield, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { predictionsAPI } from '../services/api.js';

const riskColors = {
  low: { bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/20', bar: '#10b981' },
  medium: { bg: 'bg-blue-500/10', text: 'text-blue-400', border: 'border-blue-500/20', bar: '#3b82f6' },
  high: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/20', bar: '#f59e0b' },
  critical: { bg: 'bg-red-500/10', text: 'text-red-400', border: 'border-red-500/20', bar: '#ef4444' }
};

export default function PredictionsPage() {
  const [predictions, setPredictions] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    predictionsAPI.list().then(res => { setPredictions(res.data); setLoading(false); }).catch(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" /></div>;

  const chartData = predictions.map(p => ({
    name: p.pipeline_name?.split(' ').slice(0, 2).join(' ') || 'Unknown',
    probability: +(p.failure_probability * 100).toFixed(1),
    risk: p.risk_level
  }));

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-white">Failure Predictions</h1>
        <p className="text-slate-500 text-sm mt-1.5">ML-powered failure probability analysis for each pipeline</p>
      </div>

      {/* Chart */}
      <div className="glass-card p-7">
        <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">Failure Probability by Pipeline</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData} layout="vertical" margin={{ left: 120 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.08)" />
            <XAxis type="number" domain={[0, 100]} tick={{ fontSize: 10, fill: '#64748b' }} tickFormatter={v => `${v}%`} />
            <YAxis type="category" dataKey="name" tick={{ fontSize: 11, fill: '#94a3b8' }} width={120} />
            <Tooltip formatter={(v) => [`${v}%`, 'Failure Probability']}
              contentStyle={{ background: 'rgba(15,23,42,0.95)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 12, fontSize: 12 }} />
            <Bar dataKey="probability" radius={[0, 6, 6, 0]} barSize={20}>
              {chartData.map((entry, i) => (
                <Cell key={i} fill={riskColors[entry.risk]?.bar || '#6366f1'} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Prediction Cards */}
      <div className="space-y-3">
        {predictions.map(pred => {
          const rc = riskColors[pred.risk_level] || riskColors.low;
          return (
            <div key={pred.pipeline_id} className="glass-card p-6 animate-fade-in">
              <div className="flex items-start justify-between">
                <div>
                  <div className="flex items-center gap-3 mb-2">
                    <h3 className="text-sm font-semibold text-white">{pred.pipeline_name}</h3>
                    <span className={`px-2.5 py-0.5 rounded-lg text-[10px] font-bold uppercase ${rc.bg} ${rc.text} border ${rc.border}`}>
                      {pred.risk_level} risk
                    </span>
                  </div>
                  
                  {pred.predicted_issues && pred.predicted_issues.length > 0 && (
                    <ul className="space-y-1 mt-2">
                      {pred.predicted_issues.map((issue, i) => (
                        <li key={i} className="flex items-center gap-2 text-xs text-slate-400">
                          <AlertTriangle className="w-3 h-3 text-amber-400" />
                          {issue}
                        </li>
                      ))}
                    </ul>
                  )}
                  
                  {pred.contributing_factors && pred.contributing_factors.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-4">
                      {pred.contributing_factors.map((factor, i) => (
                        <span key={i} className="px-2 py-1 rounded-md text-[10px] bg-white/5 text-slate-400 border border-white/5">
                          {factor.factor}: <span className={factor.impact === 'high' ? 'text-red-400' : 'text-amber-400'}>{factor.value}</span>
                        </span>
                      ))}
                    </div>
                  )}
                  
                  {pred.next_predicted_failure && (
                    <p className="text-xs text-red-400 mt-2 flex items-center gap-1">
                      <TrendingUp className="w-3 h-3" />
                      Next predicted failure: {pred.next_predicted_failure}
                    </p>
                  )}
                </div>
                
                <div className="text-right">
                  <p className={`text-3xl font-bold ${rc.text}`}>{(pred.failure_probability * 100).toFixed(0)}%</p>
                  <p className="text-[10px] text-slate-500 uppercase tracking-wider">Failure Prob.</p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
