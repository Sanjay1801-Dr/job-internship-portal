import React, { useState } from 'react';
import { GraduationCap, MapPin, Calendar, Clock, DollarSign, Save, X, AlertCircle } from 'lucide-react';

const INTERNSHIP_TYPES = ['FULL_TIME', 'PART_TIME', 'REMOTE', 'HYBRID'];

export default function InternshipForm({ initialData = null, onSubmit, onCancel, isSubmitting = false }) {
  const [formData, setFormData] = useState({
    title: initialData?.title || '',
    location: initialData?.location || '',
    duration: initialData?.duration || '12 Weeks',
    stipend: initialData?.stipend || '',
    stipend_currency: initialData?.stipend_currency || 'USD',
    internship_type: initialData?.internship_type || 'FULL_TIME',
    skills: initialData?.skills ? (Array.isArray(initialData.skills) ? initialData.skills.join(', ') : initialData.skills) : '',
    description: initialData?.description || '',
    responsibilities: initialData?.responsibilities || '',
    requirements: initialData?.requirements || '',
    start_date: initialData?.start_date ? initialData.start_date.slice(0, 10) : '',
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
      setError('Title must be at least 3 characters.');
      return;
    }
    if (formData.description.trim().length < 10) {
      setError('Description must be at least 10 characters.');
      return;
    }
    if (!formData.duration.trim()) {
      setError('Duration is required (e.g. 12 Weeks).');
      return;
    }

    const payload = {
      ...formData,
      title: formData.title.trim(),
      location: formData.location.trim(),
      duration: formData.duration.trim(),
      stipend: formData.stipend.trim() || null,
      description: formData.description.trim(),
      skills: formData.skills ? formData.skills.split(',').map((s) => s.trim()).filter(Boolean) : null,
      responsibilities: formData.responsibilities.trim() || null,
      requirements: formData.requirements.trim() || null,
      start_date: formData.start_date ? `${formData.start_date}T00:00:00Z` : null,
      application_deadline: formData.application_deadline ? `${formData.application_deadline}T23:59:59Z` : null,
    };

    onSubmit(payload);
  };

  return (
    <div className="bg-slate-900 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-2xl">
      <div className="flex items-center justify-between pb-5 mb-6 border-b border-slate-800">
        <div>
          <h2 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
            {initialData ? 'Edit Internship Cohort' : 'Create Internship Opportunity'}
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Publish university student co-ops, summer internships, and graduate trainee programs.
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
              Program / Internship Title <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              name="title"
              value={formData.title}
              onChange={handleChange}
              required
              placeholder="e.g. Summer 2026 Software Engineering Intern"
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
              placeholder="e.g. New York, NY or Remote"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Cohort Duration <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              name="duration"
              value={formData.duration}
              onChange={handleChange}
              required
              placeholder="e.g. 12 Weeks, 3 Months, Summer 2026"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Internship Type
            </label>
            <select
              name="internship_type"
              value={formData.internship_type}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white text-sm focus:outline-none focus:border-indigo-500"
            >
              {INTERNSHIP_TYPES.map((t) => (
                <option key={t} value={t}>
                  {t.replace('_', ' ')}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Stipend / Compensation
            </label>
            <input
              type="text"
              name="stipend"
              value={formData.stipend}
              onChange={handleChange}
              placeholder="e.g. $45/hr or $5,000/month or Paid"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Start Date
            </label>
            <input
              type="date"
              name="start_date"
              value={formData.start_date}
              onChange={handleChange}
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white text-sm focus:outline-none focus:border-indigo-500"
            />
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

          <div className="md:col-span-2">
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Skills Developed / Prerequisites (Comma-separated)
            </label>
            <input
              type="text"
              name="skills"
              value={formData.skills}
              onChange={handleChange}
              placeholder="e.g. Python, SQL, Git, Data Structures"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500"
            />
          </div>

          <div className="md:col-span-2">
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Program Curriculum &amp; Description <span className="text-rose-400">*</span>
            </label>
            <textarea
              name="description"
              rows="4"
              value={formData.description}
              onChange={handleChange}
              required
              placeholder="Describe the mentorship structure, project impact, and learning environment..."
              className="w-full px-4 py-3 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 leading-relaxed"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Learning Goals &amp; Responsibilities
            </label>
            <textarea
              name="responsibilities"
              rows="3"
              value={formData.responsibilities}
              onChange={handleChange}
              placeholder="• Pair with senior engineer&#10;• Ship features to production&#10;• Attend workshops"
              className="w-full px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/80 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 leading-relaxed"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-300 uppercase tracking-wider mb-1.5">
              Prerequisites &amp; Eligibility
            </label>
            <textarea
              name="requirements"
              rows="3"
              value={formData.requirements}
              onChange={handleChange}
              placeholder="• Currently enrolled in university degree&#10;• Passion for technology and problem-solving"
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
              Active cohort accepting student applications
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
            <span>{isSubmitting ? 'Saving...' : initialData ? 'Save Changes' : 'Create Internship'}</span>
          </button>
        </div>
      </form>
    </div>
  );
}
