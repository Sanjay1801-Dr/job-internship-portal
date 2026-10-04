import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../context/AuthContext';
import profileService from '../services/profileService';
import ProfileHeader from '../components/profile/ProfileHeader';
import ProfileForm from '../components/profile/ProfileForm';
import SkillsSection from '../components/profile/SkillsSection';
import EducationSection from '../components/profile/EducationSection';
import ExperienceSection from '../components/profile/ExperienceSection';
import ProjectsSection from '../components/profile/ProjectsSection';
import CertificationsSection from '../components/profile/CertificationsSection';
import ProfileCompletion from '../components/profile/ProfileCompletion';
import { User, Sparkles, AlertCircle, PlusCircle } from 'lucide-react';

export default function ProfilePage() {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [completion, setCompletion] = useState(null);
  const [loading, setLoading] = useState(true);
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [notification, setNotification] = useState(null);
  const [needsInitialCreation, setNeedsInitialCreation] = useState(false);
  const [initialHeadline, setInitialHeadline] = useState('');

  const showNotification = (message, type = 'success') => {
    setNotification({ message, type });
    setTimeout(() => {
      setNotification(null);
    }, 4000);
  };

  const fetchProfileData = useCallback(async () => {
    try {
      setLoading(true);
      const profileData = await profileService.getMyProfile();
      setProfile(profileData);
      setNeedsInitialCreation(false);

      // Fetch latest completion metrics
      const completionData = await profileService.getCompletion();
      setCompletion(completionData);
    } catch (err) {
      if (err?.status === 404) {
        setNeedsInitialCreation(true);
        setProfile(null);
      } else {
        showNotification(err?.message || 'Failed to load profile details', 'error');
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchProfileData();
  }, [fetchProfileData]);

  // Initial Profile Creation
  const handleCreateInitialProfile = async (e) => {
    e.preventDefault();
    try {
      setIsSaving(true);
      const newProfile = await profileService.createProfile({
        headline: initialHeadline || 'Aspiring Professional',
      });
      setProfile(newProfile);
      setNeedsInitialCreation(false);
      const comp = await profileService.getCompletion();
      setCompletion(comp);
      showNotification('Professional profile created successfully!');
    } catch (err) {
      showNotification(err?.message || 'Failed to create profile', 'error');
    } finally {
      setIsSaving(false);
    }
  };

  // Profile Scalar Updates
  const handleSaveProfile = async (formData) => {
    try {
      setIsSaving(true);
      const updated = await profileService.updateProfile(formData);
      setProfile(updated);
      setIsEditing(false);
      const comp = await profileService.getCompletion();
      setCompletion(comp);
      showNotification('Profile updated successfully!');
    } catch (err) {
      showNotification(err?.message || 'Failed to save changes', 'error');
    } finally {
      setIsSaving(false);
    }
  };

  // Child Section Actions with Instant Completion Re-calculation
  const handleAddSkill = async (skillData) => {
    await profileService.addSkill(skillData);
    await fetchProfileData();
    showNotification('Skill added!');
  };

  const handleDeleteSkill = async (skillId) => {
    await profileService.deleteSkill(skillId);
    await fetchProfileData();
    showNotification('Skill removed.');
  };

  const handleAddEducation = async (eduData) => {
    await profileService.addEducation(eduData);
    await fetchProfileData();
    showNotification('Education record added!');
  };

  const handleDeleteEducation = async (id) => {
    await profileService.deleteEducation(id);
    await fetchProfileData();
    showNotification('Education record removed.');
  };

  const handleAddExperience = async (expData) => {
    await profileService.addExperience(expData);
    await fetchProfileData();
    showNotification('Work experience added!');
  };

  const handleDeleteExperience = async (id) => {
    await profileService.deleteExperience(id);
    await fetchProfileData();
    showNotification('Work experience removed.');
  };

  const handleAddProject = async (projData) => {
    await profileService.addProject(projData);
    await fetchProfileData();
    showNotification('Project added to portfolio!');
  };

  const handleDeleteProject = async (id) => {
    await profileService.deleteProject(id);
    await fetchProfileData();
    showNotification('Project removed.');
  };

  const handleAddCertification = async (certData) => {
    await profileService.addCertification(certData);
    await fetchProfileData();
    showNotification('Certification recorded!');
  };

  const handleDeleteCertification = async (id) => {
    await profileService.deleteCertification(id);
    await fetchProfileData();
    showNotification('Certification removed.');
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="flex flex-col items-center gap-3">
          <div className="animate-spin rounded-full h-12 w-12 border-2 border-indigo-500 border-t-transparent"></div>
          <p className="text-sm font-medium text-slate-400">Loading your candidate profile...</p>
        </div>
      </div>
    );
  }

  // Initial Onboarding Card if Profile does not yet exist
  if (needsInitialCreation) {
    return (
      <div className="max-w-2xl mx-auto my-12 px-4">
        <div className="bg-slate-900 border border-slate-800 rounded-3xl p-8 sm:p-10 backdrop-blur shadow-2xl text-center relative overflow-hidden">
          <div className="w-20 h-20 mx-auto mb-6 rounded-3xl bg-gradient-to-tr from-indigo-600 via-indigo-500 to-violet-500 flex items-center justify-center text-white shadow-xl shadow-indigo-500/25">
            <Sparkles className="w-10 h-10" />
          </div>

          <h2 className="text-2xl sm:text-3xl font-extrabold text-white mb-2">
            Build Your Jobseeker Profile
          </h2>
          <p className="text-slate-400 text-sm max-w-md mx-auto mb-8 leading-relaxed">
            Welcome, <span className="font-semibold text-slate-200">{user?.full_name}</span>!
            Create your candidate portfolio to showcase your expertise, work experience, degrees, and certifications to verified hiring managers.
          </p>

          <form onSubmit={handleCreateInitialProfile} className="space-y-4 max-w-md mx-auto">
            <div>
              <label className="block text-left text-xs font-semibold uppercase tracking-wider text-slate-400 mb-2">
                Your Professional Headline
              </label>
              <input
                type="text"
                placeholder="e.g. Full-Stack Developer | React & Python"
                value={initialHeadline}
                onChange={(e) => setInitialHeadline(e.target.value)}
                className="w-full px-4 py-3 rounded-xl bg-slate-800 border border-slate-700 text-white placeholder-slate-500 text-sm focus:outline-none focus:border-indigo-500 transition"
                required
              />
            </div>

            <button
              type="submit"
              disabled={isSaving}
              className="w-full inline-flex items-center justify-center gap-2 px-6 py-3.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm transition shadow-lg shadow-indigo-600/25 active:scale-95 disabled:opacity-50"
            >
              <PlusCircle className="w-5 h-5" />
              <span>{isSaving ? 'Creating Profile...' : 'Create My Profile'}</span>
            </button>
          </form>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
      {/* Toast Notification */}
      {notification && (
        <div
          className={`fixed top-24 right-6 z-50 px-4 py-3 rounded-xl border text-sm font-medium shadow-2xl transition animate-slide-in ${
            notification.type === 'error'
              ? 'bg-rose-950/90 text-rose-300 border-rose-800'
              : 'bg-emerald-950/90 text-emerald-300 border-emerald-800'
          }`}
        >
          {notification.message}
        </div>
      )}

      {/* Profile Header */}
      <ProfileHeader
        profile={profile}
        user={user}
        onEditClick={() => setIsEditing(!isEditing)}
      />

      {/* Edit Form */}
      {isEditing && (
        <ProfileForm
          profile={profile}
          onSave={handleSaveProfile}
          onCancel={() => setIsEditing(false)}
          isSaving={isSaving}
        />
      )}

      {/* Profile Strength & Completion Section */}
      <ProfileCompletion completion={completion} />

      {/* Two Column Grid for Portfolio Sections */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-start">
        {/* Left Column: Skills & Experience */}
        <div className="space-y-8">
          <SkillsSection
            skills={profile?.skills || []}
            onAddSkill={handleAddSkill}
            onDeleteSkill={handleDeleteSkill}
          />

          <ExperienceSection
            experiences={profile?.experiences || []}
            onAddExperience={handleAddExperience}
            onDeleteExperience={handleDeleteExperience}
          />
        </div>

        {/* Right Column: Education, Projects & Certifications */}
        <div className="space-y-8">
          <EducationSection
            educations={profile?.educations || []}
            onAddEducation={handleAddEducation}
            onDeleteEducation={handleDeleteEducation}
          />

          <ProjectsSection
            projects={profile?.projects || []}
            onAddProject={handleAddProject}
            onDeleteProject={handleDeleteProject}
          />

          <CertificationsSection
            certifications={profile?.certifications || []}
            onAddCertification={handleAddCertification}
            onDeleteCertification={handleDeleteCertification}
          />
        </div>
      </div>
    </div>
  );
}
