import React from 'react';
import { Link } from 'react-router-dom';
import { Lock, Mail, ArrowLeft, Shield } from 'lucide-react';

export default function LoginPage() {
  return (
    <div className="min-h-[calc(100vh-160px)] flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md">
        <Link 
          to="/" 
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-indigo-400 transition-colors mb-6"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </Link>

        <div className="p-8 rounded-3xl glass-panel border border-slate-800 shadow-2xl relative">
          <div className="text-center mb-8">
            <div className="w-12 h-12 rounded-2xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center mx-auto mb-4 text-indigo-400">
              <Lock className="w-6 h-6" />
            </div>
            <h1 className="text-2xl font-bold text-white tracking-tight">
              Sign In to Your Account
            </h1>
            <p className="text-sm text-slate-400 mt-1">
              Access your job applications and saved bookmarks
            </p>
          </div>

          <form onSubmit={(e) => e.preventDefault()} className="space-y-4">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1.5">
                Email Address
              </label>
              <div className="relative">
                <Mail className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="email"
                  disabled
                  placeholder="name@company.com"
                  className="w-full pl-10 pr-4 py-2.5 bg-slate-900/80 border border-slate-700/80 rounded-xl text-sm text-slate-400 placeholder-slate-500 cursor-not-allowed"
                />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-medium text-slate-300">
                  Password
                </label>
                <span className="text-xs text-slate-500">
                  Forgot?
                </span>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input
                  type="password"
                  disabled
                  placeholder="••••••••••••"
                  className="w-full pl-10 pr-4 py-2.5 bg-slate-900/80 border border-slate-700/80 rounded-xl text-sm text-slate-400 placeholder-slate-500 cursor-not-allowed"
                />
              </div>
            </div>

            <button
              type="button"
              disabled
              className="w-full py-3 px-4 rounded-xl text-sm font-semibold text-white bg-indigo-600/60 cursor-not-allowed mt-2 shadow-md flex items-center justify-center gap-2"
            >
              <Shield className="w-4 h-4" />
              <span>Sign In (Phase 1 Placeholder)</span>
            </button>
          </form>

          {/* Phase 1 Explanatory Note */}
          <div className="mt-6 p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-center text-xs text-slate-400">
            Authentication with JWT, OAuth &amp; role-based access control will be implemented in Phase 2.
          </div>

          <div className="mt-6 text-center text-xs text-slate-400">
            Don't have an account yet?{' '}
            <Link to="/register" className="text-indigo-400 hover:text-indigo-300 font-semibold">
              Register now
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
