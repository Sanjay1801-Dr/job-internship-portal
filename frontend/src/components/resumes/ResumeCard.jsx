import React, { useState } from 'react';
import {
  FileText,
  Download,
  Trash2,
  RefreshCw,
  Star,
  Check,
  Calendar,
  HardDrive,
  Loader2,
} from 'lucide-react';
import resumeService from '../../services/resumeService';

export default function ResumeCard({
  resume,
  onRefresh,
  onOpenReplace,
  onError,
  onSuccess,
}) {
  const [downloading, setDownloading] = useState(false);
  const [settingDefault, setSettingDefault] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [confirmDelete, setConfirmDelete] = useState(false);

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const mb = bytes / (1024 * 1024);
    if (mb >= 1) return `${mb.toFixed(2)} MB`;
    return `${(bytes / 1024).toFixed(1)} KB`;
  };

  const handleDownload = async () => {
    setDownloading(true);
    try {
      await resumeService.downloadResume(resume.id, resume.original_filename);
    } catch (err) {
      if (onError) {
        onError(err?.message || 'Failed to download resume.');
      }
    } finally {
      setDownloading(false);
    }
  };

  const handleSetDefault = async () => {
    setSettingDefault(true);
    try {
      await resumeService.setDefaultResume(resume.id);
      if (onSuccess) {
        onSuccess(`"${resume.original_filename}" set as default resume.`);
      }
      if (onRefresh) onRefresh();
    } catch (err) {
      if (onError) {
        onError(err?.message || 'Failed to set default resume.');
      }
    } finally {
      setSettingDefault(false);
    }
  };

  const handleDelete = async () => {
    setDeleting(true);
    try {
      await resumeService.deleteResume(resume.id);
      if (onSuccess) {
        onSuccess(`"${resume.original_filename}" has been deleted.`);
      }
      if (onRefresh) onRefresh();
    } catch (err) {
      if (onError) {
        onError(err?.message || 'Failed to delete resume.');
      }
    } finally {
      setDeleting(false);
      setConfirmDelete(false);
    }
  };

  const isDocx = resume.file_extension?.toLowerCase() === '.docx';

  return (
    <div
      className={`relative rounded-3xl border transition-all duration-200 p-6 flex flex-col justify-between gap-6 backdrop-blur-md ${
        resume.is_default
          ? 'bg-slate-900/90 border-indigo-500/40 shadow-xl shadow-indigo-500/5'
          : 'bg-slate-900/60 border-slate-800 hover:border-slate-700/80 shadow-lg'
      }`}
    >
      {/* Top info */}
      <div className="space-y-4">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3 overflow-hidden">
            <div
              className={`w-11 h-11 rounded-2xl flex items-center justify-center flex-shrink-0 ${
                isDocx
                  ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                  : 'bg-rose-500/10 text-rose-400 border border-rose-500/20'
              }`}
            >
              <FileText className="w-5 h-5" />
            </div>
            <div className="truncate">
              <h4
                className="text-base font-bold text-white font-['Plus_Jakarta_Sans'] truncate"
                title={resume.original_filename}
              >
                {resume.original_filename}
              </h4>
              <div className="flex items-center gap-2 text-xs text-slate-400 pt-0.5">
                <span className="uppercase font-semibold tracking-wider text-[10px] px-1.5 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300">
                  {resume.file_extension?.replace('.', '') || 'PDF'}
                </span>
                <span>•</span>
                <span className="flex items-center gap-1">
                  <HardDrive className="w-3 h-3 text-slate-500" />
                  {formatFileSize(resume.file_size)}
                </span>
              </div>
            </div>
          </div>

          {/* Default Badge */}
          {resume.is_default && (
            <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-semibold bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
              <Star className="w-3 h-3 fill-indigo-400 text-indigo-400" />
              <span>Default</span>
            </span>
          )}
        </div>

        {/* Upload Date */}
        <div className="flex items-center gap-1.5 text-xs text-slate-400 pt-1 border-t border-slate-800/80">
          <Calendar className="w-3.5 h-3.5 text-slate-500" />
          <span>Uploaded {new Date(resume.created_at).toLocaleDateString()}</span>
        </div>
      </div>

      {/* Action Buttons */}
      <div className="pt-2 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800">
        <div className="flex items-center gap-2">
          {/* Download */}
          <button
            onClick={handleDownload}
            disabled={downloading}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-semibold text-slate-200 hover:text-white transition-colors"
            title="Download resume"
          >
            {downloading ? (
              <Loader2 className="w-3.5 h-3.5 animate-spin" />
            ) : (
              <Download className="w-3.5 h-3.5 text-indigo-400" />
            )}
            <span>Download</span>
          </button>

          {/* Replace */}
          <button
            onClick={() => onOpenReplace(resume)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl border border-slate-700 hover:bg-slate-800 text-xs font-semibold text-slate-300 hover:text-white transition-colors"
            title="Replace resume file"
          >
            <RefreshCw className="w-3.5 h-3.5 text-slate-400" />
            <span>Replace</span>
          </button>
        </div>

        <div className="flex items-center gap-2">
          {/* Set Default */}
          {!resume.is_default && (
            <button
              onClick={handleSetDefault}
              disabled={settingDefault}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-xs font-semibold text-indigo-400 hover:bg-indigo-500/10 transition-colors"
              title="Set as default resume"
            >
              {settingDefault ? (
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
              ) : (
                <Star className="w-3.5 h-3.5" />
              )}
              <span>Make Default</span>
            </button>
          )}

          {/* Delete confirmation or trigger */}
          {confirmDelete ? (
            <div className="flex items-center gap-1.5 animate-fade-in">
              <button
                onClick={handleDelete}
                disabled={deleting}
                className="px-2.5 py-1 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-md shadow-rose-600/20"
              >
                {deleting ? '...' : 'Confirm'}
              </button>
              <button
                onClick={() => setConfirmDelete(false)}
                className="px-2 py-1 rounded-lg border border-slate-700 text-slate-400 hover:text-white text-xs"
              >
                Cancel
              </button>
            </div>
          ) : (
            <button
              onClick={() => setConfirmDelete(true)}
              className="p-1.5 rounded-xl text-slate-500 hover:text-rose-400 hover:bg-rose-500/10 transition-colors"
              title="Delete resume"
            >
              <Trash2 className="w-4 h-4" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
