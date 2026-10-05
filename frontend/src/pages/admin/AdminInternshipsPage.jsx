import React, { useState, useEffect, useCallback } from 'react';
import {
  GraduationCap,
  Search,
  Filter,
  Eye,
  CheckCircle,
  XCircle,
  Building,
  Users,
  AlertCircle,
  RefreshCw,
  ShieldAlert,
} from 'lucide-react';
import AdminNav from '../../components/admin/AdminNav';
import {
  getInternships,
  getInternship,
  updateInternshipModeration,
} from '../../services/adminService';

export default function AdminInternshipsPage() {
  const [internships, setInternships] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [actionSuccess, setActionSuccess] = useState(null);

  // Filters & Pagination
  const [search, setSearch] = useState('');
  const [companySearch, setCompanySearch] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [activeFilter, setActiveFilter] = useState('');
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const [totalItems, setTotalItems] = useState(0);
  const pageSize = 10;

  // Selected internship for detail modal
  const [selectedInternship, setSelectedInternship] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  // Moderation confirm state
  const [modTarget, setModTarget] = useState(null); // { internship, action, label }
  const [modSubmitting, setModSubmitting] = useState(false);

  const fetchInternships = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const params = {
        page,
        page_size: pageSize,
      };
      if (search.trim()) params.search = search.trim();
      if (companySearch.trim()) params.company_search = companySearch.trim();
      if (statusFilter) params.status = statusFilter;
      if (activeFilter === 'active') params.is_active = true;
      if (activeFilter === 'inactive') params.is_active = false;

      const data = await getInternships(params);
      setInternships(data.items || []);
      setTotalPages(data.pages || 1);
      setTotalItems(data.total || 0);
    } catch (err) {
      console.error('Failed to load internships:', err);
      setError(err.response?.data?.detail || 'Failed to load internships.');
    } finally {
      setLoading(false);
    }
  }, [page, search, companySearch, statusFilter, activeFilter]);

  useEffect(() => {
    fetchInternships();
  }, [fetchInternships]);

  const handleOpenDetail = async (internshipId) => {
    try {
      setDetailLoading(true);
      const data = await getInternship(internshipId);
      setSelectedInternship(data);
    } catch (err) {
      console.error('Failed to load internship details:', err);
      setError('Could not retrieve full internship details.');
    } finally {
      setDetailLoading(false);
    }
  };

  const handlePerformModeration = async () => {
    if (!modTarget) return;
    try {
      setModSubmitting(true);
      setError(null);
      await updateInternshipModeration(modTarget.internship.id, modTarget.action);
      setActionSuccess(`Internship status updated successfully (${modTarget.label}).`);
      setTimeout(() => setActionSuccess(null), 4000);
      setModTarget(null);
      if (selectedInternship && selectedInternship.id === modTarget.internship.id) {
        handleOpenDetail(modTarget.internship.id);
      }
      fetchInternships();
    } catch (err) {
      console.error('Moderation error:', err);
      setError(err.response?.data?.detail || 'Failed to execute moderation action.');
    } finally {
      setModSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white flex items-center gap-3">
              <GraduationCap className="w-8 h-8 text-indigo-400" />
              Internship Management
            </h1>
            <p className="text-sm text-slate-400 mt-1">
              Oversee and moderate internship opportunities across all partner companies.
            </p>
          </div>
          <button
            onClick={() => fetchInternships()}
            disabled={loading}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-slate-900 border border-slate-800 hover:border-slate-700 text-sm font-medium text-slate-300 hover:text-white transition-all w-fit disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
        </div>

        {/* Admin Navigation */}
        <AdminNav />

        {/* Flash Notifications */}
        {actionSuccess && (
          <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-sm flex items-center gap-2 animate-fade-in">
            <CheckCircle className="w-5 h-5 shrink-0" />
            <span>{actionSuccess}</span>
          </div>
        )}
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
              placeholder="Search title, skills..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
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
              <option value="">All Publishing Statuses</option>
              <option value="published">Published</option>
              <option value="draft">Draft</option>
              <option value="closed">Closed</option>
            </select>
          </div>

          <div className="flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-slate-400 shrink-0" />
            <select
              value={activeFilter}
              onChange={(e) => {
                setActiveFilter(e.target.value);
                setPage(1);
              }}
              className="w-full px-3 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Availability</option>
              <option value="active">Active Only</option>
              <option value="inactive">Inactive / Deactivated Only</option>
            </select>
          </div>
        </div>

        {/* Results summary */}
        <div className="flex items-center justify-between text-xs text-slate-400 px-1">
          <span>Found {totalItems} total postings</span>
          <span>
            Page {page} of {totalPages}
          </span>
        </div>

        {/* Internships Table */}
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm overflow-hidden shadow-xl">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/80 text-xs font-semibold uppercase tracking-wider text-slate-400 border-b border-slate-800">
                <tr>
                  <th className="py-3.5 px-4">Title & Company</th>
                  <th className="py-3.5 px-4">Duration / Stipend</th>
                  <th className="py-3.5 px-4 text-center">Status</th>
                  <th className="py-3.5 px-4 text-center">Applicants</th>
                  <th className="py-3.5 px-4">Created / Published</th>
                  <th className="py-3.5 px-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {loading ? (
                  <tr>
                    <td colSpan="6" className="py-12 text-center text-slate-400">
                      <div className="inline-flex items-center gap-2">
                        <RefreshCw className="w-5 h-5 animate-spin text-indigo-400" />
                        <span>Loading internships...</span>
                      </div>
                    </td>
                  </tr>
                ) : internships.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="py-12 text-center text-slate-500">
                      No internships found matching the selected criteria.
                    </td>
                  </tr>
                ) : (
                  internships.map((internship) => (
                    <tr
                      key={internship.id}
                      className="hover:bg-slate-800/30 transition-colors group"
                    >
                      <td className="py-3.5 px-4">
                        <div className="font-semibold text-slate-200 group-hover:text-white flex items-center gap-2">
                          <span>{internship.title}</span>
                          {!internship.is_active && (
                            <span className="px-1.5 py-0.5 text-[10px] font-bold rounded bg-rose-500/20 text-rose-300 border border-rose-500/30">
                              DEACTIVATED
                            </span>
                          )}
                        </div>
                        <div className="text-xs text-indigo-300 flex items-center gap-1 mt-0.5">
                          <Building className="w-3 h-3" />
                          <span>{internship.company?.name || 'Unknown Company'}</span>
                        </div>
                      </td>
                      <td className="py-3.5 px-4">
                        <div className="text-xs text-slate-300">
                          {internship.duration_weeks ? `${internship.duration_weeks} weeks` : 'Flexible'}
                        </div>
                        <div className="text-[11px] text-slate-500">
                          {internship.stipend_amount
                            ? `${internship.stipend_amount} ${internship.stipend_currency || 'USD'}/mo`
                            : 'Unpaid / Experience'}
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-center">
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-medium border ${
                            internship.status === 'published'
                              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20'
                              : internship.status === 'draft'
                              ? 'bg-amber-500/10 text-amber-400 border-amber-500/20'
                              : 'bg-slate-800 text-slate-400 border-slate-700'
                          }`}
                        >
                          <span
                            className={`w-1.5 h-1.5 rounded-full ${
                              internship.status === 'published'
                                ? 'bg-emerald-400'
                                : internship.status === 'draft'
                                ? 'bg-amber-400'
                                : 'bg-slate-500'
                            }`}
                          />
                          <span className="capitalize">{internship.status}</span>
                        </span>
                      </td>
                      <td className="py-3.5 px-4 text-center">
                        <div className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-slate-950/60 border border-slate-800 text-xs font-semibold text-slate-300">
                          <Users className="w-3 h-3 text-slate-400" />
                          <span>{internship.application_count ?? 0}</span>
                        </div>
                      </td>
                      <td className="py-3.5 px-4 text-xs text-slate-400">
                        <div>
                          Created:{' '}
                          {internship.created_at
                            ? new Date(internship.created_at).toLocaleDateString()
                            : '—'}
                        </div>
                        {internship.published_at && (
                          <div className="text-[11px] text-slate-500">
                            Pub: {new Date(internship.published_at).toLocaleDateString()}
                          </div>
                        )}
                      </td>
                      <td className="py-3.5 px-4 text-right">
                        <div className="flex items-center justify-end gap-1.5">
                          <button
                            onClick={() => handleOpenDetail(internship.id)}
                            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white transition-colors"
                            title="View Internship Details"
                          >
                            <Eye className="w-4 h-4" />
                          </button>

                          {/* Moderation Actions */}
                          {internship.status === 'published' ? (
                            <button
                              onClick={() =>
                                setModTarget({
                                  internship,
                                  action: 'unpublish',
                                  label: 'Unpublish Posting',
                                })
                              }
                              className="px-2 py-1 rounded-lg bg-amber-500/10 hover:bg-amber-500/20 border border-amber-500/30 text-amber-300 text-xs transition-colors font-medium"
                              title="Unpublish (Return to Draft)"
                            >
                              Unpublish
                            </button>
                          ) : (
                            <button
                              onClick={() =>
                                setModTarget({
                                  internship,
                                  action: 'publish',
                                  label: 'Publish Posting',
                                })
                              }
                              className="px-2 py-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500/20 border border-emerald-500/30 text-emerald-300 text-xs transition-colors font-medium"
                              title="Publish Internship"
                            >
                              Publish
                            </button>
                          )}

                          {internship.is_active ? (
                            <button
                              onClick={() =>
                                setModTarget({
                                  internship,
                                  action: 'deactivate',
                                  label: 'Deactivate Internship',
                                })
                              }
                              className="px-2 py-1 rounded-lg bg-rose-500/10 hover:bg-rose-500/20 border border-rose-500/30 text-rose-300 text-xs transition-colors font-medium"
                              title="Deactivate Internship"
                            >
                              Deactivate
                            </button>
                          ) : (
                            <button
                              onClick={() =>
                                setModTarget({
                                  internship,
                                  action: 'activate',
                                  label: 'Reactivate Internship',
                                })
                              }
                              className="px-2 py-1 rounded-lg bg-blue-500/10 hover:bg-blue-500/20 border border-blue-500/30 text-blue-300 text-xs transition-colors font-medium"
                              title="Reactivate Internship"
                            >
                              Activate
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  ))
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

        {/* Internship Details Modal */}
        {selectedInternship && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto p-6 space-y-6 shadow-2xl">
              <div className="flex items-start justify-between border-b border-slate-800 pb-4">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-xl font-bold text-white">
                      {selectedInternship.title}
                    </h3>
                    <span
                      className={`text-xs px-2.5 py-0.5 rounded-full font-semibold ${
                        selectedInternship.is_active
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                          : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                      }`}
                    >
                      {selectedInternship.is_active ? 'Active' : 'Deactivated'}
                    </span>
                  </div>
                  <p className="text-sm text-indigo-400 mt-0.5">
                    {selectedInternship.company?.name || 'Company'}
                  </p>
                </div>
                <button
                  onClick={() => setSelectedInternship(null)}
                  className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                >
                  <XCircle className="w-5 h-5" />
                </button>
              </div>

              {detailLoading ? (
                <div className="py-8 text-center text-slate-400">Loading details...</div>
              ) : (
                <div className="space-y-4 text-sm text-slate-300">
                  <div className="grid grid-cols-2 gap-4 p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                    <div>
                      <span className="text-xs text-slate-500 block">Duration</span>
                      <span className="font-medium text-slate-200">
                        {selectedInternship.duration_weeks
                          ? `${selectedInternship.duration_weeks} Weeks`
                          : 'Flexible'}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">Location</span>
                      <span className="font-medium text-slate-200">
                        {selectedInternship.location || 'Remote'}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">Stipend</span>
                      <span className="font-medium text-slate-200">
                        {selectedInternship.stipend_amount
                          ? `$${selectedInternship.stipend_amount} ${selectedInternship.stipend_currency || 'USD'}/month`
                          : 'Unpaid'}
                      </span>
                    </div>
                    <div>
                      <span className="text-xs text-slate-500 block">Total Applicants</span>
                      <span className="font-medium text-slate-200">
                        {selectedInternship.application_count ?? 0}
                      </span>
                    </div>
                  </div>

                  <div>
                    <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                      Internship Description
                    </h4>
                    <p className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-xs sm:text-sm text-slate-300 whitespace-pre-line leading-relaxed">
                      {selectedInternship.description || 'No description provided.'}
                    </p>
                  </div>

                  {selectedInternship.requirements && (
                    <div>
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-1">
                        Learning Requirements & Skills
                      </h4>
                      <p className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 text-xs sm:text-sm text-slate-300 whitespace-pre-line leading-relaxed">
                        {selectedInternship.requirements}
                      </p>
                    </div>
                  )}

                  <div className="text-xs text-slate-500 pt-2 flex flex-wrap gap-4 border-t border-slate-800">
                    <span>Created: {new Date(selectedInternship.created_at).toLocaleString()}</span>
                    {selectedInternship.published_at && (
                      <span>
                        Published: {new Date(selectedInternship.published_at).toLocaleString()}
                      </span>
                    )}
                  </div>
                </div>
              )}

              <div className="flex justify-end pt-4 border-t border-slate-800">
                <button
                  onClick={() => setSelectedInternship(null)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-medium text-white transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Moderation Confirmation Dialog */}
        {modTarget && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-md p-6 space-y-4 shadow-2xl">
              <div className="flex items-center gap-3 text-amber-400">
                <ShieldAlert className="w-6 h-6 shrink-0" />
                <h3 className="text-lg font-bold text-white">{modTarget.label}</h3>
              </div>
              <p className="text-sm text-slate-300">
                Are you sure you want to perform{' '}
                <strong className="text-white capitalize">{modTarget.action}</strong> on "
                {modTarget.internship.title}"?
              </p>
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setModTarget(null)}
                  disabled={modSubmitting}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-sm font-medium text-slate-300 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handlePerformModeration}
                  disabled={modSubmitting}
                  className="px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-sm font-medium text-white shadow-lg shadow-indigo-600/20 transition-all disabled:opacity-50"
                >
                  {modSubmitting ? 'Processing...' : 'Confirm Action'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
