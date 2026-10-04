import React from 'react';
import { Filter, DollarSign, MapPin, Building2, Code2, Briefcase, Award } from 'lucide-react';

export default function JobFilters({
  filters,
  onChange,
  onReset,
}) {
  return (
    <div className="p-6 rounded-2xl bg-slate-900/90 border border-slate-800 space-y-6 shadow-xl backdrop-blur-md">
      <div className="flex items-center justify-between border-b border-slate-800 pb-4">
        <div className="flex items-center gap-2 text-white font-bold text-sm font-['Plus_Jakarta_Sans']">
          <Filter className="w-4 h-4 text-indigo-400" />
          <span>Filter Opportunities</span>
        </div>
        <button
          type="button"
          onClick={onReset}
          className="text-xs text-indigo-400 hover:text-indigo-300 font-medium transition"
        >
          Reset
        </button>
      </div>

      {/* Employment Type */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Briefcase className="w-3.5 h-3.5 text-indigo-400" />
          <span>Employment Type</span>
        </label>
        <select
          value={filters.employment_type || ''}
          onChange={(e) => onChange('employment_type', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500 transition"
        >
          <option value="">All Employment Types</option>
          <option value="FULL_TIME">Full Time</option>
          <option value="PART_TIME">Part Time</option>
          <option value="CONTRACT">Contract</option>
          <option value="INTERNSHIP">Internship</option>
          <option value="FREELANCE">Freelance</option>
          <option value="REMOTE">Remote</option>
        </select>
      </div>

      {/* Experience Level */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Award className="w-3.5 h-3.5 text-indigo-400" />
          <span>Experience Level</span>
        </label>
        <select
          value={filters.experience_level || ''}
          onChange={(e) => onChange('experience_level', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white focus:outline-none focus:border-indigo-500 transition"
        >
          <option value="">All Experience Levels</option>
          <option value="ENTRY">Entry Level</option>
          <option value="MID">Mid Level</option>
          <option value="SENIOR">Senior Level</option>
          <option value="LEAD">Lead / Architect</option>
          <option value="EXECUTIVE">Executive</option>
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
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
        />
      </div>

      {/* Company Name */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Building2 className="w-3.5 h-3.5 text-purple-400" />
          <span>Company</span>
        </label>
        <input
          type="text"
          placeholder="e.g. Google, Acme..."
          value={filters.company_name || ''}
          onChange={(e) => onChange('company_name', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
        />
      </div>

      {/* Skills */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <Code2 className="w-3.5 h-3.5 text-emerald-400" />
          <span>Required Skills</span>
        </label>
        <input
          type="text"
          placeholder="Python, React, Docker..."
          value={filters.skills || ''}
          onChange={(e) => onChange('skills', e.target.value)}
          className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
        />
      </div>

      {/* Salary Range */}
      <div className="space-y-2">
        <label className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
          <DollarSign className="w-3.5 h-3.5 text-emerald-400" />
          <span>Annual Salary Budget</span>
        </label>
        <div className="grid grid-cols-2 gap-2">
          <div>
            <span className="text-[10px] text-slate-400 block mb-1">Min ($)</span>
            <input
              type="number"
              placeholder="e.g. 60000"
              min="0"
              value={filters.salary_min || ''}
              onChange={(e) => onChange('salary_min', e.target.value)}
              className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
            />
          </div>
          <div>
            <span className="text-[10px] text-slate-400 block mb-1">Max ($)</span>
            <input
              type="number"
              placeholder="e.g. 150000"
              min="0"
              value={filters.salary_max || ''}
              onChange={(e) => onChange('salary_max', e.target.value)}
              className="w-full px-3 py-2 bg-slate-800/80 border border-slate-700/80 rounded-xl text-xs text-white placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition"
            />
          </div>
        </div>
      </div>
    </div>
  );
}
