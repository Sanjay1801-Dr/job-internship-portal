import React from 'react';
import { Briefcase, RotateCcw } from 'lucide-react';

export default function SearchEmptyState({
  title = "No Matches Found",
  message = "We couldn't find any opportunities matching your current search parameters. Try adjusting your filters or search keywords.",
  onReset,
}) {
  return (
    <div className="bg-slate-900/60 rounded-2xl border border-slate-800 p-12 text-center max-w-lg mx-auto shadow-lg">
      <div className="w-14 h-14 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center mx-auto mb-4 text-indigo-400">
        <Briefcase className="w-7 h-7" />
      </div>
      <h3 className="text-lg font-bold text-white mb-2 font-['Plus_Jakarta_Sans']">{title}</h3>
      <p className="text-slate-400 text-xs leading-relaxed mb-6">
        {message}
      </p>
      {onReset && (
        <button
          type="button"
          onClick={onReset}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md shadow-indigo-600/30 transition-all active:scale-95"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          <span>Reset All Search Filters</span>
        </button>
      )}
    </div>
  );
}
