import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Briefcase,
  GraduationCap,
  Building2,
  Calendar,
  Clock,
  ArrowRight,
  Archive,
  AlertCircle,
  Loader2,
  FileText,
  Search,
  CheckCircle2,
} from 'lucide-react';
import applicationService from '../services/applicationService';
import ApplicationStatusBadge from '../components/applications/ApplicationStatusBadge';
import PaginationControls from '../components/search/PaginationControls';

const STATUS_FILTERS = [
  { label: 'All', value: '' },
  { label: 'Submitted', value: 'SUBMITTED' },
  { label: 'Under Review', value: 'UNDER_REVIEW' },
  { label: 'Shortlisted', value: 'SHORTLISTED' },
  { label: 'Interview', value: 'INTERVIEW' },
  { label: 'Accepted', value: 'ACCEPTED' },
  { label: 'Rejected', value: 'REJECTED' },
  { label: 'Withdrawn', value: 'WITHDRAWN' },
];

export default function ApplicationsPage() {
  const [applications, setApplications] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionSuccess, setActionSuccess] = useState('');
  const [withdrawingId, setWithdrawingId] = useState(null);
  const [confirmWithdrawModal, setConfirmWithdrawModal] = useState(null);

  const pageSize = 10;

  const fetchApplications = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        page_size: pageSize,
      };
      if (statusFilter) {
        params.status = statusFilter;
      }
      const data = await applicationService.getMyApplications(params);
      setApplications(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to load your applications.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
  }, [page, statusFilter]);

  const handleWithdraw = async (applicationId) => {
    setWithdrawingId(applicationId);
    setError(null);
    try {
      await applicationService.withdrawApplication(applicationId);
      setActionSuccess('Application successfully withdrawn.');
      setConfirmWithdrawModal(null);
      fetchApplications();
      setTimeout(() => setActionSuccess(''), 5000);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to withdraw application.');
    } finally {
      setWithdrawingId(null);
    }
  };

  const isTerminal = (status) => {
    const s = status ? status.toUpperCase() : '';
    return s === 'WITHDRAWN' || s === 'ACCEPTED' || s === 'SELECTED' || s === 'REJECTED';
  };

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 mb-2">
            <FileText className="w-3.5 h-3.5" />
            <span>Candidate Portal</span>
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            My Applications
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Track and manage your submitted job and internship applications.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            to="/jobs"
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 hover:text-white transition-colors"
          >
            Explore Jobs
          </Link>
          <Link
            to="/internships"
            className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white transition-colors shadow-lg shadow-indigo-600/25"
          >
            Explore Internships
          </Link>
        </div>
      </div>

      {/* Success Notification */}
      {actionSuccess && (
        <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3 animate-fade-in">
          <CheckCircle2 className="w-5 h-5 flex-shrink-0 text-emerald-400" />
          <span>{actionSuccess}</span>
        </div>
      )}

      {/* Error Alert */}
      {error && (
        <div className="p-4 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-3 animate-fade-in">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Status Filter Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2 scrollbar-none">
        {STATUS_FILTERS.map((filter) => {
          const active = statusFilter === filter.value;
          return (
            <button
              key={filter.value}
              onClick={() => {
                setStatusFilter(filter.value);
                setPage(1);
              }}
              className={`px-3.5 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap transition-all ${
                active
                  ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/25'
                  : 'bg-slate-900/80 text-slate-400 hover:text-slate-200 hover:bg-slate-800 border border-slate-800'
              }`}
            >
              {filter.label}
            </button>
          );
        })}
      </div>

      {/* Applications List */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading your applications...</p>
        </div>
      ) : applications.length === 0 ? (
        <div className="bg-slate-900/60 rounded-3xl border border-slate-800 p-12 text-center space-y-4">
          <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto">
            <Search className="w-8 h-8" />
          </div>
          <h3 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
            No Applications Found
          </h3>
          <p className="text-slate-400 text-sm max-w-md mx-auto">
            {statusFilter
              ? `You do not have any applications currently marked as "${statusFilter.replace('_', ' ')}".`
              : "You haven't submitted any job or internship applications yet."}
          </p>
          <div className="pt-2">
            <Link
              to="/jobs"
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all"
            >
              <Briefcase className="w-4 h-4" />
              <span>Browse Open Positions</span>
            </Link>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Showing {applications.length} of {total} {total === 1 ? 'application' : 'applications'}
          </div>

          <div className="space-y-3">
            {applications.map((app) => {
              const isJob = app.job_id !== null;
              const posting = app.posting || (app.job || app.internship);
              const postingTitle = posting?.title || (isJob ? 'Job Opening' : 'Internship Cohort');
              const companyName = posting?.company_name || posting?.company?.name || 'Company';
              const location = posting?.location || 'Remote';
              const appliedDate = app.applied_at
                ? new Date(app.applied_at).toLocaleDateString(undefined, {
                    year: 'numeric',
                    month: 'short',
                    day: 'numeric',
                  })
                : 'Recently';

              return (
                <div
                  key={app.id}
                  className="bg-slate-900/90 rounded-2xl border border-slate-800 p-5 md:p-6 hover:border-slate-700 transition-all shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4"
                >
                  {/* Left: Info */}
                  <div className="space-y-2 flex-1 min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <span
                        className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-md text-[11px] font-semibold uppercase tracking-wider ${
                          isJob
                            ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                            : 'bg-violet-500/10 text-violet-400 border border-violet-500/20'
                        }`}
                      >
                        {isJob ? <Briefcase className="w-3 h-3" /> : <GraduationCap className="w-3 h-3" />}
                        <span>{isJob ? 'Job' : 'Internship'}</span>
                      </span>

                      <ApplicationStatusBadge status={app.status} />

                      {app.withdrawn_at && (
                        <span className="text-[11px] text-slate-500">
                          Withdrawn on {new Date(app.withdrawn_at).toLocaleDateString()}
                        </span>
                      )}
                    </div>

                    <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans'] truncate">
                      {postingTitle}
                    </h3>

                    <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
                      <span className="inline-flex items-center gap-1 font-medium text-slate-300">
                        <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                        {companyName}
                      </span>
                      <span>•</span>
                      <span>{location}</span>
                      <span>•</span>
                      <span className="inline-flex items-center gap-1">
                        <Calendar className="w-3.5 h-3.5" />
                        Applied {appliedDate}
                      </span>
                    </div>

                    {app.cover_letter && (
                      <p className="text-xs text-slate-400 line-clamp-1 italic bg-slate-950/40 p-2 rounded-lg border border-slate-800/60 max-w-2xl">
                        "{app.cover_letter}"
                      </p>
                    )}
                  </div>

                  {/* Right: Actions */}
                  <div className="flex items-center gap-2 self-start md:self-center">
                    <Link
                      to={`/applications/${app.id}`}
                      className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 hover:text-white text-xs font-semibold transition-colors"
                    >
                      <span>View Details</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>

                    {!isTerminal(app.status) && (
                      <button
                        onClick={() => setConfirmWithdrawModal(app.id)}
                        disabled={withdrawingId === app.id}
                        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl border border-rose-500/20 text-rose-400 hover:bg-rose-500/10 text-xs font-semibold transition-colors disabled:opacity-50"
                      >
                        <Archive className="w-3.5 h-3.5" />
                        <span>Withdraw</span>
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Pagination */}
          <div className="pt-4">
            <PaginationControls
              page={page}
              totalPages={totalPages}
              total={total}
              pageSize={pageSize}
              onPageChange={(newPage) => setPage(newPage)}
            />
          </div>
        </div>
      )}

      {/* Confirmation Modal for Withdrawal */}
      {confirmWithdrawModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4">
            <div className="w-12 h-12 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center">
              <Archive className="w-6 h-6" />
            </div>
            <h3 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
              Withdraw Application?
            </h3>
            <p className="text-slate-400 text-sm leading-relaxed">
              Are you sure you want to withdraw this application? Once withdrawn, the hiring team will be notified that you are no longer in consideration. This action cannot be undone.
            </p>
            <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
              <button
                type="button"
                onClick={() => setConfirmWithdrawModal(null)}
                className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
              >
                Keep Active
              </button>
              <button
                type="button"
                onClick={() => handleWithdraw(confirmWithdrawModal)}
                disabled={withdrawingId !== null}
                className="inline-flex items-center gap-1.5 px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-lg shadow-rose-600/30 transition-all"
              >
                {withdrawingId ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Withdrawing...</span>
                  </>
                ) : (
                  <span>Confirm Withdrawal</span>
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
