import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { dashboardAPI, examAPI, authAPI } from '../services/api';
import { 
  Users, 
  BookOpen, 
  TrendingUp, 
  Plus, 
  Eye,
  UserCheck,
  Clock,
  Award
} from 'lucide-react';
import CreateExamModal from './CreateExamModal';
import AssignExamModal from './AssignExamModal';
import ExamStatsModal from './ExamStatsModal';

const AdminDashboard = () => {
  const { user, logout } = useAuth();
  const [stats, setStats] = useState(null);
  const [exams, setExams] = useState([]);
  const [onlineStudents, setOnlineStudents] = useState([]);
  const [charts, setCharts] = useState({});
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [showStatsModal, setShowStatsModal] = useState(false);
  const [selectedExam, setSelectedExam] = useState(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      const [statsRes, examsRes, studentsRes] = await Promise.all([
        dashboardAPI.getAdminStats(),
        examAPI.getMyExams(),
        authAPI.getOnlineStudents()
      ]);

      setStats(statsRes.data.stats);
      setExams(examsRes.data.exams);
      setOnlineStudents(studentsRes.data.students);
      setCharts(statsRes.data.charts);
    } catch (error) {
      console.error('Error loading dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateExam = () => {
    setShowCreateModal(true);
  };

  const handleAssignExam = (exam) => {
    setSelectedExam(exam);
    setShowAssignModal(true);
  };

  const handleViewStats = (exam) => {
    setSelectedExam(exam);
    setShowStatsModal(true);
  };

  const onExamCreated = () => {
    setShowCreateModal(false);
    loadDashboardData();
  };

  const onExamAssigned = () => {
    setShowAssignModal(false);
    loadDashboardData();
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
              <p className="text-gray-600">Welcome back, {user.username}</p>
            </div>
            <div className="flex items-center space-x-4">
              <button
                onClick={handleCreateExam}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center"
              >
                <Plus className="h-4 w-4 mr-2" />
                Create Exam
              </button>
              <button
                onClick={logout}
                className="text-gray-600 hover:text-gray-900"
              >
                Logout
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <Users className="h-8 w-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Students</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.total_students || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <UserCheck className="h-8 w-8 text-green-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Online Students</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.online_students || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <BookOpen className="h-8 w-8 text-purple-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Exams</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.total_exams || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <TrendingUp className="h-8 w-8 text-orange-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Completed Attempts</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.completed_attempts || 0}</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Exams List */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Your Exams</h2>
              </div>
              <div className="p-6">
                {exams.length === 0 ? (
                  <div className="text-center py-8">
                    <BookOpen className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">No exams created yet</p>
                    <button
                      onClick={handleCreateExam}
                      className="mt-4 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
                    >
                      Create Your First Exam
                    </button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {exams.map((exam) => (
                      <div key={exam.id} className="border border-gray-200 rounded-lg p-4">
                        <div className="flex justify-between items-start">
                          <div>
                            <h3 className="font-semibold text-gray-900">{exam.title}</h3>
                            <p className="text-gray-600 text-sm mt-1">{exam.description}</p>
                            <div className="flex items-center mt-2 text-sm text-gray-500">
                              <Clock className="h-4 w-4 mr-1" />
                              {exam.time_limit} minutes
                              <span className="mx-2">•</span>
                              <Award className="h-4 w-4 mr-1" />
                              {exam.questions_count} questions
                              <span className="mx-2">•</span>
                              {exam.attempts_count} attempts
                            </div>
                          </div>
                          <div className="flex space-x-2">
                            <button
                              onClick={() => handleAssignExam(exam)}
                              className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700"
                            >
                              Assign
                            </button>
                            <button
                              onClick={() => handleViewStats(exam)}
                              className="bg-gray-600 text-white px-3 py-1 rounded text-sm hover:bg-gray-700 flex items-center"
                            >
                              <Eye className="h-3 w-3 mr-1" />
                              Stats
                            </button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Online Students */}
          <div>
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Online Students</h2>
              </div>
              <div className="p-6">
                {onlineStudents.length === 0 ? (
                  <p className="text-gray-600 text-center py-4">No students online</p>
                ) : (
                  <div className="space-y-3">
                    {onlineStudents.map((student) => (
                      <div key={student.id} className="flex items-center">
                        <div className="w-2 h-2 bg-green-500 rounded-full mr-3"></div>
                        <div>
                          <p className="font-medium text-gray-900">{student.username}</p>
                          <p className="text-sm text-gray-600">{student.email}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Charts */}
        {charts && Object.keys(charts).length > 0 && (
          <div className="mt-8 grid grid-cols-1 lg:grid-cols-2 gap-8">
            {charts.student_participation && (
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Student Participation</h3>
                <img 
                  src={`data:image/png;base64,${charts.student_participation}`} 
                  alt="Student Participation Chart"
                  className="w-full"
                />
              </div>
            )}
            
            {charts.score_distribution && (
              <div className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Score Distribution</h3>
                <img 
                  src={`data:image/png;base64,${charts.score_distribution}`} 
                  alt="Score Distribution Chart"
                  className="w-full"
                />
              </div>
            )}
          </div>
        )}
      </div>

      {/* Modals */}
      {showCreateModal && (
        <CreateExamModal
          onClose={() => setShowCreateModal(false)}
          onExamCreated={onExamCreated}
        />
      )}

      {showAssignModal && selectedExam && (
        <AssignExamModal
          exam={selectedExam}
          students={onlineStudents}
          onClose={() => setShowAssignModal(false)}
          onExamAssigned={onExamAssigned}
        />
      )}

      {showStatsModal && selectedExam && (
        <ExamStatsModal
          exam={selectedExam}
          onClose={() => setShowStatsModal(false)}
        />
      )}
    </div>
  );
};

export default AdminDashboard;