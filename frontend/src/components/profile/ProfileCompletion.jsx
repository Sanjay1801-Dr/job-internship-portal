import React from 'react';
import { CheckCircle2, CircleDashed, Sparkles } from 'lucide-react';

export default function ProfileCompletion({ completion }) {
  const percentage = completion?.completion_percentage || 0;
  const breakdown = completion?.breakdown || {};

  const labels = {
    basic_info: 'Contact Info',
    headline: 'Headline',
    about: 'About Me',
    location: 'Location',
    skills: 'Skills',
    education: 'Education',
    experience: 'Experience',
    projects: 'Projects',
    certifications: 'Certifications',
    professional_links: 'Social Links',
  };

  return (
    <div className="bg-slate-900/70 border border-slate-800/80 rounded-2xl p-6 backdrop-blur shadow-lg">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="text-sm font-semibold tracking-wider uppercase text-indigo-400">
              Profile Strength
            </span>
            <Sparkles className="w-4 h-4 text-indigo-400" />
          </div>
          <h3 className="text-xl font-bold text-white mt-0.5">
            {percentage === 100 ? 'All Star Profile' : `${percentage}% Completed`}
          </h3>
        </div>
        <div className="text-right">
          <span className="text-2xl font-extrabold text-white">{percentage}%</span>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="w-full bg-slate-800 rounded-full h-3 overflow-hidden p-0.5 border border-slate-700/50 mb-6">
        <div
          className={`h-full rounded-full transition-all duration-700 ${
            percentage === 100
              ? 'bg-gradient-to-r from-emerald-500 to-teal-400'
              : percentage >= 60
              ? 'bg-gradient-to-r from-indigo-500 to-violet-500'
              : 'bg-gradient-to-r from-amber-500 to-orange-500'
          }`}
          style={{ width: `${percentage}%` }}
        />
      </div>

      {/* Section Checklist Pills */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-2.5">
        {Object.entries(breakdown).map(([key, item]) => {
          const isDone = item.completed;
          return (
            <div
              key={key}
              className={`flex items-center gap-2 px-3 py-2 rounded-xl text-xs font-medium border transition ${
                isDone
                  ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
                  : 'bg-slate-800/50 border-slate-700/40 text-slate-400'
              }`}
            >
              {isDone ? (
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
              ) : (
                <CircleDashed className="w-3.5 h-3.5 text-slate-500 shrink-0" />
              )}
              <span className="truncate">{labels[key] || key}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
