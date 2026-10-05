import React, { useState, useEffect, useCallback } from 'react';
import {
  Users,
  Search,
  Filter,
  CheckCircle2,
  XCircle,
  AlertCircle,
  Loader2,
  Shield,
  Briefcase,
  Building2,
  RotateCcw,
  UserCheck,
  UserX,
} from 'lucide-react';
import adminService from '../../services/adminService';
import AdminNav from '../../components/admin/AdminNav';
import PaginationControls from '../../components/search/PaginationControls';
import { useAuth } from '../../context/AuthContext';

export default function AdminUsersPage() {
  const { user: currentAdmin } = useAuth();
  const [users, setUsers] = useState([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [page, setPage] = useState(1);

  // Filters
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [activeFilter, setActiveFilter] = useState('');

  // UI state
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState('');

  // Modals
  const [selectedUser, setSelectedUser] = useState(null);
  const [loadingDetails, setLoadingDetails] = useState(false);
  const [statusConfirmUser, setStatusConfirmUser] = useState(null);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  const pageSize = 10;

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = {
        page,
        page_size: pageSize,
      };
      if (search.trim()) params.search = search.trim();
      if (roleFilter) params.role = roleFilter;
      if (activeFilter !== '') params.is_active = activeFilter === 'true';

      const data = await adminService.getUsers(params);
      setUsers(data.items || []);
      setTotal(data.total || 0);
      setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
    } catch (err) {
      setError(err?.response?.data?.detail || err?.message || 'Failed to load users list.');
    } finally {
      setLoading(false);
    }
  }, [page, search, roleFilter, activeFilter]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchUsers();
  };

  const handleClearFilters = () => {
    setSearch('');
    setRoleFilter('');
    setActiveFilter('');
    setPage(1);
  };

  const openUserDetails = async (user) => {
    setSelectedUser(user);
    setLoadingDetails(true);
    try {
      const fullDetails = await adminService.getUser(user.id);
      setSelectedUser(fullDetails);
    } catch (err) {
      setError('Failed to fetch user full profile.');
    } finally {
      setLoadingDetails(false);
    }
  };

  const handleToggleStatus = async () => {
    if (!statusConfirmUser) return;
    setUpdatingStatus(true);
    setError(null);
    try {
      const targetStatus = !statusConfirmUser.is_active;
      const updated = await adminService.updateUserStatus(statusConfirmUser.id, targetStatus);

      setUsers((prev) =>
        prev.map((u) => (u.id === statusConfirmUser.id ? { ...u, is_active: updated.is_active } : u))
      );
      if (selectedUser?.id === statusConfirmUser.id) {
        setSelectedUser((prev) => ({ ...prev, is_active: updated.is_active }));
      }

      setSuccess(
        `User ${statusConfirmUser.full_name} has been ${
          updated.is_active ? 'activated' : 'deactivated'
        }.`
      );
      setTimeout(() => setSuccess(''), 4000);
      setStatusConfirmUser(null);
    } catch (err) {
      setError(err?.response?.data?.detail || 'Failed to change user account status.');
    } finally {
      setUpdatingStatus(false);
    }
  };

  const hasFilters = Boolean(search || roleFilter || activeFilter !== '');

  return (
    <div className="min-h-screen bg-slate-950 pb-16">
      <AdminNav />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6 animate-fade-in">
        {/* Title */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-5">
          <div>
            <h1 className="text-2xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
              User Management
            </h1>
            <p className="text-slate-400 text-xs mt-1">
              Search candidate and recruiter accounts, inspect profile details, and manage active status.
            </p>
          </div>
          <div className="text-xs text-slate-400">
            Total Users: <span className="font-bold text-white">{total}</span>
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

        {/* Filters Toolbar */}
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-4 shadow-lg flex flex-wrap items-center justify-between gap-4">
          <form onSubmit={handleSearchSubmit} className="flex items-center gap-2 flex-1 max-w-md">
            <div className="relative w-full">
              <Search className="w-4 h-4 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search user by name or email..."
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

          <div className="flex flex-wrap items-center gap-3">
            {/* Role Filter */}
            <select
              value={roleFilter}
              onChange={(e) => {
                setRoleFilter(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Roles</option>
              <option value="JOB_SEEKER">Job Seekers</option>
              <option value="RECRUITER">Recruiters</option>
              <option value="ADMIN">Administrators</option>
            </select>

            {/* Active Status Filter */}
            <select
              value={activeFilter}
              onChange={(e) => {
                setActiveFilter(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Account Statuses</option>
              <option value="true">Active Accounts</option>
              <option value="false">Deactivated Accounts</option>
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

        {/* Users Table */}
        {loading ? (
          <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
            <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
            <p className="text-slate-400 text-xs">Loading users data...</p>
          </div>
        ) : users.length === 0 ? (
          <div className="bg-slate-900/60 rounded-3xl border border-slate-800 p-12 text-center space-y-3">
            <Users className="w-8 h-8 text-slate-600 mx-auto" />
            <h3 className="text-base font-bold text-white">No Users Found</h3>
            <p className="text-slate-400 text-xs">
              {hasFilters ? 'No accounts match your current filter parameters.' : 'No users exist.'}
            </p>
          </div>
        ) : (
          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 shadow-xl overflow-hidden">
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs text-slate-300">
                <thead className="bg-slate-950/70 border-b border-slate-800 text-[11px] text-slate-400 uppercase font-semibold">
                  <tr>
                    <th className="px-5 py-3.5">User</th>
                    <th className="px-5 py-3.5">Role</th>
                    <th className="px-5 py-3.5">Affiliation / Context</th>
                    <th className="px-5 py-3.5">Status</th>
                    <th className="px-5 py-3.5">Joined Date</th>
                    <th className="px-5 py-3.5 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {users.map((u) => {
                    const isSelf = currentAdmin?.id === u.id;
                    return (
                      <tr key={u.id} className="hover:bg-slate-800/40 transition-colors">
                        <td className="px-5 py-3.5">
                          <div className="flex items-center gap-3">
                            <div className="w-8 h-8 rounded-xl bg-indigo-600/30 border border-indigo-500/30 text-indigo-300 font-bold flex items-center justify-center flex-shrink-0">
                              {u.full_name?.charAt(0) || 'U'}
                            </div>
                            <div>
                              <div className="font-semibold text-white flex items-center gap-1.5">
                                <span>{u.full_name}</span>
                                {isSelf && (
                                  <span className="text-[9px] px-1.5 py-0.2 rounded bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                                    You
                                  </span>
                                )}
                              </div>
                              <div className="text-slate-400 text-[11px]">{u.email}</div>
                            </div>
                          </div>
                        </td>

                        <td className="px-5 py-3.5">
                          <span
                            className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                              u.role === 'ADMIN'
                                ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                                : u.role === 'RECRUITER'
                                ? 'bg-purple-500/10 text-purple-400 border border-purple-500/20'
                                : 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                            }`}
                          >
                            {u.role}
                          </span>
                        </td>

                        <td className="px-5 py-3.5 text-slate-400">
                          {u.company_name ? (
                            <span className="inline-flex items-center gap-1 text-slate-300">
                              <Building2 className="w-3 h-3 text-indigo-400" />
                              <span>{u.company_name}</span>
                            </span>
                          ) : (
                            <span className="text-slate-500 italic">Independent</span>
                          )}
                        </td>

                        <td className="px-5 py-3.5">
                          <span
                            className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[10px] font-semibold ${
                              u.is_active
                                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                                : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                            }`}
                          >
                            {u.is_active ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />}
                            <span>{u.is_active ? 'Active' : 'Deactivated'}</span>
                          </span>
                        </td>

                        <td className="px-5 py-3.5 text-slate-400">
                          {new Date(u.created_at).toLocaleDateString()}
                        </td>

                        <td className="px-5 py-3.5 text-right">
                          <div className="flex items-center justify-end gap-2">
                            <button
                              onClick={() => openUserDetails(u)}
                              className="px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition-colors"
                            >
                              Details
                            </button>

                            {!isSelf && (
                              <button
                                onClick={() => setStatusConfirmUser(u)}
                                className={`px-2.5 py-1 rounded-lg text-xs font-semibold transition-colors border ${
                                  u.is_active
                                    ? 'border-rose-500/30 text-rose-400 hover:bg-rose-500/10'
                                    : 'border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10'
                                }`}
                              >
                                {u.is_active ? 'Deactivate' : 'Activate'}
                              </button>
                            )}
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

        {/* User Details Modal */}
        {selectedUser && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-5 max-h-[90vh] overflow-y-auto">
              <div className="flex items-start justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-2xl bg-indigo-600/30 border border-indigo-500/30 text-indigo-300 text-sm font-bold flex items-center justify-center">
                    {selectedUser.full_name?.charAt(0) || 'U'}
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">
                      {selectedUser.full_name}
                    </h3>
                    <p className="text-xs text-slate-400">{selectedUser.email}</p>
                  </div>
                </div>

                <button
                  onClick={() => setSelectedUser(null)}
                  className="p-1.5 rounded-lg text-slate-400 hover:text-white"
                >
                  ✕
                </button>
              </div>

              {loadingDetails ? (
                <div className="p-8 text-center text-xs text-slate-500">
                  <Loader2 className="w-6 h-6 animate-spin mx-auto mb-2 text-indigo-400" />
                  Loading user detailed profile...
                </div>
              ) : (
                <div className="space-y-4 text-xs">
                  {/* Metadata cards */}
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">User Role</span>
                      <div className="text-xs font-bold text-white mt-0.5">{selectedUser.role}</div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Account State</span>
                      <div className="text-xs font-bold text-white mt-0.5">
                        {selectedUser.is_active ? 'Active' : 'Deactivated'}
                      </div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Verified</span>
                      <div className="text-xs font-bold text-white mt-0.5">
                        {selectedUser.is_verified ? 'Yes' : 'No'}
                      </div>
                    </div>
                    <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800">
                      <span className="text-[10px] text-slate-500 uppercase font-semibold">Member Since</span>
                      <div className="text-xs font-bold text-white mt-0.5">
                        {new Date(selectedUser.created_at).toLocaleDateString()}
                      </div>
                    </div>
                  </div>

                  {/* Jobseeker details */}
                  {selectedUser.role === 'JOB_SEEKER' && (
                    <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 space-y-3">
                      <div className="text-xs font-bold text-indigo-400 uppercase tracking-wider">
                        Candidate Profile Context
                      </div>
                      <div className="flex items-center gap-4 text-slate-300">
                        <span>Total Applications: <strong className="text-white">{selectedUser.application_count}</strong></span>
                        {selectedUser.profile?.completion && (
                          <span>Profile Completion: <strong className="text-emerald-400">{selectedUser.profile.completion.percentage}%</strong></span>
                        )}
                      </div>
                      {selectedUser.profile?.headline && (
                        <p className="text-slate-300 italic">"{selectedUser.profile.headline}"</p>
                      )}
                      {selectedUser.profile?.skills?.length > 0 && (
                        <div>
                          <span className="text-[11px] text-slate-500 block mb-1">Skills:</span>
                          <div className="flex flex-wrap gap-1.5">
                            {selectedUser.profile.skills.map((s) => (
                              <span key={s.id} className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 text-[10px]">
                                {s.skill_name || s.name}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Recruiter details */}
                  {selectedUser.role === 'RECRUITER' && (
                    <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 space-y-3">
                      <div className="text-xs font-bold text-purple-400 uppercase tracking-wider">
                        Employer Context
                      </div>
                      <div className="space-y-1">
                        <div className="text-sm font-semibold text-white">
                          Company: {selectedUser.company?.name || selectedUser.company_name || 'None Assigned'}
                        </div>
                        <div className="flex items-center gap-4 text-slate-400">
                          <span>Jobs Posted: <strong className="text-white">{selectedUser.posted_jobs_count}</strong></span>
                          <span>Internships Posted: <strong className="text-white">{selectedUser.posted_internships_count}</strong></span>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}

              <div className="flex justify-end pt-2 border-t border-slate-800">
                <button
                  onClick={() => setSelectedUser(null)}
                  className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-white"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Status Confirmation Modal */}
        {statusConfirmUser && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
            <div className="w-full max-w-md bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4">
              <div className="flex items-center gap-3">
                <div
                  className={`w-10 h-10 rounded-2xl flex items-center justify-center ${
                    statusConfirmUser.is_active
                      ? 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
                      : 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                  }`}
                >
                  {statusConfirmUser.is_active ? <UserX className="w-5 h-5" /> : <UserCheck className="w-5 h-5" />}
                </div>
                <h3 className="text-base font-bold text-white font-['Plus_Jakarta_Sans']">
                  {statusConfirmUser.is_active ? 'Deactivate User Account?' : 'Reactivate User Account?'}
                </h3>
              </div>

              <p className="text-xs text-slate-400 leading-relaxed">
                {statusConfirmUser.is_active
                  ? `Deactivating ${statusConfirmUser.full_name} (${statusConfirmUser.email}) will immediately revoke authentication access and block login attempts. Historical postings and applications will remain preserved.`
                  : `Activating ${statusConfirmUser.full_name} (${statusConfirmUser.email}) will restore full access to their account.`}
              </p>

              <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setStatusConfirmUser(null)}
                  className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="button"
                  onClick={handleToggleStatus}
                  disabled={updatingStatus}
                  className={`inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-white text-xs font-semibold transition-all ${
                    statusConfirmUser.is_active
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
                    <span>Confirm {statusConfirmUser.is_active ? 'Deactivation' : 'Activation'}</span>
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
