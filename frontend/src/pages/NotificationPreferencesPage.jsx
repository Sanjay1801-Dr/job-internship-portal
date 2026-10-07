import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Bell,
  Mail,
  ShieldAlert,
  Save,
  RotateCcw,
  CheckCircle2,
  AlertCircle,
  ArrowLeft,
  FileText,
  Sparkles,
  Briefcase,
  Sliders,
} from 'lucide-react';
import notificationService from '../services/notificationService';

export default function NotificationPreferencesPage() {
  const [preferences, setPreferences] = useState({
    in_app_application_updates: true,
    in_app_recommendations: true,
    in_app_recruiter_activity: true,
    in_app_system: true,
    email_application_updates: true,
    email_recommendations: false,
    email_recruiter_activity: true,
    email_system: true,
  });

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState(null); // { type: 'success' | 'error', text: '' }

  useEffect(() => {
    fetchPreferences();
  }, []);

  const fetchPreferences = async () => {
    setLoading(true);
    setMessage(null);
    try {
      const data = await notificationService.getPreferences();
      setPreferences({
        in_app_application_updates: data.in_app_application_updates ?? true,
        in_app_recommendations: data.in_app_recommendations ?? true,
        in_app_recruiter_activity: data.in_app_recruiter_activity ?? true,
        in_app_system: data.in_app_system ?? true,
        email_application_updates: data.email_application_updates ?? true,
        email_recommendations: data.email_recommendations ?? false,
        email_recruiter_activity: data.email_recruiter_activity ?? true,
        email_system: data.email_system ?? true,
      });
    } catch (err) {
      setMessage({
        type: 'error',
        text: err?.message || 'Failed to load your notification preferences.',
      });
    } finally {
      setLoading(false);
    }
  };

  const handleToggle = (key) => {
    setPreferences((prev) => ({
      ...prev,
      [key]: !prev[key],
    }));
    if (message) setMessage(null);
  };

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setMessage(null);
    try {
      const updated = await notificationService.updatePreferences(preferences);
      setPreferences({
        in_app_application_updates: updated.in_app_application_updates,
        in_app_recommendations: updated.in_app_recommendations,
        in_app_recruiter_activity: updated.in_app_recruiter_activity,
        in_app_system: updated.in_app_system,
        email_application_updates: updated.email_application_updates,
        email_recommendations: updated.email_recommendations,
        email_recruiter_activity: updated.email_recruiter_activity,
        email_system: updated.email_system,
      });
      setMessage({
        type: 'success',
        text: 'Notification preferences updated successfully.',
      });
    } catch (err) {
      setMessage({
        type: 'error',
        text: err?.message || 'Failed to save preferences. Please try again.',
      });
    } finally {
      setSaving(false);
    }
  };

  const categories = [
    {
      id: 'application_updates',
      title: 'Application Updates',
      desc: 'Notifies you when an application is submitted, status changes, or is withdrawn.',
      icon: FileText,
      color: 'text-indigo-400',
      inAppKey: 'in_app_application_updates',
      emailKey: 'email_application_updates',
    },
    {
      id: 'recruiter_activity',
      title: 'Recruiter & Company Activity',
      desc: 'Updates on job postings, candidate submissions, and interview actions.',
      icon: Briefcase,
      color: 'text-emerald-400',
      inAppKey: 'in_app_recruiter_activity',
      emailKey: 'email_recruiter_activity',
    },
    {
      id: 'recommendations',
      title: 'AI Recommendations & Matches',
      desc: 'Suggested roles matching your resume, skills gap insights, and new matching openings.',
      icon: Sparkles,
      color: 'text-violet-400',
      inAppKey: 'in_app_recommendations',
      emailKey: 'email_recommendations',
    },
    {
      id: 'system',
      title: 'Platform & System Announcements',
      desc: 'Product updates, platform maintenance, and non-security announcements.',
      icon: Bell,
      color: 'text-sky-400',
      inAppKey: 'in_app_system',
      emailKey: 'email_system',
    },
  ];

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-in fade-in duration-200">
      {/* Top Breadcrumb & Header */}
      <div className="mb-6">
        <Link
          to="/notifications"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-white transition mb-3"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Notifications</span>
        </Link>
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center">
            <Sliders className="w-5 h-5 text-indigo-400" />
          </div>
          <div>
            <h1 className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
              Notification Preferences
            </h1>
            <p className="text-sm text-slate-400">
              Customize how and when CareerPulse reaches you across in-app alerts and email.
            </p>
          </div>
        </div>
      </div>

      {/* Security Protection Notice */}
      <div className="p-4 mb-6 rounded-xl bg-slate-900/80 border border-indigo-500/30 flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
        <div className="text-xs leading-relaxed">
          <span className="font-semibold text-white">Security & Policy Alerts Protected: </span>
          <span className="text-slate-300">
            Critical notifications (such as account status changes, password updates, and policy enforcement)
            are always delivered to ensure account security and cannot be disabled.
          </span>
        </div>
      </div>

      {/* Feedback Alert */}
      {message && (
        <div
          className={`p-4 mb-6 rounded-xl flex items-center gap-3 text-xs font-medium ${
            message.type === 'success'
              ? 'bg-emerald-500/10 border border-emerald-500/30 text-emerald-300'
              : 'bg-rose-500/10 border border-rose-500/30 text-rose-300'
          }`}
        >
          {message.type === 'success' ? (
            <CheckCircle2 className="w-4 h-4 flex-shrink-0 text-emerald-400" />
          ) : (
            <AlertCircle className="w-4 h-4 flex-shrink-0 text-rose-400" />
          )}
          <span>{message.text}</span>
        </div>
      )}

      {loading ? (
        <div className="py-16 text-center text-sm text-slate-400">
          Loading notification settings...
        </div>
      ) : (
        <form onSubmit={handleSave} className="space-y-6">
          <div className="bg-slate-900/80 border border-slate-800 rounded-2xl overflow-hidden shadow-xl">
            {/* Header row */}
            <div className="px-6 py-4 bg-slate-800/60 border-b border-slate-800 flex items-center justify-between text-xs font-semibold text-slate-300">
              <span>Notification Categories</span>
              <div className="flex items-center gap-8 sm:gap-12 mr-2">
                <span className="flex items-center gap-1.5 text-slate-300">
                  <Bell className="w-3.5 h-3.5 text-indigo-400" /> In-App
                </span>
                <span className="flex items-center gap-1.5 text-slate-300">
                  <Mail className="w-3.5 h-3.5 text-sky-400" /> Email
                </span>
              </div>
            </div>

            {/* List */}
            <div className="divide-y divide-slate-800">
              {categories.map((cat) => {
                const IconComponent = cat.icon;
                return (
                  <div
                    key={cat.id}
                    className="p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4 hover:bg-slate-800/30 transition"
                  >
                    <div className="flex items-start gap-4">
                      <div className="p-2.5 rounded-xl bg-slate-800 border border-slate-700/60 flex-shrink-0 mt-0.5">
                        <IconComponent className={`w-5 h-5 ${cat.color}`} />
                      </div>
                      <div>
                        <h3 className="text-sm font-semibold text-white">{cat.title}</h3>
                        <p className="text-xs text-slate-400 mt-0.5 leading-relaxed max-w-md">
                          {cat.desc}
                        </p>
                      </div>
                    </div>

                    {/* Channel Toggles */}
                    <div className="flex items-center justify-end gap-10 sm:gap-14 pt-2 sm:pt-0">
                      {/* In-app toggle */}
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          className="sr-only peer"
                          checked={preferences[cat.inAppKey]}
                          onChange={() => handleToggle(cat.inAppKey)}
                        />
                        <div className="w-11 h-6 bg-slate-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600"></div>
                      </label>

                      {/* Email toggle */}
                      <label className="relative inline-flex items-center cursor-pointer">
                        <input
                          type="checkbox"
                          className="sr-only peer"
                          checked={preferences[cat.emailKey]}
                          onChange={() => handleToggle(cat.emailKey)}
                        />
                        <div className="w-11 h-6 bg-slate-700 peer-focus:outline-none rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-slate-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-indigo-600"></div>
                      </label>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Form Actions */}
          <div className="flex items-center justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={fetchPreferences}
              disabled={saving}
              className="px-4 py-2.5 rounded-xl text-xs font-semibold text-slate-300 bg-slate-800/80 hover:bg-slate-700 border border-slate-700/80 transition flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Reset</span>
            </button>
            <button
              type="submit"
              disabled={saving}
              className="px-6 py-2.5 rounded-xl text-xs font-semibold text-white bg-indigo-600 hover:bg-indigo-500 shadow-md shadow-indigo-600/30 transition flex items-center gap-1.5 disabled:opacity-50"
            >
              <Save className="w-4 h-4" />
              <span>{saving ? 'Saving...' : 'Save Preferences'}</span>
            </button>
          </div>
        </form>
      )}
    </div>
  );
}
