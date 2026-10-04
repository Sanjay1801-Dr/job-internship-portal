import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Search,
  GraduationCap,
  MapPin,
  Calendar,
  Clock,
  ArrowLeft,
  Building2,
  DollarSign,
  Loader2,
  ExternalLink,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react';
import internshipService from '../services/internshipService';

export default function InternshipsPage() {
  const [internships, setInternships] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 10;

  // Filter inputs
  const [searchLocation, setSearchLocation] = useState('');
  const [searchType, setSearchType] = useState('');

  const fetchInternships = async (targetPage = page) => {
    setLoading(true);
    try {
      const params = {
        page: targetPage,
        page_size: pageSize,
        is_active: true,
        is_published: true,
      };
      if (searchLocation.trim()) params.location = searchLocation.trim();
      if (searchType) params.internship_type = searchType;

      const data = await internshipService.listInternships(params);
      setInternships(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      console.error('Failed to load public internships:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInternships(1);
    setPage(1);
  }, [searchType]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    setPage(1);
    fetchInternships(1);
  };

  const handlePageChange = (newPage) => {
    setPage(newPage);
    fetchInternships(newPage);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 w-full space-y-8">
      {/* Header & Breadcrumb */}
      <div>
        <Link
          to="/"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-purple-400 transition-colors mb-3"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </Link>
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
              Internship Opportunities
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Curated student internships, co-ops, and early-career pathways from premier tech employers.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-purple-500/10 border border-purple-500/30 text-purple-300 text-xs font-medium self-start md:self-auto">
            <GraduationCap className="w-4 h-4 text-purple-400" />
            <span>Student &amp; Early Talent Track</span>
          </div>
        </div>
      </div>

      {/* Filter / Search Bar */}
      <div className="p-4 sm:p-6 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl backdrop-blur-md">
        <form onSubmit={handleSearchSubmit} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <div className="relative">
            <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
            <input
              type="text"
              placeholder="Location or 'Remote'..."
              value={searchLocation}
              onChange={(e) => setSearchLocation(e.target.value)}
              className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-purple-500"
            />
          </div>

          <div>
            <select
              value={searchType}
              onChange={(e) => setSearchType(e.target.value)}
              className="w-full px-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white focus:outline-none focus:border-purple-500"
            >
              <option value="">All Internship Types</option>
              <option value="SUMMER">Summer Internship</option>
              <option value="WINTER">Winter Internship</option>
              <option value="FALL">Fall Internship</option>
              <option value="SPRING">Spring Internship</option>
              <option value="CO_OP">Co-op Program</option>
              <option value="VIRTUAL">Virtual / Remote</option>
              <option value="YEAR_ROUND">Year-Round</option>
            </select>
          </div>

          <button
            type="submit"
            className="flex items-center justify-center gap-2 py-2.5 px-4 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-sm font-semibold transition shadow-md shadow-purple-600/30"
          >
            <Search className="w-4 h-4" />
            <span>Search Internships</span>
          </button>
        </form>
      </div>

      {/* Content Area */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading curated internships...</p>
        </div>
      ) : internships.length === 0 ? (
        <div className="bg-slate-900/60 rounded-2xl border border-slate-800 p-12 text-center max-w-lg mx-auto">
          <GraduationCap className="w-12 h-12 text-slate-500 mx-auto mb-3" />
          <h3 className="text-lg font-bold text-white mb-1">No Internships Found</h3>
          <p className="text-slate-400 text-sm mb-4">
            No active student programs match your current filter criteria.
          </p>
          <button
            onClick={() => {
              setSearchLocation('');
              setSearchType('');
              fetchInternships(1);
            }}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold transition"
          >
            Clear Search Filters
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>Showing {internships.length} of {total} open opportunities</span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {internships.map((internship) => (
              <div
                key={internship.id}
                className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 hover:border-purple-500/50 transition-all flex flex-col justify-between group shadow-lg"
              >
                <div>
                  <div className="flex items-center justify-between gap-2 mb-3">
                    <span className="px-2.5 py-0.5 rounded text-[11px] font-semibold bg-purple-500/10 text-purple-400 border border-purple-500/20">
                      {internship.internship_type?.replace('_', ' ')}
                    </span>
                    {internship.duration && (
                      <span className="text-xs text-slate-400 flex items-center gap-1">
                        <Clock className="w-3.5 h-3.5 text-slate-400" />
                        {internship.duration}
                      </span>
                    )}
                  </div>

                  <h3 className="text-lg font-bold text-white mb-2 leading-snug group-hover:text-purple-400 transition-colors font-['Plus_Jakarta_Sans']">
                    <Link to={`/internships/${internship.id}`}>{internship.title}</Link>
                  </h3>

                  <div className="space-y-1.5 text-xs text-slate-400 mb-4">
                    {internship.company && (
                      <div className="flex items-center gap-2 text-slate-300 font-medium">
                        <Building2 className="w-3.5 h-3.5 text-purple-400" />
                        <Link
                          to={`/company/${internship.company.id}`}
                          className="hover:underline"
                        >
                          {internship.company.name}
                        </Link>
                      </div>
                    )}
                    <div className="flex items-center gap-2">
                      <MapPin className="w-3.5 h-3.5 text-slate-500" />
                      <span>{internship.location}</span>
                    </div>
                    {internship.start_date && (
                      <div className="flex items-center gap-2">
                        <Calendar className="w-3.5 h-3.5 text-slate-500" />
                        <span>Starts: {internship.start_date}</span>
                      </div>
                    )}
                  </div>

                  <p className="text-xs text-slate-400 line-clamp-3 mb-4 leading-relaxed">
                    {internship.description}
                  </p>

                  {/* Stipend pill */}
                  <div className="p-2.5 rounded-xl bg-slate-800/60 border border-slate-700/60 text-xs mb-3">
                    <span className="text-slate-400 block text-[10px] uppercase font-mono">
                      Stipend / Compensation
                    </span>
                    <span className="text-emerald-400 font-semibold flex items-center gap-1 mt-0.5">
                      <DollarSign className="w-3.5 h-3.5" />
                      {internship.stipend !== null && internship.stipend !== undefined
                        ? internship.stipend > 0
                          ? `${internship.stipend_currency || 'USD'} ${internship.stipend.toLocaleString()}`
                          : 'Unpaid / Experience'
                        : 'Competitive / Unspecified'}
                    </span>
                  </div>

                  {internship.skills && internship.skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1 mb-4">
                      {internship.skills.slice(0, 4).map((skill, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-slate-800 text-[11px] text-slate-400 border border-slate-700/40"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                <div className="pt-4 border-t border-slate-800 flex items-center justify-between gap-3">
                  <span className="text-[11px] text-slate-500">
                    {new Date(internship.created_at).toLocaleDateString()}
                  </span>
                  <Link
                    to={`/internships/${internship.id}`}
                    className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-purple-600/80 hover:bg-purple-600 text-white text-xs font-semibold shadow-md transition-all active:scale-95"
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
