import React from 'react';
import { CheckCircle2, FileEdit, AlertCircle, Ban } from 'lucide-react';

export default function PostingStatusBadge({ isPublished, isActive }) {
  if (!isActive) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-300 border border-rose-500/30">
        <Ban className="w-3.5 h-3.5 text-rose-400" />
        Closed
      </span>
    );
  }

  if (isPublished) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
        <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
        Published
      </span>
    );
  }

  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
      <FileEdit className="w-3.5 h-3.5 text-amber-400" />
      Draft
    </span>
  );
}
