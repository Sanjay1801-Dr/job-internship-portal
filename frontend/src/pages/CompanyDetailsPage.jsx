import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Loader2, AlertCircle, ArrowLeft, Building2 } from 'lucide-react';
import companyService from '../services/companyService';
import CompanyHeader from '../components/company/CompanyHeader';
import CompanyOverview from '../components/company/CompanyOverview';

export default function CompanyDetailsPage() {
  const { companyId } = useParams();
  const [company, setCompany] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchCompany = async () => {
      setLoading(true);
      setError(null);
      try {
        const data = await companyService.getCompanyById(companyId);
        setCompany(data);
      } catch (err) {
        setError(err?.message || `Company with ID ${companyId} not found.`);
      } finally {
        setLoading(false);
      }
    };

    if (companyId) {
      fetchCompany();
    }
  }, [companyId]);

  if (loading) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center gap-3">
        <Loader2 className="w-10 h-10 text-indigo-500 animate-spin" />
        <p className="text-slate-400 text-sm font-medium">Loading employer profile...</p>
      </div>
    );
  }

  if (error || !company) {
    return (
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-16 text-center">
        <div className="w-16 h-16 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="w-8 h-8" />
        </div>
        <h2 className="text-2xl font-bold text-white mb-2 font-['Plus_Jakarta_Sans']">
          Company Not Found
        </h2>
        <p className="text-slate-400 text-sm max-w-md mx-auto mb-6">
          {error || "The requested employer profile does not exist or may have been deactivated."}
        </p>
        <Link
          to="/companies"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Browse All Companies</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
      {/* Back button */}
      <div>
        <Link
          to="/companies"
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-400 hover:text-white transition"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Companies Directory</span>
        </Link>
      </div>

      {/* Header Banner */}
      <CompanyHeader company={company} isRecruiterView={false} />

      {/* Detail Overview */}
      <CompanyOverview company={company} />
    </div>
  );
}
