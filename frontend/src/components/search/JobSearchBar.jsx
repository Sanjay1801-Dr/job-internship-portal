import React from 'react';
import { Search, MapPin, SlidersHorizontal, ArrowUpDown } from 'lucide-react';

export default function JobSearchBar({
  searchQuery,
  onSearchChange,
  locationQuery,
  onLocationChange,
  sortBy,
  onSortChange,
  sortOptions = [
    { value: 'newest', label: 'Newest First' },
    { value: 'oldest', label: 'Oldest First' },
    { value: 'salary', label: 'Highest Compensation' },
    { value: 'title', label: 'Title (A-Z)' },
    { value: 'company', label: 'Company (A-Z)' },
    { value: 'relevance', label: 'Most Relevant' },
  ],
  onSubmit,
  onToggleMobileFilters,
  isMobileFiltersOpen,
}) {
  return (
    <div className="p-4 sm:p-5 rounded-2xl bg-slate-900/90 border border-slate-800 shadow-xl backdrop-blur-md space-y-3">
      <form onSubmit={onSubmit} className="flex flex-col md:flex-row items-center gap-3">
        {/* Keyword Search */}
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            placeholder="Search by job title, keywords, tech stack..."
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
          />
        </div>

        {/* Location Search */}
        <div className="relative w-full md:w-64">
          <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-3.5" />
          <input
            type="text"
            placeholder="City, State, or 'Remote'..."
            value={locationQuery}
            onChange={(e) => onLocationChange(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
          />
        </div>

        {/* Actions: Search Button & Mobile Filter Toggle */}
        <div className="flex items-center gap-2 w-full md:w-auto">
          <button
            type="submit"
            className="flex-1 md:flex-none flex items-center justify-center gap-2 py-2.5 px-6 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-sm font-semibold transition shadow-md shadow-indigo-600/30 active:scale-95"
          >
            <Search className="w-4 h-4" />
            <span>Search</span>
          </button>

          {/* Mobile Filter Toggle */}
          <button
            type="button"
            onClick={onToggleMobileFilters}
            className={`lg:hidden flex items-center justify-center p-2.5 rounded-xl border transition ${
              isMobileFiltersOpen
                ? 'bg-indigo-600 text-white border-indigo-500'
                : 'bg-slate-800 text-slate-300 border-slate-700 hover:text-white'
            }`}
            title="Toggle Filter Options"
          >
            <SlidersHorizontal className="w-4 h-4" />
          </button>
        </div>
      </form>

      {/* Sort row */}
      <div className="flex items-center justify-end gap-2 pt-2 border-t border-slate-800/60 text-xs">
        <span className="text-slate-400 flex items-center gap-1 font-medium">
          <ArrowUpDown className="w-3.5 h-3.5 text-indigo-400" />
          <span>Sort By:</span>
        </span>
        <select
          value={sortBy}
          onChange={(e) => onSortChange(e.target.value)}
          className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded-lg text-xs text-white focus:outline-none focus:border-indigo-500 transition"
        >
          {sortOptions.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>
    </div>
  );
}
