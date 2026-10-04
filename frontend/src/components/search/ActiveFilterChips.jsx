import React from 'react';
import { X, RotateCcw } from 'lucide-react';

export default function ActiveFilterChips({ filters, onRemoveFilter, onClearAll }) {
  const activeChips = [];

  if (filters.q) {
    activeChips.push({ key: 'q', label: `Keyword: "${filters.q}"` });
  }
  if (filters.location) {
    activeChips.push({ key: 'location', label: `Location: ${filters.location}` });
  }
  if (filters.employment_type) {
    activeChips.push({
      key: 'employment_type',
      label: `Type: ${filters.employment_type.replace('_', ' ')}`,
    });
  }
  if (filters.experience_level) {
    activeChips.push({
      key: 'experience_level',
      label: `Level: ${filters.experience_level}`,
    });
  }
  if (filters.internship_type) {
    activeChips.push({
      key: 'internship_type',
      label: `Type: ${filters.internship_type.replace('_', ' ')}`,
    });
  }
  if (filters.company_name) {
    activeChips.push({
      key: 'company_name',
      label: `Company: ${filters.company_name}`,
    });
  }
  if (filters.skills) {
    activeChips.push({
      key: 'skills',
      label: `Skills: ${filters.skills}`,
    });
  }
  if (filters.salary_min) {
    activeChips.push({
      key: 'salary_min',
      label: `Min Salary: $${Number(filters.salary_min).toLocaleString()}`,
    });
  }
  if (filters.salary_max) {
    activeChips.push({
      key: 'salary_max',
      label: `Max Salary: $${Number(filters.salary_max).toLocaleString()}`,
    });
  }
  if (filters.stipend_min) {
    activeChips.push({
      key: 'stipend_min',
      label: `Min Stipend: $${Number(filters.stipend_min).toLocaleString()}`,
    });
  }
  if (filters.stipend_max) {
    activeChips.push({
      key: 'stipend_max',
      label: `Max Stipend: $${Number(filters.stipend_max).toLocaleString()}`,
    });
  }

  if (activeChips.length === 0) return null;

  return (
    <div className="flex flex-wrap items-center gap-2 pt-2">
      <span className="text-xs text-slate-400 font-medium">Active Filters:</span>
      {activeChips.map((chip) => (
        <span
          key={chip.key}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs font-medium"
        >
          <span>{chip.label}</span>
          <button
            type="button"
            onClick={() => onRemoveFilter(chip.key)}
            className="hover:text-white transition-colors"
            title={`Remove ${chip.label}`}
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </span>
      ))}

      <button
        type="button"
        onClick={onClearAll}
        className="inline-flex items-center gap-1 text-xs text-rose-400 hover:text-rose-300 ml-2 transition-colors font-medium"
      >
        <RotateCcw className="w-3 h-3" />
        <span>Clear All</span>
      </button>
    </div>
  );
}
