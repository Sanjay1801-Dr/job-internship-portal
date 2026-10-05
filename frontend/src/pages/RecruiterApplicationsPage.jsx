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
} from 'lucide-react';
import applicationService from '../services/applicationService';
import ApplicationStatusBadge from '../components/applications/ApplicationStatusBadge';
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

const VALID_TRANSITIONS = {
  SUBMITTED: ['UNDER_REVIEW', 'SHORTLISTED', 'REJECTED'],
  APPLIED: ['UNDER_REVIEW', 'SHORTLISTED', 'REJECTED'],
  UNDER_REVIEW: ['SHORTLISTED', 'INTERVIEW', 'REJECTED'],
  SHORTLISTED: ['INTERVIEW', 'ACCEPTED', 'REJECTED'],
  INTERVIEW: ['ACCEPTED', 'SHORTLISTED', 'REJECTED'],
  REJECTED: ['UNDER_REVIEW'], // Documented re-open workflow
  ACCEPTED: [],
  SELECTED: [],
  WITHDRAWN: [],
};

export default function RecruiterApplicationsPage() {
  const [applications, setApplications] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionSuccess, setActionSuccess] = useState('');
  const [updatingId, setUpdatingId] = useState(null);
  const [selectedApplication, setSelectedApplication] = useState(null);
  const [downloadingResumeId, setDownloadingResumeId] = useState(null);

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

  const pageSize = 10;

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

      const data = await applicationService.getCompanyApplications(params);
      setApplications(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
          'Failed to load company applications. Ensure you are associated with an active company.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchApplications();
  }, [page, statusFilter, typeFilter]);

  const handleStatusChange = async (applicationId, newStatus) => {
    setUpdatingId(applicationId);
    setError(null);
    try {
      const updated = await applicationService.updateApplicationStatus(applicationId, newStatus);
      setApplications((prev) =>
        prev.map((app) => (app.id === applicationId ? updated : app))
      );
      if (selectedApplication?.id === applicationId) {
        setSelectedApplication(updated);
      }
      setActionSuccess(`Application status updated to ${newStatus.replace('_', ' ')}.`);
      setTimeout(() => setActionSuccess(''), 4000);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update application status.');
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 mb-2">
            <Users className="w-3.5 h-3.5" />
            <span>Recruiter Candidate Management</span>
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            Candidate Applications
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Review incoming submissions, examine cover letters, and manage hiring pipeline statuses.
          </p>
        </div>

        <div className="flex items-center gap-3">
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

      {/* Filters Bar */}
      <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-4 shadow-lg flex flex-wrap items-center justify-between gap-4">
        <div className="flex flex-wrap items-center gap-3">
          {/* Status Filter */}
          <div className="flex items-center gap-2">
            <label className="text-xs font-semibold text-slate-400">Status:</label>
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
          </div>

          {/* Type Filter */}
          <div className="flex items-center gap-2">
            <label className="text-xs font-semibold text-slate-400">Target:</label>
            <select
              value={typeFilter}
              onChange={(e) => {
                setTypeFilter(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950/70 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Postings</option>
              <option value="JOB">Jobs Only</option>
              <option value="INTERNSHIP">Internships Only</option>
            </select>
          </div>
        </div>

        <div className="text-xs text-slate-400 font-medium">
          Total: <span className="text-white font-bold">{total}</span> applicants
        </div>
      </div>

      {/* Applications Table / Cards */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading applications...</p>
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
            {statusFilter || typeFilter
              ? 'No candidates match the specified filter criteria.'
              : 'Your company currently has no candidate applications.'}
          </p>
        </div>
      ) : (
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 shadow-xl overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/70 border-b border-slate-800 text-xs text-slate-400 uppercase font-semibold">
                <tr>
                  <th className="px-6 py-4">Applicant</th>
                  <th className="px-6 py-4">Position Applied</th>
                  <th className="px-6 py-4">Status</th>
                  <th className="px-6 py-4">Applied Date</th>
                  <th className="px-6 py-4 text-right">Actions / Review</th>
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
                  const currentStatus = app.status ? app.status.toUpperCase() : 'SUBMITTED';
                  const transitions = VALID_TRANSITIONS[currentStatus] || [];
                  const isWithdrawn = currentStatus === 'WITHDRAWN';

                  return (
                    <tr key={app.id} className="hover:bg-slate-800/40 transition-colors">
                      {/* Applicant info */}
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-3">
                          <div className="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center text-white text-xs font-bold">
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

                      {/* Position Applied */}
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

                      {/* Applied Date */}
                      <td className="px-6 py-4 text-xs text-slate-400">
                        {new Date(app.applied_at).toLocaleDateString()}
                      </td>

                      {/* Actions */}
                      <td className="px-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {/* Status Transition Select */}
                          {!isWithdrawn && transitions.length > 0 ? (
                            <select
                              disabled={updatingId === app.id}
                              value={app.status}
                              onChange={(e) => handleStatusChange(app.id, e.target.value)}
                              className="px-2.5 py-1.5 bg-slate-950/80 border border-slate-700/80 rounded-xl text-xs text-indigo-300 font-semibold focus:outline-none focus:border-indigo-500 transition-colors"
                            >
                              <option value={app.status} disabled>
                                Status: {app.status.replace('_', ' ')}
                              </option>
                              {transitions.map((t) => (
                                <option key={t} value={t}>
                                  Set to: {t.replace('_', ' ')}
                                </option>
                              ))}
                            </select>
                          ) : (
                            <span className="text-xs text-slate-500 italic">
                              {isWithdrawn ? 'Withdrawn' : 'Finalized'}
                            </span>
                          )}

                          <button
                            onClick={() => setSelectedApplication(app)}
                            className="px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 hover:text-white transition-colors"
                          >
                            Review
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

      {/* Application Detail Modal */}
      {selectedApplication && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
          <div className="w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-3xl p-6 md:p-8 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto">
            <div className="flex items-start justify-between gap-4 border-b border-slate-800 pb-4">
              <div>
                <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-400 mb-1">
                  <span>Application #{selectedApplication.id}</span>
                </div>
                <h3 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
                  {selectedApplication.applicant_name_snapshot ||
                    selectedApplication.applicant?.full_name ||
                    'Candidate'}
                </h3>
                <p className="text-xs text-slate-400">
                  {selectedApplication.applicant_email_snapshot ||
                    selectedApplication.applicant?.email}
                </p>
              </div>

              <button
                onClick={() => setSelectedApplication(null)}
                className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
              >
                ✕
              </button>
            </div>

            {/* Position details */}
            <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 space-y-2">
              <span className="text-xs text-slate-500 uppercase font-semibold">Position</span>
              <div className="text-base font-bold text-white">
                {selectedApplication.posting?.title ||
                  selectedApplication.job?.title ||
                  selectedApplication.internship?.title ||
                  'Posting'}
              </div>
              <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400">
                <ApplicationStatusBadge status={selectedApplication.status} />
                <span>•</span>
                <span>Submitted: {new Date(selectedApplication.applied_at).toLocaleString()}</span>
              </div>
            </div>

            {/* Cover Letter */}
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-indigo-400" />
                <span>Cover Letter</span>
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

            {/* Attached Resume (Phase 10) */}
            <div className="space-y-2">
              <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
                <FileText className="w-3.5 h-3.5 text-indigo-400" />
                <span>Attached Resume</span>
              </h4>

              {selectedApplication.resume || selectedApplication.resume_id ? (
                <div className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800 flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3 overflow-hidden">
                    <div className="p-2 rounded-xl bg-indigo-500/10 text-indigo-400">
                      <FileText className="w-4 h-4" />
                    </div>
                    <div className="truncate">
                      <div className="text-sm font-semibold text-white truncate">
                        {selectedApplication.resume?.original_filename || selectedApplication.resume_filename || 'candidate_resume.pdf'}
                      </div>
                      <div className="flex items-center gap-2 text-xs text-slate-400">
                        <span className="uppercase text-[10px] font-semibold text-slate-300">
                          {selectedApplication.resume?.file_extension?.replace('.', '') || selectedApplication.resume_type?.split('/')?.[1] || 'PDF'}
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
                    className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 transition-all flex-shrink-0"
                  >
                    {downloadingResumeId === selectedApplication.id ? (
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    ) : (
                      <Download className="w-3.5 h-3.5" />
                    )}
                    <span>Download Resume</span>
                  </button>
                </div>
              ) : (
                <div className="p-3.5 rounded-xl bg-slate-950/40 border border-slate-800 text-xs text-slate-500 italic">
                  Candidate did not attach a resume to this application.
                </div>
              )}
            </div>

            {/* Status Change CTA in Modal */}
            {selectedApplication.status !== 'WITHDRAWN' &&
              VALID_TRANSITIONS[selectedApplication.status]?.length > 0 && (
                <div className="p-4 rounded-2xl bg-indigo-950/20 border border-indigo-500/20 space-y-3">
                  <div className="text-xs font-semibold text-indigo-300">
                    Advance Candidate in Pipeline:
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {VALID_TRANSITIONS[selectedApplication.status].map((nextStatus) => (
                      <button
                        key={nextStatus}
                        onClick={() =>
                          handleStatusChange(selectedApplication.id, nextStatus)
                        }
                        disabled={updatingId === selectedApplication.id}
                        className="px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold transition-all shadow-md shadow-indigo-600/20"
                      >
                        Set to {nextStatus.replace('_', ' ')}
                      </button>
                    ))}
                  </div>
                </div>
              )}

            <div className="flex justify-end pt-2">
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
    </div>
  );
}
