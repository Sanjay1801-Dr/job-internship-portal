import React from 'react';
import {
  Clock,
  Search,
  Star,
  Users,
  CheckCircle2,
  XCircle,
  Archive,
} from 'lucide-react';

const statusConfig = {
  SUBMITTED: {
    label: 'Submitted',
    icon: Clock,
    classes: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
  },
  APPLIED: {
    label: 'Submitted',
    icon: Clock,
    classes: 'bg-blue-500/15 text-blue-300 border-blue-500/30',
  },
  UNDER_REVIEW: {
    label: 'Under Review',
    icon: Search,
    classes: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
  },
  SHORTLISTED: {
    label: 'Shortlisted',
    icon: Star,
    classes: 'bg-purple-500/15 text-purple-300 border-purple-500/30',
  },
  INTERVIEW: {
    label: 'Interview',
    icon: Users,
    classes: 'bg-indigo-500/15 text-indigo-300 border-indigo-500/30',
  },
  ACCEPTED: {
    label: 'Accepted',
    icon: CheckCircle2,
    classes: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  },
  SELECTED: {
    label: 'Accepted',
    icon: CheckCircle2,
    classes: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
  },
  REJECTED: {
    label: 'Rejected',
    icon: XCircle,
    classes: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
  },
  WITHDRAWN: {
    label: 'Withdrawn',
    icon: Archive,
    classes: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
  },
};

export default function ApplicationStatusBadge({ status, size = 'sm' }) {
  const normalized = status ? status.toUpperCase().trim() : 'SUBMITTED';
  const config = statusConfig[normalized] || {
    label: status || 'Unknown',
    icon: Clock,
    classes: 'bg-slate-800 text-slate-400 border-slate-700',
  };

  const Icon = config.icon;
  const sizeClasses =
    size === 'lg'
      ? 'px-3 py-1.5 text-xs font-semibold'
      : 'px-2.5 py-0.5 text-[11px] font-medium';

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border ${sizeClasses} ${config.classes}`}
    >
      <Icon className={size === 'lg' ? 'w-3.5 h-3.5' : 'w-3 h-3'} />
      <span>{config.label}</span>
    </span>
  );
}
