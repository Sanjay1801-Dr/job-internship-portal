import React from 'react';
import { Link } from 'react-router-dom';
import { Search, Briefcase, Filter, MapPin, Clock, ArrowLeft, Building2 } from 'lucide-react';

export default function JobsPage() {
  const sampleJobs = [
    {
      title: 'Senior Full-Stack Engineer',
      company: 'TechVision Labs',
      location: 'San Francisco, CA (Hybrid)',
      type: 'Full-time',
      salary: '$140k - $180k',
      tags: ['React', 'FastAPI', 'PostgreSQL'],
      posted: '2 days ago',
    },
    {
      title: 'Backend Systems Engineer',
      company: 'CloudScale Infrastructure',
      location: 'Remote (US/Global)',
      type: 'Full-time',
      salary: '$130k - $165k',
      tags: ['Python', 'Docker', 'Kubernetes'],
      posted: '3 days ago',
    },
    {
      title: 'Frontend React Developer',
      company: 'Nexus Creative Studio',
      location: 'New York, NY',
      type: 'Full-time',
      salary: '$110k - $140k',
      tags: ['React', 'TypeScript', 'Tailwind CSS'],
      posted: '5 days ago',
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
              Explore Job Openings
            </h1>
            <p className="text-slate-400 text-sm mt-1">
              Browse full-time, remote, and contract career opportunities.
            </p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-lg bg-indigo-500/10 border border-indigo-500/30 text-indigo-300 text-xs font-medium self-start md:self-auto">
            <span>Phase 1: UI Scaffolding Active</span>
          </div>
        </div>
      </div>

      {/* Filter / Search Bar Mockup */}
      <div className="p-4 rounded-2xl bg-slate-900/80 border border-slate-800 shadow-lg mb-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              readOnly
              placeholder="Search by job title, skill, or keyword..."
              className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-slate-300 placeholder-slate-500 focus:outline-none cursor-not-allowed"
            />
          </div>
          <div className="relative">
            <MapPin className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              readOnly
              placeholder="Location or 'Remote'..."
              className="w-full pl-10 pr-4 py-2.5 bg-slate-800/80 border border-slate-700/80 rounded-xl text-sm text-slate-300 placeholder-slate-500 focus:outline-none cursor-not-allowed"
            />
          </div>
          <button
            type="button"
            className="flex items-center justify-center gap-2 py-2.5 px-4 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl text-sm font-semibold transition-colors"
          >
            <Filter className="w-4 h-4" />
            <span>Apply Filters (Demo)</span>
          </button>
        </div>
      </div>

      {/* Job Cards */}
      <div className="space-y-4">
        {sampleJobs.map((job, idx) => (
          <div
            key={idx}
            className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 hover:border-slate-700 transition-all flex flex-col md:flex-row md:items-center justify-between gap-4"
          >
            <div className="space-y-2">
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold px-2.5 py-0.5 rounded bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                  {job.type}
                </span>
                <span className="text-xs text-slate-400 flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {job.posted}
                </span>
              </div>
              <h3 className="text-xl font-bold text-white hover:text-indigo-300 transition-colors">
                {job.title}
              </h3>
              <div className="flex flex-wrap items-center gap-3 text-sm text-slate-400">
                <span className="flex items-center gap-1.5 text-slate-300 font-medium">
                  <Building2 className="w-4 h-4 text-indigo-400" />
                  {job.company}
                </span>
                <span>•</span>
                <span className="flex items-center gap-1.5">
                  <MapPin className="w-4 h-4 text-slate-400" />
                  {job.location}
                </span>
                <span>•</span>
                <span className="text-emerald-400 font-semibold">{job.salary}</span>
              </div>
              <div className="flex flex-wrap gap-2 pt-2">
                {job.tags.map((tag, tIdx) => (
                  <span
                    key={tIdx}
                    className="px-2 py-0.5 text-xs rounded bg-slate-800 text-slate-300 border border-slate-700"
                  >
                    {tag}
                  </span>
                ))}
              </div>
            </div>

            <div className="flex md:flex-col items-center justify-end gap-2 shrink-0">
              <button
                type="button"
                className="w-full md:w-auto px-5 py-2.5 rounded-xl bg-slate-800 text-slate-200 hover:bg-slate-700 text-sm font-medium border border-slate-700/80 transition-colors"
              >
                Quick View
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Phase 1 Architecture Notice */}
      <div className="mt-8 p-4 rounded-xl bg-slate-900/40 border border-slate-800 text-center text-xs text-slate-400">
        Job search and direct application processing will be connected to the PostgreSQL database in Phase 2.
      </div>
    </div>
  );
}
