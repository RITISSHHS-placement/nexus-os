import { Outlet, NavLink, useNavigate } from 'react-router-dom';
import { useAuthStore } from '../store/auth';
import {
  LayoutDashboard, Target, Bot, GitBranch, Shield,
  Rocket, AlertTriangle, Settings, LogOut, Search, Bell, Zap,
} from 'lucide-react';

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard', grad: 'from-indigo-500 to-violet-500' },
  { to: '/missions', icon: Target, label: 'Missions', grad: 'from-orange-500 to-rose-500' },
  { to: '/agents', icon: Bot, label: 'Agents', grad: 'from-emerald-500 to-teal-500' },
  { to: '/repositories', icon: GitBranch, label: 'Repositories', grad: 'from-sky-500 to-blue-600' },
  { to: '/security', icon: Shield, label: 'Security', grad: 'from-rose-500 to-red-600' },
  { to: '/deployments', icon: Rocket, label: 'Deployments', grad: 'from-violet-500 to-fuchsia-500' },
  { to: '/incidents', icon: AlertTriangle, label: 'Incidents', grad: 'from-amber-500 to-orange-500' },
  { to: '/settings', icon: Settings, label: 'Settings', grad: 'from-slate-500 to-slate-600' },
];

export default function Layout() {
  const { user, logout } = useAuthStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const greeting = () => {
    const h = new Date().getHours();
    if (h < 12) return 'Good Morning';
    if (h < 17) return 'Good Afternoon';
    return 'Good Evening';
  };

  const name = user?.display_name || user?.username || 'User';

  return (
    <div className="flex h-screen bg-surface-100 overflow-hidden">
      {/* ═══ SIDEBAR with visible NEXUS wordmark ═══ */}
      <aside className="w-[228px] flex flex-col bg-white border-r border-surface-200/60 shadow-sidebar">
        {/* LOGO — big, colorful, unmistakable */}
        <div className="px-4 pt-5 pb-4">
          <div className="logo-block">
            <div className="logo-mark">
              <Zap className="w-6 h-6" fill="currentColor" />
            </div>
            <div>
              <h1
                className="text-[22px] font-black leading-none tracking-tight"
                style={{
                  background: 'linear-gradient(135deg, #6366f1 0%, #8b5cf6 45%, #d946ef 100%)',
                  WebkitBackgroundClip: 'text',
                  backgroundClip: 'text',
                  WebkitTextFillColor: 'transparent',
                }}
              >
                NEXUS
              </h1>
              <p className="text-[10px] font-bold text-surface-400 uppercase tracking-[0.18em] mt-1">
                AI Ops Platform
              </p>
            </div>
          </div>
        </div>

        {/* Nav with labels */}
        <nav className="flex-1 flex flex-col gap-1 px-3 overflow-y-auto">
          {navItems.map(({ to, icon: Icon, label, grad }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) => `sidebar-link ${isActive ? 'active' : ''}`}
            >
              <span className="w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0">
                <Icon className="w-[18px] h-[18px]" />
              </span>
              <span className="flex-1">{label}</span>
              <span className={`w-1.5 h-1.5 rounded-full bg-gradient-to-br ${grad} opacity-70`} />
            </NavLink>
          ))}
        </nav>

        {/* User + logout */}
        <div className="p-3 border-t border-surface-100">
          <div className="flex items-center gap-2.5 px-2 py-2">
            <div
              className="w-9 h-9 rounded-full flex items-center justify-center text-white font-black text-sm flex-shrink-0"
              style={{ background: 'linear-gradient(135deg, #6366f1, #d946ef)' }}
            >
              {name[0].toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="text-[13px] font-bold text-surface-800 truncate">{name}</p>
              <p className="text-[10px] font-semibold text-emerald-600 uppercase tracking-wide">● Online</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="sidebar-link text-rose-500 hover:!bg-rose-50 hover:!text-rose-600 w-full"
          >
            <LogOut className="w-[18px] h-[18px]" />
            <span>Sign Out</span>
          </button>
        </div>
      </aside>

      {/* ═══ MAIN AREA ═══ */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* ═══ TOP BAR ═══ */}
        <header className="h-16 bg-white border-b border-surface-200/60 flex items-center justify-between px-6 flex-shrink-0">
          <div className="flex items-center gap-3">
            <div
              className="w-10 h-10 rounded-full flex items-center justify-center text-white font-black text-sm"
              style={{ background: 'linear-gradient(135deg, #6366f1, #8b5cf6)' }}
            >
              {name[0].toUpperCase()}
            </div>
            <h2 className="text-[17px] font-extrabold text-gray-900">
              {greeting()}, <span className="gradient-text">{name}</span>
            </h2>
          </div>

          <div className="flex items-center gap-3">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-surface-400" />
              <input
                type="text"
                placeholder="Search results"
                className="input !py-2 pl-9 pr-4 w-56 text-[13px]"
              />
            </div>

            <button className="w-9 h-9 rounded-xl flex items-center justify-center text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-colors relative">
              <Bell className="w-[18px] h-[18px]" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-rose-500 ring-2 ring-white" />
            </button>

            <div
              className="w-10 h-10 rounded-full flex items-center justify-center text-white font-black text-sm cursor-pointer"
              style={{ background: 'linear-gradient(135deg, #6366f1, #d946ef)' }}
            >
              {name[0].toUpperCase()}
            </div>
          </div>
        </header>

        {/* ═══ CONTENT ═══ */}
        <main className="flex-1 overflow-auto p-6">
          <div className="page-enter max-w-[1500px] mx-auto">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  );
}
