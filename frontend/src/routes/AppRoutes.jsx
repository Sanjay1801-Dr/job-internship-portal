import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from '../layouts/MainLayout';
import HomePage from '../pages/HomePage';
import JobsPage from '../pages/JobsPage';
import JobDetailsPage from '../pages/JobDetailsPage';
import InternshipsPage from '../pages/InternshipsPage';
import InternshipDetailsPage from '../pages/InternshipDetailsPage';
import CompaniesPage from '../pages/CompaniesPage';
import CompanyDetailsPage from '../pages/CompanyDetailsPage';
import CompanyManagementPage from '../pages/CompanyManagementPage';
import RecruiterJobsPage from '../pages/RecruiterJobsPage';
import RecruiterInternshipsPage from '../pages/RecruiterInternshipsPage';
import LoginPage from '../pages/LoginPage';
import RegisterPage from '../pages/RegisterPage';
import ProfilePage from '../pages/ProfilePage';
import ApplicationsPage from '../pages/ApplicationsPage';
import ApplicationDetailsPage from '../pages/ApplicationDetailsPage';
import RecruiterApplicationsPage from '../pages/RecruiterApplicationsPage';
import ResumesPage from '../pages/ResumesPage';
import NotFoundPage from '../pages/NotFoundPage';
import ProtectedRoute from './ProtectedRoute';

export default function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<HomePage />} />
        
        {/* Public Postings */}
        <Route path="jobs" element={<JobsPage />} />
        <Route path="jobs/:jobId" element={<JobDetailsPage />} />
        <Route path="internships" element={<InternshipsPage />} />
        <Route path="internships/:internshipId" element={<InternshipDetailsPage />} />
        
        {/* Companies */}
        <Route path="companies" element={<CompaniesPage />} />
        <Route path="company/:companyId" element={<CompanyDetailsPage />} />
        
        {/* Auth */}
        <Route path="login" element={<LoginPage />} />
        <Route path="register" element={<RegisterPage />} />

        {/* Jobseeker Profile & Applications */}
        <Route
          path="profile"
          element={
            <ProtectedRoute allowedRoles={['JOB_SEEKER']}>
              <ProfilePage />
            </ProtectedRoute>
          }
        />
        <Route
          path="resumes"
          element={
            <ProtectedRoute allowedRoles={['JOB_SEEKER']}>
              <ResumesPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="applications"
          element={
            <ProtectedRoute allowedRoles={['JOB_SEEKER']}>
              <ApplicationsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="my-applications"
          element={<Navigate to="/applications" replace />}
        />
        <Route
          path="applications/:applicationId"
          element={
            <ProtectedRoute allowedRoles={['JOB_SEEKER']}>
              <ApplicationDetailsPage />
            </ProtectedRoute>
          }
        />

        {/* Recruiter Management Routes */}
        <Route
          path="recruiter/company"
          element={
            <ProtectedRoute allowedRoles={['RECRUITER', 'ADMIN']}>
              <CompanyManagementPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="recruiter/jobs"
          element={
            <ProtectedRoute allowedRoles={['RECRUITER', 'ADMIN']}>
              <RecruiterJobsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="recruiter/internships"
          element={
            <ProtectedRoute allowedRoles={['RECRUITER', 'ADMIN']}>
              <RecruiterInternshipsPage />
            </ProtectedRoute>
          }
        />
        <Route
          path="recruiter/applications"
          element={
            <ProtectedRoute allowedRoles={['RECRUITER', 'ADMIN']}>
              <RecruiterApplicationsPage />
            </ProtectedRoute>
          }
        />

        <Route
          path="company/manage"
          element={<Navigate to="/recruiter/company" replace />}
        />

        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
