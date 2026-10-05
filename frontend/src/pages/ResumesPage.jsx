import React, { useState, useEffect } from 'react';
import {
  FileText,
  Plus,
  AlertCircle,
  CheckCircle2,
  Loader2,
  Info,
  ShieldCheck,
} from 'lucide-react';
import resumeService from '../services/resumeService';
import ResumeCard from '../components/resumes/ResumeCard';
import ResumeUploadModal from '../components/resumes/ResumeUploadModal';

export default function ResumesPage() {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [successMessage, setSuccessMessage] = useState('');

  // Modal states
  const [uploadModalOpen, setUploadModalOpen] = useState(false);
  const [replaceTarget, setReplaceTarget] = useState(null);

  const fetchResumes = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await resumeService.getMyResumes();
      setResumes(data || []);
    } catch (err) {
      setError(err?.message || 'Failed to load your resumes.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchResumes();
  }, []);

  const handleSuccess = (msg) => {
    setSuccessMessage(msg);
    setTimeout(() => setSuccessMessage(''), 5000);
  };

  const handleOpenReplace = (resume) => {
    setReplaceTarget(resume);
  };

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8 animate-fade-in">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-6">
        <div>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 mb-2">
            <FileText className="w-3.5 h-3.5" />
            <span>Document Management</span>
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            My Resumes
          </h1>
          <p className="text-slate-400 text-sm mt-1">
            Upload, manage, and select resumes for job and internship applications.
          </p>
        </div>

        <div>
          <button
            onClick={() => setUploadModalOpen(true)}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/30 transition-all active:scale-95"
          >
            <Plus className="w-4 h-4" />
            <span>Upload Resume</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      {successMessage && (
        <div className="p-4 rounded-xl bg-emerald-500/15 border border-emerald-500/30 text-emerald-300 text-sm flex items-center gap-3 animate-fade-in">
          <CheckCircle2 className="w-5 h-5 flex-shrink-0 text-emerald-400" />
          <span>{successMessage}</span>
        </div>
      )}

      {error && (
        <div className="p-4 rounded-xl bg-rose-500/15 border border-rose-500/30 text-rose-300 text-sm flex items-center gap-3 animate-fade-in">
          <AlertCircle className="w-5 h-5 flex-shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Guidelines info card */}
      <div className="p-4 sm:p-5 rounded-2xl bg-indigo-950/20 border border-indigo-500/20 flex items-start gap-4 text-xs text-indigo-200/90 leading-relaxed">
        <ShieldCheck className="w-5 h-5 text-indigo-400 flex-shrink-0 mt-0.5" />
        <div>
          <span className="font-bold text-white block pb-0.5">Secure Document Protection</span>
          Files are verified with cryptographic magic byte checks and stored securely outside public web roots. Supported formats are <strong className="text-white">.PDF</strong> and <strong className="text-white">.DOCX</strong> (Max 5 MB). Mark a resume as your default to automatically pre-select it when applying.
        </div>
      </div>

      {/* Content */}
      {loading ? (
        <div className="min-h-[40vh] flex flex-col items-center justify-center gap-3">
          <Loader2 className="w-8 h-8 text-indigo-500 animate-spin" />
          <p className="text-slate-400 text-sm">Loading your resumes...</p>
        </div>
      ) : resumes.length === 0 ? (
        <div className="p-12 text-center rounded-3xl bg-slate-900/40 border border-slate-800/80 space-y-4 max-w-xl mx-auto">
          <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto">
            <FileText className="w-8 h-8" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white font-['Plus_Jakarta_Sans']">
              No resumes uploaded yet
            </h3>
            <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
              Upload your first resume in PDF or DOCX format to start applying to curated jobs and internship cohorts.
            </p>
          </div>
          <button
            onClick={() => setUploadModalOpen(true)}
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/30 transition-all"
          >
            <Plus className="w-4 h-4" />
            <span>Upload My First Resume</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {resumes.map((resume) => (
            <ResumeCard
              key={resume.id}
              resume={resume}
              onRefresh={fetchResumes}
              onOpenReplace={handleOpenReplace}
              onError={(msg) => setError(msg)}
              onSuccess={handleSuccess}
            />
          ))}
        </div>
      )}

      {/* Upload Modal */}
      <ResumeUploadModal
        isOpen={uploadModalOpen}
        onClose={() => setUploadModalOpen(false)}
        onSuccess={(uploaded) => {
          handleSuccess(`"${uploaded.original_filename}" successfully uploaded.`);
          fetchResumes();
        }}
      />

      {/* Replace Modal */}
      {replaceTarget && (
        <ResumeUploadModal
          isOpen={Boolean(replaceTarget)}
          onClose={() => setReplaceTarget(null)}
          replaceResumeId={replaceTarget.id}
          initialFilename={replaceTarget.original_filename}
          onSuccess={(replaced) => {
            handleSuccess(`"${replaced.original_filename}" successfully replaced.`);
            setReplaceTarget(null);
            fetchResumes();
          }}
        />
      )}
    </div>
  );
}
