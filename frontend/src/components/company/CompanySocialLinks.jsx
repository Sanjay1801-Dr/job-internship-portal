import React from 'react';
import { Globe } from 'lucide-react';
import { getSafeUrl } from '../../utils/url';

export default function CompanySocialLinks({ company }) {
  if (!company) return null;

  const links = [
    {
      name: 'Website',
      url: company.website,
      icon: <Globe className="w-4 h-4 text-emerald-400" />,
      bg: 'hover:border-emerald-500/40 hover:bg-emerald-500/10 text-emerald-300',
    },
    {
      name: 'LinkedIn',
      url: company.linkedin_url,
      icon: (
        <svg className="w-4 h-4 text-sky-400 fill-current" viewBox="0 0 24 24">
          <path d="M19 3a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h14m-.5 15.5v-5.3a3.26 3.26 0 0 0-3.26-3.26c-.85 0-1.84.52-2.28 1.3v-1.11h-2.79v8.37h2.79v-4.93c0-.77.62-1.4 1.39-1.4a1.4 1.4 0 0 1 1.4 1.4v4.93h2.75M6.46 8.76a1.64 1.64 0 1 0 0-3.28 1.64 1.64 0 0 0 0 3.28m1.4 9.74V9.93H5.06v8.57h2.8z" />
        </svg>
      ),
      bg: 'hover:border-sky-500/40 hover:bg-sky-500/10 text-sky-300',
    },
    {
      name: 'GitHub',
      url: company.github_url,
      icon: (
        <svg className="w-4 h-4 text-slate-300 fill-current" viewBox="0 0 24 24">
          <path fillRule="evenodd" clipRule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z" />
        </svg>
      ),
      bg: 'hover:border-slate-500/40 hover:bg-slate-500/10 text-slate-300',
    },
    {
      name: 'Twitter / X',
      url: company.twitter_url,
      icon: (
        <svg className="w-4 h-4 text-cyan-400 fill-current" viewBox="0 0 24 24">
          <path d="M18.244 2.25h3.308l-7.227 8.26 8.502 11.24H16.17l-5.214-6.817L4.99 21.75H1.68l7.73-8.835L1.254 2.25H8.08l4.713 6.231zm-1.161 17.52h1.833L7.084 4.126H5.117z" />
        </svg>
      ),
      bg: 'hover:border-cyan-500/40 hover:bg-cyan-500/10 text-cyan-300',
    },
  ];

  const activeLinks = links.filter((l) => Boolean(l.url));

  if (activeLinks.length === 0) {
    return (
      <span className="text-xs text-slate-500 italic">No social links configured</span>
    );
  }

  return (
    <div className="flex flex-wrap items-center gap-2">
      {activeLinks.map((link) => (
        <a
          key={link.name}
          href={getSafeUrl(link.url)}
          target="_blank"
          rel="noopener noreferrer"
          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800/80 border border-slate-700/60 text-xs font-medium transition-all duration-150 ${link.bg}`}
        >
          {link.icon}
          <span>{link.name}</span>
        </a>
      ))}
    </div>
  );
}
