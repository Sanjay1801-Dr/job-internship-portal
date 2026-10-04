import React from 'react';
import { Filter, DollarSign, MapPin, Building2, Code2, GraduationCap } from 'lucide-react';

export default function InternshipFilters({
  filters,
  onChange,
  onReset,
}) {
  return (
    <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-6 shadow-xl backdrop-blur-md">
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center gap-2 text-white font-bold text-sm font-['Plus_Jakarta_Sans']">
          <Filter className="w-4 h-4 text-purple-400" />
          <span>Filter Cohorts</span>
        </div>
        <button
          type="button"
          onClick={onReset}
          className="text-xs text-purple-400 hover:text-purple-300 font-medium transition"
        >
          Reset
        </button>
      </div>

      {/* Internship Type */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <GraduationCap className="w-3.5 h-3.5 text-purple-400" />
          <span>Cohort Track</span>
        </label>
        <select
          value={filters.internship_type || ''}
          onChange={(e) => onChange('internship_type', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white focus:outline-none focus:border-purple-500 transition"
        >
          <option value="">All Internship Types</option>
          <option value="SUMMER">Summer Internship</option>
          <option value="WINTER">Winter Internship</option>
          <option value="FALL">Fall Internship</option>
          <option value="SPRING">Spring Internship</option>
          <option value="CO_OP">Co-op Program</option>
          <option value="VIRTUAL">Virtual / Remote</option>
          <option value="YEAR_ROUND">Year-Round</option>
          <option value="FULL_TIME">Full Time</option>
          <option value="PART_TIME">Part Time</option>
          <option value="REMOTE">Remote</option>
          <option value="HYBRID">Hybrid</option>
        </select>
      </div>

      {/* Location */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <MapPin className="w-3.5 h-3.5 text-rose-400" />
          <span>Location</span>
        </label>
        <input
          type="text"
          placeholder="City, State, or 'Remote'..."
          value={filters.location || ''}
          onChange={(e) => onChange('location', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
        />
      </div>

      {/* Company Name */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Building2 className="w-3.5 h-3.5 text-indigo-400" />
          <span>Company</span>
        </label>
        <input
          type="text"
          placeholder="e.g. OpenAI, Meta..."
          value={filters.company_name || ''}
          onChange={(e) => onChange('company_name', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
        />
      </div>

      {/* Skills */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Code2 className="w-3.5 h-3.5 text-emerald-400" />
          <span>Skills / Technologies</span>
        </label>
        <input
          type="text"
          placeholder="PyTorch, React, Java..."
          value={filters.skills || ''}
          onChange={(e) => onChange('skills', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
        />
      </div>

      {/* Stipend Range */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <DollarSign className="w-3.5 h-3.5 text-emerald-400" />
          <span>Stipend Filter</span>
        </label>
        <div className="grid grid-cols-2 gap-2">
          <div>
            <span className="text-[10px] text-slate-400 block mb-1">Min ($)</span>
            <input
              type="number"
              placeholder="e.g. 25"
              min="0"
              value={filters.stipend_min || ''}
              onChange={(e) => onChange('stipend_min', e.target.value)}
              className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
            />
          </div>
          <div>
            <span className="text-[10px] text-slate-400 block mb-1">Max ($)</span>
            <input
              type="number"
              placeholder="e.g. 60"
              min="0"
              value={filters.stipend_max || ''}
              onChange={(e) => onChange('stipend_max', e.target.value)}
              className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-purple-500 transition"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
