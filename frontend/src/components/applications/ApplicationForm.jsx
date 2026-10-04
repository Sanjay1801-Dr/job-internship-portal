import React, { useState } from 'react';
import {
  X,
  Send,
  Building2,
  MapPin,
  Briefcase,
  GraduationCap,
  Calendar,
  AlertCircle,
  Loader2,
  FileText,
} from 'lucide-react';
import applicationService from '../../services/applicationService';

export default function ApplicationForm({
  targetType = 'JOB', // 'JOB' or 'INTERNSHIP'
  posting,
  onClose,
  onSuccess,
}) {
  const [coverLetter, setCoverLetter] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const MAX_CHARS = 10000;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (coverLetter.length > MAX_CHARS) {
      setError(`Cover letter cannot exceed ${MAX_CHARS.toLocaleString()} characters.`);
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        cover_letter: coverLetter.trim() || null,
      };

      let result;
      if (targetType === 'JOB') {
        result = await applicationService.applyToJob(posting.id, payload);
      } else {
        result = await applicationService.applyToInternship(posting.id, payload);
      }

      if (onSuccess) {
        onSuccess(result);
      }
    } catch (err) {
      const detail = err.response?.data?.detail;
      if (Array.isArray(detail)) {
        setError(detail.map((d) => d.msg).join(', '));
      } else if (typeof detail === 'string') {
        setError(detail);
      } else {
        setError('Failed to submit application. Please check requirements and try again.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  const isJob = targetType === 'JOB';
  const companyName = posting.company?.name || 'Company';

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-2xl bg-slate-900 border border-slate-800 rounded-3xl p-6 md:p-8 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-start justify-between gap-4">
          <div className="space-y-1">
            <div className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
              {isJob ? <Briefcase className="w-3.5 h-3.5" /> : <GraduationCap className="w-3.5 h-3.5" />}
              <span>{isJob ? 'Job Application' : 'Internship Application'}</span>
            </div>
            <h2 className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
              Apply for {posting.title}
            </h2>
            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 pt-1">
              <span className="inline-flex items-center gap-1 text-slate-300 font-medium">
                <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                {companyName}
              </span>
              <span className="inline-flex items-center gap-1">
                <MapPin className="w-3.5 h-3.5 text-slate-400" />
                {posting.location || 'Remote'}
              </span>
              {posting.application_deadline && (
                <span className="inline-flex items-center gap-1 text-amber-400/90">
                  <Calendar className="w-3.5 h-3.5" />
                  Deadline: {new Date(posting.application_deadline).toLocaleDateString()}
                </span>
              )}
            </div>
          </div>

          <button
            onClick={onClose}
            disabled={submitting}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-sm flex items-start gap-3">
            <AlertCircle className="w-5 h-5 flex-shrink-0 mt-0.5 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {/* Application Form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Cover Letter */}
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <label
                htmlFor="cover_letter"
                className="text-sm font-semibold text-slate-200 flex items-center gap-2"
              >
                <FileText className="w-4 h-4 text-indigo-400" />
                <span>Cover Letter (Optional)</span>
              </label>
              <span
                className={`text-xs ${
                  coverLetter.length > MAX_CHARS ? 'text-rose-400 font-bold' : 'text-slate-400'
                }`}
              >
                {coverLetter.length.toLocaleString()} / {MAX_CHARS.toLocaleString()}
              </span>
            </div>
            <textarea
              id="cover_letter"
              rows={7}
              value={coverLetter}
              onChange={(e) => setCoverLetter(e.target.value)}
              placeholder="Introduce yourself, highlight relevant experiences or projects, and explain why you're a great fit for this opportunity..."
              className="w-full px-4 py-3 bg-slate-950/60 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500 text-sm leading-relaxed transition-all resize-y"
            />
            <p className="text-xs text-slate-400">
              Note: Full resume upload &amp; parsing will be available in Phase 10. Your candidate profile snapshot is automatically submitted with this application.
            </p>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-800">
            <button
              type="button"
              onClick={onClose}
              disabled={submitting}
              className="px-5 py-2.5 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 hover:text-white text-sm font-semibold transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting || coverLetter.length > MAX_CHARS}
              className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 disabled:pointer-events-none text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all active:scale-95"
            >
              {submitting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin text-white" />
                  <span>Submitting Application...</span>
                </>
              ) : (
                <>
                  <Send className="w-4 h-4 text-indigo-200" />
                  <span>Submit Application</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
