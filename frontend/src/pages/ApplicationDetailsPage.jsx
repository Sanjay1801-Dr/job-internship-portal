import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Briefcase,
  GraduationCap,
  Building2,
  MapPin,
  Calendar,
  Archive,
  AlertCircle,
  Loader2,
  FileText,
  CheckCircle2,
  ExternalLink,
  Download,
} from 'lucide-react';
import applicationService from '../services/applicationService';
import ApplicationStatusBadge from '../components/applications/ApplicationStatusBadge';
import ApplicationStatusTimeline from '../components/applications/ApplicationStatusTimeline';

export default function ApplicationDetailsPage() {
  const { applicationId } = useParams();

  const [application, setApplication] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [withdrawing, setWithdrawing] = useState(false);
  const [confirmWithdrawModal, setConfirmWithdrawModal] = useState(false);
  const [withdrawReason, setWithdrawReason] = useState('');
  const [actionSuccess, setActionSuccess] = useState('');
  const [downloadingResume, setDownloadingResume] = useState(false);

  const handleDownloadResume = async () => {
    if (!application?.resume_id && !application?.resume) return;
    setDownloadingResume(true);
    try {
      const filename =
        application.resume?.original_filename ||
        application.resume_filename ||
        'application_resume.pdf';
      await applicationService.downloadApplicationResume(application.id, filename);
    } catch (err) {
      setError(err?.message || 'Failed to download attached resume.');
    } finally {
      setDownloadingResume(false);
    }
  };

  const fetchApplication = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await applicationService.getApplication(applicationId);
      setApplication(data);
      if (data.status_history && data.status_history.length > 0) {
        setHistory(data.status_history);
      } else {
        // Fetch explicit audit trail if not embedded
        try {
          const histData = await applicationService.getApplicationHistory(applicationId);
          setHistory(histData || []);
        } catch {
          setHistory([]);
        }
      }
    } catch (err) {
      setError(
        err?.response?.data?.detail ||
          'Failed to load application details or you are not authorized to view it.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (applicationId) {
      fetchApplication();
    }
  }, [applicationId]);

  const handleWithdraw = async () => {
    setWithdrawing(true);
    setError(null);
    try {
      const updated = await applicationService.withdrawApplication(
        applicationId,
        withdrawReason.trim() || null
      );
      setApplication(updated);
      if (updated.status_history) {
        setHistory(updated.status_history);
      } else {
        try {
          const histData = await applicationService.getApplicationHistory(applicationId);
          setHistory(histData || []);
        } catch {
          // ignore
        }
      }
      setConfirmWithdrawModal(false);
      setWithdrawReason('');
      setActionSuccess('Application has been successfully withdrawn.');
      setTimeout(() => setActionSuccess(''), 5000);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to withdraw application.');
    } finally {
      setWithdrawing(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-[60vh] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-9 h-9 text-indigo-500 animate-spin" />
        <p className="text-slate-400 text-sm">Loading application details...</p>
      </div>
    );
  }

  if (error || !application) {
    return (
      <div className="max-w-2xl mx-auto px-4 py-16 text-center space-y-4">
        <div className="w-16 h-16 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center mx-auto">
          <AlertCircle className="w-8 h-8" />
        </div>
        <h2 className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
          Application Error
        </h2>
        <p className="text-slate-400 text-sm max-w-md mx-auto">{error}</p>
        <div className="pt-2">
          <Link
            to="/applications"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to My Applications</span>
          </Link>
        </div>
      </div>
    );
  }

  const isJob = application.job_id !== null;
  const posting = application.posting || application.job || application.internship;
  const postingTitle = posting?.title || (isJob ? 'Job Opening' : 'Internship Cohort');
  const companyName = posting?.company_name || posting?.company?.name || 'Company';
  const location = posting?.location || 'Remote';
  const postingUrl = isJob
    ? `/jobs/${application.job_id}`
    : `/internships/${application.internship_id}`;

  const isTerminal =
    application.status === 'WITHDRAWN' ||
    application.status === 'ACCEPTED' ||
    application.status === 'SELECTED' ||
    application.status === 'REJECTED';

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      {/* Back button */}
      <div>
        <Link
          to="/applications"
          className="inline-flex items-center gap-2 text-xs font-semibold text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to My Applications</span>
        </Link>
      </div>

      {/* Success Notification */}
      {actionSuccess && (
        <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3">
          <CheckCircle2 className="w-5 h-5 flex-shrink-0 text-emerald-400" />
          <span>{actionSuccess}</span>
        </div>
      )}

      {/* Main Header Card */}
      <div className="bg-slate-900/90 rounded-3xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 border-b border-slate-800 pb-6">
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <span
                className={`inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md text-xs font-semibold uppercase tracking-wider ${
                  isJob
                    ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                    : 'bg-violet-500/10 text-violet-400 border border-violet-500/20'
                }`}
              >
                {isJob ? <Briefcase className="w-3.5 h-3.5" /> : <GraduationCap className="w-3.5 h-3.5" />}
                <span>{isJob ? 'Job Application' : 'Internship Application'}</span>
              </span>

              <ApplicationStatusBadge status={application.status} size="lg" />
            </div>

            <h1 className="text-2xl sm:text-3xl font-bold text-white font-['Plus_Jakarta_Sans']">
              {postingTitle}
            </h1>

            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 pt-1">
              <span className="inline-flex items-center gap-1.5 text-slate-300 font-medium">
                <Building2 className="w-4 h-4 text-indigo-400" />
                {companyName}
              </span>
              <span>•</span>
              <span className="inline-flex items-center gap-1">
                <MapPin className="w-4 h-4 text-slate-400" />
                {location}
              </span>
              <span>•</span>
              <span className="inline-flex items-center gap-1">
                <Calendar className="w-4 h-4" />
                Submitted {new Date(application.applied_at).toLocaleDateString()}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <Link
              to={postingUrl}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 hover:text-white transition-colors"
            >
              <span>View Original Listing</span>
              <ExternalLink className="w-3.5 h-3.5" />
            </Link>

            {!isTerminal && (
              <button
                onClick={() => setConfirmWithdrawModal(true)}
                className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl border border-rose-500/20 text-rose-400 hover:bg-rose-500/10 text-xs font-semibold transition-colors"
              >
                <Archive className="w-3.5 h-3.5" />
                <span>Withdraw Application</span>
              </button>
            )}
          </div>
        </div>

        {/* Status Meta Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-xs text-slate-500 uppercase font-semibold">Current Review Status</span>
            <div className="text-sm font-bold text-white flex items-center gap-2 pt-1">
              <ApplicationStatusBadge status={application.status} />
            </div>
          </div>

          <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-xs text-slate-500 uppercase font-semibold">Submission Date</span>
            <p className="text-sm font-bold text-white pt-1">
              {new Date(application.applied_at).toLocaleString()}
            </p>
          </div>

          <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800/80 space-y-1">
            <span className="text-xs text-slate-500 uppercase font-semibold">Last Updated</span>
            <p className="text-sm font-bold text-white pt-1">
              {new Date(application.updated_at).toLocaleString()}
            </p>
          </div>
        </div>

        {/* Application Status Timeline Component */}
        <div className="pt-2 border-t border-slate-800">
          <ApplicationStatusTimeline
            history={history}
            currentStatus={application.status}
          />
        </div>

        {/* Cover Letter Section */}
        <div className="space-y-3 pt-4 border-t border-slate-800">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider text-slate-400 flex items-center gap-2">
            <FileText className="w-4 h-4 text-indigo-400" />
            <span>Submitted Cover Letter</span>
          </h3>

          {application.cover_letter ? (
            <div className="p-5 rounded-2xl bg-slate-950/60 border border-slate-800 text-sm text-slate-300 leading-relaxed whitespace-pre-line font-mono">
              {application.cover_letter}
            </div>
          ) : (
            <p className="text-xs text-slate-500 italic p-4 rounded-xl bg-slate-950/40 border border-slate-800/60">
              No cover letter was submitted with this application.
            </p>
          )}
        </div>

        {/* Attached Resume Section (Phase 10) */}
        <div className="space-y-3 pt-2 border-t border-slate-800">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider text-slate-400 flex items-center gap-2">
            <FileText className="w-4 h-4 text-indigo-400" />
            <span>Attached Resume</span>
          </h3>

          {application.resume || application.resume_id ? (
            <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex items-center gap-3 overflow-hidden">
                <div className="p-2.5 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
                  <FileText className="w-5 h-5" />
                </div>
                <div className="truncate">
                  <div className="text-sm font-semibold text-white truncate">
                    {application.resume?.original_filename || application.resume_filename || 'Attached Resume'}
                  </div>
                  <div className="flex items-center gap-2 text-xs text-slate-400 pt-0.5">
                    <span className="uppercase text-[10px] font-semibold px-1.5 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300">
                      {application.resume?.file_extension?.replace('.', '') || application.resume_type?.split('/')?.[1] || 'PDF'}
                    </span>
                    {application.resume?.file_size ? (
                      <>
                        <span>•</span>
                        <span>
                          {application.resume.file_size > 1024 * 1024
                            ? `${(application.resume.file_size / (1024 * 1024)).toFixed(2)} MB`
                            : `${(application.resume.file_size / 1024).toFixed(1)} KB`}
                        </span>
                      </>
                    ) : null}
                  </div>
                </div>
              </div>

              <button
                onClick={handleDownloadResume}
                disabled={downloadingResume}
                className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold shadow-md shadow-indigo-600/20 transition-all flex-shrink-0"
              >
                {downloadingResume ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Download className="w-3.5 h-3.5" />
                )}
                <span>Download Resume</span>
              </button>
            </div>
          ) : (
            <p className="text-xs text-slate-500 italic p-4 rounded-xl bg-slate-950/40 border border-slate-800/60">
              No resume was attached to this application. (Profile snapshot was used)
            </p>
          )}
        </div>
      </div>

      {/* Confirmation & Reason Modal */}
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

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-slate-300">
                Reason for Withdrawal <span className="text-slate-500 font-normal">(Optional)</span>
              </label>
              <textarea
                value={withdrawReason}
                onChange={(e) => setWithdrawReason(e.target.value)}
                maxLength={1000}
                placeholder="e.g., Accepted another offer, scheduling conflict, etc."
                rows={3}
                className="w-full bg-slate-950 border border-slate-800 rounded-xl p-3 text-xs text-white placeholder-slate-600 focus:outline-none focus:border-indigo-500 resize-none transition-colors"
              />
              <div className="text-[10px] text-slate-500 text-right">
                {withdrawReason.length}/1000
              </div>
            </div>

            <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
              <button
                type="button"
                onClick={() => {
                  setConfirmWithdrawModal(false);
                  setWithdrawReason('');
                }}
                className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
              >
                Keep Active
              </button>
              <button
                type="button"
                onClick={handleWithdraw}
                disabled={withdrawing}
                className="inline-flex items-center gap-1.5 px-5 py-2 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-lg shadow-rose-600/30 transition-all"
              >
                {withdrawing ? (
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
