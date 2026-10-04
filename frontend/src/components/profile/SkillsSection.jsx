import React, { useState } from 'react';
import { Plus, Trash2, Code2, Sparkles, X } from 'lucide-react';

export default function SkillsSection({ skills = [], onAddSkill, onDeleteSkill }) {
  const [showAddForm, setShowAddForm] = useState(false);
  const [name, setName] = useState('');
  const [proficiencyLevel, setProficiencyLevel] = useState('INTERMEDIATE');
  const [years, setYears] = useState(1.0);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!name.trim()) return;
    setLoading(true);
    setError(null);
    try {
      await onAddSkill({
        name: name.trim(),
        proficiency_level: proficiencyLevel,
        years_of_experience: parseFloat(years) || 0,
      });
      setName('');
      setYears(1.0);
      setShowAddForm(false);
    } catch (err) {
      setError(err?.message || 'Failed to add skill');
    } finally {
      setLoading(false);
    }
  };

  const getBadgeColor = (level) => {
    switch (level) {
      case 'EXPERT':
        return 'bg-purple-500/10 text-purple-300 border-purple-500/30';
      case 'ADVANCED':
        return 'bg-indigo-500/10 text-indigo-300 border-indigo-500/30';
      case 'INTERMEDIATE':
        return 'bg-blue-500/10 text-blue-300 border-blue-500/30';
      default:
        return 'bg-slate-700/40 text-slate-300 border-slate-600/40';
    }
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 backdrop-blur shadow-lg">
      <div className="flex items-center justify-between mb-5">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
            <Code2 className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-white">Skills &amp; Competencies</h3>
            <p className="text-xs text-slate-400">Technical languages, frameworks, and methodologies</p>
          </div>
        </div>

        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-300 border border-indigo-500/30 font-medium text-xs transition"
        >
          <Plus className="w-4 h-4" /> Add Skill
        </button>
      </div>

      {/* Add Skill Drawer */}
      {showAddForm && (
        <form onSubmit={handleSubmit} className="mb-6 p-4 rounded-xl bg-slate-800/60 border border-slate-700/60">
          <div className="flex items-center justify-between mb-3">
            <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-300">New Skill</h4>
            <button
              type="button"
              onClick={() => setShowAddForm(false)}
              className="text-slate-400 hover:text-white"
            >
              <X className="w-4 h-4" />
            </button>
          </div>

          {error && <div className="text-xs text-rose-400 mb-3">{error}</div>}

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-3">
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Skill Name</label>
              <input
                type="text"
                placeholder="e.g. React, Python, Docker"
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
                required
              />
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Proficiency</label>
              <select
                value={proficiencyLevel}
                onChange={(e) => setProficiencyLevel(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              >
                <option value="BEGINNER">Beginner</option>
                <option value="INTERMEDIATE">Intermediate</option>
                <option value="ADVANCED">Advanced</option>
                <option value="EXPERT">Expert</option>
              </select>
            </div>
            <div>
              <label className="block text-[11px] font-medium text-slate-400 mb-1">Years of Exp</label>
              <input
                type="number"
                step="0.5"
                min="0"
                max="60"
                value={years}
                onChange={(e) => setYears(e.target.value)}
                className="w-full px-3 py-2 rounded-lg bg-slate-900 border border-slate-700 text-white text-xs focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <div className="flex justify-end gap-2">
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
              {loading ? 'Adding...' : 'Add to Profile'}
            </button>
          </div>
        </form>
      )}

      {/* Skills Badges List */}
      {skills.length === 0 ? (
        <div className="text-center py-6 text-slate-500 text-sm border border-dashed border-slate-800 rounded-xl">
          No skills added yet. Add your core languages and technologies to boost your profile score.
        </div>
      ) : (
        <div className="flex flex-wrap gap-2.5">
          {skills.map((item) => (
            <div
              key={item.id}
              className={`group flex items-center gap-2 pl-3 pr-2 py-1.5 rounded-xl border text-xs font-medium transition ${getBadgeColor(
                item.proficiency_level
              )}`}
            >
              <span>{item.skill?.name || 'Skill'}</span>
              <span className="text-[10px] opacity-75">
                • {item.years_of_experience > 0 ? `${item.years_of_experience}y` : item.proficiency_level.toLowerCase()}
              </span>
              <button
                onClick={() => onDeleteSkill(item.skill_id)}
                className="opacity-60 hover:opacity-100 hover:text-rose-400 transition p-1"
                title="Remove Skill"
              >
                <Trash2 className="w-3 h-3" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
