import React from 'react';
import { CheckCircle2, AlertCircle, Sparkles } from 'lucide-react';

export default function CompanyCompletion({ completion }) {
  if (!completion) return null;

  const { percentage = 0, completed_sections = [], missing_sections = [] } = completion;

  const getColorTier = (pct) => {
    if (pct >= 80) return 'from-emerald-500 to-teal-400 text-emerald-400 border-emerald-500/30';
    if (pct >= 50) return 'from-indigo-500 to-violet-400 text-indigo-400 border-indigo-500/30';
    return 'from-amber-500 to-orange-400 text-amber-400 border-amber-500/30';
  };

  return (
    <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <Sparkles className="w-5 h-5 text-indigo-400" />
            <h3 className="text-base font-semibold text-white">Company Profile Strength</h3>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            Complete your company branding and details to attract top tier candidates.
          </p>
        </div>

        <div className="flex items-baseline gap-1">
          <span className="text-3xl font-extrabold text-white font-['Plus_Jakarta_Sans']">
            {percentage}%
          </span>
          <span className="text-xs text-slate-400 font-medium">completed</span>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="w-full h-2.5 bg-slate-800 rounded-full overflow-hidden mb-6 p-0.5 border border-slate-700/50">
        <div
          className={`h-full rounded-full bg-gradient-to-r ${getColorTier(percentage)} transition-all duration-500 ease-out`}
          style={{ width: `${Math.max(5, percentage)}%` }}
        />
      </div>

      {/* Status Breakdown */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Completed */}
        <div className="space-y-2">
          <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">
            Completed Sections ({completed_sections.length})
          </span>
          <div className="flex flex-wrap gap-1.5">
            {completed_sections.map((section) => (
              <span
                key={section}
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-xs font-medium"
              >
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                {section}
              </span>
            ))}
          </div>
        </div>

        {/* Missing */}
        {missing_sections.length > 0 && (
          <div className="space-y-2">
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block">
              Recommended Additions ({missing_sections.length})
            </span>
            <div className="flex flex-wrap gap-1.5">
              {missing_sections.map((section) => (
                <span
                  key={section}
                  className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-800/80 border border-slate-700/60 text-slate-400 text-xs font-medium"
                >
                  <AlertCircle className="w-3.5 h-3.5 text-amber-400" />
                  {section}
                </span>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
