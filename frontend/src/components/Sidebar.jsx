import React from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, GitBranch, AlertTriangle, Bell, Brain, TrendingUp, ChevronLeft, ChevronRight, LogOut, Zap } from 'lucide-react';

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/pipelines', icon: GitBranch, label: 'Pipelines' },
  { to: '/anomalies', icon: AlertTriangle, label: 'Anomalies' },
  { to: '/alerts', icon: Bell, label: 'Alerts' },
  { to: '/insights', icon: Brain, label: 'AI Insights' },
  { to: '/predictions', icon: TrendingUp, label: 'Predictions' },
];

export default function Sidebar({ collapsed, onToggle, onLogout }) {
  return (
    <aside className={`fixed left-0 top-0 h-full z-50 flex flex-col transition-all duration-300 ${collapsed ? 'w-[72px]' : 'w-[260px]'}`}
      style={{ background: 'linear-gradient(180deg, #0f172a 0%, #020617 100%)', borderRight: '1px solid rgba(99,102,241,0.1)' }}>
      
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-6 border-b border-indigo-500/10">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-400 flex items-center justify-center shrink-0">
          <Zap className="w-5 h-5 text-white" />
        </div>
        {!collapsed && (
          <div className="animate-fade-in">
            <h1 className="text-base font-bold gradient-text leading-tight">DataPulse</h1>
            <p className="text-[10px] text-slate-500 font-medium tracking-wider uppercase mt-0.5">AI Monitor</p>
          </div>
        )}
      </div>

      {/* Nav */}
      <nav className="flex-1 py-5 px-3 space-y-1.5 overflow-y-auto">
        {navItems.map(({ to, icon: Icon, label }) => (
          <NavLink key={to} to={to} end={to === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-medium transition-all duration-200 group
              ${isActive
                ? 'bg-indigo-500/15 text-indigo-400 shadow-lg shadow-indigo-500/10'
                : 'text-slate-400 hover:text-slate-200 hover:bg-white/5'
              }`
            }>
            <Icon className="w-5 h-5 shrink-0" />
            {!collapsed && <span className="animate-fade-in">{label}</span>}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-3 py-5 border-t border-indigo-500/10 space-y-2">
        <button onClick={onLogout}
          className="flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-medium text-slate-400 hover:text-red-400 hover:bg-red-500/10 transition-all w-full">
          <LogOut className="w-5 h-5 shrink-0" />
          {!collapsed && <span>Logout</span>}
        </button>
        <button onClick={onToggle}
          className="flex items-center justify-center w-full py-2.5 rounded-xl text-slate-500 hover:text-slate-300 hover:bg-white/5 transition-all">
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>
    </aside>
  );
}
