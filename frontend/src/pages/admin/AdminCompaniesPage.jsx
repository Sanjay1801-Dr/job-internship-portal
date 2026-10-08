import React, { useState, useEffect, useCallback } from 'react';
import {
  Building2,
  Search,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Loader2,
  ExternalLink,
  Users,
  RotateCcw,
} from 'lucide-react';
import adminService from '../../services/adminService';
import AdminNav from '../../components/admin/AdminNav';
import PaginationControls from '../../components/search/PaginationControls';
import { getSafeUrl } from '../../utils/url';

export default function AdminCompaniesPage() {
  const [companies, setCompanies] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);

  // Filters
  const [search, setSearch] = useState('');
  const [activeFilter, setActiveFilter] = useState('');

  // UI state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState('');

  // Modals
  const [selectedCompany, setSelectedCompany] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [statusConfirmCompany, setStatusConfirmCompany] = useState(null);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  const pageSize = 10;

  const fetchCompanies = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        page_size: pageSize,
      };
      if (search.trim()) params.search = search.trim();
      if (activeFilter !== '') params.is_active = activeFilter === 'true';

      const data = await adminService.getCompanies(params);
      setCompanies(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load companies.');
    } finally {
      setLoading(false);
    }
  }, [page, search, activeFilter]);

  useEffect(() => {
    fetchCompanies();
  }, [fetchCompanies]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchCompanies();
  };

  const handleClearFilters = () => {
    setSearch('');
    setActiveFilter('');
    setPage(1);
  };

  const openCompanyDetails = async (comp) => {
    setSelectedCompany(comp);
    setLoadingDetails(true);
    try {
      const full = await adminService.getCompany(comp.id);
      setSelectedCompany(full);
    } catch {
      setError('Failed to fetch detailed company profile.');
    } finally {
      setLoadingDetails(false);
    }
  };

  const handleToggleStatus = async () => {
    if (!statusConfirmCompany) return;
    setUpdatingStatus(true);
    setError(null);
    try {
      const target = !statusConfirmCompany.is_active;
      const updated = await adminService.updateCompanyStatus(statusConfirmCompany.id, target);

      setCompanies((prev) =>
        prev.map((c) => (c.id === statusConfirmCompany.id ? { ...c, is_active: updated.is_active } : c))
      );
      if (selectedCompany?.id === statusConfirmCompany.id) {
        setSelectedCompany((prev) => ({ ...prev, is_active: updated.is_active }));
      }

      setSuccess(
        `Company ${statusConfirmCompany.name} is now ${
          updated.is_active ? 'active' : 'deactivated'
        }.`
      );
      setTimeout(() => setSuccess(''), 4000);
      setStatusConfirmCompany(null);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to update company status.');
    } finally {
      setUpdatingStatus(false);
    }
  };

  const hasFilters = Boolean(search || activeFilter !== '');

  return (
    <div className="min-h-screen bg-slate-950 pb-16">
      <AdminNav />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6 animate-fade-in">
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-5">
          <div>
            <h1 className="text-2xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
              Company & Employer Governance
            </h1>
            <p className="text-slate-400 text-xs mt-1">
              Oversee employer organizations, check affiliated recruiters, inspect active postings, and control platform status.
            </p>
          </div>
          <div className="text-xs text-slate-400">
            Total Companies: <span className="font-bold text-white">{total}</span>
          </div>
        </div>

        {/* Notifications */}
        {success && (
          <div className="p-3.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-xs flex items-center gap-2.5">
            <CheckCircle2 className="w-4 h-4 flex-shrink-0" />
            <span>{success}</span>
          </div>
        )}
        {error && (
          <div className="p-3.5 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2.5">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
          </div>
        )}

        {/* Filters */}
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-4 shadow-lg flex flex-wrap items-center justify-between gap-4">
          <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 flex-1 max-w-md">
            <div className="relative w-full">
              <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search by company name, industry, or location..."
                className="w-full pl-9 pr-3 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <button
              type="submit"
              className="px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold"
            >
              Search
            </button>
          </form>

          <div className="flex items-center gap-3">
            <select
              value={activeFilter}
              onChange={(e) => {
                setActiveFilter(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Company Statuses</option>
              <option value="true">Active Organizations</option>
              <option value="false">Deactivated Organizations</option>
            </select>

            {hasFilters && (
              <button
                onClick={handleClearFilters}
                className="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl border border-slate-700 text-slate-400 hover:text-white text-xs transition-colors"
              >
                <RotateCcw className="w-3 h-3" />
                <span>Reset</span>
              </button>
            )}
          </div>
        </div>

        {/* Company Table */}
        {loading ? (
          <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
            <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
            <p className="text-slate-400 text-xs">Loading companies...</p>
          </div>
        ) : companies.length === 0 ? (
          <div className="bg-slate-900/60 rounded-3xl border border-slate-800 p-12 text-center space-y-3">
            <Building2 className="w-8 h-8 text-slate-600 mx-auto" />
            <h3 className="text-base font-bold text-white">No Companies Found</h3>
            <p className="text-slate-400 text-xs">
              {hasFilters ? 'No companies match the current search or filters.' : 'No companies registered.'}
            </p>
          </div>
        ) : (
          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 shadow-xl overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950/70 border-b border-slate-800 text-[11px] text-slate-400 uppercase font-semibold">
                  <tr>
                    <th className="px-5 py-3.5">Company</th>
                    <th className="px-5 py-3.5">Industry</th>
                    <th className="px-5 py-3.5">Location</th>
                    <th className="px-5 py-3.5">Recruiters</th>
                    <th className="px-5 py-3.5">Postings</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {companies.map((c) => (
                    <tr key={c.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-3">
                          <div className="w-8 h-8 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 font-bold flex items-center justify-center flex-shrink-0">
                            <Building2 className="w-4 h-4" />
                          </div>
                          <div>
                            <div className="font-semibold text-white">{c.name}</div>
                            {c.website && (
                              <a
                                href={getSafeUrl(c.website)}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="text-[11px] text-indigo-400 hover:underline flex items-center gap-1"
                              >
                                <span>{c.website.replace(/^https?:\/\//, '')}</span>
                                <ExternalLink className="w-2.5 h-2.5" />
                              </a>
                            )}
                          </div>
                        </div>
                      </td>

                      <td className="px-5 py-3.5 text-slate-400">
                        {c.industry || 'Unspecified'}
                      </td>

                      <td className="px-5 py-3.5 text-slate-400">
                        {c.location || 'Remote'}
                      </td>

                      <td className="px-5 py-3.5">
                        <span className="inline-flex items-center gap-1 font-semibold text-slate-300">
                          <Users className="w-3 h-3 text-slate-500" />
                          <span>{c.recruiter_count}</span>
                        </span>
                      </td>

                      <td className="px-5 py-3.5">
                        <div className="flex items-center gap-2 text-slate-400">
                          <span>{c.job_count} jobs</span>
                          <span>•</span>
                          <span>{c.internship_count} interns</span>
                        </div>
                      </td>

                      <td className="px-5 py-3.5">
                        <span
                          className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold ${
                            c.is_active
                              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                              : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                          }`}
                        >
                          {c.is_active ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
                          <span>{c.is_active ? 'Active' : 'Deactivated'}</span>
                        </span>
                      </td>

                      <td className="px-5 py-3.5 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            onClick={() => openCompanyDetails(c)}
                            className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition-colors"
                          >
                            Details
                          </button>
                          <button
                            onClick={() => setStatusConfirmCompany(c)}
                            className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition-colors border ${
                              c.is_active
                                ? 'border-rose-500/30 text-rose-400 hover:bg-rose-500/10'
                                : 'border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10'
                            }`}
                          >
                            {c.is_active ? 'Deactivate' : 'Activate'}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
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

        {/* Company Details Modal */}
        {selectedCompany && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-5 max-h-[90vh] overflow-y-auto">
              <div className="flex items-start justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
                    <Building2 className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">
                      {selectedCompany.name}
                    </h3>
                    <div className="text-xs text-slate-400 flex items-center gap-2">
                      <span>{selectedCompany.industry || 'General Industry'}</span>
                      <span>•</span>
                      <span>{selectedCompany.location || 'Remote'}</span>
                    </div>
                  </div>
                </div>

                <button
                  onClick={() => setSelectedCompany(null)}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-white"
                >
                  ✕
                </button>
              </div>

              {loadingDetails ? (
                <div className="p-8 text-center text-xs text-slate-500">
                  <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-400" />
                  Loading company profile...
                </div>
              ) : (
                <div className="space-y-4 text-xs">
                  {/* Summary metric pills */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Jobs Posted</span>
                      <div className="text-base font-bold text-white mt-0.5">{selectedCompany.job_count}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Internships</span>
                      <div className="text-base font-bold text-white mt-0.5">{selectedCompany.internship_count}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Applications</span>
                      <div className="text-base font-bold text-white mt-0.5">{selectedCompany.application_count}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Status</span>
                      <div className="text-xs font-bold text-emerald-400 mt-1">
                        {selectedCompany.is_active ? 'Active' : 'Deactivated'}
                      </div>
                    </div>
                  </div>

                  {/* Description */}
                  {selectedCompany.description && (
                    <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-1">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">About Organization</span>
                      <p className="text-slate-300 leading-relaxed">{selectedCompany.description}</p>
                    </div>
                  )}

                  {/* Recruiters List */}
                  <div className="space-y-2">
                    <span className="text-[10px] text-slate-500 uppercase font-semibold block">
                      Associated Recruiters ({selectedCompany.recruiters?.length || 0})
                    </span>
                    {!selectedCompany.recruiters || selectedCompany.recruiters.length === 0 ? (
                      <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800 text-slate-500 italic">
                        No recruiters currently associated with this company.
                      </div>
                    ) : (
                      <div className="space-y-1.5">
                        {selectedCompany.recruiters.map((r) => (
                          <div
                            key={r.id}
                            className="p-2.5 rounded-xl bg-slate-950/60 border border-slate-800 flex items-center justify-between"
                          >
                            <div>
                              <div className="font-semibold text-white">{r.full_name}</div>
                              <div className="text-[11px] text-slate-400">{r.email}</div>
                            </div>
                            <span
                              className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                                r.is_active ? 'text-emerald-400' : 'text-rose-400'
                              }`}
                            >
                              {r.is_active ? 'Active' : 'Deactivated'}
                            </span>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              <div className="flex justify-end pt-2 border-t border-slate-800">
                <button
                  onClick={() => setSelectedCompany(null)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Status Confirmation Modal */}
        {statusConfirmCompany && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4">
              <div className="flex items-center gap-3">
                <div
                  className={`w-10 h-10 rounded-2xl flex items-center justify-center ${
                    statusConfirmCompany.is_active
                      ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                      : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                  }`}
                >
                  <Building2 className="w-5 h-5" />
                </div>
                <h3 className="text-base font-bold text-white font-['Plus_Jakarta_Sans']">
                  {statusConfirmCompany.is_active ? 'Deactivate Company?' : 'Reactivate Company?'}
                </h3>
              </div>

              <p className="text-xs text-slate-400 leading-relaxed">
                {statusConfirmCompany.is_active
                  ? `Deactivating "${statusConfirmCompany.name}" will flag the company as inactive. Existing job postings, internships, and candidate applications remain preserved in the database.`
                  : `Activating "${statusConfirmCompany.name}" will restore active status across the platform.`}
              </p>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setStatusConfirmCompany(null)}
                  className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleToggleStatus}
                  disabled={updatingStatus}
                  className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-white text-xs font-semibold transition-all ${
                    statusConfirmCompany.is_active
                      ? 'bg-rose-600 hover:bg-rose-500'
                      : 'bg-emerald-600 hover:bg-emerald-500'
                  }`}
                >
                  {updatingStatus ? (
                    <>
                      <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      <span>Updating...</span>
                    </>
                  ) : (
                    <span>Confirm {statusConfirmCompany.is_active ? 'Deactivation' : 'Activation'}</span>
                  )}
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
