import React, { useState, useRef } from 'react';
import {
  X,
  UploadCloud,
  FileText,
  AlertCircle,
  Loader2,
  CheckCircle2,
} from 'lucide-react';
import resumeService from '../../services/resumeService';

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024; // 5 MB
const ALLOWED_EXTENSIONS = ['.pdf', '.docx'];

export default function ResumeUploadModal({
  isOpen,
  onClose,
  onSuccess,
  replaceResumeId = null,
  initialFilename = '',
}) {
  const [file, setFile] = useState(null);
  const [setDefault, setSetDefault] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const fileInputRef = useRef(null);

  if (!isOpen) return null;

  const isReplaceMode = Boolean(replaceResumeId);

  const validateFile = (selectedFile) => {
    if (!selectedFile) return 'Please choose a file to upload.';

    const ext = '.' + selectedFile.name.split('.').pop().toLowerCase();
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      return 'Only PDF and DOCX files are supported.';
    }

    if (selectedFile.size > MAX_FILE_SIZE_BYTES) {
      return 'Maximum file size is 5 MB.';
    }

    return null;
  };

  const handleFileChange = (e) => {
    setError('');
    const selected = e.target.files?.[0];
    if (selected) {
      const validationError = validateFile(selected);
      if (validationError) {
        setError(validationError);
        setFile(null);
      } else {
        setFile(selected);
      }
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    setError('');
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) {
      const validationError = validateFile(dropped);
      if (validationError) {
        setError(validationError);
        setFile(null);
      } else {
        setFile(dropped);
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) {
      setError('Please select a resume file (.pdf or .docx) to proceed.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const formData = new FormData();
      formData.append('file', file);

      let result;
      if (isReplaceMode) {
        result = await resumeService.replaceResume(replaceResumeId, formData);
      } else {
        formData.append('set_default', setDefault ? 'true' : 'false');
        result = await resumeService.uploadResume(formData);
      }

      if (onSuccess) {
        onSuccess(result);
      }
      onClose();
    } catch (err) {
      setError(
        err?.message ||
        err?.response?.data?.detail ||
        'Failed to upload resume. Please check file format and size.'
      );
    } finally {
      setLoading(false);
    }
  };

  const formatFileSize = (bytes) => {
    if (!bytes) return '0 B';
    const mb = bytes / (1024 * 1024);
    if (mb >= 1) return `${mb.toFixed(2)} MB`;
    return `${(bytes / 1024).toFixed(1)} KB`;
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm animate-fade-in">
      <div className="relative w-full max-w-lg bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-6">
        {/* Header */}
        <div className="flex items-start justify-between">
          <div>
            <h3 className="text-xl font-bold text-white font-['Plus_Jakarta_Sans']">
              {isReplaceMode ? 'Replace Resume' : 'Upload Resume'}
            </h3>
            <p className="text-xs text-slate-400 mt-1">
              {isReplaceMode
                ? `Upload a new document to update "${initialFilename}". Resume ID and default state will be preserved.`
                : 'Upload your resume to use for future job and internship applications.'}
            </p>
          </div>
          <button
            onClick={onClose}
            disabled={loading}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Error message */}
        {error && (
          <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-xs flex items-start gap-2.5">
            <AlertCircle className="w-4 h-4 flex-shrink-0 mt-0.5 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {/* Upload Form */}
        <form onSubmit={handleSubmit} className="space-y-5">
          {/* Dropzone */}
          <div
            onDragOver={(e) => {
              e.preventDefault();
              setDragOver(true);
            }}
            onDragLeave={() => setDragOver(false)}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
            className={`border-2 border-dashed rounded-2xl p-6 text-center cursor-pointer transition-all duration-200 ${
              dragOver
                ? 'border-indigo-500 bg-indigo-500/10'
                : 'border-slate-700/80 hover:border-indigo-500/50 bg-slate-950/50'
            }`}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document"
              className="hidden"
            />

            <div className="flex flex-col items-center justify-center gap-3">
              <div className="w-12 h-12 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center">
                <UploadCloud className="w-6 h-6" />
              </div>
              <div>
                <p className="text-sm font-semibold text-slate-200">
                  Click to choose file or drag &amp; drop
                </p>
                <p className="text-xs text-slate-400 mt-1">
                  Supported: <span className="text-indigo-400 font-medium">.PDF, .DOCX</span> (Max 5 MB)
                </p>
              </div>
            </div>
          </div>

          {/* Selected File Preview */}
          {file && (
            <div className="p-3.5 rounded-xl bg-slate-950/70 border border-slate-800 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3 overflow-hidden">
                <div className="p-2 rounded-lg bg-indigo-500/20 text-indigo-300">
                  <FileText className="w-5 h-5 flex-shrink-0" />
                </div>
                <div className="truncate">
                  <p className="text-xs font-semibold text-white truncate">{file.name}</p>
                  <p className="text-[11px] text-slate-400">{formatFileSize(file.size)}</p>
                </div>
              </div>
              <button
                type="button"
                onClick={() => setFile(null)}
                className="text-slate-400 hover:text-white p-1 text-xs"
              >
                Change
              </button>
            </div>
          )}

          {/* Set default option (only for new upload) */}
          {!isReplaceMode && (
            <label className="flex items-center gap-3 text-xs text-slate-300 cursor-pointer pt-1">
              <input
                type="checkbox"
                checked={setDefault}
                onChange={(e) => setSetDefault(e.target.checked)}
                className="w-4 h-4 rounded border-slate-700 bg-slate-950 text-indigo-600 focus:ring-indigo-500/50"
              />
              <span>Set as my default resume for applications</span>
            </label>
          )}

          {/* Actions */}
          <div className="flex items-center justify-end gap-3 pt-3 border-t border-slate-800">
            <button
              type="button"
              onClick={onClose}
              disabled={loading}
              className="px-4 py-2 rounded-xl border border-slate-700 text-slate-300 hover:bg-slate-800 text-xs font-semibold"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || !file}
              className="inline-flex items-center gap-2 px-5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white text-xs font-semibold shadow-lg shadow-indigo-600/30 transition-all"
            >
              {loading ? (
                <>
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  <span>{isReplaceMode ? 'Replacing...' : 'Uploading...'}</span>
                </>
              ) : (
                <span>{isReplaceMode ? 'Confirm Replace' : 'Upload Resume'}</span>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
