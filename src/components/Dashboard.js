import React from 'react';
import { useAuth } from '../contexts/SimpleAuthContext';
import SimpleAdminDashboard from './SimpleAdminDashboard';
import StudentDashboard from './StudentDashboard';

const Dashboard = () => {
  const { user, isAdmin, isStudent } = useAuth();

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Access Denied</h2>
          <p className="text-gray-600">Please log in to access the dashboard.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {isAdmin && <SimpleAdminDashboard />}
      {isStudent && <StudentDashboard />}
    </div>
  );
};

export default Dashboard;