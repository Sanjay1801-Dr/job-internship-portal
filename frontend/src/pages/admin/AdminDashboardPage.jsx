import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  Building2,
  Briefcase,
  GraduationCap,
  FileSpreadsheet,
  Clock,
  ArrowRight,
  Loader2,
  AlertCircle,
  Activity,
  Sparkles,
} from 'lucide-react';
import adminService from '../../services/adminService';
import AdminNav from '../../components/admin/AdminNav';
import ApplicationStatusBadge from '../../components/applications/ApplicationStatusBadge';

export default function AdminDashboardPage() {
  const [stats, setStats] = useState(null);
  const [activity, setActivity] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activityTab, setActivityTab] = useState('applications'); // 'applications' | 'users' | 'jobs' | 'internships'

  useEffect(() => {
    const fetchDashboardData = async () => {
      setLoading(true);
      setError(null);
      try {
        const [statsData, activityData] = await Promise.all([
          adminService.getDashboardStats(),
          adminService.getRecentActivity(),
        ]);
        setStats(statsData);
        setActivity(activityData);
      } catch (err) {
        setError(err?.response?.data?.detail || err?.message || 'Failed to load dashboard metrics.');
      } finally {
        setLoading(false);
      }
    };
    fetchDashboardData();
  }, []);

  return (
    <div className="min-h-screen bg-slate-950 pb-16">
      <AdminNav />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8 animate-fade-in">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-6">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 mb-2">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Platform Governance</span>
            </div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
              Administrator Overview
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Real-time platform metrics, user growth, publication health, and candidate pipeline tracking.
            </p>
          </div>

          <div className="flex items-center gap-2 text-xs text-slate-400 font-medium">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
            <span>Database Status: Connected (Production Architecture)</span>
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {loading ? (
          <div className="min-h-[50vh] flex flex-col items-center justify-center gap-3">
            <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
            <p className="text-slate-400 text-sm">Aggregating platform statistics...</p>
          </div>
        ) : stats ? (
          <>
            {/* Top Stat Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
              {/* Users */}
              <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-3 relative overflow-hidden group">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-xs font-semibold uppercase tracking-wider">Total Users</span>
                  <div className="p-2 rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/20">
                    <Users className="w-4 h-4" />
                  </div>
                </div>
                <div className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {stats.total_users}
                </div>
                <div className="flex items-center gap-2 text-[11px] text-slate-400 pt-1 border-t border-slate-800/80">
                  <span className="text-blue-400 font-semibold">{stats.total_jobseekers}</span> seekers
                  <span>•</span>
                  <span className="text-purple-400 font-semibold">{stats.total_recruiters}</span> recruiters
                </div>
              </div>

              {/* Companies */}
              <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-3 relative overflow-hidden group">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-xs font-semibold uppercase tracking-wider">Companies</span>
                  <div className="p-2 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                    <Building2 className="w-4 h-4" />
                  </div>
                </div>
                <div className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {stats.total_companies}
                </div>
                <div className="text-[11px] text-slate-400 pt-1 border-t border-slate-800/80 truncate">
                  Registered employers & organizations
                </div>
              </div>

              {/* Jobs */}
              <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-3 relative overflow-hidden group">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-xs font-semibold uppercase tracking-wider">Job Postings</span>
                  <div className="p-2 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    <Briefcase className="w-4 h-4" />
                  </div>
                </div>
                <div className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {stats.total_jobs}
                </div>
                <div className="flex items-center gap-2 text-[11px] text-slate-400 pt-1 border-t border-slate-800/80">
                  <span className="text-emerald-400 font-semibold">{stats.published_jobs}</span> published
                  <span>•</span>
                  <span className="text-teal-400 font-semibold">{stats.active_jobs}</span> active
                </div>
              </div>

              {/* Internships */}
              <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-3 relative overflow-hidden group">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-xs font-semibold uppercase tracking-wider">Internships</span>
                  <div className="p-2 rounded-xl bg-violet-500/10 text-violet-400 border border-violet-500/20">
                    <GraduationCap className="w-4 h-4" />
                  </div>
                </div>
                <div className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {stats.total_internships}
                </div>
                <div className="flex items-center gap-2 text-[11px] text-slate-400 pt-1 border-t border-slate-800/80">
                  <span className="text-violet-400 font-semibold">{stats.published_internships}</span> published
                  <span>•</span>
                  <span className="text-purple-400 font-semibold">{stats.active_internships}</span> active
                </div>
              </div>

              {/* Applications */}
              <div className="p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-3 relative overflow-hidden group">
                <div className="flex items-center justify-between text-slate-400">
                  <span className="text-xs font-semibold uppercase tracking-wider">Applications</span>
                  <div className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
                    <FileSpreadsheet className="w-4 h-4" />
                  </div>
                </div>
                <div className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
                  {stats.total_applications}
                </div>
                <div className="text-[11px] text-slate-400 pt-1 border-t border-slate-800/80 truncate">
                  Platform-wide total submissions
                </div>
              </div>
            </div>

            {/* Application Pipeline Status Breakdown */}
            <div className="p-6 rounded-3xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center gap-2">
                  <Activity className="w-4 h-4 text-indigo-400" />
                  <h2 className="text-sm font-bold text-white uppercase tracking-wider">
                    Application Pipeline Distribution
                  </h2>
                </div>
                <Link
                  to="/admin/applications"
                  className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:text-indigo-300 transition-colors"
                >
                  <span>View All Applications</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-blue-400 uppercase">Submitted</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.submitted_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-amber-400 uppercase">Under Review</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.under_review_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-purple-400 uppercase">Shortlisted</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.shortlisted_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-indigo-400 uppercase">Interview</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.interview_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-emerald-400 uppercase">Accepted</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.accepted_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-rose-400 uppercase">Rejected</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.rejected_applications}
                  </div>
                </div>

                <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
                  <span className="text-[11px] font-semibold text-slate-400 uppercase">Withdrawn</span>
                  <div className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                    {stats.withdrawn_applications}
                  </div>
                </div>
              </div>
            </div>

            {/* Recent Activity Section */}
            {activity && (
              <div className="p-6 rounded-3xl bg-slate-900/90 border border-slate-800 shadow-xl space-y-5">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
                  <div className="flex items-center gap-2">
                    <Clock className="w-4 h-4 text-indigo-400" />
                    <h2 className="text-sm font-bold text-white uppercase tracking-wider">
                      Recent Platform Activity
                    </h2>
                  </div>

                  <div className="flex items-center p-1 rounded-xl bg-slate-950/80 border border-slate-800">
                    <button
                      onClick={() => setActivityTab('applications')}
                      className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                        activityTab === 'applications'
                          ? 'bg-indigo-600 text-white shadow-sm'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      Applications ({activity.applications.length})
                    </button>
                    <button
                      onClick={() => setActivityTab('users')}
                      className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                        activityTab === 'users'
                          ? 'bg-indigo-600 text-white shadow-sm'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      Users ({activity.users.length})
                    </button>
                    <button
                      onClick={() => setActivityTab('jobs')}
                      className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                        activityTab === 'jobs'
                          ? 'bg-indigo-600 text-white shadow-sm'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      Jobs ({activity.jobs.length})
                    </button>
                    <button
                      onClick={() => setActivityTab('internships')}
                      className={`px-3 py-1 rounded-lg text-xs font-semibold transition-all ${
                        activityTab === 'internships'
                          ? 'bg-indigo-600 text-white shadow-sm'
                          : 'text-slate-400 hover:text-white'
                      }`}
                    >
                      Internships ({activity.internships.length})
                    </button>
                  </div>
                </div>

                {/* Tab: Applications */}
                {activityTab === 'applications' && (
                  <div className="space-y-2">
                    {activity.applications.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500 italic">
                        No recent applications recorded.
                      </div>
                    ) : (
                      activity.applications.map((app) => (
                        <div
                          key={app.id}
                          className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between gap-4 hover:border-slate-700 transition-colors"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <div className="w-8 h-8 rounded-lg bg-indigo-500/10 text-indigo-400 flex items-center justify-center text-xs font-bold flex-shrink-0">
                              {app.applicant_name.charAt(0)}
                            </div>
                            <div className="truncate">
                              <div className="text-xs font-bold text-white truncate">
                                {app.applicant_name}{' '}
                                <span className="font-normal text-slate-400">applied to</span>{' '}
                                <span className="text-indigo-300">{app.posting_title}</span>
                              </div>
                              <div className="text-[10px] text-slate-500 flex items-center gap-2 mt-0.5">
                                <span>{app.company_name}</span>
                                <span>•</span>
                                <span>{new Date(app.applied_at).toLocaleString()}</span>
                              </div>
                            </div>
                          </div>
                          <ApplicationStatusBadge status={app.status} size="sm" />
                        </div>
                      ))
                    )}
                  </div>
                )}

                {/* Tab: Users */}
                {activityTab === 'users' && (
                  <div className="space-y-2">
                    {activity.users.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500 italic">
                        No recent users recorded.
                      </div>
                    ) : (
                      activity.users.map((u) => (
                        <div
                          key={u.id}
                          className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between gap-4 hover:border-slate-700 transition-colors"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <div className="w-8 h-8 rounded-lg bg-blue-500/10 text-blue-400 flex items-center justify-center text-xs font-bold flex-shrink-0">
                              {u.full_name.charAt(0)}
                            </div>
                            <div className="truncate">
                              <div className="text-xs font-bold text-white truncate">{u.full_name}</div>
                              <div className="text-[10px] text-slate-500">{u.email}</div>
                            </div>
                          </div>

                          <div className="flex items-center gap-3">
                            <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-800 text-slate-300 border border-slate-700">
                              {u.role}
                            </span>
                            <span className="text-[10px] text-slate-500">
                              {new Date(u.created_at).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}

                {/* Tab: Jobs */}
                {activityTab === 'jobs' && (
                  <div className="space-y-2">
                    {activity.jobs.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500 italic">
                        No recent job postings recorded.
                      </div>
                    ) : (
                      activity.jobs.map((j) => (
                        <div
                          key={j.id}
                          className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between gap-4 hover:border-slate-700 transition-colors"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 text-emerald-400 flex items-center justify-center text-xs font-bold flex-shrink-0">
                              <Briefcase className="w-4 h-4" />
                            </div>
                            <div className="truncate">
                              <div className="text-xs font-bold text-white truncate">{j.title}</div>
                              <div className="text-[10px] text-slate-500">{j.company_name}</div>
                            </div>
                          </div>

                          <div className="flex items-center gap-2">
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                                j.is_published
                                  ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                                  : 'bg-slate-800 text-slate-400'
                              }`}
                            >
                              {j.is_published ? 'Published' : 'Draft'}
                            </span>
                            <span className="text-[10px] text-slate-500">
                              {new Date(j.created_at).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}

                {/* Tab: Internships */}
                {activityTab === 'internships' && (
                  <div className="space-y-2">
                    {activity.internships.length === 0 ? (
                      <div className="p-8 text-center text-xs text-slate-500 italic">
                        No recent internship postings recorded.
                      </div>
                    ) : (
                      activity.internships.map((i) => (
                        <div
                          key={i.id}
                          className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-between gap-4 hover:border-slate-700 transition-colors"
                        >
                          <div className="flex items-center gap-3 min-w-0">
                            <div className="w-8 h-8 rounded-lg bg-violet-500/10 text-violet-400 flex items-center justify-center text-xs font-bold flex-shrink-0">
                              <GraduationCap className="w-4 h-4" />
                            </div>
                            <div className="truncate">
                              <div className="text-xs font-bold text-white truncate">{i.title}</div>
                              <div className="text-[10px] text-slate-500">{i.company_name}</div>
                            </div>
                          </div>

                          <div className="flex items-center gap-2">
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-semibold ${
                                i.is_published
                                  ? 'bg-violet-500/10 text-violet-400 border border-violet-500/20'
                                  : 'bg-slate-800 text-slate-400'
                              }`}
                            >
                              {i.is_published ? 'Published' : 'Draft'}
                            </span>
                            <span className="text-[10px] text-slate-500">
                              {new Date(i.created_at).toLocaleDateString()}
                            </span>
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                )}
              </div>
            )}
          </>
        ) : null}
      </main>
    </div>
  );
}
