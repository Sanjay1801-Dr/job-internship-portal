import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import {
  Bell,
  CheckCheck,
  Check,
  Filter,
  FileText,
  Briefcase,
  Sparkles,
  ShieldAlert,
  Info,
  Clock,
  ArrowRight,
  Settings,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
} from 'lucide-react';
import notificationService from '../services/notificationService';
import { useAuth } from '../context/AuthContext';

export default function NotificationsPage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [notifications, setNotifications] = useState([]);
  const [total, setTotal] = useState(0);
  const [unreadCount, setUnreadCount] = useState(0);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(15);
  const [activeTab, setActiveTab] = useState('ALL'); // 'ALL' | 'UNREAD' | 'APPLICATIONS' | 'POSTINGS' | 'SYSTEM'
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchNotifications = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      let typeFilter = null;
      let unreadOnly = false;

      if (activeTab === 'UNREAD') {
        unreadOnly = true;
      } else if (activeTab === 'APPLICATIONS') {
        typeFilter = 'APPLICATION_SUBMITTED';
      } else if (activeTab === 'POSTINGS') {
        typeFilter = 'JOB_PUBLISHED';
      } else if (activeTab === 'SYSTEM') {
        typeFilter = 'SECURITY';
      }

      const data = await notificationService.getNotifications({
        page,
        pageSize,
        unreadOnly,
        type: typeFilter,
      });

      setNotifications(data.items || []);
      setTotal(data.total || 0);
      setUnreadCount(data.unread_count || 0);
    } catch (err) {
      setError(err?.message || 'Failed to load notifications.');
    } finally {
      setLoading(false);
    }
  }, [page, pageSize, activeTab]);

  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  const handleMarkAsRead = async (id, e) => {
    e.stopPropagation();
    try {
      await notificationService.markAsRead(id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, is_read: true, read_at: new Date().toISOString() } : n))
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    } catch {
      // Fallback
    }
  };

  const handleMarkAllRead = async () => {
    try {
      await notificationService.markAllAsRead();
      setNotifications((prev) =>
        prev.map((n) => ({ ...n, is_read: true, read_at: new Date().toISOString() }))
      );
      setUnreadCount(0);
    } catch {
      // Fallback
    }
  };

  const handleNotificationClick = async (notif) => {
    if (!notif.is_read) {
      try {
        await notificationService.markAsRead(notif.id);
        setUnreadCount((prev) => Math.max(0, prev - 1));
      } catch {
        // Continue navigation
      }
    }

    if (notif.related_entity_type === 'APPLICATION' && notif.related_entity_id) {
      if (user?.role === 'RECRUITER') {
        navigate('/recruiter/applications');
      } else if (user?.role === 'ADMIN') {
        navigate('/admin/applications');
      } else {
        navigate(`/applications/${notif.related_entity_id}`);
      }
    } else if (notif.related_entity_type === 'JOB' && notif.related_entity_id) {
      navigate(`/jobs/${notif.related_entity_id}`);
    } else if (notif.related_entity_type === 'INTERNSHIP' && notif.related_entity_id) {
      navigate(`/internships/${notif.related_entity_id}`);
    } else if (notif.related_entity_type === 'SECURITY') {
      navigate('/settings/notifications');
    }
  };

  const formatTimestamp = (isoString) => {
    if (!isoString) return '';
    const date = new Date(isoString);
    return date.toLocaleString(undefined, {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  const getNotificationIcon = (type) => {
    switch (type) {
      case 'APPLICATION_SUBMITTED':
      case 'NEW_APPLICATION_RECEIVED':
      case 'APPLICATION_STATUS_CHANGED':
      case 'APPLICATION_WITHDRAWN':
        return <FileText className="w-5 h-5 text-indigo-400" />;
      case 'JOB_PUBLISHED':
      case 'JOB_CLOSED':
        return <Briefcase className="w-5 h-5 text-emerald-400" />;
      case 'INTERNSHIP_PUBLISHED':
      case 'INTERNSHIP_CLOSED':
        return <Sparkles className="w-5 h-5 text-violet-400" />;
      case 'SECURITY':
        return <ShieldAlert className="w-5 h-5 text-rose-400" />;
      default:
        return <Info className="w-5 h-5 text-sky-400" />;
    }
  };

  const totalPages = Math.ceil(total / pageSize) || 1;

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8 animate-in fade-in duration-200">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center">
              <Bell className="w-5 h-5 text-indigo-400" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-white font-['Plus_Jakarta_Sans']">
                Notification Center
              </h1>
              <p className="text-sm text-slate-400">
                Track status changes, opportunity alerts, and recruitment activities.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          {unreadCount > 0 && (
            <button
              onClick={handleMarkAllRead}
              className="px-3.5 py-2 text-xs font-semibold text-slate-200 bg-slate-800 hover:bg-slate-700 border border-slate-700/80 rounded-lg flex items-center gap-2 transition"
              title="Mark all notifications as read"
            >
              <CheckCheck className="w-4 h-4 text-indigo-400" />
              <span>Mark all read</span>
            </button>
          )}

          <Link
            to="/settings/notifications"
            className="px-3.5 py-2 text-xs font-semibold text-slate-200 bg-slate-800/80 hover:bg-slate-700 border border-slate-700/80 rounded-lg flex items-center gap-2 transition"
            title="Notification Preferences"
          >
            <Settings className="w-4 h-4 text-slate-400" />
            <span>Preferences</span>
          </Link>
        </div>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 mb-6 border-b border-slate-800 pb-3 overflow-x-auto">
        {[
          { key: 'ALL', label: 'All Notifications', count: null },
          { key: 'UNREAD', label: 'Unread', count: unreadCount },
          { key: 'APPLICATIONS', label: 'Applications', count: null },
          { key: 'POSTINGS', label: 'Postings', count: null },
          { key: 'SYSTEM', label: 'Security & System', count: null },
        ].map((tab) => (
          <button
            key={tab.key}
            onClick={() => {
              setActiveTab(tab.key);
              setPage(1);
            }}
            className={`px-4 py-2 rounded-lg text-xs font-semibold whitespace-nowrap transition flex items-center gap-2 ${
              activeTab === tab.key
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30'
                : 'text-slate-400 hover:text-white hover:bg-slate-800/60'
            }`}
          >
            <span>{tab.label}</span>
            {tab.count !== null && tab.count > 0 && (
              <span
                className={`px-1.5 py-0.2 rounded-full text-[10px] ${
                  activeTab === tab.key ? 'bg-indigo-800 text-white' : 'bg-rose-500/20 text-rose-300'
                }`}
              >
                {tab.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Notification List Body */}
      {loading ? (
        <div className="py-16 text-center">
          <RefreshCw className="w-8 h-8 text-indigo-400 animate-spin mx-auto mb-3" />
          <p className="text-sm text-slate-400">Loading your notifications...</p>
        </div>
      ) : error ? (
        <div className="p-6 rounded-xl bg-rose-500/10 border border-rose-500/20 text-center text-rose-300 text-sm">
          {error}
        </div>
      ) : notifications.length === 0 ? (
        <div className="py-16 text-center bg-slate-900/50 border border-slate-800/80 rounded-2xl p-8">
          <Bell className="w-12 h-12 text-slate-600 mx-auto mb-3" />
          <h3 className="text-base font-semibold text-white">No notifications found</h3>
          <p className="text-xs text-slate-400 mt-1 max-w-sm mx-auto">
            {activeTab === 'UNREAD'
              ? 'You are completely caught up! No unread notifications.'
              : 'You have no notifications in this category yet.'}
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {notifications.map((notif) => (
            <div
              key={notif.id}
              onClick={() => handleNotificationClick(notif)}
              className={`p-4 sm:p-5 rounded-xl border transition-all cursor-pointer flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                !notif.is_read
                  ? 'bg-slate-800/70 border-indigo-500/40 shadow-lg shadow-indigo-950/20 hover:border-indigo-400/60'
                  : 'bg-slate-900/60 border-slate-800 hover:border-slate-700 hover:bg-slate-850/60'
              }`}
            >
              <div className="flex items-start gap-4 flex-1 min-w-0">
                <div className="p-2.5 rounded-xl bg-slate-800 border border-slate-700/60 flex-shrink-0 mt-0.5">
                  {getNotificationIcon(notif.notification_type)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1 flex-wrap">
                    <span className="text-sm font-semibold text-white">
                      {notif.title}
                    </span>
                    {!notif.is_read && (
                      <span className="px-2 py-0.5 text-[10px] uppercase font-bold tracking-wider bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 rounded">
                        New
                      </span>
                    )}
                    <span className="text-[11px] text-slate-500 flex items-center gap-1 ml-auto sm:ml-0">
                      <Clock className="w-3 h-3" />
                      {formatTimestamp(notif.created_at)}
                    </span>
                  </div>
                  <p className="text-xs text-slate-300 leading-relaxed">
                    {notif.message}
                  </p>
                </div>
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-2 self-end sm:self-center flex-shrink-0">
                {!notif.is_read && (
                  <button
                    onClick={(e) => handleMarkAsRead(notif.id, e)}
                    className="p-2 text-xs text-slate-400 hover:text-white hover:bg-slate-700/60 rounded-lg transition"
                    title="Mark as read"
                    aria-label="Mark notification as read"
                  >
                    <Check className="w-4 h-4" />
                  </button>
                )}

                {notif.related_entity_id && (
                  <button
                    onClick={() => handleNotificationClick(notif)}
                    className="px-3 py-1.5 text-xs font-medium text-indigo-400 hover:text-indigo-300 hover:bg-indigo-500/10 rounded-lg flex items-center gap-1 transition"
                  >
                    <span>View</span>
                    <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Pagination Controls */}
      {totalPages > 1 && (
        <div className="mt-8 flex items-center justify-between border-t border-slate-800 pt-4 text-xs text-slate-400">
          <span>
            Showing page {page} of {totalPages} ({total} total)
          </span>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page <= 1}
              className="p-2 rounded-lg bg-slate-800 border border-slate-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-700 text-white transition"
              aria-label="Previous Page"
            >
              <ChevronLeft className="w-4 h-4" />
            </button>
            <button
              onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              disabled={page >= totalPages}
              className="p-2 rounded-lg bg-slate-800 border border-slate-700 disabled:opacity-50 disabled:cursor-not-allowed hover:bg-slate-700 text-white transition"
              aria-label="Next Page"
            >
              <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
