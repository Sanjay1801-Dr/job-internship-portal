import React, { useState, useEffect } from 'react';
import {
  GraduationCap,
  PlusCircle,
  Loader2,
  AlertCircle,
  CheckCircle2,
  Edit3,
  Trash2,
  Clock,
  DollarSign,
  MapPin,
  ExternalLink,
} from 'lucide-react';
import { Link } from 'react-router-dom';
import internshipService from '../services/internshipService';
import PostingStatusBadge from '../components/postings/PostingStatusBadge';
import InternshipForm from '../components/postings/InternshipForm';

export default function RecruiterInternshipsPage() {
  const [internships, setInternships] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState(null);

  // Form modal state
  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingInternship, setEditingInternship] = useState(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const fetchInternships = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await internshipService.getMyCompanyInternships({ page: 1, page_size: 50 });
      setInternships(data.items || []);
    } catch (err) {
      setError(err?.message || 'Failed to load company internships.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInternships();
  }, []);

  const handleOpenCreate = () => {
    setEditingInternship(null);
    setIsFormOpen(true);
  };

  const handleOpenEdit = (internship) => {
    setEditingInternship(internship);
    setIsFormOpen(true);
  };

  const handleFormSubmit = async (payload) => {
    setIsSubmitting(true);
    setError(null);
    try {
      if (editingInternship) {
        await internshipService.updateInternship(editingInternship.id, payload);
        setSuccessMessage('Internship cohort updated successfully!');
      } else {
        await internshipService.createInternship(payload);
        setSuccessMessage('New internship cohort posted successfully!');
      }
      setIsFormOpen(false);
      setEditingInternship(null);
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchInternships();
    } catch (err) {
      setError(err?.message || 'Failed to save internship.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleTogglePublish = async (internship) => {
    try {
      if (internship.is_published) {
        await internshipService.unpublishInternship(internship.id);
        setSuccessMessage(`"${internship.title}" moved to draft status.`);
      } else {
        await internshipService.publishInternship(internship.id);
        setSuccessMessage(`"${internship.title}" published successfully!`);
      }
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchInternships();
    } catch (err) {
      setError(err?.message || 'Failed to update publishing status.');
    }
  };

  const handleToggleActive = async (internship) => {
    try {
      if (internship.is_active) {
        await internshipService.deactivateInternship(internship.id);
        setSuccessMessage(`"${internship.title}" deactivated/closed.`);
      } else {
        await internshipService.activateInternship(internship.id);
        setSuccessMessage(`"${internship.title}" reopened and activated.`);
      }
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchInternships();
    } catch (err) {
      setError(err?.message || 'Failed to update active status.');
    }
  };

  const handleDelete = async (internship) => {
    if (!window.confirm(`Permanently delete "${internship.title}"? This action cannot be undone.`)) {
      return;
    }
    try {
      await internshipService.deleteInternship(internship.id);
      setSuccessMessage('Internship cohort deleted.');
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchInternships();
    } catch (err) {
      setError(err?.message || 'Failed to delete internship.');
    }
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Toast Feedback */}
      {successMessage && (
        <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3 shadow-lg">
          <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0" />
          <span className="font-medium">{successMessage}</span>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-3 shadow-lg">
          <AlertCircle className="w-5 h-5 text-rose-400 flex-shrink-0" />
          <span className="font-medium">{error}</span>
        </div>
      )}

      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-violet-500/10 text-violet-400 border border-violet-500/20">
            <GraduationCap className="w-3.5 h-3.5" />
            <span>Recruiter Console</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            Internship Cohort Management
          </h1>
          <p className="text-slate-400 text-sm">
            Launch and oversee university co-ops, summer internships, and emerging talent tracks.
          </p>
        </div>

        <div>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all active:scale-95"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Post Internship</span>
          </button>
        </div>
      </div>

      {/* Form Drawer / Area */}
      {isFormOpen && (
        <div className="transition-all duration-300">
          <InternshipForm
            initialData={editingInternship}
            onSubmit={handleFormSubmit}
            onCancel={() => {
              setIsFormOpen(false);
              setEditingInternship(null);
            }}
            isSubmitting={isSubmitting}
          />
        </div>
      )}

      {/* Cohorts List */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading your company's internship cohorts...</p>
        </div>
      ) : internships.length === 0 ? (
        <div className="bg-slate-900/60 rounded-2xl border border-slate-800 p-12 text-center max-w-lg mx-auto">
          <GraduationCap className="w-12 h-12 text-slate-500 mx-auto mb-3" />
          <h3 className="text-lg font-bold text-white mb-1">No Internships Posted Yet</h3>
          <p className="text-slate-400 text-sm mb-5">
            Your organization has not published any internship opportunities. Post a cohort to reach students and early-career candidates.
          </p>
          <button
            onClick={handleOpenCreate}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-md transition"
          >
            <PlusCircle className="w-4 h-4" />
            <span>Post Internship Cohort</span>
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="flex items-center justify-between text-xs text-slate-400 px-1">
            <span>Showing {internships.length} internship cohorts for your organization</span>
          </div>

          <div className="grid grid-cols-1 gap-4">
            {internships.map((internship) => (
              <div
                key={internship.id}
                className="bg-slate-900/90 rounded-2xl border border-slate-800 hover:border-slate-700/80 p-6 backdrop-blur-md shadow-lg transition-all flex flex-col md:flex-row md:items-center justify-between gap-6"
              >
                <div className="space-y-3 flex-1 min-w-0">
                  <div className="flex flex-wrap items-center gap-3">
                    <h3 className="text-lg font-bold text-white truncate font-['Plus_Jakarta_Sans']">
                      {internship.title}
                    </h3>
                    <PostingStatusBadge isPublished={internship.is_published} isActive={internship.is_active} />
                  </div>

                  <div className="flex flex-wrap items-center gap-3 text-xs text-slate-300">
                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60">
                      <MapPin className="w-3.5 h-3.5 text-rose-400" />
                      {internship.location}
                    </span>

                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60">
                      <Clock className="w-3.5 h-3.5 text-indigo-400" />
                      {internship.duration}
                    </span>

                    <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-800 border border-slate-700/60">
                      {internship.internship_type?.replace('_', ' ')}
                    </span>

                    {internship.stipend && (
                      <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300">
                        <DollarSign className="w-3.5 h-3.5 text-emerald-400" />
                        {internship.stipend}
                      </span>
                    )}
                  </div>

                  {internship.skills && internship.skills.length > 0 && (
                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {internship.skills.slice(0, 5).map((skill, idx) => (
                        <span
                          key={idx}
                          className="px-2 py-0.5 rounded bg-slate-800 text-[11px] text-slate-400 border border-slate-700/40"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                {/* Actions Toolbar */}
                <div className="flex flex-wrap items-center gap-2 md:self-center pt-4 md:pt-0 border-t md:border-t-0 border-slate-800">
                  <Link
                    to={`/internships/${internship.id}`}
                    target="_blank"
                    className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 text-xs transition"
                    title="View public page"
                  >
                    <ExternalLink className="w-4 h-4" />
                  </Link>

                  <button
                    onClick={() => handleOpenEdit(internship)}
                    className="p-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 hover:text-white border border-slate-700 text-xs transition"
                    title="Edit details"
                  >
                    <Edit3 className="w-4 h-4" />
                  </button>

                  <button
                    onClick={() => handleTogglePublish(internship)}
                    className={`px-3 py-1.5 rounded-xl border text-xs font-semibold transition ${
                      internship.is_published
                        ? 'bg-amber-500/10 border-amber-500/30 text-amber-300 hover:bg-amber-500/20'
                        : 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/20'
                    }`}
                  >
                    {internship.is_published ? 'Unpublish' : 'Publish'}
                  </button>

                  <button
                    onClick={() => handleToggleActive(internship)}
                    className={`px-3 py-1.5 rounded-xl border text-xs font-semibold transition ${
                      internship.is_active
                        ? 'bg-rose-500/10 border-rose-500/30 text-rose-300 hover:bg-rose-500/20'
                        : 'bg-indigo-500/10 border-indigo-500/30 text-indigo-300 hover:bg-indigo-500/20'
                    }`}
                  >
                    {internship.is_active ? 'Close' : 'Reopen'}
                  </button>

                  <button
                    onClick={() => handleDelete(internship)}
                    className="p-2 rounded-xl bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30 text-xs transition"
                    title="Delete permanently"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
