import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  ChevronDown,
  ChevronUp,
  FileText,
  Loader2,
  ArrowRight,
  TrendingUp,
} from 'lucide-react';
import { matchJob, matchInternship } from '../../services/aiService';
import { useAuth } from '../../context/AuthContext';

export default function AIMatchCard({
  opportunityType = 'JOB',
  opportunityId,
  opportunityTitle = '',
  resumes = [],
}) {
  const { user, isAuthenticated } = useAuth();
  const [matchData, setMatchData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [expanded, setExpanded] = useState(false);
  const [selectedResumeId, setSelectedResumeId] = useState('');

  useEffect(() => {
    if (!isAuthenticated || user?.role !== 'JOB_SEEKER') {
      setLoading(false);
      return;
    }

    const fetchMatch = async () => {
      try {
        setLoading(true);
        setError(null);
        let data;
        const resId = selectedResumeId ? parseInt(selectedResumeId) : null;
        if (opportunityType === 'JOB') {
          data = await matchJob(opportunityId, resId);
        } else {
          data = await matchInternship(opportunityId, resId);
        }
        setMatchData(data);
      } catch (err) {
        console.error('Failed to load AI match:', err);
        setError('Could not calculate AI match score.');
      } finally {
        setLoading(false);
      }
    };

    if (opportunityId) {
      fetchMatch();
    }
  }, [opportunityId, opportunityType, selectedResumeId, isAuthenticated, user]);

  if (!isAuthenticated || user?.role !== 'JOB_SEEKER') {
    return null;
  }

  const getScoreColor = (score) => {
    if (score >= 75) return 'text-emerald-400 border-emerald-500/30 bg-emerald-500/10';
    if (score >= 50) return 'text-indigo-400 border-indigo-500/30 bg-indigo-500/10';
    if (score >= 30) return 'text-amber-400 border-amber-500/30 bg-amber-500/10';
    return 'text-slate-400 border-slate-700 bg-slate-800/40';
  };

  const getProgressColor = (score) => {
    if (score >= 75) return 'bg-emerald-500';
    if (score >= 50) return 'bg-indigo-500';
    if (score >= 30) return 'bg-amber-500';
    return 'bg-slate-500';
  };

  return (
    <div className="rounded-2xl bg-gradient-to-br from-slate-900/90 via-slate-900/70 to-indigo-950/30 border border-indigo-500/20 p-5 shadow-xl backdrop-blur-sm">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-500/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 shadow-md shadow-indigo-500/10">
            <Sparkles className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-white font-['Plus_Jakarta_Sans']">
                AI Match Score
              </h3>
              <span className="px-2 py-0.5 text-[10px] uppercase font-bold tracking-wider rounded-md bg-indigo-500/20 text-indigo-300 border border-indigo-500/30">
                Explainable AI
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Personalized alignment based on your skills, experience, and profile.
            </p>
          </div>
        </div>

        {/* Score indicator or loading */}
        {loading ? (
          <div className="flex items-center gap-2 text-xs text-slate-400 px-4 py-2 rounded-xl bg-slate-950/60 border border-slate-800">
            <Loader2 className="w-4 h-4 animate-spin text-indigo-400" />
            <span>Calculating match...</span>
          </div>
        ) : matchData ? (
          <div className="flex items-center gap-3">
            <div
              className={`flex items-center gap-2 px-3.5 py-1.5 rounded-xl border text-sm font-bold shadow-sm ${getScoreColor(
                matchData.match_score
              )}`}
            >
              <TrendingUp className="w-4 h-4" />
              <span>{matchData.match_score}% Match</span>
            </div>
            <button
              onClick={() => setExpanded(!expanded)}
              className="p-2 rounded-xl bg-slate-800/80 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-700/60 transition-all text-xs flex items-center gap-1 font-medium"
              aria-label="Toggle AI match details"
            >
              <span>{expanded ? 'Hide Details' : 'View Breakdown'}</span>
              {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
            </button>
          </div>
        ) : (
          <div className="text-xs text-slate-400">
            <Link
              to="/resumes"
              className="text-indigo-400 hover:text-indigo-300 underline inline-flex items-center gap-1"
            >
              Upload a resume
            </Link>{' '}
            to unlock match scoring.
          </div>
        )}
      </div>

      {/* Progress Bar */}
      {matchData && !loading && (
        <div className="mt-4">
          <div className="w-full h-2 rounded-full bg-slate-800 overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-700 ${getProgressColor(
                matchData.match_score
              )}`}
              style={{ width: `${Math.max(4, matchData.match_score)}%` }}
            />
          </div>
        </div>
      )}

      {/* Expandable Breakdown Drawer */}
      {expanded && matchData && (
        <div className="mt-5 pt-5 border-t border-slate-800/80 space-y-4 text-xs animate-fade-in">
          {/* Resume switcher if candidate has multiple resumes */}
          {resumes && resumes.length > 1 && (
            <div className="flex items-center justify-between bg-slate-950/60 p-2.5 rounded-xl border border-slate-800">
              <span className="text-slate-400 flex items-center gap-1.5">
                <FileText className="w-3.5 h-3.5 text-indigo-400" />
                <span>Evaluate against resume:</span>
              </span>
              <select
                value={selectedResumeId}
                onChange={(e) => setSelectedResumeId(e.target.value)}
                className="bg-slate-900 border border-slate-700 text-slate-200 text-xs rounded-lg px-2.5 py-1 focus:outline-none focus:border-indigo-500"
              >
                <option value="">Default Resume / Profile</option>
                {resumes.map((r) => (
                  <option key={r.id} value={r.id}>
                    {r.original_filename}
                  </option>
                ))}
              </select>
            </div>
          )}

          {/* Sub-Score Breakdown Pill Grid */}
          {matchData.score_breakdown && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 text-center">
                <span className="text-slate-500 block text-[10px] uppercase font-semibold">
                  Skill Match (50%)
                </span>
                <span className="text-base font-bold text-white">
                  {matchData.score_breakdown.skills_score ?? 0}%
                </span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 text-center">
                <span className="text-slate-500 block text-[10px] uppercase font-semibold">
                  Content Relevance (25%)
                </span>
                <span className="text-base font-bold text-white">
                  {matchData.score_breakdown.content_similarity ?? 0}%
                </span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 text-center">
                <span className="text-slate-500 block text-[10px] uppercase font-semibold">
                  Experience Fit (15%)
                </span>
                <span className="text-base font-bold text-white">
                  {matchData.score_breakdown.experience_score ?? 0}%
                </span>
              </div>
              <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 text-center">
                <span className="text-slate-500 block text-[10px] uppercase font-semibold">
                  Profile Depth (10%)
                </span>
                <span className="text-base font-bold text-white">
                  {matchData.score_breakdown.profile_score ?? 0}%
                </span>
              </div>
            </div>
          )}

          {/* Matched vs Missing Skills */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2">
              <div className="flex items-center gap-1.5 text-emerald-400 font-semibold text-xs">
                <CheckCircle2 className="w-4 h-4" />
                <span>Matched Skills ({matchData.matched_skills.length})</span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {matchData.matched_skills.length > 0 ? (
                  matchData.matched_skills.map((skill) => (
                    <span
                      key={skill}
                      className="px-2 py-0.5 rounded-md bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 text-[11px] font-medium"
                    >
                      ✓ {skill}
                    </span>
                  ))
                ) : (
                  <span className="text-slate-500 text-xs italic">
                    No direct skill matches detected.
                  </span>
                )}
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-2">
              <div className="flex items-center gap-1.5 text-amber-400 font-semibold text-xs">
                <AlertTriangle className="w-4 h-4" />
                <span>Missing Skills ({matchData.missing_skills.length})</span>
              </div>
              <div className="flex flex-wrap gap-1.5">
                {matchData.missing_skills.length > 0 ? (
                  matchData.missing_skills.map((skill) => (
                    <span
                      key={skill}
                      className="px-2 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-300 text-[11px] font-medium"
                    >
                      ○ {skill}
                    </span>
                  ))
                ) : (
                  <span className="text-emerald-400 text-xs font-medium">
                    All required skills present!
                  </span>
                )}
              </div>
            </div>
          </div>

          {/* Explainable Reasons & Suggestions */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {matchData.matching_reasons.length > 0 && (
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1.5">
                <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-indigo-400" />
                  Why This Matches:
                </span>
                <ul className="space-y-1 text-slate-400 text-[11px] list-disc list-inside">
                  {matchData.matching_reasons.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
              </div>
            )}

            {matchData.improvement_suggestions.length > 0 && (
              <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1.5">
                <span className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <Lightbulb className="w-3.5 h-3.5 text-amber-400" />
                  How to Improve:
                </span>
                <ul className="space-y-1 text-slate-400 text-[11px] list-disc list-inside">
                  {matchData.improvement_suggestions.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div className="flex justify-end pt-1">
            <Link
              to="/ai"
              className="text-indigo-400 hover:text-indigo-300 text-xs font-semibold inline-flex items-center gap-1"
            >
              <span>Explore AI Career Assistant</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
