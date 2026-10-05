import React, { useState, useEffect, useCallback } from 'react';
import {
  FileText,
  Search,
  Filter,
  Eye,
  Building,
  Mail,
  Download,
  AlertCircle,
  RefreshCw,
  Briefcase,
  GraduationCap,
  XCircle,
} from 'lucide-react';
import AdminNav from '../../components/admin/AdminNav';
import ApplicationStatusBadge from '../../components/applications/ApplicationStatusBadge';
import ApplicationStatusTimeline from '../../components/applications/ApplicationStatusTimeline';
import { getApplications, getApplication } from '../../services/adminService';
import applicationService from '../../services/applicationService';

export default function AdminApplicationsPage() {
  const [applications, setApplications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Filters & Pagination
  const [candidateSearch, setCandidateSearch] = useState('');
  const [companySearch, setCompanySearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [typeFilter, setTypeFilter] = useState(''); // JOB, INTERNSHIP
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const pageSize = 10;

  // Selected application for detail modal
  const [selectedApp, setSelectedApp] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [downloadingResume, setDownloadingResume] = useState(false);

  const fetchApplications = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params = {
        page,
        page_size: pageSize,
      };
      if (candidateSearch.trim()) params.candidate_search = candidateSearch.trim();
      if (companySearch.trim()) params.company_search = companySearch.trim();
      if (statusFilter) params.status = statusFilter;
      if (typeFilter) params.application_type = typeFilter;

      const data = await getApplications(params);
      setApplications(data.items || []);
      setTotalPages(data.pages || 1);
      setTotalItems(data.total || 0);
    } catch (err) {
      console.error('Failed to load applications:', err);
      setError(err.response?.data?.detail || 'Failed to load platform applications.');
    } finally {
      setLoading(false);
    }
  }, [page, candidateSearch, companySearch, statusFilter, typeFilter]);

  useEffect(() => {
    fetchApplications();
  }, [fetchApplications]);

  const handleOpenDetail = async (appId) => {
    try {
      setDetailLoading(true);
      const data = await getApplication(appId);
      setSelectedApp(data);
    } catch (err) {
      console.error('Failed to load application details:', err);
      setError('Could not retrieve full application details.');
    } finally {
      setDetailLoading(false);
    }
  };

  const handleDownloadResume = async (app) => {
    if (!app || (!app.resume_id && !app.resume)) return;
    try {
      setDownloadingResume(true);
      const filename =
        app.resume?.original_filename ||
        `resume_${app.candidate?.name || 'applicant'}.pdf`.replace(/\s+/g, '_');
      await applicationService.downloadApplicationResume(app.id, filename);
    } catch (err) {
      console.error('Failed to download resume:', err);
      setError('Failed to download candidate resume.');
    } finally {
      setDownloadingResume(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white flex items-center gap-3">
              <FileText className="w-8 h-8 text-indigo-400" />
              Application Oversight
            </h1>
            <p className="text-sm text-slate-400 mt-1">
              Global monitoring and audit history for all candidate submissions across the platform.
            </p>
          </div>
          <button
            onClick={() => fetchApplications()}
            disabled={loading}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 hover:border-slate-700 text-sm font-medium text-slate-300 hover:text-white transition-all w-fit disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {/* Admin Navigation */}
        <AdminNav />

        {/* Error Notification */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-sm flex items-center gap-2">
            <AlertCircle className="w-5 h-5 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Filters */}
        <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="relative">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Search candidate name / email..."
              value={candidateSearch}
              onChange={(e) => {
                setCandidateSearch(e.target.value);
                setPage(1);
              }}
              className="w-full pl-10 pr-4 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div className="relative">
            <Building className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <input
              type="text"
              placeholder="Filter by company..."
              value={companySearch}
              onChange={(e) => {
                setCompanySearch(e.target.value);
                setPage(1);
              }}
              className="w-full pl-10 pr-4 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div className="flex items-center gap-2">
            <Filter className="w-4 h-4 text-slate-400 shrink-0" />
            <select
              value={statusFilter}
              onChange={(e) => {
                setStatusFilter(e.target.value);
                setPage(1);
              }}
              className="w-full px-3 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Application Statuses</option>
              <option value="SUBMITTED">Submitted</option>
              <option value="UNDER_REVIEW">Under Review</option>
              <option value="SHORTLISTED">Shortlisted</option>
              <option value="INTERVIEW">Interview</option>
              <option value="ACCEPTED">Accepted</option>
              <option value="REJECTED">Rejected</option>
              <option value="WITHDRAWN">Withdrawn</option>
            </select>
          </div>

          <div className="flex items-center gap-2">
            <Briefcase className="w-4 h-4 text-slate-400 shrink-0" />
            <select
              value={typeFilter}
              onChange={(e) => {
                setTypeFilter(e.target.value);
                setPage(1);
              }}
              className="w-full px-3 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Opportunity Types</option>
              <option value="JOB">Jobs Only</option>
              <option value="INTERNSHIP">Internships Only</option>
            </select>
          </div>
        </div>

        {/* Results summary */}
        <div className="flex items-center justify-between text-xs text-slate-400 px-1">
          <span>Found {totalItems} total applications</span>
          <span>
            Page {page} of {totalPages}
          </span>
        </div>

        {/* Applications Table */}
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm overflow-hidden shadow-xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/80 text-xs font-semibold uppercase tracking-wider text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-3.5 px-4">Candidate</th>
                  <th className="py-3.5 px-4">Opportunity & Company</th>
                  <th className="py-3.5 px-4 text-center">Type</th>
                  <th className="py-3.5 px-4 text-center">Status</th>
                  <th className="py-3.5 px-4">Applied Date</th>
                  <th className="py-3.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {loading ? (
                  <tr>
                    <td colSpan="6" className="py-12 text-center text-slate-400">
                      <div className="inline-flex items-center gap-2">
                        <RefreshCw className="w-5 h-5 animate-spin text-indigo-400" />
                        <span>Loading applications...</span>
                      </div>
                    </td>
                  </tr>
                ) : applications.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="py-12 text-center text-slate-500">
                      No applications found matching the selected criteria.
                    </td>
                  </tr>
                ) : (
                  applications.map((app) => {
                    const isJob = app.target_type === 'JOB';
                    const targetTitle = isJob ? app.job?.title : app.internship?.title;
                    const companyName = isJob
                      ? app.job?.company?.name
                      : app.internship?.company?.name;

                    return (
                      <tr
                        key={app.id}
                        className="hover:bg-slate-800/30 transition-colors group"
                      >
                        <td className="py-3.5 px-4">
                          <div className="font-semibold text-slate-200 group-hover:text-white">
                            {app.candidate?.name || 'Applicant'}
                          </div>
                          <div className="text-xs text-slate-400 flex items-center gap-1 mt-0.5">
                            <Mail className="w-3 h-3 text-slate-500" />
                            <span>{app.candidate?.email || 'No email'}</span>
                          </div>
                        </td>
                        <td className="py-3.5 px-4">
                          <div className="text-sm font-medium text-slate-200">
                            {targetTitle || 'Untitled Position'}
                          </div>
                          <div className="text-xs text-indigo-400 flex items-center gap-1 mt-0.5">
                            <Building className="w-3 h-3" />
                            <span>{companyName || 'Unknown Company'}</span>
                          </div>
                        </td>
                        <td className="py-3.5 px-4 text-center">
                          <span
                            className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[11px] font-semibold ${
                              isJob
                                ? 'bg-indigo-500/10 text-indigo-300 border border-indigo-500/20'
                                : 'bg-emerald-500/10 text-emerald-300 border border-emerald-500/20'
                            }`}
                          >
                            {isJob ? (
                              <Briefcase className="w-3 h-3" />
                            ) : (
                              <GraduationCap className="w-3 h-3" />
                            )}
                            <span>{app.target_type}</span>
                          </span>
                        </td>
                        <td className="py-3.5 px-4 text-center">
                          <ApplicationStatusBadge status={app.status} size="sm" />
                        </td>
                        <td className="py-3.5 px-4 text-xs text-slate-400">
                          <div>
                            {app.applied_at
                              ? new Date(app.applied_at).toLocaleDateString()
                              : '—'}
                          </div>
                          {app.updated_at && (
                            <div className="text-[11px] text-slate-500">
                              Updated: {new Date(app.updated_at).toLocaleDateString()}
                            </div>
                          )}
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <button
                            onClick={() => handleOpenDetail(app.id)}
                            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 hover:text-white transition-colors"
                          >
                            <Eye className="w-3.5 h-3.5" />
                            <span>Details</span>
                          </button>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="flex items-center justify-between px-4 py-3 bg-slate-950/60 border-t border-slate-800 text-xs text-slate-400">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page <= 1}
                className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed"
              >
                Previous
              </button>
              <span>
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                disabled={page >= totalPages}
                className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-800 hover:border-slate-700 disabled:opacity-40 disabled:cursor-not-allowed"
              >
                Next
              </button>
            </div>
          )}
        </div>

        {/* Application Details Modal */}
        {selectedApp && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-3xl max-h-[90vh] overflow-y-auto p-6 space-y-6 shadow-2xl">
              <div className="flex items-start justify-between border-b border-slate-800 pb-4">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-xl font-bold text-white">
                      Application #{selectedApp.id}
                    </h3>
                    <ApplicationStatusBadge status={selectedApp.status} size="lg" />
                  </div>
                  <p className="text-sm text-indigo-400 mt-1">
                    {selectedApp.target_type === 'JOB'
                      ? selectedApp.job?.title
                      : selectedApp.internship?.title}{' '}
                    •{' '}
                    <span className="text-slate-300">
                      {selectedApp.target_type === 'JOB'
                        ? selectedApp.job?.company?.name
                        : selectedApp.internship?.company?.name}
                    </span>
                  </p>
                </div>
                <button
                  onClick={() => setSelectedApp(null)}
                  className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                >
                  <XCircle className="w-5 h-5" />
                </button>
              </div>

              {detailLoading ? (
                <div className="py-8 text-center text-slate-400">Loading details...</div>
              ) : (
                <div className="space-y-6 text-sm text-slate-300">
                  {/* Candidate Profile Details */}
                  <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-3">
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Candidate Information
                    </h4>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs sm:text-sm">
                      <div>
                        <span className="text-slate-500 block">Full Name</span>
                        <span className="font-medium text-slate-200">
                          {selectedApp.candidate?.name || 'Applicant'}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Email Address</span>
                        <span className="font-medium text-slate-200">
                          {selectedApp.candidate?.email || 'N/A'}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Phone</span>
                        <span className="font-medium text-slate-200">
                          {selectedApp.candidate?.phone || 'Not provided'}
                        </span>
                      </div>
                      <div>
                        <span className="text-slate-500 block">Location</span>
                        <span className="font-medium text-slate-200">
                          {selectedApp.candidate?.location || 'Not provided'}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Attached Resume */}
                  <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 flex items-center justify-between">
                    <div>
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Attached Resume
                      </h4>
                      <p className="text-xs text-slate-400 mt-1">
                        {selectedApp.resume
                          ? selectedApp.resume.original_filename
                          : selectedApp.resume_id
                          ? `Resume ID: ${selectedApp.resume_id}`
                          : 'No resume attached'}
                      </p>
                    </div>
                    {selectedApp.resume_id && (
                      <button
                        onClick={() => handleDownloadResume(selectedApp)}
                        disabled={downloadingResume}
                        className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-xs font-medium text-white transition-colors disabled:opacity-50"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>{downloadingResume ? 'Downloading...' : 'Download Resume'}</span>
                      </button>
                    )}
                  </div>

                  {/* Cover Letter */}
                  {selectedApp.cover_letter && (
                    <div>
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                        Cover Letter / Statement
                      </h4>
                      <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-xs sm:text-sm text-slate-300 whitespace-pre-line leading-relaxed">
                        {selectedApp.cover_letter}
                      </div>
                    </div>
                  )}

                  {/* Audit History Timeline */}
                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
                      Application Status History & Audit Trail
                    </h4>
                    <ApplicationStatusTimeline
                      history={selectedApp.status_history || []}
                      currentStatus={selectedApp.status}
                    />
                  </div>
                </div>
              )}

              <div className="flex justify-end pt-4 border-t border-slate-800">
                <button
                  onClick={() => setSelectedApp(null)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-medium text-white transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
