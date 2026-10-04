import React, { useState } from 'react';
import { Plus, Trash2, GraduationCap, Calendar, X } from 'lucide-react';

export default function EducationSection({ educations = [], onAddEducation, onDeleteEducation }) {
  const [showAddForm, setShowAddForm] = useState(false);
  const [formData, setFormData] = useState({
    institution: '',
    degree: '',
    field_of_study: '',
    start_date: '',
    end_date: '',
    is_current: false,
    grade: '',
    description: '',
  });
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const payload = {
        ...formData,
        end_date: formData.is_current ? null : formData.end_date || null,
      };
      await onAddEducation(payload);
      setFormData({
        institution: '',
        degree: '',
        field_of_study: '',
        start_date: '',
        end_date: '',
        is_current: false,
        grade: '',
        description: '',
      });
      setShowAddForm(false);
    } catch (err) {
      setError(err?.message || 'Failed to add education entry');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 backdrop-blur shadow-lg">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/20">
            <GraduationCap className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Education &amp; Academics</h3>
            <p className="text-xs text-slate-400">Degrees, academic institutions, and relevant coursework</p>
          </div>
        </div>

        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-medium text-xs transition"
        >
          <Plus className="w-4 h-4" /> Add Education
        </button>
      </div>

      {/* Add Education Form */}
      {showAddForm && (
        <form onSubmit={handleSubmit} className="mb-6 p-5 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-4">
          <div className="flex items-center justify-between">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300">Add Academic Record</h4>
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="text-slate-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {error && <div className="text-xs text-rose-400">{error}</div>}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Institution *</label>
              <input
                type="text"
                placeholder="e.g. Stanford University"
                value={formData.institution}
                onChange={(e) => setFormData({ ...formData, institution: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Degree *</label>
              <input
                type="text"
                placeholder="e.g. Bachelor of Science"
                value={formData.degree}
                onChange={(e) => setFormData({ ...formData, degree: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Field of Study</label>
              <input
                type="text"
                placeholder="e.g. Computer Science"
                value={formData.field_of_study}
                onChange={(e) => setFormData({ ...formData, field_of_study: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Grade / GPA</label>
              <input
                type="text"
                placeholder="e.g. 3.8 / 4.0 or First Class"
                value={formData.grade}
                onChange={(e) => setFormData({ ...formData, grade: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Start Date *</label>
              <input
                type="date"
                value={formData.start_date}
                onChange={(e) => setFormData({ ...formData, start_date: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">
                End Date {formData.is_current && '(Present)'}
              </label>
              <input
                type="date"
                value={formData.end_date}
                disabled={formData.is_current}
                onChange={(e) => setFormData({ ...formData, end_date: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500 disabled:opacity-30"
              />
            </div>
          </div>

          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id="edu_current"
              checked={formData.is_current}
              onChange={(e) => setFormData({ ...formData, is_current: e.target.checked })}
              className="rounded bg-slate-900 border-slate-700 text-indigo-600 focus:ring-0"
            />
            <label htmlFor="edu_current" className="text-xs text-slate-300">
              I am currently enrolled here
            </label>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="px-3 py-1.5 text-xs text-slate-400 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition disabled:opacity-50"
            >
              {loading ? 'Saving...' : 'Save Education'}
            </button>
          </div>
        </form>
      )}

      {/* Education Timeline */}
      {educations.length === 0 ? (
        <div className="text-center py-6 text-slate-500 text-sm border border-dashed border-slate-800 rounded-xl">
          No education records added yet. Add your university, college, or school.
        </div>
      ) : (
        <div className="space-y-4">
          {educations.map((edu) => (
            <div
              key={edu.id}
              className="p-4 rounded-xl bg-slate-800/40 border border-slate-700/50 flex items-start justify-between gap-4 group"
            >
              <div>
                <h4 className="text-base font-semibold text-white">{edu.institution}</h4>
                <p className="text-sm text-indigo-400 font-medium">
                  {edu.degree}
                  {edu.field_of_study ? ` in ${edu.field_of_study}` : ''}
                </p>
                <div className="flex items-center gap-3 text-xs text-slate-400 mt-1">
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5 text-slate-500" />
                    {edu.start_date} — {edu.is_current ? 'Present' : edu.end_date || 'N/A'}
                  </span>
                  {edu.grade && (
                    <span className="px-2 py-0.5 rounded-md bg-slate-700/50 text-slate-300 font-medium">
                      {edu.grade}
                    </span>
                  )}
                </div>
                {edu.description && (
                  <p className="text-xs text-slate-400 mt-2 leading-relaxed">{edu.description}</p>
                )}
              </div>

              <button
                onClick={() => onDeleteEducation(edu.id)}
                className="opacity-40 group-hover:opacity-100 hover:text-rose-400 transition p-1.5 text-slate-400"
                title="Delete education record"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
