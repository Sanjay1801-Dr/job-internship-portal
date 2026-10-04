import React, { useState, useEffect } from 'react';
import {
  Building2,
  Sparkles,
  PlusCircle,
  Loader2,
  AlertCircle,
  Briefcase,
  CheckCircle2,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import companyService from '../services/companyService';
import CompanyHeader from '../components/company/CompanyHeader';
import CompanyCompletion from '../components/company/CompanyCompletion';
import CompanyOverview from '../components/company/CompanyOverview';
import CompanyForm from '../components/company/CompanyForm';

export default function CompanyManagementPage() {
  const { user } = useAuth();
  const [company, setCompany] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isEditing, setIsEditing] = useState(false);
  const [successMessage, setSuccessMessage] = useState(null);

  const fetchCompanyData = async () => {
    setLoading(true);
    setError(null);
    try {
      const companyData = await companyService.getMyCompany();
      setCompany(companyData);

      try {
        const summaryData = await companyService.getMyCompanySummary();
        setSummary(summaryData);
      } catch (sumErr) {
        console.warn('Could not load company summary:', sumErr);
      }
    } catch (err) {
      if (err?.status === 404) {
        // Recruiter has not registered a company yet
        setCompany(null);
      } else {
        setError(err?.message || 'Failed to load company profile.');
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCompanyData();
  }, []);

  const handleCreateCompany = async (formData) => {
    setError(null);
    try {
      const created = await companyService.createCompany(formData);
      setCompany(created);
      setIsEditing(false);
      setSuccessMessage('Company profile successfully registered!');
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchCompanyData();
    } catch (err) {
      throw err;
    }
  };

  const handleUpdateCompany = async (formData) => {
    setError(null);
    try {
      const updated = await companyService.updateMyCompany(formData);
      setCompany(updated);
      setIsEditing(false);
      setSuccessMessage('Company profile updated successfully!');
      setTimeout(() => setSuccessMessage(null), 4000);
      fetchCompanyData();
    } catch (err) {
      throw err;
    }
  };

  if (loading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
        <p className="text-slate-400 text-sm font-medium">Loading company dashboard...</p>
      </div>
    );
  }

  // State A: Recruiter has NO company affiliated yet -> Onboarding flow
  if (!company) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="text-center mb-8">
          <div className="w-16 h-16 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-4 shadow-lg shadow-indigo-500/10">
            <Building2 className="w-8 h-8" />
          </div>
          <h1 className="text-3xl font-extrabold text-white tracking-tight font-['Plus_Jakarta_Sans']">
            Welcome to Recruiter Portal
          </h1>
          <p className="text-slate-400 text-sm max-w-lg mx-auto mt-2">
            You do not have an employer organization affiliated with your account. Register your
            company profile to begin creating job postings and internship opportunities.
          </p>
        </div>

        <CompanyForm onSubmit={handleCreateCompany} isNew={true} />
      </div>
    );
  }

  // State B: Recruiter HAS a company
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
      <CompanyHeader
        company={company}
        isRecruiterView={true}
        onEdit={() => setIsEditing(!isEditing)}
      />

      {/* Edit Form Modal/Drawer Area */}
      {isEditing ? (
        <div className="transition-all duration-300">
          <CompanyForm
            initialData={company}
            onSubmit={handleUpdateCompany}
            onCancel={() => setIsEditing(false)}
            isNew={false}
          />
        </div>
      ) : (
        <>
          {/* Company Profile Completion Meter */}
          {summary?.profile_completion && (
            <CompanyCompletion completion={summary.profile_completion} />
          )}

          {/* Overview & Detail Metrics */}
          <CompanyOverview company={company} summary={summary} />
        </>
      )}
    </div>
  );
}
