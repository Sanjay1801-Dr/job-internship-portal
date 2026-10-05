import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  FileText,
  CheckCircle2,
  AlertTriangle,
  Lightbulb,
  Building,
  MapPin,
  ArrowRight,
  RefreshCw,
  Award,
  Layers,
  Compass,
} from 'lucide-react';
import {
  analyzeResume,
  getJobRecommendations,
  getInternshipRecommendations,
} from '../services/aiService';
import resumeService from '../services/resumeService';

export default function AIAssistantPage() {
  const [activeTab, setActiveTab] = useState('analysis'); // 'analysis', 'recommendations', 'skillgap'
  
  // Resumes state
  const [resumes, setResumes] = useState([]);
  const [selectedResumeId, setSelectedResumeId] = useState('');
  const [resumesLoading, setResumesLoading] = useState(true);

  // Analysis state
  const [analysis, setAnalysis] = useState(null);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisError, setAnalysisError] = useState(null);

  // Recommendations state
  const [recType, setRecType] = useState('jobs'); // 'jobs' or 'internships'
  const [jobRecs, setJobRecs] = useState([]);
  const [internshipRecs, setInternshipRecs] = useState([]);
  const [recsLoading, setRecsLoading] = useState(false);
  const [recsError, setRecsError] = useState(null);

  // Fetch candidate resumes on mount
  useEffect(() => {
    const fetchResumes = async () => {
      try {
        setResumesLoading(true);
        const data = await resumeService.getResumes();
        setResumes(data || []);
        // Select default resume initially if present
        const def = data.find((r) => r.is_default);
        if (def) {
          setSelectedResumeId(def.id);
        } else if (data.length > 0) {
          setSelectedResumeId(data[0].id);
        }
      } catch (err) {
        console.error('Failed to load candidate resumes:', err);
      } finally {
        setResumesLoading(false);
      }
    };
    fetchResumes();
  }, []);

  // Fetch recommendations when active tab switches to recommendations
  useEffect(() => {
    if (activeTab === 'recommendations') {
      const fetchRecs = async () => {
        try {
          setRecsLoading(true);
          setRecsError(null);
          if (recType === 'jobs') {
            const data = await getJobRecommendations(15);
            setJobRecs(data.items || []);
          } else {
            const data = await getInternshipRecommendations(15);
            setInternshipRecs(data.items || []);
          }
        } catch (err) {
          console.error('Failed to load AI recommendations:', err);
          setRecsError('Could not calculate personalized recommendations.');
        } finally {
          setRecsLoading(false);
        }
      };
      fetchRecs();
    }
  }, [activeTab, recType]);

  const handleAnalyzeResume = async () => {
    if (!selectedResumeId) return;
    try {
      setAnalyzing(true);
      setAnalysisError(null);
      const data = await analyzeResume(selectedResumeId);
      setAnalysis(data);
    } catch (err) {
      console.error('Resume analysis failed:', err);
      setAnalysisError(
        err.response?.data?.detail || 'Failed to analyze resume. Please try again.'
      );
    } finally {
      setAnalyzing(false);
    }
  };

  const getScoreBadge = (score) => {
    if (score >= 80) return { label: 'Exceptional', color: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30' };
    if (score >= 60) return { label: 'Good', color: 'text-indigo-400 bg-indigo-500/10 border-indigo-500/30' };
    if (score >= 40) return { label: 'Moderate', color: 'text-amber-400 bg-amber-500/10 border-amber-500/30' };
    return { label: 'Needs Improvement', color: 'text-rose-400 bg-rose-500/10 border-rose-500/30' };
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 py-10 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header Hero */}
        <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-900/40 via-purple-900/20 to-slate-900/60 border border-indigo-500/20 p-8 sm:p-10 shadow-2xl backdrop-blur-md">
          <div className="max-w-3xl space-y-4">
            <div className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-indigo-500/20 border border-indigo-500/30 text-indigo-300 text-xs font-semibold uppercase tracking-wider">
              <Sparkles className="w-3.5 h-3.5" />
              <span>NLP-Powered Career Intelligence</span>
            </div>
            <h1 className="text-3xl sm:text-4xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
              AI Career Assistant
            </h1>
            <p className="text-base text-slate-300 leading-relaxed">
              Leverage explainable NLP algorithms to analyze your resume quality, extract technical skills, evaluate job fit, and receive personalized opportunities matched to your background.
            </p>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex border-b border-slate-800 text-sm font-medium gap-2">
          <button
            onClick={() => setActiveTab('analysis')}
            className={`pb-3 px-4 flex items-center gap-2 border-b-2 transition-all ${
              activeTab === 'analysis'
                ? 'border-indigo-500 text-white font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Award className="w-4 h-4 text-indigo-400" />
            <span>Resume Analysis &amp; Quality</span>
          </button>

          <button
            onClick={() => setActiveTab('recommendations')}
            className={`pb-3 px-4 flex items-center gap-2 border-b-2 transition-all ${
              activeTab === 'recommendations'
                ? 'border-indigo-500 text-white font-semibold'
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            <Compass className="w-4 h-4 text-indigo-400" />
            <span>Recommended For You</span>
          </button>
        </div>

        {/* ========================================================================= */}
        {/* TAB 1: RESUME ANALYSIS & QUALITY SCORE */}
        {/* ========================================================================= */}
        {activeTab === 'analysis' && (
          <div className="space-y-6">
            {/* Resume Selector Control Card */}
            <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm space-y-4 shadow-xl">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h2 className="text-lg font-bold text-white flex items-center gap-2">
                    <FileText className="w-5 h-5 text-indigo-400" />
                    Select Resume for AI Evaluation
                  </h2>
                  <p className="text-xs text-slate-400 mt-1">
                    Choose one of your uploaded resumes to perform instant NLP skill extraction and quality scoring.
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  {resumesLoading ? (
                    <div className="text-xs text-slate-400 flex items-center gap-2">
                      <RefreshCw className="w-3.5 h-3.5 animate-spin text-indigo-400" />
                      <span>Loading resumes...</span>
                    </div>
                  ) : resumes.length === 0 ? (
                    <Link
                      to="/resumes"
                      className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-xs font-semibold text-white shadow-lg shadow-indigo-600/20 transition-all"
                    >
                      <FileText className="w-4 h-4" />
                      Upload Resume First
                    </Link>
                  ) : (
                    <>
                      <select
                        value={selectedResumeId}
                        onChange={(e) => setSelectedResumeId(e.target.value)}
                        className="px-3 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-xs sm:text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                      >
                        {resumes.map((r) => (
                          <option key={r.id} value={r.id}>
                            {r.original_filename} {r.is_default ? '(Default)' : ''}
                          </option>
                        ))}
                      </select>

                      <button
                        onClick={handleAnalyzeResume}
                        disabled={analyzing || !selectedResumeId}
                        className="inline-flex items-center gap-2 px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-xs sm:text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition-all disabled:opacity-50"
                      >
                        {analyzing ? (
                          <>
                            <RefreshCw className="w-4 h-4 animate-spin" />
                            <span>Analyzing...</span>
                          </>
                        ) : (
                          <>
                            <Sparkles className="w-4 h-4 text-indigo-200" />
                            <span>Run AI Analysis</span>
                          </>
                        )}
                      </button>
                    </>
                  )}
                </div>
              </div>

              {analysisError && (
                <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 shrink-0" />
                  <span>{analysisError}</span>
                </div>
              )}
            </div>

            {/* Analysis Results */}
            {analysis && (
              <div className="space-y-6 animate-fade-in">
                {/* Score & Metrics Overview Card */}
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  {/* Quality Score Circle Card */}
                  <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm flex flex-col items-center justify-center text-center space-y-3 shadow-xl">
                    <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                      Overall Quality Score
                    </span>
                    <div className="relative flex items-center justify-center">
                      <div className="w-32 h-32 rounded-full border-4 border-slate-800 flex items-center justify-center">
                        <div className="flex flex-col items-center">
                          <span className="text-4xl font-extrabold text-white">
                            {analysis.resume_quality_score}
                          </span>
                          <span className="text-xs text-slate-400">out of 100</span>
                        </div>
                      </div>
                    </div>
                    {(() => {
                      const badge = getScoreBadge(analysis.resume_quality_score);
                      return (
                        <span
                          className={`px-3 py-1 rounded-full text-xs font-semibold border ${badge.color}`}
                        >
                          {badge.label}
                        </span>
                      );
                    })()}
                    <div className="text-xs text-slate-500">
                      Inferred Level:{' '}
                      <span className="text-slate-300 font-semibold">
                        {analysis.experience_level}
                      </span>{' '}
                      • {analysis.word_count} words
                    </div>
                  </div>

                  {/* Component Breakdown */}
                  <div className="lg:col-span-2 p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm space-y-4 shadow-xl">
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <Layers className="w-4 h-4 text-indigo-400" />
                      Quality Score Breakdown
                    </h3>
                    <div className="space-y-3 text-xs">
                      <div>
                        <div className="flex justify-between text-slate-300 mb-1">
                          <span>Skills Completeness</span>
                          <span className="font-semibold text-white">
                            {analysis.quality_breakdown.skills ?? 0} / 30 pts
                          </span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-indigo-500 rounded-full"
                            style={{
                              width: `${((analysis.quality_breakdown.skills ?? 0) / 30) * 100}%`,
                            }}
                          />
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-slate-300 mb-1">
                          <span>Experience &amp; Quantitative Impact</span>
                          <span className="font-semibold text-white">
                            {analysis.quality_breakdown.experience_and_projects ?? 0} / 25 pts
                          </span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-emerald-500 rounded-full"
                            style={{
                              width: `${((analysis.quality_breakdown.experience_and_projects ?? 0) / 25) * 100}%`,
                            }}
                          />
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-slate-300 mb-1">
                          <span>Education Credentials</span>
                          <span className="font-semibold text-white">
                            {analysis.quality_breakdown.education ?? 0} / 15 pts
                          </span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-purple-500 rounded-full"
                            style={{
                              width: `${((analysis.quality_breakdown.education ?? 0) / 15) * 100}%`,
                            }}
                          />
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-slate-300 mb-1">
                          <span>Contact Details &amp; Professional Links</span>
                          <span className="font-semibold text-white">
                            {analysis.quality_breakdown.contact_details ?? 0} / 10 pts
                          </span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-blue-500 rounded-full"
                            style={{
                              width: `${((analysis.quality_breakdown.contact_details ?? 0) / 10) * 100}%`,
                            }}
                          />
                        </div>
                      </div>

                      <div>
                        <div className="flex justify-between text-slate-300 mb-1">
                          <span>Structure &amp; Section Layout</span>
                          <span className="font-semibold text-white">
                            {analysis.quality_breakdown.structure_and_keywords ?? 0} / 20 pts
                          </span>
                        </div>
                        <div className="w-full h-1.5 rounded-full bg-slate-800 overflow-hidden">
                          <div
                            className="h-full bg-amber-500 rounded-full"
                            style={{
                              width: `${((analysis.quality_breakdown.structure_and_keywords ?? 0) / 20) * 100}%`,
                            }}
                          />
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Categorized Skills Section */}
                <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm space-y-4 shadow-xl">
                  <div className="flex items-center justify-between">
                    <h3 className="text-base font-bold text-white flex items-center gap-2">
                      <Sparkles className="w-4 h-4 text-indigo-400" />
                      Detected Technical Skills ({analysis.skills.length})
                    </h3>
                    <span className="text-xs text-slate-400">Canonical Normalized Taxonomy</span>
                  </div>

                  {Object.keys(analysis.categorized_skills || {}).length > 0 ? (
                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                      {Object.entries(analysis.categorized_skills).map(([category, skills]) => (
                        <div
                          key={category}
                          className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-2"
                        >
                          <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                            {category} ({skills.length})
                          </span>
                          <div className="flex flex-wrap gap-1.5">
                            {skills.map((s) => (
                              <span
                                key={s}
                                className="px-2 py-0.5 rounded-md bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 text-xs font-medium"
                              >
                                {s}
                              </span>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <p className="text-xs text-slate-500">
                      No technical skills detected in this document. Consider adding a dedicated Skills section.
                    </p>
                  )}
                </div>

                {/* Strengths & Actionable Improvements */}
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Strengths */}
                  <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm space-y-3 shadow-xl">
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                      Key Profile Strengths
                    </h3>
                    {analysis.strengths && analysis.strengths.length > 0 ? (
                      <ul className="space-y-2 text-xs text-slate-300">
                        {analysis.strengths.map((str, idx) => (
                          <li
                            key={idx}
                            className="flex items-start gap-2 p-2.5 rounded-xl bg-emerald-500/5 border border-emerald-500/20"
                          >
                            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                            <span>{str}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-slate-500">No major strengths identified yet.</p>
                    )}
                  </div>

                  {/* Improvements */}
                  <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 backdrop-blur-sm space-y-3 shadow-xl">
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <Lightbulb className="w-4 h-4 text-amber-400" />
                      Actionable Recommendations
                    </h3>
                    {analysis.improvement_areas && analysis.improvement_areas.length > 0 ? (
                      <ul className="space-y-2 text-xs text-slate-300">
                        {analysis.improvement_areas.map((imp, idx) => (
                          <li
                            key={idx}
                            className="flex items-start gap-2 p-2.5 rounded-xl bg-amber-500/5 border border-amber-500/20"
                          >
                            <Lightbulb className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                            <span>{imp}</span>
                          </li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-xs text-emerald-400">
                        Your resume document satisfies all core formatting and keyword criteria!
                      </p>
                    )}
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* ========================================================================= */}
        {/* TAB 2: PERSONALIZED RECOMMENDATIONS */}
        {/* ========================================================================= */}
        {activeTab === 'recommendations' && (
          <div className="space-y-6">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h2 className="text-lg font-bold text-white">Recommended Opportunities</h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Opportunities ranked by weighted AI skill overlap, domain relevance, and experience fit.
                </p>
              </div>

              {/* Sub-tab pills */}
              <div className="inline-flex rounded-xl bg-slate-900 border border-slate-800 p-1">
                <button
                  onClick={() => setRecType('jobs')}
                  className={`px-4 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    recType === 'jobs'
                      ? 'bg-indigo-600 text-white shadow-md'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  Jobs
                </button>
                <button
                  onClick={() => setRecType('internships')}
                  className={`px-4 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                    recType === 'internships'
                      ? 'bg-indigo-600 text-white shadow-md'
                      : 'text-slate-400 hover:text-white'
                  }`}
                >
                  Internships
                </button>
              </div>
            </div>

            {recsLoading ? (
              <div className="py-16 text-center text-slate-400 space-y-2">
                <RefreshCw className="w-6 h-6 animate-spin text-indigo-400 mx-auto" />
                <p className="text-xs">Calculating personalized opportunity matches...</p>
              </div>
            ) : recsError ? (
              <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-400 text-xs">
                {recsError}
              </div>
            ) : recType === 'jobs' ? (
              jobRecs.length === 0 ? (
                <div className="p-12 text-center rounded-2xl bg-slate-900/60 border border-slate-800 text-slate-500 text-sm">
                  No active job recommendations found at this time.
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {jobRecs.map((job) => (
                    <div
                      key={job.job_id}
                      className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 hover:border-indigo-500/40 transition-all flex flex-col justify-between space-y-4 shadow-xl group"
                    >
                      <div className="space-y-2">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <h3 className="font-bold text-white text-base group-hover:text-indigo-300 transition-colors">
                              {job.title}
                            </h3>
                            <div className="text-xs text-indigo-400 flex items-center gap-1 mt-0.5">
                              <Building className="w-3.5 h-3.5" />
                              <span>{job.company_name}</span>
                            </div>
                          </div>
                          <span
                            className={`px-2.5 py-1 rounded-xl text-xs font-bold border ${
                              job.match_score >= 70
                                ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                                : 'bg-indigo-500/10 text-indigo-300 border-indigo-500/30'
                            }`}
                          >
                            {job.match_score}% Match
                          </span>
                        </div>

                        <div className="flex items-center gap-4 text-xs text-slate-400">
                          <span className="flex items-center gap-1">
                            <MapPin className="w-3 h-3 text-slate-500" />
                            <span>{job.location || 'Remote'}</span>
                          </span>
                          <span className="capitalize">{job.employment_type?.replace('_', ' ')}</span>
                          {job.salary_min && job.salary_max && (
                            <span>
                              ${job.salary_min.toLocaleString()} - ${job.salary_max.toLocaleString()}
                            </span>
                          )}
                        </div>

                        {/* Matched vs Missing Skills */}
                        <div className="space-y-1.5 pt-2">
                          <div className="flex flex-wrap gap-1">
                            {job.matched_skills.map((s) => (
                              <span
                                key={s}
                                className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 text-[10px] font-semibold border border-emerald-500/20"
                              >
                                ✓ {s}
                              </span>
                            ))}
                            {job.missing_skills.map((s) => (
                              <span
                                key={s}
                                className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-300 text-[10px] font-semibold border border-amber-500/20"
                              >
                                ○ {s}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>

                      <div className="pt-3 border-t border-slate-800 flex items-center justify-between">
                        <span className="text-[11px] text-slate-500">
                          {job.matching_reasons?.[0] || 'Direct skill match'}
                        </span>
                        <Link
                          to={`/jobs/${job.job_id}`}
                          className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:text-indigo-300"
                        >
                          <span>View Job</span>
                          <ArrowRight className="w-3.5 h-3.5" />
                        </Link>
                      </div>
                    </div>
                  ))}
                </div>
              )
            ) : internshipRecs.length === 0 ? (
              <div className="p-12 text-center rounded-2xl bg-slate-900/60 border border-slate-800 text-slate-500 text-sm">
                No active internship recommendations found at this time.
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {internshipRecs.map((internship) => (
                  <div
                    key={internship.internship_id}
                    className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 hover:border-indigo-500/40 transition-all flex flex-col justify-between space-y-4 shadow-xl group"
                  >
                    <div className="space-y-2">
                      <div className="flex items-start justify-between gap-3">
                        <div>
                          <h3 className="font-bold text-white text-base group-hover:text-indigo-300 transition-colors">
                            {internship.title}
                          </h3>
                          <div className="text-xs text-indigo-400 flex items-center gap-1 mt-0.5">
                            <Building className="w-3.5 h-3.5" />
                            <span>{internship.company_name}</span>
                          </div>
                        </div>
                        <span
                          className={`px-2.5 py-1 rounded-xl text-xs font-bold border ${
                            internship.match_score >= 70
                              ? 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30'
                              : 'bg-indigo-500/10 text-indigo-300 border-indigo-500/30'
                          }`}
                        >
                          {internship.match_score}% Match
                        </span>
                      </div>

                      <div className="flex items-center gap-4 text-xs text-slate-400">
                        <span className="flex items-center gap-1">
                          <MapPin className="w-3 h-3 text-slate-500" />
                          <span>{internship.location || 'Remote'}</span>
                        </span>
                        <span>{internship.duration || 'Flexible'}</span>
                        <span>{internship.stipend || 'Paid / Competitive'}</span>
                      </div>

                      <div className="space-y-1.5 pt-2">
                        <div className="flex flex-wrap gap-1">
                          {internship.matched_skills.map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300 text-[10px] font-semibold border border-emerald-500/20"
                            >
                              ✓ {s}
                            </span>
                          ))}
                          {internship.missing_skills.map((s) => (
                            <span
                              key={s}
                              className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-300 text-[10px] font-semibold border border-amber-500/20"
                            >
                              ○ {s}
                            </span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <div className="pt-3 border-t border-slate-800 flex items-center justify-between">
                      <span className="text-[11px] text-slate-500">
                        {internship.matching_reasons?.[0] || 'Cohort fit'}
                      </span>
                      <Link
                        to={`/internships/${internship.internship_id}`}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-indigo-400 hover:text-indigo-300"
                      >
                        <span>View Internship</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
