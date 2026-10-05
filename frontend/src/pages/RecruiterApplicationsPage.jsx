import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  CheckCircle2,
  AlertCircle,
  Loader2,
  FileText,
  Mail,
  Download,
  Kanban,
  List,
  Filter,
  RotateCcw,
  MessageSquare,
  ChevronRight,
} from 'lucide-react';
import applicationService from '../services/applicationService';
import jobService from '../services/jobService';
import internshipService from '../services/internshipService';
import ApplicationStatusBadge from '../components/applications/ApplicationStatusBadge';
import ApplicationStatusTimeline from '../components/applications/ApplicationStatusTimeline';
import PaginationControls from '../components/search/PaginationControls';

const STATUS_OPTIONS = [
  { label: 'All Statuses', value: '' },
  { label: 'Submitted', value: 'SUBMITTED' },
  { label: 'Under Review', value: 'UNDER_REVIEW' },
  { label: 'Shortlisted', value: 'SHORTLISTED' },
  { label: 'Interview', value: 'INTERVIEW' },
  { label: 'Accepted', value: 'ACCEPTED' },
  { label: 'Rejected', value: 'REJECTED' },
  { label: 'Withdrawn', value: 'WITHDRAWN' },
];

const PIPELINE_COLUMNS = [
  { id: 'SUBMITTED', label: 'Submitted', color: 'border-blue-500/40 text-blue-400 bg-blue-500/10' },
  { id: 'UNDER_REVIEW', label: 'Under Review', color: 'border-amber-500/40 text-amber-400 bg-amber-500/10' },
  { id: 'SHORTLISTED', label: 'Shortlisted', color: 'border-purple-500/40 text-purple-400 bg-purple-500/10' },
  { id: 'INTERVIEW', label: 'Interview', color: 'border-indigo-500/40 text-indigo-400 bg-indigo-500/10' },
  { id: 'ACCEPTED', label: 'Accepted', color: 'border-emerald-500/40 text-emerald-400 bg-emerald-500/10' },
  { id: 'REJECTED', label: 'Rejected', color: 'border-rose-500/40 text-rose-400 bg-rose-500/10' },
];

const VALID_TRANSITIONS = {
  SUBMITTED: ['UNDER_REVIEW', 'SHORTLISTED', 'REJECTED'],
  APPLIED: ['UNDER_REVIEW', 'SHORTLISTED', 'REJECTED'],
  UNDER_REVIEW: ['SHORTLISTED', 'INTERVIEW', 'REJECTED'],
  SHORTLISTED: ['INTERVIEW', 'ACCEPTED', 'REJECTED'],
  INTERVIEW: ['ACCEPTED', 'SHORTLISTED', 'REJECTED'],
  REJECTED: ['UNDER_REVIEW'], // Re-open workflow
  ACCEPTED: [],
  SELECTED: [],
  WITHDRAWN: [],
};

export default function RecruiterApplicationsPage() {
  const [viewMode, setViewMode] = useState('board'); // 'board' | 'table'
  const [applications, setApplications] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);

  // Filters
  const [statusFilter, setStatusFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [jobFilter, setJobFilter] = useState('');
  const [internshipFilter, setInternshipFilter] = useState('');

  // Dropdown options
  const [companyJobs, setCompanyJobs] = useState([]);
  const [companyInternships, setCompanyInternships] = useState([]);

  // UI state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionSuccess, setActionSuccess] = useState('');
  const [downloadingResumeId, setDownloadingResumeId] = useState(null);

  // Detail Modal state
  const [selectedApplication, setSelectedApplication] = useState(null);
  const [selectedAppHistory, setSelectedAppHistory] = useState([]);
  const [loadingAppDetail, setLoadingAppDetail] = useState(false);

  // Status Change Dialog state
  const [statusModalApp, setStatusModalApp] = useState(null);
  const [targetStatus, setTargetStatus] = useState('');
  const [statusComment, setStatusComment] = useState('');
  const [statusUpdating, setStatusUpdating] = useState(false);
  const [statusUpdateError, setStatusUpdateError] = useState(null);

  const pageSize = viewMode === 'board' ? 30 : 10;

  // Load recruiter's company jobs and internships for filtering
  useEffect(() => {
    const loadFilterOptions = async () => {
      try {
        const [jobsRes, internsRes] = await Promise.allSettled([
          jobService.getMyCompanyJobs({ page: 1, page_size: 50 }),
          internshipService.getMyCompanyInternships({ page: 1, page_size: 50 }),
        ]);
        if (jobsRes.status === 'fulfilled' && jobsRes.value?.items) {
          setCompanyJobs(jobsRes.value.items);
        }
        if (internsRes.status === 'fulfilled' && internsRes.value?.items) {
          setCompanyInternships(internsRes.value.items);
        }
      } catch {
        // Non-blocking filter population
      }
    };
    loadFilterOptions();
  }, []);

  const fetchApplications = async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        page_size: pageSize,
      };
      if (statusFilter) params.status = statusFilter;
      if (typeFilter) params.application_type = typeFilter;
      if (jobFilter) params.job_id = jobFilter;
      if (internshipFilter) params.internship_id = internshipFilter;

      const data = await applicationService.getCompanyApplications(params);
      setApplications(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
          err?.message ||
          'Failed to load company applications. Ensure you are associated with an active company.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
  }, [page, statusFilter, typeFilter, jobFilter, internshipFilter, viewMode]);

  const handleDownloadApplicationResume = async (app) => {
    if (!app?.resume_id && !app?.resume) return;
    setDownloadingResumeId(app.id);
    try {
      const filename =
        app.resume?.original_filename ||
        app.resume_filename ||
        `resume_candidate_${app.id}.pdf`;
      await applicationService.downloadApplicationResume(app.id, filename);
    } catch (err) {
      setError(err?.message || 'Failed to download candidate resume.');
    } finally {
      setDownloadingResumeId(null);
    }
  };

  const openStatusModal = (app, defaultNext = '') => {
    setStatusModalApp(app);
    const valid = VALID_TRANSITIONS[app.status ? app.status.toUpperCase() : 'SUBMITTED'] || [];
    setTargetStatus(defaultNext || valid[0] || '');
    setStatusComment('');
    setStatusUpdateError(null);
  };

  const handleConfirmStatusChange = async (e) => {
    e.preventDefault();
    if (!statusModalApp || !targetStatus) return;

    setStatusUpdating(true);
    setStatusUpdateError(null);
    try {
      const updated = await applicationService.updateApplicationStatus(
        statusModalApp.id,
        targetStatus,
        statusComment.trim() || null
      );

      // Update in applications list
      setApplications((prev) =>
        prev.map((app) => (app.id === statusModalApp.id ? updated : app))
      );

      // Update in selectedApplication modal if open
      if (selectedApplication?.id === statusModalApp.id) {
        setSelectedApplication(updated);
        if (updated.status_history) {
          setSelectedAppHistory(updated.status_history);
        }
      }

      setActionSuccess(
        `Application #${statusModalApp.id} status updated to ${targetStatus.replace('_', ' ')}.`
      );
      setTimeout(() => setActionSuccess(''), 4000);
      setStatusModalApp(null);
    } catch (err) {
      setStatusUpdateError(
        err?.response?.data?.detail ||
          err?.message ||
          'Failed to update application status. Transition may not be allowed.'
      );
    } finally {
      setStatusUpdating(false);
    }
  };

  const openDetailModal = async (app) => {
    setSelectedApplication(app);
    setSelectedAppHistory(app.status_history || []);
    setLoadingAppDetail(true);
    try {
      const [fullApp, history] = await Promise.allSettled([
        applicationService.getApplication(app.id),
        applicationService.getApplicationHistory(app.id),
      ]);
      if (fullApp.status === 'fulfilled') {
        setSelectedApplication(fullApp.value);
      }
      if (history.status === 'fulfilled') {
        setSelectedAppHistory(history.value || []);
      } else if (fullApp.status === 'fulfilled' && fullApp.value.status_history) {
        setSelectedAppHistory(fullApp.value.status_history);
      }
    } catch {
      // Keep baseline application data
    } finally {
      setLoadingAppDetail(false);
    }
  };

  const clearFilters = () => {
    setStatusFilter('');
    setTypeFilter('');
    setJobFilter('');
    setInternshipFilter('');
    setPage(1);
  };

  const hasActiveFilters = Boolean(statusFilter || typeFilter || jobFilter || internshipFilter);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 mb-2">
            <Users className="w-3.5 h-3.5" />
            <span>Recruiter Candidate Management</span>
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            Application Pipeline
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Track candidates through recruitment stages, review cover letters & resumes, and update application statuses.
          </p>
        </div>

        <div className="flex items-center gap-3">
          {/* View Mode Toggle */}
          <div className="flex items-center p-1 rounded-xl bg-slate-900 border border-slate-800">
            <button
              onClick={() => setViewMode('board')}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'board'
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
              title="Pipeline Board View"
            >
              <Kanban className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Pipeline Board</span>
            </button>
            <button
              onClick={() => setViewMode('table')}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                viewMode === 'table'
                  ? 'bg-indigo-600 text-white shadow-sm'
                  : 'text-slate-400 hover:text-white'
              }`}
              title="Table View"
            >
              <List className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Table View</span>
            </button>
          </div>

          <Link
            to="/recruiter/jobs"
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 hover:text-white transition-colors"
          >
            Manage Jobs
          </Link>
          <Link
            to="/recruiter/internships"
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-300 hover:text-white transition-colors"
          >
            Manage Internships
          </Link>
        </div>
      </div>

      {/* Notifications */}
      {actionSuccess && (
        <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3 animate-fade-in">
          <CheckCircle2 className="w-5 h-5 flex-shrink-0 text-emerald-400" />
          <span>{actionSuccess}</span>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-3 animate-fade-in">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Filter Toolbar */}
      <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-4 shadow-lg space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-400">
              <Filter className="w-3.5 h-3.5 text-indigo-400" />
              <span>Filters:</span>
            </div>

            {/* Status Filter */}
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              {STATUS_OPTIONS.map((opt) => (
                <option key={opt.value} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>

            {/* Type Filter */}
            <select
              value={typeFilter}
              onChange={(e) => {
                setTypeFilter(e.target.value);
                if (e.target.value === 'JOB') setInternshipFilter('');
                if (e.target.value === 'INTERNSHIP') setJobFilter('');
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Types</option>
              <option value="JOB">Jobs Only</option>
              <option value="INTERNSHIP">Internships Only</option>
            </select>

            {/* Job Filter */}
            {typeFilter !== 'INTERNSHIP' && companyJobs.length > 0 && (
              <select
                value={jobFilter}
                onChange={(e) => {
                  setJobFilter(e.target.value);
                  setPage(1);
                }}
                className="px-3 py-1.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500 max-w-[200px] truncate"
              >
                <option value="">All Jobs</option>
                {companyJobs.map((j) => (
                  <option key={j.id} value={j.id}>
                    {j.title}
                  </option>
                ))}
              </select>
            )}

            {/* Internship Filter */}
            {typeFilter !== 'JOB' && companyInternships.length > 0 && (
              <select
                value={internshipFilter}
                onChange={(e) => {
                  setInternshipFilter(e.target.value);
                  setPage(1);
                }}
                className="px-3 py-1.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500 max-w-[200px] truncate"
              >
                <option value="">All Internships</option>
                {companyInternships.map((i) => (
                  <option key={i.id} value={i.id}>
                    {i.title}
                  </option>
                ))}
              </select>
            )}

            {/* Clear filters button */}
            {hasActiveFilters && (
              <button
                onClick={clearFilters}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl border border-slate-700 text-slate-400 hover:text-white text-xs transition-colors"
              >
                <RotateCcw className="w-3 h-3" />
                <span>Reset</span>
              </button>
            )}
          </div>

          <div className="text-xs text-slate-400 font-medium">
            Showing <span className="text-white font-bold">{applications.length}</span> of{' '}
            <span className="text-white font-bold">{total}</span> total applications
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-9 h-9 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading applications pipeline...</p>
        </div>
      ) : applications.length === 0 ? (
        <div className="bg-slate-900/60 rounded-3xl border border-slate-800 p-12 text-center space-y-4">
          <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto">
            <Users className="w-8 h-8" />
          </div>
          <h3 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
            No Applications Found
          </h3>
          <p className="text-slate-400 text-sm max-w-md mx-auto">
            {hasActiveFilters
              ? 'No candidates match the specified filter criteria. Try resetting filters.'
              : 'Your company currently has no candidate applications.'}
          </p>
          {hasActiveFilters && (
            <button
              onClick={clearFilters}
              className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white transition-colors"
            >
              Clear All Filters
            </button>
          )}
        </div>
      ) : viewMode === 'board' ? (
        /* ================= 1. PIPELINE KANBAN BOARD VIEW ================= */
        <div className="space-y-6">
          <div className="overflow-x-auto pb-4">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4 min-w-[1200px]">
              {PIPELINE_COLUMNS.map((col) => {
                const columnApps = applications.filter((app) => {
                  const norm = (app.status || '').toUpperCase();
                  if (col.id === 'SUBMITTED') return norm === 'SUBMITTED' || norm === 'APPLIED';
                  if (col.id === 'ACCEPTED') return norm === 'ACCEPTED' || norm === 'SELECTED';
                  return norm === col.id;
                });

                return (
                  <div
                    key={col.id}
                    className="flex flex-col rounded-2xl bg-slate-950/70 border border-slate-800/80 min-h-[500px]"
                  >
                    {/* Column Header */}
                    <div className="p-3.5 border-b border-slate-800 flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span
                          className={`w-2.5 h-2.5 rounded-full ${
                            col.id === 'ACCEPTED'
                              ? 'bg-emerald-500'
                              : col.id === 'REJECTED'
                              ? 'bg-rose-500'
                              : col.id === 'INTERVIEW'
                              ? 'bg-indigo-500'
                              : col.id === 'SHORTLISTED'
                              ? 'bg-purple-500'
                              : col.id === 'UNDER_REVIEW'
                              ? 'bg-amber-500'
                              : 'bg-blue-500'
                          }`}
                        />
                        <h3 className="text-xs font-bold text-white uppercase tracking-wider">
                          {col.label}
                        </h3>
                      </div>
                      <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-slate-900 border border-slate-700 text-slate-300">
                        {columnApps.length}
                      </span>
                    </div>

                    {/* Column Cards Container */}
                    <div className="p-3 space-y-3 flex-1 overflow-y-auto max-h-[700px]">
                      {columnApps.length === 0 ? (
                        <div className="h-32 flex items-center justify-center text-center text-xs text-slate-600 italic">
                          No applications
                        </div>
                      ) : (
                        columnApps.map((app) => {
                          const isJob = app.job_id !== null;
                          const posting = app.posting || app.job || app.internship;
                          const postingTitle =
                            posting?.title || (isJob ? 'Job Opening' : 'Internship');
                          const applicant = app.applicant || app.user;
                          const applicantName =
                            app.applicant_name_snapshot || applicant?.full_name || 'Candidate';
                          const hasResume = Boolean(app.resume_id || app.resume);
                          const transitions =
                            VALID_TRANSITIONS[(app.status || '').toUpperCase()] || [];

                          return (
                            <div
                              key={app.id}
                              className="p-3.5 rounded-xl bg-slate-900/90 border border-slate-800/90 hover:border-slate-700 shadow-md space-y-3 transition-all group"
                            >
                              {/* Candidate Info */}
                              <div className="flex items-start justify-between gap-2">
                                <div className="flex items-center gap-2 min-w-0">
                                  <div className="w-7 h-7 rounded-lg bg-indigo-600/30 border border-indigo-500/30 text-indigo-300 font-bold text-xs flex items-center justify-center flex-shrink-0">
                                    {applicantName.charAt(0)}
                                  </div>
                                  <div className="min-w-0">
                                    <div className="text-xs font-bold text-white truncate">
                                      {applicantName}
                                    </div>
                                    <div className="text-[10px] text-slate-500 truncate">
                                      #{app.id} • {new Date(app.applied_at).toLocaleDateString()}
                                    </div>
                                  </div>
                                </div>

                                <span
                                  className={`px-1.5 py-0.5 rounded text-[9px] font-bold uppercase tracking-wider ${
                                    isJob
                                      ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                                      : 'bg-violet-500/10 text-violet-400 border border-violet-500/20'
                                  }`}
                                >
                                  {isJob ? 'Job' : 'Intern'}
                                </span>
                              </div>

                              {/* Posting Title */}
                              <div className="text-xs text-slate-300 font-medium truncate">
                                {postingTitle}
                              </div>

                              {/* Latest Review Note if present */}
                              {app.latest_status_change?.comment && (
                                <div className="text-[10px] text-slate-400 bg-slate-950/60 p-2 rounded-lg border border-slate-800/80 truncate flex items-center gap-1.5">
                                  <MessageSquare className="w-3 h-3 text-indigo-400 flex-shrink-0" />
                                  <span className="truncate">{app.latest_status_change.comment}</span>
                                </div>
                              )}

                              {/* Action Footer */}
                              <div className="pt-2 border-t border-slate-800/80 flex items-center justify-between gap-2">
                                <div className="flex items-center gap-1.5">
                                  {hasResume && (
                                    <button
                                      onClick={() => handleDownloadApplicationResume(app)}
                                      disabled={downloadingResumeId === app.id}
                                      className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors"
                                      title="Download attached resume"
                                    >
                                      {downloadingResumeId === app.id ? (
                                        <Loader2 className="w-3 h-3 animate-spin text-indigo-400" />
                                      ) : (
                                        <Download className="w-3 h-3" />
                                      )}
                                    </button>
                                  )}

                                  <button
                                    onClick={() => openDetailModal(app)}
                                    className="px-2 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white text-[11px] font-semibold transition-colors"
                                  >
                                    Review
                                  </button>
                                </div>

                                {/* Status Update Control */}
                                {transitions.length > 0 && app.status !== 'WITHDRAWN' && (
                                  <button
                                    onClick={() => openStatusModal(app)}
                                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-[11px] font-semibold transition-all shadow-sm shadow-indigo-600/20"
                                  >
                                    <span>Advance</span>
                                    <ChevronRight className="w-3 h-3" />
                                  </button>
                                )}
                              </div>
                            </div>
                          );
                        })
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Pagination */}
          <div className="p-4 rounded-2xl bg-slate-900/90 border border-slate-800">
            <PaginationControls
              page={page}
              totalPages={totalPages}
              total={total}
              pageSize={pageSize}
              onPageChange={(p) => setPage(p)}
            />
          </div>
        </div>
      ) : (
        /* ================= 2. TABULAR LIST VIEW ================= */
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 shadow-xl overflow-hidden space-y-0">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/70 border-b border-slate-800 text-xs text-slate-400 uppercase font-semibold">
                <tr>
                  <th className="px-6 py-4">Applicant</th>
                  <th className="px-6 py-4">Target Position</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Resume</th>
                  <th className="px-6 py-4">Applied Date</th>
                  <th className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {applications.map((app) => {
                  const isJob = app.job_id !== null;
                  const posting = app.posting || app.job || app.internship;
                  const postingTitle = posting?.title || (isJob ? 'Job Opening' : 'Internship');
                  const applicant = app.applicant || app.user;
                  const applicantName =
                    app.applicant_name_snapshot || applicant?.full_name || 'Candidate';
                  const applicantEmail =
                    app.applicant_email_snapshot || applicant?.email || 'N/A';
                  const hasResume = Boolean(app.resume_id || app.resume);
                  const transitions =
                    VALID_TRANSITIONS[(app.status || '').toUpperCase()] || [];

                  return (
                    <tr key={app.id} className="hover:bg-slate-800/40 transition-colors">
                      {/* Candidate info */}
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                            {applicantName.charAt(0)}
                          </div>
                          <div>
                            <div className="font-semibold text-white">{applicantName}</div>
                            <div className="text-xs text-slate-400 flex items-center gap-1">
                              <Mail className="w-3 h-3 text-slate-500" />
                              <span>{applicantEmail}</span>
                            </div>
                          </div>
                        </div>
                      </td>

                      {/* Position */}
                      <td className="px-6 py-4">
                        <div className="space-y-1">
                          <span
                            className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold uppercase ${
                              isJob
                                ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                                : 'bg-violet-500/10 text-violet-400 border border-violet-500/20'
                            }`}
                          >
                            {isJob ? 'Job' : 'Internship'}
                          </span>
                          <div className="font-medium text-slate-200 truncate max-w-xs">
                            {postingTitle}
                          </div>
                        </div>
                      </td>

                      {/* Status */}
                      <td className="px-6 py-4">
                        <ApplicationStatusBadge status={app.status} />
                      </td>

                      {/* Resume */}
                      <td className="px-6 py-4">
                        {hasResume ? (
                          <button
                            onClick={() => handleDownloadApplicationResume(app)}
                            disabled={downloadingResumeId === app.id}
                            className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 hover:bg-indigo-500/20 text-xs font-semibold transition-colors"
                          >
                            {downloadingResumeId === app.id ? (
                              <Loader2 className="w-3 h-3 animate-spin" />
                            ) : (
                              <Download className="w-3 h-3" />
                            )}
                            <span>Resume</span>
                          </button>
                        ) : (
                          <span className="text-xs text-slate-500 italic">Snapshot only</span>
                        )}
                      </td>

                      {/* Applied Date */}
                      <td className="px-6 py-4 text-xs text-slate-400">
                        {new Date(app.applied_at).toLocaleDateString()}
                      </td>

                      {/* Actions */}
                      <td className="px-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {transitions.length > 0 && app.status !== 'WITHDRAWN' ? (
                            <button
                              onClick={() => openStatusModal(app)}
                              className="px-3 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-all shadow-sm shadow-indigo-600/20"
                            >
                              Update Status
                            </button>
                          ) : (
                            <span className="text-xs text-slate-500 italic">
                              {app.status === 'WITHDRAWN' ? 'Withdrawn' : 'Finalized'}
                            </span>
                          )}

                          <button
                            onClick={() => openDetailModal(app)}
                            className="px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 hover:text-white transition-colors"
                          >
                            Details
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-slate-800">
            <PaginationControls
              page={page}
              totalPages={totalPages}
              total={total}
              pageSize={pageSize}
              onPageChange={(p) => setPage(p)}
            />
          </div>
        </div>
      )}

      {/* ================= 3. APPLICATION DETAIL / REVIEW MODAL ================= */}
      {selectedApplication && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-3xl bg-slate-900 border border-slate-800 rounded-3xl p-6 md:p-8 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto">
            {/* Header */}
            <div className="flex items-start justify-between gap-4 border-b border-slate-800 pb-4">
              <div>
                <div className="inline-flex items-center gap-2 text-xs font-semibold text-indigo-400 mb-1">
                  <span>Application #{selectedApplication.id}</span>
                  <span>•</span>
                  <span>Submitted {new Date(selectedApplication.applied_at).toLocaleDateString()}</span>
                </div>
                <h3 className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                  {selectedApplication.applicant_name_snapshot ||
                    selectedApplication.applicant?.full_name ||
                    'Candidate'}
                </h3>
                <div className="text-xs text-slate-400 flex items-center gap-3 mt-1">
                  <span className="flex items-center gap-1">
                    <Mail className="w-3.5 h-3.5 text-slate-500" />
                    {selectedApplication.applicant_email_snapshot ||
                      selectedApplication.applicant?.email}
                  </span>
                  {selectedApplication.applicant?.phone && (
                    <span>• {selectedApplication.applicant.phone}</span>
                  )}
                </div>
              </div>

              <button
                onClick={() => setSelectedApplication(null)}
                className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              >
                ✕
              </button>
            </div>

            {/* Position details */}
            <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div className="space-y-1">
                <span className="text-xs text-slate-500 uppercase font-semibold">Position Applied</span>
                <div className="text-base font-bold text-white">
                  {selectedApplication.posting?.title ||
                    selectedApplication.job?.title ||
                    selectedApplication.internship?.title ||
                    'Position'}
                </div>
                <div className="text-xs text-slate-400">
                  {selectedApplication.posting?.company_name || 'Your Company'}
                </div>
              </div>

              <div className="flex items-center gap-3">
                <ApplicationStatusBadge status={selectedApplication.status} size="lg" />
                {VALID_TRANSITIONS[(selectedApplication.status || '').toUpperCase()]?.length > 0 &&
                  selectedApplication.status !== 'WITHDRAWN' && (
                    <button
                      onClick={() => openStatusModal(selectedApplication)}
                      className="px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 transition-all"
                    >
                      Update Status
                    </button>
                  )}
              </div>
            </div>

            {/* Cover Letter */}
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-indigo-400" />
                <span>Applicant Cover Letter</span>
              </h4>
              {selectedApplication.cover_letter ? (
                <div className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800 text-sm text-slate-200 leading-relaxed whitespace-pre-line font-mono">
                  {selectedApplication.cover_letter}
                </div>
              ) : (
                <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800 text-xs text-slate-500 italic">
                  Candidate did not provide a cover letter.
                </div>
              )}
            </div>

            {/* Attached Resume */}
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-indigo-400" />
                <span>Attached Resume</span>
              </h4>

              {selectedApplication.resume || selectedApplication.resume_id ? (
                <div className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3 overflow-hidden">
                    <div className="p-2.5 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                      <FileText className="w-5 h-5" />
                    </div>
                    <div className="truncate">
                      <div className="text-sm font-semibold text-white truncate">
                        {selectedApplication.resume?.original_filename ||
                          selectedApplication.resume_filename ||
                          'candidate_resume.pdf'}
                      </div>
                      <div className="flex items-center gap-2 text-xs text-slate-400 pt-0.5">
                        <span className="uppercase text-[10px] font-semibold text-slate-300">
                          {selectedApplication.resume?.file_extension?.replace('.', '') ||
                            selectedApplication.resume_type?.split('/')?.[1] ||
                            'PDF'}
                        </span>
                        {selectedApplication.resume?.file_size ? (
                          <>
                            <span>•</span>
                            <span>
                              {selectedApplication.resume.file_size > 1024 * 1024
                                ? `${(selectedApplication.resume.file_size / (1024 * 1024)).toFixed(2)} MB`
                                : `${(selectedApplication.resume.file_size / 1024).toFixed(1)} KB`}
                            </span>
                          </>
                        ) : null}
                      </div>
                    </div>
                  </div>

                  <button
                    onClick={() => handleDownloadApplicationResume(selectedApplication)}
                    disabled={downloadingResumeId === selectedApplication.id}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 transition-all flex-shrink-0"
                  >
                    {downloadingResumeId === selectedApplication.id ? (
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    ) : (
                      <Download className="w-3.5 h-3.5" />
                    )}
                    <span>Download Attached Resume</span>
                  </button>
                </div>
              ) : (
                <div className="p-3.5 rounded-xl bg-slate-950/40 border border-slate-800 text-xs text-slate-500 italic">
                  No resume file was attached to this application (Profile snapshot was used).
                </div>
              )}
            </div>

            {/* Application Status History Timeline */}
            <div className="pt-2 border-t border-slate-800">
              {loadingAppDetail ? (
                <div className="p-6 text-center text-xs text-slate-500">
                  <Loader2 className="w-5 h-5 animate-spin mx-auto mb-2 text-indigo-400" />
                  Loading status history audit trail...
                </div>
              ) : (
                <ApplicationStatusTimeline
                  history={selectedAppHistory}
                  currentStatus={selectedApplication.status}
                />
              )}
            </div>

            {/* Footer */}
            <div className="flex justify-end pt-2 border-t border-slate-800">
              <button
                onClick={() => setSelectedApplication(null)}
                className="px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ================= 4. STATUS UPDATE DIALOG MODAL ================= */}
      {statusModalApp && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4">
            <div className="flex items-start justify-between gap-3 border-b border-slate-800 pb-3">
              <div>
                <span className="text-[10px] font-bold text-indigo-400 uppercase tracking-wider">
                  Update Candidate Stage
                </span>
                <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">
                  {statusModalApp.applicant_name_snapshot ||
                    statusModalApp.applicant?.full_name ||
                    'Candidate'}
                </h3>
              </div>
              <button
                onClick={() => setStatusModalApp(null)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                ✕
              </button>
            </div>

            {statusUpdateError && (
              <div className="p-3 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 flex-shrink-0" />
                <span>{statusUpdateError}</span>
              </div>
            )}

            <form onSubmit={handleConfirmStatusChange} className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1">
                  Current Status:
                </label>
                <div className="mb-3">
                  <ApplicationStatusBadge status={statusModalApp.status} />
                </div>

                <label className="text-xs font-semibold text-slate-300 block mb-1">
                  Select New Status <span className="text-rose-400">*</span>
                </label>
                <select
                  value={targetStatus}
                  onChange={(e) => setTargetStatus(e.target.value)}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
                  required
                >
                  {(VALID_TRANSITIONS[(statusModalApp.status || '').toUpperCase()] || []).map((t) => (
                    <option key={t} value={t}>
                      {t.replace('_', ' ')}
                    </option>
                  ))}
                </select>
                <p className="text-[10px] text-slate-500 mt-1">
                  Available transitions are enforced according to the hiring pipeline workflow.
                </p>
              </div>

              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1">
                  Reviewer Notes / Comment <span className="text-slate-500 font-normal">(Optional)</span>
                </label>
                <textarea
                  value={statusComment}
                  onChange={(e) => setStatusComment(e.target.value)}
                  maxLength={1000}
                  rows={3}
                  placeholder="e.g., Shortlisted for technical round; Scheduled phone screen for Friday 2pm"
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500 resize-none"
                />
                <div className="text-[10px] text-slate-500 text-right">
                  {statusComment.length}/1000
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setStatusModalApp(null)}
                  className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
                >
                  Cancel
                </button>

                <button
                  type="submit"
                  disabled={statusUpdating || !targetStatus}
                  className="inline-flex items-center gap-1.5 px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold shadow-lg shadow-indigo-600/30 transition-all"
                >
                  {statusUpdating ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Updating...</span>
                    </>
                  ) : (
                    <span>Confirm Status Change</span>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
