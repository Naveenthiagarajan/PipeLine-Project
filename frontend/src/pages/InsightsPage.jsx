import React, { useState, useEffect } from 'react';
import { Brain, Sparkles, Lightbulb, Target, BookOpen } from 'lucide-react';
import { insightsAPI } from '../services/api.js';

const typeConfig = {
  root_cause: { icon: Target, color: 'text-red-400', bg: 'bg-red-500/10', label: 'Root Cause' },
  summary: { icon: BookOpen, color: 'text-blue-400', bg: 'bg-blue-500/10', label: 'Summary' },
  recommendation: { icon: Lightbulb, color: 'text-amber-400', bg: 'bg-amber-500/10', label: 'Recommendation' },
  prediction: { icon: Sparkles, color: 'text-purple-400', bg: 'bg-purple-500/10', label: 'Prediction' }
};

export default function InsightsPage() {
  const [insights, setInsights] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    insightsAPI.list().then(res => { setInsights(res.data); setLoading(false); }).catch(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><div className="w-10 h-10 border-4 border-indigo-500/30 border-t-indigo-500 rounded-full animate-spin" /></div>;

  return (
    <div className="space-y-8">
      <div>
        <div className="flex items-center gap-3">
          <h1 className="text-2xl font-bold text-white">AI Insights</h1>
          <span className="px-2 py-0.5 rounded-md text-[10px] font-bold bg-gradient-to-r from-indigo-500 to-cyan-500 text-white uppercase tracking-wider">AI Powered</span>
        </div>
        <p className="text-slate-500 text-sm mt-1.5">AI-generated root cause analysis, summaries, and recommendations</p>
      </div>

      <div className="space-y-5">
        {insights.map(insight => {
          const config = typeConfig[insight.insight_type] || typeConfig.root_cause;
          const Icon = config.icon;
          return (
            <div key={insight.id} className="glass-card p-7 animate-slide-up">
              <div className="flex items-start gap-4">
                <div className={`w-11 h-11 rounded-xl ${config.bg} flex items-center justify-center shrink-0`}>
                  <Icon className={`w-5 h-5 ${config.color}`} />
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-3">
                    <span className={`px-2 py-0.5 rounded-md text-[10px] font-bold uppercase ${config.bg} ${config.color}`}>{config.label}</span>
                    <span className="text-[10px] text-slate-600">{new Date(insight.generated_at).toLocaleString()}</span>
                    <span className="text-[10px] text-cyan-500 flex items-center gap-1">
                      <Brain className="w-3 h-3" /> {(insight.confidence_score * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <h3 className="text-base font-bold text-white mb-4">{insight.title}</h3>
                  <div className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">{insight.content}</div>
                  
                  {insight.recommendations && insight.recommendations.length > 0 && (
                    <div className="mt-5 p-4 rounded-xl bg-indigo-500/5 border border-indigo-500/10">
                      <p className="text-xs font-semibold text-indigo-400 uppercase tracking-wider mb-2">💡 Recommendations</p>
                      <ul className="space-y-1.5">
                        {insight.recommendations.map((rec, i) => (
                          <li key={i} className="flex items-start gap-2 text-xs text-slate-400">
                            <span className="text-indigo-400 mt-0.5">→</span>
                            <span>{rec}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </div>
            </div>
          );
        })}
        {insights.length === 0 && (
          <div className="text-center py-16 text-slate-500">
            <Brain className="w-12 h-12 mx-auto mb-3 opacity-30" />
            <p>No AI insights generated yet</p>
          </div>
        )}
      </div>
    </div>
  );
}
