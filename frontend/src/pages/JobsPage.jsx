import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  Briefcase,
  MapPin,
  Clock,
  ArrowLeft,
  Building2,
  DollarSign,
  Loader2,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import jobService from '../services/jobService';

export default function JobsPage() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  // Filter inputs
  const [searchLocation, setSearchLocation] = useState('');
  const [searchType, setSearchType] = useState('');
  const [searchLevel, setSearchLevel] = useState('');

  const fetchJobs = async (targetPage = page) => {
    setLoading(true);
    try {
      const params = {
        page: targetPage,
        page_size: pageSize,
        is_active: true,
        is_published: true,
      };
      if (searchLocation.trim()) params.location = searchLocation.trim();
      if (searchType) params.employment_type = searchType;
      if (searchLevel) params.experience_level = searchLevel;

      const data = await jobService.listJobs(params);
      setJobs(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      console.error('Failed to load public jobs:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchJobs(1);
    setPage(1);
  }, [searchType, searchLevel]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchJobs(1);
  };

  const handlePageChange = (newPage) => {
    setPage(newPage);
    fetchJobs(newPage);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 w-full space-y-8">
      {/* Header & Breadcrumb */}
      <div>
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-indigo-400 transition-colors mb-3"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </Link>
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
              Explore Career Openings
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Browse verified full-time, contract, and remote career opportunities from top employers.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-medium self-start md:self-auto">
            <span>Phase 7: Live Posting Pipeline Active</span>
          </div>
        </div>
      </div>

      {/* Filter / Search Bar */}
      <div className="p-4 sm:p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl backdrop-blur-md">
        <form onSubmit={handleSearchSubmit} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          <div className="relative">
            <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              placeholder="Location or 'Remote'..."
              value={searchLocation}
              onChange={(e) => setSearchLocation(e.target.value)}
              className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <select
              value={searchType}
              onChange={(e) => setSearchType(e.target.value)}
              className="w-full px-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Employment Types</option>
              <option value="FULL_TIME">Full Time</option>
              <option value="PART_TIME">Part Time</option>
              <option value="CONTRACT">Contract</option>
              <option value="FREELANCE">Freelance</option>
            </select>
          </div>

          <div>
            <select
              value={searchLevel}
              onChange={(e) => setSearchLevel(e.target.value)}
              className="w-full px-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white focus:outline-none focus:border-indigo-500"
            >
              <option value="">All Experience Levels</option>
              <option value="ENTRY">Entry Level</option>
              <option value="MID">Mid Level</option>
              <option value="SENIOR">Senior Level</option>
              <option value="LEAD">Lead / Architect</option>
              <option value="EXECUTIVE">Executive</option>
            </select>
          </div>

          <button
            type="submit"
            className="flex items-center justify-center gap-2 py-2.5 px-4 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-sm font-semibold transition shadow-md shadow-indigo-600/30"
          >
            <Search className="w-4 h-4" />
            <span>Search Jobs</span>
          </button>
        </form>
      </div>

      {/* Content Area */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading available job listings...</p>
        </div>
      ) : jobs.length === 0 ? (
        <div className="bg-slate-900/60 rounded-2xl border border-slate-800 p-12 text-center max-w-lg mx-auto">
          <Briefcase className="w-12 h-12 text-slate-500 mx-auto mb-3" />
          <h3 className="text-lg font-bold text-white mb-1">No Jobs Found</h3>
          <p className="text-slate-400 text-sm mb-4">
            No active positions match your current filter parameters. Try clearing your filters or check back later.
          </p>
          <button
            onClick={() => {
              setSearchLocation('');
              setSearchType('');
              setSearchLevel('');
              fetchJobs(1);
            }}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition"
          >
            Clear Search Filters
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>Showing {jobs.length} of {total} open positions</span>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {jobs.map((job) => (
              <div
                key={job.id}
                className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 hover:border-indigo-500/50 transition-all flex flex-col md:flex-row md:items-center justify-between gap-6 group shadow-lg"
              >
                <div className="space-y-3 flex-1 min-w-0">
                  <div>
                    <h3 className="text-xl font-bold text-white group-hover:text-indigo-400 transition-colors font-['Plus_Jakarta_Sans']">
                      <Link to={`/jobs/${job.id}`}>{job.title}</Link>
                    </h3>
                    {job.company && (
                      <div className="flex items-center gap-2 text-xs text-slate-300 mt-1">
                        <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                        <Link
                          to={`/company/${job.company.id}`}
                          className="hover:underline font-medium"
                        >
                          {job.company.name}
                        </Link>
                        {job.company.industry && (
                          <span className="text-slate-500">• {job.company.industry}</span>
                        )}
                      </div>
                    )}
                  </div>

                  <p className="text-xs text-slate-400 line-clamp-2 leading-relaxed">
                    {job.description}
                  </p>

                  <div className="flex flex-wrap items-center gap-2.5 text-xs text-slate-300 pt-1">
                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60">
                      <MapPin className="w-3 h-3 text-rose-400" />
                      {job.location}
                    </span>

                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60">
                      <Briefcase className="w-3 h-3 text-indigo-400" />
                      {job.employment_type?.replace('_', ' ')}
                    </span>

                    <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60 text-indigo-300">
                      Level: {job.experience_level}
                    </span>

                    {(job.salary_min || job.salary_max) && (
                      <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 font-medium">
                        <DollarSign className="w-3 h-3 text-emerald-400" />
                        {job.salary_min ? `${job.salary_currency} ${job.salary_min.toLocaleString()}` : ''}
                        {job.salary_min && job.salary_max ? ' - ' : ''}
                        {job.salary_max ? `${job.salary_currency} ${job.salary_max.toLocaleString()}` : ''}
                      </span>
                    )}
                  </div>

                  {job.skills && job.skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {job.skills.slice(0, 5).map((skill, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-slate-800/80 text-[11px] text-slate-400 border border-slate-700/40"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="flex flex-col items-start md:items-end gap-3 md:self-center pt-4 md:pt-0 border-t md:border-t-0 border-slate-800">
                  <span className="text-xs text-slate-400">
                    Posted {new Date(job.created_at).toLocaleDateString()}
                  </span>

                  <Link
                    to={`/jobs/${job.id}`}
                    className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/30 transition-all active:scale-95"
                  >
                    <span>View Details</span>
                    <ExternalLink className="w-3.5 h-3.5" />
                  </Link>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Pagination Controls */}
      {totalPages > 1 && (
        <div className="flex items-center justify-center gap-2 pt-6">
          <button
            onClick={() => handlePageChange(page - 1)}
            disabled={page <= 1}
            className="p-2 rounded-xl bg-slate-800 border border-slate-700 text-slate-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition"
          >
            <ChevronLeft className="w-5 h-5" />
          </button>

          <span className="text-xs text-slate-400 px-3">
            Page <span className="text-white font-semibold">{page}</span> of{' '}
            <span className="text-white font-semibold">{totalPages}</span>
          </span>

          <button
            onClick={() => handlePageChange(page + 1)}
            disabled={page >= totalPages}
            className="p-2 rounded-xl bg-slate-800 border border-slate-700 text-slate-300 hover:text-white disabled:opacity-40 disabled:cursor-not-allowed transition"
          >
            <ChevronRight className="w-5 h-5" />
          </button>
        </div>
      )}
    </div>
  );
}
