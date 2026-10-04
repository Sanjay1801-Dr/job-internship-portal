import React from 'react';
import { Link } from 'react-router-dom';
import { GraduationCap, ArrowLeft, Building2, MapPin, Calendar, Award } from 'lucide-react';

export default function InternshipsPage() {
  const sampleInternships = [
    {
      title: 'Summer 2026 Software Engineer Intern',
      company: 'Apex Systems',
      location: 'Seattle, WA (On-site)',
      duration: '12 Weeks (Paid)',
      stipend: '$52 / hour + Housing Stipend',
      eligibility: 'Sophomore, Junior, or Master Students',
      cohort: 'Summer 2026',
    },
    {
      title: 'Machine Learning Research Intern',
      company: 'Cognitive Dynamics',
      location: 'Boston, MA (Hybrid)',
      duration: '16 Weeks (Paid)',
      stipend: '$55 / hour',
      eligibility: 'MS/PhD Candidates in CS or related fields',
      cohort: 'Fall 2026',
    },
    {
      title: 'Product Design & UX Intern',
      company: 'Pulse Creative',
      location: 'Remote',
      duration: '10 Weeks (Paid)',
      stipend: '$40 / hour',
      eligibility: 'Undergraduate Students',
      cohort: 'Summer 2026',
    },
  ];

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 w-full">
      {/* Header & Breadcrumb */}
      <div className="mb-8">
        <Link 
          to="/" 
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-indigo-400 transition-colors mb-3"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </Link>
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-extrabold text-white tracking-tight">
              Internship Opportunities
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Curated student internships, co-ops, and early-career pathways.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-purple-500/10 border border-purple-500/30 text-purple-300 text-xs font-medium self-start md:self-auto">
            <GraduationCap className="w-4 h-4 text-purple-400" />
            <span>Student &amp; Early Talent Track</span>
          </div>
        </div>
      </div>

      {/* Internships List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {sampleInternships.map((internship, idx) => (
          <div
            key={idx}
            className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 hover:border-purple-500/40 transition-all flex flex-col justify-between"
          >
            <div>
              <div className="flex items-center justify-between gap-2 mb-3">
                <span className="px-2.5 py-0.5 rounded text-[11px] font-semibold bg-purple-500/10 text-purple-400 border border-purple-500/20">
                  {internship.cohort}
                </span>
                <span className="text-xs text-slate-400 flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5 text-slate-400" />
                  {internship.duration}
                </span>
              </div>

              <h3 className="text-lg font-bold text-white mb-2 leading-snug">
                {internship.title}
              </h3>

              <div className="space-y-1.5 text-xs text-slate-400 mb-4">
                <div className="flex items-center gap-2 text-slate-300 font-medium">
                  <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                  {internship.company}
                </div>
                <div className="flex items-center gap-2">
                  <MapPin className="w-3.5 h-3.5 text-slate-500" />
                  {internship.location}
                </div>
                <div className="flex items-center gap-2">
                  <Award className="w-3.5 h-3.5 text-amber-400" />
                  <span>{internship.eligibility}</span>
                </div>
              </div>

              <div className="p-2.5 rounded-lg bg-slate-800/60 border border-slate-700/60 text-xs">
                <span className="text-slate-400 block text-[10px] uppercase font-mono">Stipend &amp; Benefits</span>
                <span className="text-emerald-400 font-semibold">{internship.stipend}</span>
              </div>
            </div>

            <div className="mt-6 pt-4 border-t border-slate-800">
              <button
                type="button"
                className="w-full py-2.5 rounded-xl bg-purple-600/80 hover:bg-purple-600 text-white text-xs font-semibold shadow-md transition-colors"
              >
                View Details &amp; Apply
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Notice */}
      <div className="mt-10 p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-center text-xs text-slate-400">
        Direct university credential verification and internship cohort matching will be launched in Phase 2.
      </div>
    </div>
  );
}
