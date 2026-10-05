import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  MapPin,
  Clock,
  DollarSign,
  Building2,
  ArrowLeft,
  Loader2,
  AlertCircle,
  CheckCircle2,
  Sparkles,
} from 'lucide-react';
import internshipService from '../services/internshipService';
import applicationService from '../services/applicationService';
import { useAuth } from '../context/AuthContext';
import ApplicationForm from '../components/applications/ApplicationForm';
import ApplicationStatusBadge from '../components/applications/ApplicationStatusBadge';
import AIMatchCard from '../components/ai/AIMatchCard';

export default function InternshipDetailsPage() {
  const { internshipId } = useParams();
  const { user, isAuthenticated } = useAuth();
  const [internship, setInternship] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [hasApplied, setHasApplied] = useState(false);
  const [applicationStatus, setApplicationStatus] = useState(null);
  const [showApplyModal, setShowApplyModal] = useState(false);
  const [applySuccessMsg, setApplySuccessMsg] = useState('');

  useEffect(() => {
    const fetchInternship = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await internshipService.getInternshipById(internshipId);
        setInternship(data);
      } catch (err) {
        setError(err?.message || `Internship cohort with ID ${internshipId} not found.`);
      } finally {
        setLoading(false);
      }
    };

    if (internshipId) {
      fetchInternship();
    }
  }, [internshipId]);

  useEffect(() => {
    if (isAuthenticated && user?.role === 'JOB_SEEKER' && internshipId) {
      applicationService.checkApplication({ internship_id: Number(internshipId) })
        .then((res) => {
          if (res?.has_applied) {
            setHasApplied(true);
            setApplicationStatus(res.status);
          }
        })
        .catch((err) => console.error('Failed to check internship application status:', err));
    }
  }, [internshipId, isAuthenticated, user]);

  const handleApplySuccess = (createdApp) => {
    setShowApplyModal(false);
    setHasApplied(true);
    setApplicationStatus(createdApp.status || 'SUBMITTED');
    setApplySuccessMsg('Congratulations! Your internship application has been submitted successfully.');
    setTimeout(() => setApplySuccessMsg(''), 6000);
  };

  if (loading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
        <p className="text-slate-400 text-sm font-medium">Loading internship cohort...</p>
      </div>
    );
  }

  if (error || !internship) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
        <div className="w-16 h-16 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-8 h-8" />
        </div>
        <h2 className="text-2xl font-bold text-white mb-2 font-['Plus_Jakarta_Sans']">
          Cohort Not Found
        </h2>
        <p className="text-slate-400 text-sm max-w-md mx-auto mb-6">
          {error || 'This internship opportunity is no longer accepting applications or is currently unpublished.'}
        </p>
        <Link
          to="/internships"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Browse All Internships</span>
        </Link>
      </div>
    );
  }

  const company = internship.company;
  const companyInitials = company?.name
    ? company.name
        .split(' ')
        .map((n) => n[0])
        .slice(0, 2)
        .join('')
        .toUpperCase()
    : 'CO';

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Back button */}
      <div>
        <Link
          to="/internships"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-400 hover:text-white transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to All Internships</span>
        </Link>
      </div>

      {/* Main Header Banner */}
      <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl relative overflow-hidden">
        <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 relative z-10">
          <div className="flex flex-col sm:flex-row items-start sm:items-center gap-5">
            {company?.logo_url ? (
              <img
                src={company.logo_url}
                alt={`${company.name} logo`}
                className="w-16 h-16 sm:w-20 sm:h-20 rounded-2xl object-cover bg-slate-800 border-2 border-slate-700/80 shadow-md"
                onError={(e) => {
                  e.target.style.display = 'none';
                  e.target.nextSibling.style.display = 'flex';
                }}
              />
            ) : null}
            <div
              className={`w-16 h-16 sm:w-20 sm:h-20 rounded-2xl bg-gradient-to-tr from-violet-600 to-indigo-500 items-center justify-center text-white text-xl font-bold border-2 border-violet-400/40 shadow-md ${
                company?.logo_url ? 'hidden' : 'flex'
              }`}
            >
              {companyInitials}
            </div>

            <div className="space-y-1.5">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
                {internship.title}
              </h1>

              {company && (
                <div className="flex items-center gap-2 text-sm text-slate-300">
                  <Building2 className="w-4 h-4 text-violet-400" />
                  <Link
                    to={`/company/${company.id}`}
                    className="font-medium hover:text-violet-400 transition"
                  >
                    {company.name}
                  </Link>
                  {company.industry && (
                    <span className="text-xs text-slate-500">• {company.industry}</span>
                  )}
                </div>
              )}

              {/* Meta Pills */}
              <div className="flex flex-wrap items-center gap-2.5 pt-2 text-xs text-slate-300">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800 border border-slate-700/60">
                  <MapPin className="w-3.5 h-3.5 text-rose-400" />
                  {internship.location}
                </span>

                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800 border border-slate-700/60">
                  <Clock className="w-3.5 h-3.5 text-indigo-400" />
                  {internship.duration}
                </span>

                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-lg bg-slate-800 border border-slate-700/60">
                  {internship.internship_type?.replace('_', ' ')}
                </span>

                {internship.stipend && (
                  <span className="inline-flex items-center gap-1 px-3 py-1 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 font-medium">
                    <DollarSign className="w-3.5 h-3.5 text-emerald-400" />
                    {internship.stipend}
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Action / Apply CTA */}
          <div className="flex flex-col items-start md:items-end gap-2 md:self-start">
            {!isAuthenticated ? (
              <Link
                to={`/login?redirect=/internships/${internshipId}`}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-violet-600 hover:bg-violet-500 text-white font-semibold shadow-lg shadow-violet-600/30 transition-all active:scale-95 text-sm"
              >
                <Sparkles className="w-4 h-4 text-violet-200" />
                <span>Login to Apply</span>
              </Link>
            ) : user?.role === 'JOB_SEEKER' ? (
              hasApplied ? (
                <div className="flex flex-col items-start md:items-end gap-1.5">
                  <div className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm font-semibold shadow-sm">
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                    <span>Application Submitted</span>
                  </div>
                  {applicationStatus && (
                    <div className="flex items-center gap-1.5 text-xs text-slate-400">
                      <span>Status:</span>
                      <ApplicationStatusBadge status={applicationStatus} />
                    </div>
                  )}
                </div>
              ) : isDeadlinePassed ? (
                <div className="px-4 py-2.5 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs font-semibold">
                  Application Deadline Passed
                </div>
              ) : (
                <button
                  onClick={() => setShowApplyModal(true)}
                  className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-violet-600 hover:bg-violet-500 text-white font-semibold shadow-lg shadow-violet-600/30 transition-all active:scale-95 text-sm"
                >
                  <Sparkles className="w-4 h-4 text-violet-200" />
                  <span>Apply for Internship</span>
                </button>
              )
            ) : (
              <div className="px-4 py-2.5 rounded-xl bg-slate-800/80 border border-slate-700/60 text-slate-400 text-xs font-medium">
                Viewing as {user?.role === 'ADMIN' ? 'Administrator' : 'Recruiter'}
              </div>
            )}
            <span className="text-[11px] text-slate-500">
              {hasApplied ? 'You have applied to this internship cohort' : 'Applications open for eligible students'}
            </span>
          </div>
        </div>
      </div>

      {/* Success banner */}
      {applySuccessMsg && (
        <div className="p-4 rounded-2xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3 animate-fade-in shadow-lg">
          <CheckCircle2 className="w-5 h-5 flex-shrink-0 text-emerald-400" />
          <span>{applySuccessMsg}</span>
        </div>
      )}

      {/* AI Opportunity Match & Skill Gap Section */}
      {isAuthenticated && user?.role === 'JOB_SEEKER' && (
        <AIMatchCard
          opportunityType="INTERNSHIP"
          opportunityId={internship.id}
          opportunityTitle={internship.title}
        />
      )}

      {/* Details Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          {/* Overview */}
          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl space-y-4">
            <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">Curriculum &amp; Program Overview</h3>
            <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">
              {internship.description}
            </p>
          </div>

          {/* Responsibilities */}
          {internship.responsibilities && (
            <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl space-y-3">
              <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">Learning Objectives &amp; Duties</h3>
              <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">
                {internship.responsibilities}
              </p>
            </div>
          )}

          {/* Requirements */}
          {internship.requirements && (
            <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 md:p-8 backdrop-blur-md shadow-xl space-y-3">
              <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">Eligibility &amp; Prerequisites</h3>
              <p className="text-sm text-slate-300 leading-relaxed whitespace-pre-line">
                {internship.requirements}
              </p>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl space-y-4">
            <h4 className="text-sm font-semibold text-white uppercase tracking-wider text-slate-400 border-b border-slate-800 pb-3">
              Cohort Snapshot
            </h4>

            <div className="space-y-3 text-sm">
              <div className="flex items-center justify-between">
                <span className="text-slate-400">Duration</span>
                <span className="text-slate-200 font-medium">{internship.duration}</span>
              </div>

              <div className="flex items-center justify-between">
                <span className="text-slate-400">Track Type</span>
                <span className="text-slate-200 font-medium">{internship.internship_type?.replace('_', ' ')}</span>
              </div>

              {internship.start_date && (
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Commencement</span>
                  <span className="text-slate-200 font-medium">
                    {new Date(internship.start_date).toLocaleDateString()}
                  </span>
                </div>
              )}

              {internship.application_deadline && (
                <div className="flex items-center justify-between">
                  <span className="text-slate-400">Cutoff Date</span>
                  <span className="text-amber-400 font-medium">
                    {new Date(internship.application_deadline).toLocaleDateString()}
                  </span>
                </div>
              )}
            </div>
          </div>

          {/* Desired Skills */}
          {internship.skills && internship.skills.length > 0 && (
            <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl space-y-3">
              <h4 className="text-sm font-semibold text-white uppercase tracking-wider text-slate-400 border-b border-slate-800 pb-3">
                Skills &amp; Technologies
              </h4>
              <div className="flex flex-wrap gap-2">
                {internship.skills.map((skill, idx) => (
                  <span
                    key={idx}
                    className="px-3 py-1 rounded-lg bg-violet-500/10 border border-violet-500/20 text-violet-300 text-xs font-medium"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Employer Card */}
          {company && (
            <div className="bg-slate-900/90 rounded-2xl border border-slate-800 p-6 backdrop-blur-md shadow-xl space-y-4">
              <h4 className="text-sm font-semibold text-white uppercase tracking-wider text-slate-400 border-b border-slate-800 pb-3">
                Host Employer
              </h4>

              <div className="flex items-center gap-3">
                <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-violet-600 to-indigo-500 flex items-center justify-center text-white font-bold text-base">
                  {companyInitials}
                </div>
                <div>
                  <h5 className="text-sm font-bold text-white">{company.name}</h5>
                  <p className="text-xs text-slate-400">{company.location || 'Headquarters'}</p>
                </div>
              </div>

              <Link
                to={`/company/${company.id}`}
                className="w-full text-center block px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-violet-300 hover:text-white transition"
              >
                View Full Company Profile
              </Link>
            </div>
          )}
        </div>
      </div>

      {/* Application Form Modal */}
      {showApplyModal && (
        <ApplicationForm
          targetType="INTERNSHIP"
          posting={internship}
          onClose={() => setShowApplyModal(false)}
          onSuccess={handleApplySuccess}
        />
      )}
    </div>
  );
}
