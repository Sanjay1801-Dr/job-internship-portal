import React from 'react';
import {
  CheckCircle2,
  Clock,
  Search,
  Star,
  Users,
  Award,
  XCircle,
  Archive,
  MessageSquare,
  User,
  ShieldCheck,
} from 'lucide-react';
import ApplicationStatusBadge from './ApplicationStatusBadge';

const STAGE_ORDER = ['SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'INTERVIEW', 'ACCEPTED'];

const STAGE_METADATA = {
  SUBMITTED: { label: 'Application Submitted', icon: Clock },
  APPLIED: { label: 'Application Submitted', icon: Clock },
  UNDER_REVIEW: { label: 'Under Review', icon: Search },
  SHORTLISTED: { label: 'Shortlisted', icon: Star },
  INTERVIEW: { label: 'Interview Scheduled', icon: Users },
  ACCEPTED: { label: 'Offer Accepted', icon: Award },
  SELECTED: { label: 'Offer Accepted', icon: Award },
  REJECTED: { label: 'Application Rejected', icon: XCircle },
  WITHDRAWN: { label: 'Application Withdrawn', icon: Archive },
};

export default function ApplicationStatusTimeline({ history = [], currentStatus = 'SUBMITTED' }) {
  const normCurrent = currentStatus ? currentStatus.toUpperCase().trim() : 'SUBMITTED';

  // Determine stage progression index for standard pipeline
  const currentStageIndex = STAGE_ORDER.indexOf(
    normCurrent === 'APPLIED' ? 'SUBMITTED' : normCurrent === 'SELECTED' ? 'ACCEPTED' : normCurrent
  );

  const isRejected = normCurrent === 'REJECTED';
  const isWithdrawn = normCurrent === 'WITHDRAWN';

  // Sort history chronologically ascending
  const sortedHistory = [...history].sort(
    (a, b) => new Date(a.changed_at) - new Date(b.changed_at) || a.id - b.id
  );

  return (
    <div className="space-y-6">
      {/* 1. Visual Progress Pipeline (Standard Workflow Steps) */}
      {!isWithdrawn && !isRejected && (
        <div className="p-4 sm:p-6 rounded-2xl bg-slate-950/60 border border-slate-800/80">
          <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-4">
            Application Progress
          </div>

          <div className="relative">
            {/* Connecting progress line */}
            <div className="hidden sm:block absolute top-1/2 left-0 right-0 h-0.5 bg-slate-800 -translate-y-1/2 z-0" />
            <div
              className="hidden sm:block absolute top-1/2 left-0 h-0.5 bg-indigo-500 -translate-y-1/2 z-0 transition-all duration-500"
              style={{
                width:
                  currentStageIndex >= 0
                    ? `${(currentStageIndex / (STAGE_ORDER.length - 1)) * 100}%`
                    : '0%',
              }}
            />

            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 relative z-10">
              {STAGE_ORDER.map((stage, idx) => {
                const isPassed = currentStageIndex > idx;
                const isCurrent = currentStageIndex === idx;
                const meta = STAGE_METADATA[stage];
                const Icon = meta.icon;

                return (
                  <div
                    key={stage}
                    className={`flex sm:flex-col items-center gap-3 sm:gap-2 p-2.5 sm:p-2 rounded-xl transition-all ${
                      isCurrent
                        ? 'bg-indigo-500/10 sm:bg-transparent border sm:border-transparent border-indigo-500/30'
                        : ''
                    }`}
                  >
                    <div
                      className={`w-9 h-9 rounded-full flex items-center justify-center border-2 transition-all flex-shrink-0 ${
                        isPassed
                          ? 'bg-emerald-500/20 border-emerald-500 text-emerald-400'
                          : isCurrent
                          ? 'bg-indigo-600 border-indigo-400 text-white shadow-lg shadow-indigo-600/40 ring-4 ring-indigo-500/20'
                          : 'bg-slate-900 border-slate-800 text-slate-600'
                      }`}
                    >
                      {isPassed ? (
                        <CheckCircle2 className="w-5 h-5" />
                      ) : (
                        <Icon className="w-4 h-4" />
                      )}
                    </div>
                    <div className="text-left sm:text-center min-w-0">
                      <div
                        className={`text-xs font-semibold truncate ${
                          isCurrent
                            ? 'text-indigo-300 font-bold'
                            : isPassed
                            ? 'text-slate-300'
                            : 'text-slate-500'
                        }`}
                      >
                        {meta.label}
                      </div>
                      <div className="text-[10px] text-slate-500 sm:block hidden">
                        {isCurrent ? 'Current' : isPassed ? 'Completed' : 'Upcoming'}
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* Terminal Notice Card for Withdrawn or Rejected */}
      {isWithdrawn && (
        <div className="p-4 sm:p-5 rounded-2xl bg-slate-900/90 border border-slate-800 flex items-start gap-3">
          <div className="p-2 rounded-xl bg-slate-800 text-slate-400 flex-shrink-0">
            <Archive className="w-5 h-5" />
          </div>
          <div>
            <div className="text-sm font-bold text-white">Application Withdrawn</div>
            <p className="text-xs text-slate-400 mt-0.5">
              This application was voluntarily withdrawn by the candidate and is no longer being actively reviewed.
            </p>
          </div>
        </div>
      )}

      {isRejected && (
        <div className="p-4 sm:p-5 rounded-2xl bg-rose-500/10 border border-rose-500/20 flex items-start gap-3">
          <div className="p-2 rounded-xl bg-rose-500/20 text-rose-400 flex-shrink-0">
            <XCircle className="w-5 h-5" />
          </div>
          <div>
            <div className="text-sm font-bold text-rose-300">Application Status: Not Selected</div>
            <p className="text-xs text-rose-400/80 mt-0.5">
              Thank you for taking the time to apply. At this stage, the hiring team has decided to pursue other candidates whose qualifications more closely align with current needs.
            </p>
          </div>
        </div>
      )}

      {/* 2. Detailed Audit History Log */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-white uppercase tracking-wider text-slate-400 flex items-center gap-2">
            <Clock className="w-4 h-4 text-indigo-400" />
            <span>Activity & Review Timeline ({sortedHistory.length} {sortedHistory.length === 1 ? 'event' : 'events'})</span>
          </h3>
        </div>

        {sortedHistory.length === 0 ? (
          <div className="p-5 rounded-2xl bg-slate-950/40 border border-slate-800/80 text-center text-xs text-slate-500 italic">
            No status transition logs recorded for this application.
          </div>
        ) : (
          <div className="relative pl-6 space-y-6 before:content-[''] before:absolute before:left-2.5 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-800">
            {sortedHistory.map((entry, index) => {
              const isLast = index === sortedHistory.length - 1;
              const formattedDate = new Date(entry.changed_at).toLocaleString(undefined, {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
              });

              return (
                <div key={entry.id || index} className="relative group">
                  {/* Timeline Node Dot */}
                  <div
                    className={`absolute -left-6 top-1.5 w-3.5 h-3.5 rounded-full border-2 transition-all ${
                      isLast
                        ? 'bg-indigo-500 border-indigo-300 ring-4 ring-indigo-500/20'
                        : 'bg-slate-900 border-slate-700'
                    }`}
                  />

                  {/* Event Card */}
                  <div
                    className={`p-4 rounded-2xl border transition-all ${
                      isLast
                        ? 'bg-slate-900/95 border-indigo-500/30 shadow-lg shadow-indigo-500/5'
                        : 'bg-slate-950/60 border-slate-800/80 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <ApplicationStatusBadge status={entry.new_status} size="sm" />
                        {entry.old_status && (
                          <span className="text-[11px] text-slate-500 hidden sm:inline">
                            from <span className="font-mono text-slate-400">{entry.old_status}</span>
                          </span>
                        )}
                        {isLast && (
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
                            Current Stage
                          </span>
                        )}
                      </div>

                      <div className="text-[11px] text-slate-400 font-mono">
                        {formattedDate}
                      </div>
                    </div>

                    {/* Actor Details */}
                    {entry.changed_by_name && (
                      <div className="flex items-center gap-1.5 text-xs text-slate-400 mt-2">
                        {entry.changed_by_role === 'ADMIN' ? (
                          <ShieldCheck className="w-3.5 h-3.5 text-amber-400" />
                        ) : (
                          <User className="w-3.5 h-3.5 text-slate-500" />
                        )}
                        <span className="text-slate-300 font-medium">{entry.changed_by_name}</span>
                        {entry.changed_by_role && (
                          <span className="text-[10px] px-1.5 py-0.2 rounded bg-slate-800 text-slate-400 border border-slate-700">
                            {entry.changed_by_role}
                          </span>
                        )}
                      </div>
                    )}

                    {/* Reviewer / Candidate Comment */}
                    {entry.comment && (
                      <div className="mt-3 p-3 rounded-xl bg-slate-900/80 border border-slate-800/80 text-xs text-slate-300 flex items-start gap-2.5">
                        <MessageSquare className="w-3.5 h-3.5 text-indigo-400 flex-shrink-0 mt-0.5" />
                        <span className="leading-relaxed whitespace-pre-wrap">{entry.comment}</span>
                      </div>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
