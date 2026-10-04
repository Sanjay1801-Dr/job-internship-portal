import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  Briefcase,
  MapPin,
  Clock,
  ArrowLeft,
  Building2,
  DollarSign,
  Loader2,
  ExternalLink,
  SlidersHorizontal,
} from 'lucide-react';
import jobService from '../services/jobService';
import JobSearchBar from '../components/search/JobSearchBar';
import JobFilters from '../components/search/JobFilters';
import ActiveFilterChips from '../components/search/ActiveFilterChips';
import PaginationControls from '../components/search/PaginationControls';
import SearchEmptyState from '../components/search/SearchEmptyState';

export default function JobsPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  // Primary state derived from URL search parameters
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  // Local draft inputs for the top search bar (to avoid firing requests on every character)
  const [searchQuery, setSearchQuery] = useState(searchParams.get('q') || '');
  const [locationQuery, setLocationQuery] = useState(searchParams.get('location') || '');

  // Current applied filters object extracted from URL
  const currentFilters = {
    q: searchParams.get('q') || '',
    location: searchParams.get('location') || '',
    employment_type: searchParams.get('employment_type') || '',
    experience_level: searchParams.get('experience_level') || '',
    company_name: searchParams.get('company_name') || '',
    skills: searchParams.get('skills') || '',
    salary_min: searchParams.get('salary_min') || '',
    salary_max: searchParams.get('salary_max') || '',
    sort_by: searchParams.get('sort_by') || 'newest',
    sort_order: searchParams.get('sort_order') || 'desc',
    page: parseInt(searchParams.get('page') || '1', 10),
    page_size: parseInt(searchParams.get('page_size') || '10', 10),
  };

  // Sync search bar local inputs when URL changes externally (e.g. back button)
  useEffect(() => {
    setSearchQuery(searchParams.get('q') || '');
    setLocationQuery(searchParams.get('location') || '');
  }, [searchParams]);

  // Fetch jobs from backend whenever searchParams change
  useEffect(() => {
    let isMounted = true;
    const fetchJobs = async () => {
      setLoading(true);
      try {
        const page = parseInt(searchParams.get('page') || '1', 10);
        const pageSize = parseInt(searchParams.get('page_size') || '10', 10);
        const params = {
          is_active: true,
          is_published: true,
          page,
          page_size: pageSize,
          sort_by: searchParams.get('sort_by') || 'newest',
          sort_order: searchParams.get('sort_order') || 'desc',
        };

        if (searchParams.get('q')) params.q = searchParams.get('q');
        if (searchParams.get('location')) params.location = searchParams.get('location');
        if (searchParams.get('employment_type')) params.employment_type = searchParams.get('employment_type');
        if (searchParams.get('experience_level')) params.experience_level = searchParams.get('experience_level');
        if (searchParams.get('company_name')) params.company_name = searchParams.get('company_name');
        if (searchParams.get('skills')) params.skills = searchParams.get('skills');
        if (searchParams.get('salary_min')) params.salary_min = Number(searchParams.get('salary_min'));
        if (searchParams.get('salary_max')) params.salary_max = Number(searchParams.get('salary_max'));

        const data = await jobService.listJobs(params);
        if (!isMounted) return;
        setJobs(data.items || []);
        setTotal(data.total || 0);
        setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
      } catch (err) {
        if (!isMounted) return;
        console.error('Failed to load jobs matching search:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchJobs();
    return () => {
      isMounted = false;
    };
  }, [searchParams]);

  // Update URL helper
  const updateURLParams = (updates, resetPage = true) => {
    const next = new URLSearchParams(searchParams);
    Object.entries(updates).forEach(([key, val]) => {
      if (val !== null && val !== undefined && val !== '') {
        next.set(key, val);
      } else {
        next.delete(key);
      }
    });
    if (resetPage) {
      next.set('page', '1');
    }
    setSearchParams(next);
  };

  // Top search bar submit handler
  const handleSearchSubmit = (e) => {
    e.preventDefault();
    updateURLParams({
      q: searchQuery.trim(),
      location: locationQuery.trim(),
    });
  };

  // Filter change handler (e.g. from sidebar)
  const handleFilterChange = (key, value) => {
    updateURLParams({ [key]: value });
  };

  // Remove individual active filter
  const handleRemoveFilter = (key) => {
    if (key === 'q') setSearchQuery('');
    if (key === 'location') setLocationQuery('');
    updateURLParams({ [key]: '' });
  };

  // Clear all filters
  const handleClearAll = () => {
    setSearchQuery('');
    setLocationQuery('');
    setSearchParams(new URLSearchParams({ page: '1', page_size: '10' }));
  };

  // Sort handler
  const handleSortChange = (newSortBy) => {
    // If sorting by salary, default to desc (highest) unless specified
    const order = newSortBy === 'oldest' ? 'asc' : 'desc';
    updateURLParams({ sort_by: newSortBy, sort_order: order }, false);
  };

  // Page change handler
  const handlePageChange = (newPage) => {
    const next = new URLSearchParams(searchParams);
    next.set('page', newPage.toString());
    setSearchParams(next);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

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
              Search and filter through verified tech, engineering, and remote opportunities.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-medium self-start md:self-auto">
            <span>Phase 8: Advanced Search &amp; Multi-Facet Filtering</span>
          </div>
        </div>
      </div>

      {/* Top Search & Sort Bar */}
      <JobSearchBar
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        locationQuery={locationQuery}
        onLocationChange={setLocationQuery}
        sortBy={currentFilters.sort_by}
        onSortChange={handleSortChange}
        onSubmit={handleSearchSubmit}
        onToggleMobileFilters={() => setMobileFiltersOpen(!mobileFiltersOpen)}
        isMobileFiltersOpen={mobileFiltersOpen}
      />

      {/* Active Filter Chips */}
      <ActiveFilterChips
        filters={currentFilters}
        onRemoveFilter={handleRemoveFilter}
        onClearAll={handleClearAll}
      />

      {/* Main Grid: Sidebar Filters + Results */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8 items-start">
        {/* Left Sidebar Filter Panel (Desktop) */}
        <div className="hidden lg:block lg:col-span-1 sticky top-24">
          <JobFilters
            filters={currentFilters}
            onChange={handleFilterChange}
            onReset={handleClearAll}
          />
        </div>

        {/* Mobile Filters Drawer / Collapsible */}
        {mobileFiltersOpen && (
          <div className="lg:hidden col-span-1">
            <JobFilters
              filters={currentFilters}
              onChange={handleFilterChange}
              onReset={handleClearAll}
            />
          </div>
        )}

        {/* Right Listings Column */}
        <div className="col-span-1 lg:col-span-3 space-y-4">
          {/* Header Count Bar */}
          <div className="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>
              Showing <strong className="text-white font-semibold">{jobs.length}</strong> of{' '}
              <strong className="text-white font-semibold">{total}</strong> jobs found
            </span>
          </div>

          {/* Results Area */}
          {loading ? (
            <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
              <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
              <p className="text-slate-400 text-sm">Searching available positions...</p>
            </div>
          ) : jobs.length === 0 ? (
            <SearchEmptyState onReset={handleClearAll} />
          ) : (
            <div className="space-y-4">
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

              {/* Pagination */}
              <PaginationControls
                page={currentFilters.page}
                totalPages={totalPages}
                total={total}
                onPageChange={handlePageChange}
              />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
