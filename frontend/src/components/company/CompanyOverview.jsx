import React from 'react';
import {
  Briefcase,
  GraduationCap,
  Users,
  Building2,
  Mail,
  Phone,
  Globe,
  MapPin,
  Calendar,
  ShieldCheck,
} from 'lucide-react';
import { getSafeUrl } from '../../utils/url';

export default function CompanyOverview({ company, summary }) {
  if (!company) return null;

  return (
    <div className="space-y-6">
      {/* High-Level Metric Tiles (if summary provided) */}
      {summary && (
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-5 backdrop-blur-md shadow-lg flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
              <Briefcase className="w-6 h-6" />
            </div>
            <div>
              <span className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                {summary.total_jobs ?? 0}
              </span>
              <p className="text-xs text-slate-400 font-medium">Job Postings</p>
            </div>
          </div>

          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-5 backdrop-blur-md shadow-lg flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-violet-500/10 border border-violet-500/20 flex items-center justify-center text-violet-400">
              <GraduationCap className="w-6 h-6" />
            </div>
            <div>
              <span className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                {summary.total_internships ?? 0}
              </span>
              <p className="text-xs text-slate-400 font-medium">Internship Cohorts</p>
            </div>
          </div>

          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-5 backdrop-blur-md shadow-lg flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-400">
              <Users className="w-6 h-6" />
            </div>
            <div>
              <span className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                {summary.total_recruiters ?? 1}
              </span>
              <p className="text-xs text-slate-400 font-medium">Talent Team</p>
            </div>
          </div>
        </div>
      )}

      {/* About Section */}
      <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl">
        <h3 className="text-lg font-bold text-white mb-3 flex items-center gap-2">
          <Building2 className="w-5 h-5 text-indigo-400" />
          About {company.name}
        </h3>
        {company.description ? (
          <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">
            {company.description}
          </p>
        ) : (
          <p className="text-sm text-slate-500 italic">
            No company description provided yet. Add an overview of your mission, products, and culture.
          </p>
        )}
      </div>

      {/* Corporate Metadata Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Contact & Location Info */}
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl space-y-4">
          <h4 className="text-sm font-semibold text-white uppercase tracking-wider text-slate-400 border-b border-slate-800 pb-3 flex items-center gap-2">
            <MapPin className="w-4 h-4 text-rose-400" />
            Contact &amp; Location
          </h4>

          <div className="space-y-3 text-sm">
            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400 flex items-center gap-2">
                <Globe className="w-4 h-4 text-emerald-400" />
                Website
              </span>
              {company.website ? (
                <a
                  href={getSafeUrl(company.website)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-indigo-400 hover:text-indigo-300 font-medium truncate max-w-[200px]"
                >
                  {company.website.replace(/^https?:\/\//, '')}
                </a>
              ) : (
                <span className="text-slate-500 italic text-xs">Not specified</span>
              )}
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400 flex items-center gap-2">
                <Mail className="w-4 h-4 text-sky-400" />
                Contact Email
              </span>
              {company.email ? (
                <a
                  href={`mailto:${company.email}`}
                  className="text-slate-200 hover:text-indigo-300 font-medium"
                >
                  {company.email}
                </a>
              ) : (
                <span className="text-slate-500 italic text-xs">Not specified</span>
              )}
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400 flex items-center gap-2">
                <Phone className="w-4 h-4 text-amber-400" />
                Phone
              </span>
              <span className="text-slate-200 font-medium">
                {company.phone || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400 flex items-center gap-2">
                <MapPin className="w-4 h-4 text-rose-400" />
                Headquarters
              </span>
              <span className="text-slate-200 font-medium text-right">
                {[company.city, company.state, company.country || company.location]
                  .filter(Boolean)
                  .join(', ') || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>
          </div>
        </div>

        {/* Company Attributes */}
        <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl space-y-4">
          <h4 className="text-sm font-semibold text-white uppercase tracking-wider text-slate-400 border-b border-slate-800 pb-3 flex items-center gap-2">
            <ShieldCheck className="w-4 h-4 text-indigo-400" />
            Company Details
          </h4>

          <div className="space-y-3 text-sm">
            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400">Industry</span>
              <span className="text-slate-200 font-medium">
                {company.industry || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400">Company Size</span>
              <span className="text-slate-200 font-medium">
                {company.company_size || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400">Founded Year</span>
              <span className="text-slate-200 font-medium">
                {company.founded_year || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>

            <div className="flex items-center justify-between py-1">
              <span className="text-slate-400">Legal Entity Name</span>
              <span className="text-slate-200 font-medium truncate max-w-[200px]">
                {company.legal_name || <span className="text-slate-500 italic text-xs">Not specified</span>}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
