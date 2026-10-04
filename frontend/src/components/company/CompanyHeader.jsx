import React from 'react';
import { Link } from 'react-router-dom';
import {
  Building2,
  MapPin,
  Users,
  Calendar,
  CheckCircle2,
  Edit3,
  ExternalLink,
} from 'lucide-react';
import CompanySocialLinks from './CompanySocialLinks';

export default function CompanyHeader({ company, onEdit, isRecruiterView = false }) {
  if (!company) return null;

  const initials = company.name
    ? company.name
        .split(' ')
        .map((n) => n[0])
        .slice(0, 2)
        .join('')
        .toUpperCase()
    : 'CO';

  return (
    <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl relative overflow-hidden">
      {/* Background ambient glow */}
      <div className="absolute top-0 right-0 -mr-20 -mt-20 w-72 h-72 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />

      <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 relative z-10">
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-5">
          {/* Logo / Avatar */}
          <div className="relative group">
            {company.logo_url ? (
              <img
                src={company.logo_url}
                alt={`${company.name} logo`}
                className="w-20 h-20 sm:w-24 sm:h-24 rounded-2xl object-cover bg-slate-800 border-2 border-slate-700/80 shadow-lg"
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.nextSibling.style.display = 'flex';
                }}
              />
            ) : null}
            <div
              className={`w-20 h-20 sm:w-24 sm:h-24 rounded-2xl bg-gradient-to-tr from-indigo-600 to-violet-500 items-center justify-center text-white text-2xl font-bold border-2 border-indigo-400/40 shadow-lg shadow-indigo-500/20 ${
                company.logo_url ? 'hidden' : 'flex'
              }`}
            >
              {initials}
            </div>
          </div>

          {/* Core Info */}
          <div className="space-y-2">
            <div className="flex flex-wrap items-center gap-3">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
                {company.name}
              </h1>

              {company.is_active ? (
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Active Employer
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-400 border border-rose-500/30">
                  Inactive
                </span>
              )}
            </div>

            {company.legal_name && (
              <p className="text-xs text-slate-400 font-medium">
                Legal entity: <span className="text-slate-300">{company.legal_name}</span>
              </p>
            )}

            {/* Badges / Meta Pills */}
            <div className="flex flex-wrap items-center gap-3 pt-1 text-xs text-slate-300">
              {company.industry && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/80 border border-slate-700/60">
                  <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                  {company.industry}
                </span>
              )}

              {company.company_size && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/80 border border-slate-700/60">
                  <Users className="w-3.5 h-3.5 text-sky-400" />
                  {company.company_size}
                </span>
              )}

              {(company.location || company.city) && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/80 border border-slate-700/60">
                  <MapPin className="w-3.5 h-3.5 text-rose-400" />
                  {[company.city, company.state, company.country || company.location]
                    .filter(Boolean)
                    .join(', ')}
                </span>
              )}

              {company.founded_year && (
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800/80 border border-slate-700/60">
                  <Calendar className="w-3.5 h-3.5 text-amber-400" />
                  Founded {company.founded_year}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-3 md:self-start">
          {isRecruiterView && onEdit && (
            <button
              onClick={onEdit}
              className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all active:scale-95"
            >
              <Edit3 className="w-4 h-4" />
              <span>Edit Company</span>
            </button>
          )}

          {company.id && (
            <Link
              to={`/company/${company.id}`}
              className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700/80 text-slate-300 hover:text-white border border-slate-700 text-sm font-medium transition"
              title="Preview public profile page"
            >
              <span>Public View</span>
              <ExternalLink className="w-3.5 h-3.5 text-slate-400" />
            </Link>
          )}
        </div>
      </div>

      {/* Social Links Row */}
      <div className="mt-6 pt-5 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-4">
        <CompanySocialLinks company={company} />

        <div className="text-xs text-slate-400">
          Member since {new Date(company.created_at).toLocaleDateString(undefined, { month: 'short', year: 'numeric' })}
        </div>
      </div>
    </div>
  );
}
