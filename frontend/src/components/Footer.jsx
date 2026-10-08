import React from 'react';
import { Briefcase, Heart, Shield, Code, Terminal } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Footer() {
  return (
    <footer className="border-t border-slate-800/80 bg-slate-950/60 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          {/* Brand Info */}
          <div className="md:col-span-2 space-y-4">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-lg bg-indigo-600 flex items-center justify-center">
                <Briefcase className="w-5 h-5 text-white" />
              </div>
              <span className="text-lg font-bold text-white tracking-tight">
                Career<span className="text-indigo-400">Pulse</span>
              </span>
            </div>
            <p className="text-slate-400 text-sm max-w-md leading-relaxed">
              A modern, production-grade full-stack portal connecting ambitious students and professionals with top internships and high-impact career opportunities.
            </p>
            <div className="flex items-center gap-2 text-xs text-slate-500">
              <Terminal className="w-3.5 h-3.5 text-indigo-400" />
              <span>FastAPI (Python) + React (Vite) + Tailwind CSS</span>
            </div>
          </div>

          {/* Quick Links */}
          <div>
            <h4 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">
              Explore Portal
            </h4>
            <ul className="space-y-2.5 text-sm text-slate-400">
              <li>
                <Link to="/" className="hover:text-indigo-400 transition-colors">
                  Home Overview
                </Link>
              </li>
              <li>
                <Link to="/jobs" className="hover:text-indigo-400 transition-colors">
                  Browse Jobs
                </Link>
              </li>
              <li>
                <Link to="/internships" className="hover:text-indigo-400 transition-colors">
                  Browse Internships
                </Link>
              </li>
              <li>
                <a 
                  href={`${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/docs`} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="hover:text-indigo-400 transition-colors inline-flex items-center gap-1"
                >
                  API Docs (Swagger)
                </a>
              </li>
            </ul>
          </div>

          {/* Development Status */}
          <div>
            <h4 className="text-sm font-semibold text-slate-200 uppercase tracking-wider mb-4">
              Platform Status
            </h4>
            <div className="p-3 rounded-lg bg-slate-900 border border-slate-800 text-xs space-y-1.5">
              <div className="flex items-center justify-between text-slate-300 font-medium">
                <span>Stage</span>
                <span className="text-emerald-400 font-semibold">Production Ready</span>
              </div>
              <p className="text-slate-400">
                Full-Stack Job &amp; Internship Platform v1.0.0
              </p>
              <div className="pt-2 border-t border-slate-800 text-[11px] text-slate-500">
                All 16 Development Phases Complete
              </div>
            </div>
          </div>

        </div>

        {/* Bottom bar */}
        <div className="pt-8 border-t border-slate-800/60 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-500">
          <p>© {new Date().getFullYear()} CareerPulse. All rights reserved.</p>
          <div className="flex items-center gap-1">
            <span>Built with precision &amp; modern engineering standards</span>
          </div>
        </div>
      </div>
    </footer>
  );
}
