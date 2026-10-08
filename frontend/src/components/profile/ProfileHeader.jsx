import React from 'react';
import { MapPin, Mail, Phone, Globe, ExternalLink, Edit3, UserCheck } from 'lucide-react';
import { getSafeUrl } from '../../utils/url';


export default function ProfileHeader({ profile, user, onEditClick }) {
  const initials = user?.full_name
    ? user.full_name
        .split(' ')
        .map((n) => n[0])
        .join('')
        .toUpperCase()
        .slice(0, 2)
    : 'JS';

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 sm:p-8 backdrop-blur shadow-xl relative overflow-hidden">
      {/* Ambient background glow */}
      <div className="absolute -top-24 -right-24 w-72 h-72 bg-indigo-500/10 rounded-full blur-3xl pointer-events-none" />

      <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 relative z-10">
        <div className="flex flex-col sm:flex-row gap-5 items-start">
          {/* Avatar / Photo */}
          <div className="relative">
            {profile?.profile_image_url ? (
              <img
                src={profile.profile_image_url}
                alt={user?.full_name || 'Profile'}
                className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl object-cover border-2 border-indigo-500/30 shadow-md shadow-indigo-500/10"
              />
            ) : (
              <div className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-gradient-to-tr from-indigo-600 via-indigo-500 to-violet-500 flex items-center justify-center text-3xl font-extrabold text-white shadow-lg shadow-indigo-500/20">
                {initials}
              </div>
            )}
            <span className="absolute -bottom-1 -right-1 px-2 py-0.5 text-[10px] font-bold tracking-wider uppercase bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 rounded-md flex items-center gap-1">
              <UserCheck className="w-2.5 h-2.5" /> Candidate
            </span>
          </div>

          {/* Details */}
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              {user?.full_name || 'Candidate Name'}
            </h1>
            <p className="text-base sm:text-lg text-indigo-400 font-medium mt-1">
              {profile?.headline || 'No headline set yet — Click Edit Profile to add one'}
            </p>

            {/* Quick Metadata badges */}
            <div className="flex flex-wrap items-center gap-y-2 gap-x-4 mt-3 text-sm text-slate-400">
              <div className="flex items-center gap-1.5">
                <Mail className="w-4 h-4 text-slate-500" />
                <span>{user?.email}</span>
              </div>
              {(profile?.phone || user?.phone) && (
                <div className="flex items-center gap-1.5">
                  <Phone className="w-4 h-4 text-slate-500" />
                  <span>{profile?.phone || user?.phone}</span>
                </div>
              )}
              {(profile?.location || profile?.city) && (
                <div className="flex items-center gap-1.5">
                  <MapPin className="w-4 h-4 text-slate-500" />
                  <span>
                    {profile?.location || `${profile?.city || ''}${profile?.country ? `, ${profile.country}` : ''}`}
                  </span>
                </div>
              )}
            </div>

            {/* Social / Portfolio Links */}
            <div className="flex flex-wrap items-center gap-2 mt-4">
              {profile?.github_url && (
                <a
                  href={getSafeUrl(profile.github_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700/60 transition"
                >
                  <svg className="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24">
                    <path fillRule="evenodd" clipRule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z" />
                  </svg>
                  <span>GitHub</span>
                </a>
              )}
              {profile?.linkedin_url && (
                <a
                  href={getSafeUrl(profile.linkedin_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-blue-500/10 hover:bg-blue-500/20 text-blue-300 border border-blue-500/30 transition"
                >
                  <svg className="w-3.5 h-3.5 fill-current" viewBox="0 0 24 24">
                    <path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z" />
                  </svg>
                  <span>LinkedIn</span>
                </a>
              )}
              {profile?.portfolio_url && (
                <a
                  href={getSafeUrl(profile.portfolio_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-purple-500/10 hover:bg-purple-500/20 text-purple-300 border border-purple-500/30 transition"
                >
                  <ExternalLink className="w-3.5 h-3.5" /> Portfolio
                </a>
              )}
              {profile?.website_url && (
                <a
                  href={getSafeUrl(profile.website_url)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800/80 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700/60 transition"
                >
                  <Globe className="w-3.5 h-3.5" /> Website
                </a>
              )}
            </div>
          </div>
        </div>

        {/* Action Button */}
        <button
          onClick={onEditClick}
          className="self-start inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-medium text-sm transition shadow-lg shadow-indigo-600/25 active:scale-95"
        >
          <Edit3 className="w-4 h-4" />
          <span>Edit Profile</span>
        </button>
      </div>

      {/* About text summary */}
      {profile?.about && (
        <div className="mt-6 pt-6 border-t border-slate-800/80">
          <h4 className="text-xs uppercase font-semibold text-slate-400 tracking-wider mb-2">About</h4>
          <p className="text-slate-300 text-sm leading-relaxed whitespace-pre-line">
            {profile.about}
          </p>
        </div>
      )}
    </div>
  );
}
