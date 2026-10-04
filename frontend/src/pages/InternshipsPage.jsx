import React, { useState, useEffect } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  GraduationCap,
  MapPin,
  Calendar,
  Clock,
  ArrowLeft,
  Building2,
  DollarSign,
  Loader2,
  ExternalLink,
} from 'lucide-react';
import internshipService from '../services/internshipService';
import JobSearchBar from '../components/search/JobSearchBar';
import InternshipFilters from '../components/search/InternshipFilters';
import ActiveFilterChips from '../components/search/ActiveFilterChips';
import PaginationControls from '../components/search/PaginationControls';
import SearchEmptyState from '../components/search/SearchEmptyState';

export default function InternshipsPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  // Primary state derived from URL
  const [internships, setInternships] = useState([]);
  const [loading, setLoading] = useState(true);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(1);
  const [mobileFiltersOpen, setMobileFiltersOpen] = useState(false);

  // Local search bar inputs
  const [searchQuery, setSearchQuery] = useState(searchParams.get('q') || '');
  const [locationQuery, setLocationQuery] = useState(searchParams.get('location') || '');

  // Current applied filters object extracted from URL
  const currentFilters = {
    q: searchParams.get('q') || '',
    location: searchParams.get('location') || '',
    internship_type: searchParams.get('internship_type') || '',
    company_name: searchParams.get('company_name') || '',
    skills: searchParams.get('skills') || '',
    stipend_min: searchParams.get('stipend_min') || '',
    stipend_max: searchParams.get('stipend_max') || '',
    sort_by: searchParams.get('sort_by') || 'newest',
    sort_order: searchParams.get('sort_order') || 'desc',
    page: parseInt(searchParams.get('page') || '1', 10),
    page_size: parseInt(searchParams.get('page_size') || '10', 10),
  };

  useEffect(() => {
    setSearchQuery(searchParams.get('q') || '');
    setLocationQuery(searchParams.get('location') || '');
  }, [searchParams]);

  // Fetch internships from backend whenever searchParams change
  useEffect(() => {
    let isMounted = true;
    const fetchInternships = async () => {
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
        if (searchParams.get('internship_type')) params.internship_type = searchParams.get('internship_type');
        if (searchParams.get('company_name')) params.company_name = searchParams.get('company_name');
        if (searchParams.get('skills')) params.skills = searchParams.get('skills');
        if (searchParams.get('stipend_min')) params.stipend_min = Number(searchParams.get('stipend_min'));
        if (searchParams.get('stipend_max')) params.stipend_max = Number(searchParams.get('stipend_max'));

        const data = await internshipService.listInternships(params);
        if (!isMounted) return;
        setInternships(data.items || []);
        setTotal(data.total || 0);
        setTotalPages(data.total_pages || Math.ceil((data.total || 0) / pageSize) || 1);
      } catch (err) {
        if (!isMounted) return;
        console.error('Failed to load internships matching search:', err);
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchInternships();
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

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    updateURLParams({
      q: searchQuery.trim(),
      location: locationQuery.trim(),
    });
  };

  const handleFilterChange = (key, value) => {
    updateURLParams({ [key]: value });
  };

  const handleRemoveFilter = (key) => {
    if (key === 'q') setSearchQuery('');
    if (key === 'location') setLocationQuery('');
    updateURLParams({ [key]: '' });
  };

  const handleClearAll = () => {
    setSearchQuery('');
    setLocationQuery('');
    setSearchParams(new URLSearchParams({ page: '1', page_size: '10' }));
  };

  const handleSortChange = (newSortBy) => {
    const order = newSortBy === 'oldest' ? 'asc' : 'desc';
    updateURLParams({ sort_by: newSortBy, sort_order: order }, false);
  };

  const handlePageChange = (newPage) => {
    const next = new URLSearchParams(searchParams);
    next.set('page', newPage.toString());
    setSearchParams(next);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const internshipSortOptions = [
    { value: 'newest', label: 'Newest First' },
    { value: 'oldest', label: 'Oldest First' },
    { value: 'stipend', label: 'Highest Stipend' },
    { value: 'title', label: 'Title (A-Z)' },
    { value: 'company', label: 'Company (A-Z)' },
    { value: 'relevance', label: 'Most Relevant' },
  ];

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
              Curated student internships, co-ops, and early-career pathways with transparent stipends.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-purple-500/10 border border-purple-500/30 text-purple-300 text-xs font-medium self-start md:self-auto">
            <GraduationCap className="w-4 h-4 text-purple-400" />
            <span>Student &amp; Early Talent Track</span>
          </div>
        </div>
      </div>

      {/* Top Search Bar */}
      <JobSearchBar
        searchQuery={searchQuery}
        onSearchChange={setSearchQuery}
        locationQuery={locationQuery}
        onLocationChange={setLocationQuery}
        sortBy={currentFilters.sort_by}
        onSortChange={handleSortChange}
        sortOptions={internshipSortOptions}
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
          <InternshipFilters
            filters={currentFilters}
            onChange={handleFilterChange}
            onReset={handleClearAll}
          />
        </div>

        {/* Mobile Filters Drawer */}
        {mobileFiltersOpen && (
          <div className="lg:hidden col-span-1">
            <InternshipFilters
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
              Showing <strong className="text-white font-semibold">{internships.length}</strong> of{' '}
              <strong className="text-white font-semibold">{total}</strong> cohorts found
            </span>
          </div>

          {/* Results Area */}
          {loading ? (
            <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
              <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
              <p className="text-slate-400 text-sm">Searching available internship cohorts...</p>
            </div>
          ) : internships.length === 0 ? (
            <SearchEmptyState
              title="No Internship Cohorts Found"
              message="No student programs match your current filter parameters. Try clearing your filters or changing your search criteria."
              onReset={handleClearAll}
            />
          ) : (
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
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
                            <span>Starts: {new Date(internship.start_date).toLocaleDateString()}</span>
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
                            ? internship.stipend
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
