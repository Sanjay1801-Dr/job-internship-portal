import React from 'react';
import { Link } from 'react-router-dom';
import { 
  Briefcase, 
  GraduationCap, 
  Search, 
  ArrowRight, 
  CheckCircle2, 
  Sparkles, 
  Building2, 
  TrendingUp, 
  ShieldCheck, 
  Users,
  Compass,
  Layers
} from 'lucide-react';
import { useApiHealth } from '../hooks/useApiHealth';

export default function HomePage() {
  const { health, loading, error } = useApiHealth();

  const metrics = [
    { label: 'Active Opportunities', value: '12,500+', change: '+18% this month' },
    { label: 'Verified Employers', value: '850+', change: 'Fortune 500 & Startups' },
    { label: 'Student Internships', value: '4,200+', change: 'Paid & Accredited' },
    { label: 'Placement Rate', value: '94.6%', change: 'Direct Hire Pathway' },
  ];

  const categories = [
    { title: 'Software Engineering', count: '1,420 Openings', icon: Layers, color: 'from-blue-500/20 to-indigo-500/10 text-indigo-400' },
    { title: 'Internship Programs', count: '890 Positions', icon: GraduationCap, color: 'from-purple-500/20 to-pink-500/10 text-purple-400' },
    { title: 'Product & Design', count: '630 Openings', icon: Compass, color: 'from-cyan-500/20 to-blue-500/10 text-cyan-400' },
    { title: 'Data & AI Research', count: '750 Openings', icon: TrendingUp, color: 'from-emerald-500/20 to-teal-500/10 text-emerald-400' },
  ];

  const highlights = [
    {
      title: 'Curated Opportunities',
      desc: 'Every listing is verified to ensure legitimate roles, transparent compensation, and credible teams.',
      icon: ShieldCheck,
    },
    {
      title: 'Direct Talent Matching',
      desc: 'Seamless application pipelines designed to connect candidates directly with technical recruiters.',
      icon: Users,
    },
    {
      title: 'Student-to-Professional Pipeline',
      desc: 'Dedicated tracks for summer internships, co-ops, and entry-level positions tailored for university grads.',
      icon: GraduationCap,
    },
  ];

  return (
    <div className="flex flex-col w-full">
      {/* Hero Section */}
      <section className="relative pt-12 pb-20 md:pt-20 md:pb-28 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative z-10">
          
          {/* Phase 1 Status Pill */}
          <div className="inline-flex items-center gap-2 px-3.5 py-1.5 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-300 border border-indigo-500/30 mb-8 backdrop-blur-md animate-fade-in shadow-sm">
            <Sparkles className="w-3.5 h-3.5 text-indigo-400" />
            <span>Phase 1 Architecture Initialized • Full-Stack Foundation</span>
          </div>

          {/* Main Hero Headline */}
          <h1 className="text-4xl sm:text-5xl md:text-6xl lg:text-7xl font-extrabold tracking-tight text-white max-w-4xl mx-auto leading-[1.12]">
            Launch Your Future with{' '}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-indigo-400 via-purple-300 to-pink-400">
              Top Jobs &amp; Internships
            </span>
          </h1>

          {/* Short Description */}
          <p className="mt-6 text-lg sm:text-xl text-slate-300 max-w-2xl mx-auto leading-relaxed font-normal">
            A production-ready portal connecting ambitious candidates, students, and experienced builders with vetted industry positions and career-defining internships.
          </p>

          {/* Primary Action Buttons */}
          <div className="mt-10 flex flex-wrap items-center justify-center gap-4">
            <Link
              to="/jobs"
              className="inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded-xl text-base font-semibold text-white bg-indigo-600 hover:bg-indigo-500 active:scale-95 shadow-lg shadow-indigo-600/30 transition-all duration-200 group"
            >
              <Search className="w-5 h-5 text-indigo-200 group-hover:scale-110 transition-transform" />
              <span>Search Jobs</span>
              <ArrowRight className="w-4 h-4 text-indigo-200 group-hover:translate-x-1 transition-transform" />
            </Link>

            <Link
              to="/internships"
              className="inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded-xl text-base font-semibold text-slate-100 bg-slate-800/90 hover:bg-slate-700/90 hover:text-white border border-slate-700/80 active:scale-95 shadow-md transition-all duration-200 group"
            >
              <GraduationCap className="w-5 h-5 text-purple-400 group-hover:scale-110 transition-transform" />
              <span>Find Internships</span>
            </Link>

            <Link
              to="/register"
              className="inline-flex items-center justify-center gap-2 px-5 py-3.5 rounded-xl text-base font-medium text-slate-300 hover:text-white hover:bg-slate-800/50 transition-colors"
            >
              <span>Register as Candidate</span>
            </Link>
          </div>

          {/* Backend Connection Live Card */}
          <div className="mt-14 max-w-xl mx-auto p-4 rounded-2xl glass-panel text-left">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-3">
              <div className="flex items-center gap-2">
                <div className={`w-2.5 h-2.5 rounded-full ${loading ? 'bg-amber-400 animate-ping' : error ? 'bg-rose-500' : 'bg-emerald-400'}`} />
                <span className="text-xs font-semibold text-slate-200 tracking-wide uppercase">
                  Backend API Live Connection
                </span>
              </div>
              <span className="text-[11px] text-slate-400 font-mono">
                {import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}
              </span>
            </div>
            
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
              <div className="bg-slate-900/60 p-2.5 rounded-lg border border-slate-800/60">
                <span className="text-slate-400 block text-[10px] uppercase font-mono">Status</span>
                <span className={`font-semibold capitalize ${error ? 'text-rose-400' : 'text-emerald-400'}`}>
                  {loading ? 'Verifying...' : error ? 'Unreachable' : health?.status || 'Active'}
                </span>
              </div>
              <div className="bg-slate-900/60 p-2.5 rounded-lg border border-slate-800/60">
                <span className="text-slate-400 block text-[10px] uppercase font-mono">Framework</span>
                <span className="font-semibold text-slate-200">FastAPI (Python)</span>
              </div>
              <div className="bg-slate-900/60 p-2.5 rounded-lg border border-slate-800/60 col-span-2 sm:col-span-1">
                <span className="text-slate-400 block text-[10px] uppercase font-mono">Version</span>
                <span className="font-semibold text-slate-200">{health?.version || 'v1.0.0'}</span>
              </div>
            </div>
          </div>

        </div>
      </section>

      {/* Metrics Section */}
      <section className="border-y border-slate-800/80 bg-slate-900/40 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-6 sm:gap-8">
            {metrics.map((metric, idx) => (
              <div key={idx} className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/50">
                <div className="text-2xl sm:text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {metric.value}
                </div>
                <div className="text-sm font-semibold text-slate-300 mt-1">
                  {metric.label}
                </div>
                <div className="text-xs text-indigo-400 mt-1">
                  {metric.change}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Popular Tracks Preview */}
      <section className="py-16 md:py-24">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row md:items-end justify-between mb-12">
            <div>
              <span className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                Featured Sectors
              </span>
              <h2 className="text-3xl font-bold text-white mt-2">
                Explore In-Demand Opportunities
              </h2>
            </div>
            <p className="text-slate-400 text-sm max-w-md mt-2 md:mt-0">
              Browse positions across high-growth engineering domains, internship cohorts, and innovative organizations.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {categories.map((cat, idx) => {
              const IconComponent = cat.icon;
              return (
                <div 
                  key={idx}
                  className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800/80 hover:border-indigo-500/50 hover:bg-slate-900/80 transition-all duration-200 group flex flex-col justify-between"
                >
                  <div>
                    <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${cat.color} flex items-center justify-center mb-4 group-hover:scale-105 transition-transform`}>
                      <IconComponent className="w-6 h-6" />
                    </div>
                    <h3 className="text-lg font-semibold text-white group-hover:text-indigo-300 transition-colors">
                      {cat.title}
                    </h3>
                    <p className="text-sm text-slate-400 mt-1">
                      {cat.count}
                    </p>
                  </div>
                  <div className="mt-6 pt-4 border-t border-slate-800/60 flex items-center text-xs font-semibold text-indigo-400 group-hover:text-indigo-300">
                    <span>View track</span>
                    <ArrowRight className="w-3.5 h-3.5 ml-1 group-hover:translate-x-1 transition-transform" />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Feature Highlights */}
      <section className="py-16 bg-slate-900/30 border-t border-slate-800/60">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-2xl mx-auto mb-16">
            <span className="text-xs font-bold uppercase tracking-wider text-indigo-400">
              Engineered For Results
            </span>
            <h2 className="text-3xl font-bold text-white mt-2">
              Why Candidates &amp; Recruiters Choose Us
            </h2>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {highlights.map((item, idx) => {
              const ItemIcon = item.icon;
              return (
                <div key={idx} className="p-6 rounded-2xl bg-slate-900/40 border border-slate-800/60">
                  <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400 mb-4">
                    <ItemIcon className="w-5 h-5" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">
                    {item.title}
                  </h3>
                  <p className="text-slate-400 text-sm leading-relaxed">
                    {item.desc}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Call To Action Banner */}
      <section className="py-16 md:py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="relative rounded-3xl bg-gradient-to-r from-indigo-900/60 via-purple-900/40 to-slate-900/90 border border-indigo-500/30 p-8 md:p-12 overflow-hidden text-center md:text-left flex flex-col md:flex-row items-center justify-between gap-8">
            <div className="max-w-xl">
              <h2 className="text-2xl sm:text-3xl font-bold text-white">
                Ready to take the next leap in your career?
              </h2>
              <p className="text-slate-300 text-sm mt-2 leading-relaxed">
                Join our candidate network today to receive tailored job alerts, internship cohort invites, and direct recruiter outreach.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-3">
              <Link
                to="/register"
                className="px-6 py-3 rounded-xl bg-white text-slate-900 font-semibold hover:bg-slate-100 shadow-lg transition-all text-sm"
              >
                Create Free Account
              </Link>
              <Link
                to="/login"
                className="px-6 py-3 rounded-xl bg-slate-800/80 text-white font-medium hover:bg-slate-800 border border-slate-700/60 text-sm transition-all"
              >
                Sign In
              </Link>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
