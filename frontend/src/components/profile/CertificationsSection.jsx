import React, { useState } from 'react';
import { Plus, Trash2, Award, ExternalLink, Calendar, X } from 'lucide-react';
import { getSafeUrl } from '../../utils/url';

export default function CertificationsSection({ certifications = [], onAddCertification, onDeleteCertification }) {
  const [showAddForm, setShowAddForm] = useState(false);
  const [formData, setFormData] = useState({
    name: '',
    issuing_organization: '',
    issue_date: '',
    expiry_date: '',
    credential_id: '',
    credential_url: '',
  });
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      const payload = {
        ...formData,
        expiry_date: formData.expiry_date || null,
        credential_id: formData.credential_id || null,
        credential_url: formData.credential_url || null,
      };
      await onAddCertification(payload);
      setFormData({
        name: '',
        issuing_organization: '',
        issue_date: '',
        expiry_date: '',
        credential_id: '',
        credential_url: '',
      });
      setShowAddForm(false);
    } catch (err) {
      setError(err?.message || 'Failed to add certification');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 backdrop-blur shadow-lg">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/20">
            <Award className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Certifications &amp; Licenses</h3>
            <p className="text-xs text-slate-400">Industry qualifications, vendor certificates, and credentials</p>
          </div>
        </div>

        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-medium text-xs transition"
        >
          <Plus className="w-4 h-4" /> Add Certification
        </button>
      </div>

      {/* Add Certification Form */}
      {showAddForm && (
        <form onSubmit={handleSubmit} className="mb-6 p-5 rounded-xl bg-slate-800/60 border border-slate-700/60 space-y-4">
          <div className="flex items-center justify-between">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300">Add Professional Certificate</h4>
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="text-slate-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {error && <div className="text-xs text-rose-400">{error}</div>}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Certification Name *</label>
              <input
                type="text"
                placeholder="e.g. AWS Solutions Architect Associate"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Issuing Body / Authority *</label>
              <input
                type="text"
                placeholder="e.g. Amazon Web Services, Linux Foundation"
                value={formData.issuing_organization}
                onChange={(e) => setFormData({ ...formData, issuing_organization: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Issue Date *</label>
              <input
                type="date"
                value={formData.issue_date}
                onChange={(e) => setFormData({ ...formData, issue_date: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Expiry Date (Optional)</label>
              <input
                type="date"
                value={formData.expiry_date}
                onChange={(e) => setFormData({ ...formData, expiry_date: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Credential ID (Optional)</label>
              <input
                type="text"
                placeholder="e.g. ABC-123456"
                value={formData.credential_id}
                onChange={(e) => setFormData({ ...formData, credential_id: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Verification URL (Optional)</label>
              <input
                type="url"
                placeholder="https://credly.com/badges/..."
                value={formData.credential_url}
                onChange={(e) => setFormData({ ...formData, credential_url: e.target.value })}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="px-3 py-1.5 text-xs text-slate-400 hover:text-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="px-3.5 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-medium transition disabled:opacity-50"
            >
              {loading ? 'Saving...' : 'Save Certificate'}
            </button>
          </div>
        </form>
      )}

      {/* Certifications List */}
      {certifications.length === 0 ? (
        <div className="text-center py-6 text-slate-500 text-sm border border-dashed border-slate-800 rounded-xl">
          No certifications listed yet. Add cloud, security, or domain accreditations.
        </div>
      ) : (
        <div className="space-y-3">
          {certifications.map((cert) => (
            <div
              key={cert.id}
              className="p-4 rounded-xl bg-slate-800/40 border border-slate-700/50 flex items-start justify-between gap-4 group"
            >
              <div>
                <h4 className="text-base font-semibold text-white">{cert.name}</h4>
                <p className="text-sm text-indigo-400 font-medium">{cert.issuing_organization}</p>
                <div className="flex flex-wrap items-center gap-3 text-xs text-slate-400 mt-1">
                  <span className="flex items-center gap-1">
                    <Calendar className="w-3.5 h-3.5 text-slate-500" />
                    Issued: {cert.issue_date}
                    {cert.expiry_date ? ` • Expires: ${cert.expiry_date}` : ' • Never Expires'}
                  </span>
                  {cert.credential_id && (
                    <span className="text-slate-400">ID: {cert.credential_id}</span>
                  )}
                  {cert.credential_url && (
                    <a
                      href={getSafeUrl(cert.credential_url)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1 text-indigo-400 hover:text-indigo-300"
                    >
                      <ExternalLink className="w-3 h-3" /> Verify Credential
                    </a>
                  )}
                </div>
              </div>

              <button
                onClick={() => onDeleteCertification(cert.id)}
                className="opacity-40 group-hover:opacity-100 hover:text-rose-400 transition p-1.5 text-slate-400"
                title="Delete certification"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
