import React, { useState } from 'react';
import { Briefcase, DollarSign, MapPin, Calendar, Save, X, AlertCircle } from 'lucide-react';

const EMPLOYMENT_TYPES = ['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERNSHIP', 'FREELANCE'];
const EXPERIENCE_LEVELS = ['ENTRY', 'MID', 'SENIOR', 'LEAD', 'EXECUTIVE'];

export default function JobForm({ initialData = null, onSubmit, onCancel, isSubmitting = false }) {
  const [formData, setFormData] = useState({
    title: initialData?.title || '',
    location: initialData?.location || '',
    employment_type: initialData?.employment_type || 'FULL_TIME',
    experience_level: initialData?.experience_level || 'MID',
    salary_min: initialData?.salary_min !== null && initialData?.salary_min !== undefined ? initialData.salary_min : '',
    salary_max: initialData?.salary_max !== null && initialData?.salary_max !== undefined ? initialData.salary_max : '',
    salary_currency: initialData?.salary_currency || 'USD',
    skills: initialData?.skills ? (Array.isArray(initialData.skills) ? initialData.skills.join(', ') : initialData.skills) : '',
    benefits: initialData?.benefits ? (Array.isArray(initialData.benefits) ? initialData.benefits.join(', ') : initialData.benefits) : '',
    description: initialData?.description || '',
    responsibilities: initialData?.responsibilities || '',
    requirements: initialData?.requirements || '',
    qualifications: initialData?.qualifications || '',
    application_deadline: initialData?.application_deadline ? initialData.application_deadline.slice(0, 10) : '',
    is_published: initialData?.is_published !== undefined ? initialData.is_published : true,
    is_active: initialData?.is_active !== undefined ? initialData.is_active : true,
  });

  const [error, setError] = useState(null);

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    setError(null);

    if (formData.title.trim().length < 3) {
      setError('Job title must be at least 3 characters.');
      return;
    }
    if (formData.description.trim().length < 10) {
      setError('Job description must be at least 10 characters.');
      return;
    }

    const sMin = formData.salary_min !== '' ? parseFloat(formData.salary_min) : null;
    const sMax = formData.salary_max !== '' ? parseFloat(formData.salary_max) : null;

    if (sMin !== null && sMin < 0) {
      setError('Minimum salary cannot be negative.');
      return;
    }
    if (sMax !== null && sMax < 0) {
      setError('Maximum salary cannot be negative.');
      return;
    }
    if (sMin !== null && sMax !== null && sMax < sMin) {
      setError('Maximum salary cannot be less than minimum salary.');
      return;
    }

    const payload = {
      ...formData,
      title: formData.title.trim(),
      location: formData.location.trim(),
      description: formData.description.trim(),
      salary_min: sMin,
      salary_max: sMax,
      skills: formData.skills ? formData.skills.split(',').map((s) => s.trim()).filter(Boolean) : null,
      benefits: formData.benefits ? formData.benefits.split(',').map((b) => b.trim()).filter(Boolean) : null,
      responsibilities: formData.responsibilities.trim() || null,
      requirements: formData.requirements.trim() || null,
      qualifications: formData.qualifications.trim() || null,
      application_deadline: formData.application_deadline ? `${formData.application_deadline}T23:59:59Z` : null,
    };

    onSubmit(payload);
  };

  return (
    <div className="bg-slate-900 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-2xl">
      <div className="flex items-center justify-between pb-5 mb-6 border-b border-slate-800">
        <div>
          <h2 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
            {initialData ? 'Edit Career Opportunity' : 'Create New Job Posting'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Specify the role expectations, requirements, compensation, and publication state.
          </p>
        </div>

        {onCancel && (
          <button
            onClick={onCancel}
            className="p-2 text-slate-400 hover:text-white rounded-lg hover:bg-slate-800 transition"
          >
            <X className="w-5 h-5" />
          </button>
        )}
      </div>

      {error && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-rose-300 text-sm">
          <AlertCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
          <span>{error}</span>
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Job Title <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              name="title"
              value={formData.title}
              onChange={handleChange}
              required
              placeholder="e.g. Senior Full-Stack Engineer"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Work Location <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              name="location"
              value={formData.location}
              onChange={handleChange}
              required
              placeholder="e.g. San Francisco, CA or Remote"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Employment Type
            </label>
            <select
              name="employment_type"
              value={formData.employment_type}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white text-sm focus:outline-none focus:border-indigo-500"
            >
              {EMPLOYMENT_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t.replace('_', ' ')}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Experience Level
            </label>
            <select
              name="experience_level"
              value={formData.experience_level}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white text-sm focus:outline-none focus:border-indigo-500"
            >
              {EXPERIENCE_LEVELS.map((lvl) => (
                <option key={lvl} value={lvl}>
                  {lvl}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Application Deadline
            </label>
            <input
              type="date"
              name="application_deadline"
              value={formData.application_deadline}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          {/* Salary Grid */}
          <div className="md:col-span-2 grid grid-cols-1 sm:grid-cols-3 gap-3 p-4 rounded-xl bg-slate-800/40 border border-slate-800">
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
                Min Annual Salary
              </label>
              <input
                type="number"
                name="salary_min"
                value={formData.salary_min}
                onChange={handleChange}
                min="0"
                placeholder="e.g. 100000"
                className="w-full px-3 py-2 rounded-lg bg-slate-800 border border-slate-700 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
                Max Annual Salary
              </label>
              <input
                type="number"
                name="salary_max"
                value={formData.salary_max}
                onChange={handleChange}
                min="0"
                placeholder="e.g. 150000"
                className="w-full px-3 py-2 rounded-lg bg-slate-800 border border-slate-700 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-400 uppercase tracking-wider mb-1">
                Currency
              </label>
              <input
                type="text"
                name="salary_currency"
                value={formData.salary_currency}
                onChange={handleChange}
                placeholder="USD"
                className="w-full px-3 py-2 rounded-lg bg-slate-800 border border-slate-700 text-white text-sm focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          {/* Skills & Benefits */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Required Skills (Comma-separated)
            </label>
            <input
              type="text"
              name="skills"
              value={formData.skills}
              onChange={handleChange}
              placeholder="e.g. Python, FastAPI, PostgreSQL, Docker"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Perks &amp; Benefits (Comma-separated)
            </label>
            <input
              type="text"
              name="benefits"
              value={formData.benefits}
              onChange={handleChange}
              placeholder="e.g. Health Insurance, 401(k) Match, Remote Stipend"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          {/* Long Description Areas */}
          <div className="md:col-span-2">
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Job Description / Mission <span className="text-rose-400">*</span>
            </label>
            <textarea
              name="description"
              rows="4"
              value={formData.description}
              onChange={handleChange}
              required
              placeholder="Provide a comprehensive summary of the team, product, and mission..."
              className="w-full px-4 py-3 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 leading-relaxed"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Key Responsibilities
            </label>
            <textarea
              name="responsibilities"
              rows="3"
              value={formData.responsibilities}
              onChange={handleChange}
              placeholder="• Architect microservices&#10;• Mentor engineers&#10;• Review PRs"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 leading-relaxed"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Qualifications &amp; Requirements
            </label>
            <textarea
              name="requirements"
              rows="3"
              value={formData.requirements}
              onChange={handleChange}
              placeholder="• 5+ years with Python or Go&#10;• BS in Computer Science or equivalent"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 leading-relaxed"
            />
          </div>
        </div>

        {/* Status Toggles */}
        <div className="pt-4 border-t border-slate-800 flex flex-wrap items-center gap-6">
          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              name="is_published"
              checked={formData.is_published}
              onChange={handleChange}
              className="w-4 h-4 rounded border-slate-700 text-indigo-600 focus:ring-indigo-500 bg-slate-800"
            />
            <span className="text-xs font-semibold text-slate-300">
              Publish immediately (uncheck to save as draft)
            </span>
          </label>

          <label className="flex items-center gap-3 cursor-pointer">
            <input
              type="checkbox"
              name="is_active"
              checked={formData.is_active}
              onChange={handleChange}
              className="w-4 h-4 rounded border-slate-700 text-indigo-600 focus:ring-indigo-500 bg-slate-800"
            />
            <span className="text-xs font-semibold text-slate-300">
              Active listing accepting candidate applications
            </span>
          </label>
        </div>

        {/* Buttons */}
        <div className="pt-4 border-t border-slate-800 flex items-center justify-end gap-3">
          {onCancel && (
            <button
              type="button"
              onClick={onCancel}
              className="px-5 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-sm font-semibold transition"
            >
              Cancel
            </button>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all active:scale-95"
          >
            <Save className="w-4 h-4" />
            <span>{isSubmitting ? 'Saving...' : initialData ? 'Save Changes' : 'Create Job'}</span>
          </button>
        </div>
      </form>
    </div>
  );
}
