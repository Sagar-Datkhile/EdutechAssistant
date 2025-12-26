import React, { useState } from 'react';
import { useAuth } from '../contexts/SimpleAuthContext';
import { useExam } from '../contexts/ExamContext';
import { 
  BookOpen, 
  Clock, 
  Award,
  Play,
  CheckCircle
} from 'lucide-react';
import SimpleExamTaking from './SimpleExamTaking';

const StudentDashboard = () => {
  const { user, logout } = useAuth();
  const { getMyExams, attempts } = useExam();
  const [selectedExam, setSelectedExam] = useState(null);
  const [showExamTaking, setShowExamTaking] = useState(false);

  const assignedExams = getMyExams();
  const myAttempts = attempts.filter(a => a.studentId === user.id);
  const completedAttempts = myAttempts.filter(a => a.isCompleted);
  
  // Calculate stats
  const stats = {
    total_assigned: assignedExams.length,
    completed_exams: completedAttempts.length,
    pending_exams: assignedExams.length - completedAttempts.length,
    average_percentage: completedAttempts.length > 0 
      ? completedAttempts.reduce((sum, a) => sum + (a.totalScore / a.maxScore * 100), 0) / completedAttempts.length
      : 0
  };

  // Get pending exams (not yet attempted)
  const pending_exams = assignedExams.filter(exam => 
    !myAttempts.some(attempt => attempt.examId === exam.id)
  ).map(exam => ({
    exam_id: exam.id,
    title: exam.title,
    description: exam.description,
    time_limit: exam.timeLimit,
    assigned_at: new Date().toISOString() // Mock assignment date
  }));

  // Get recent results
  const recent_results = completedAttempts
    .sort((a, b) => new Date(b.completedAt) - new Date(a.completedAt))
    .slice(0, 5)
    .map(attempt => {
      const exam = assignedExams.find(e => e.id === attempt.examId);
      return {
        exam_title: exam?.title || 'Unknown Exam',
        score: attempt.totalScore,
        max_score: attempt.maxScore,
        percentage: (attempt.totalScore / attempt.maxScore * 100),
        completed_at: attempt.completedAt
      };
    });

  const handleStartExam = (pendingExam) => {
    // Find the original exam from assignedExams
    const originalExam = assignedExams.find(e => e.id === pendingExam.exam_id);
    setSelectedExam(originalExam);
    setShowExamTaking(true);
  };

  const handleExamCompleted = () => {
    setShowExamTaking(false);
    setSelectedExam(null);
  };

  if (showExamTaking && selectedExam) {
    return (
      <SimpleExamTaking 
        exam={selectedExam} 
        onComplete={handleExamCompleted}
        onCancel={() => setShowExamTaking(false)}
      />
    );
  }



  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Student Dashboard</h1>
              <p className="text-gray-600">Welcome back, {user.username}</p>
            </div>
            <button
              onClick={logout}
              className="text-gray-600 hover:text-gray-900"
            >
              Logout
            </button>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <BookOpen className="h-8 w-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Assigned</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.total_assigned || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <CheckCircle className="h-8 w-8 text-green-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Completed</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.completed_exams || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <Clock className="h-8 w-8 text-orange-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Pending</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.pending_exams || 0}</p>
              </div>
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg shadow">
            <div className="flex items-center">
              <Award className="h-8 w-8 text-purple-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Average Score</p>
                <p className="text-2xl font-bold text-gray-900">{stats?.average_percentage?.toFixed(1) || 0}%</p>
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Pending Exams */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Pending Exams</h2>
              </div>
              <div className="p-6">
                {!pending_exams || pending_exams.length === 0 ? (
                  <div className="text-center py-8">
                    <CheckCircle className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                    <p className="text-gray-600">No pending exams</p>
                    <p className="text-sm text-gray-500 mt-2">All caught up! Check back later for new assignments.</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {pending_exams.map((exam) => (
                      <div key={exam.exam_id} className="border border-gray-200 rounded-lg p-4">
                        <div className="flex justify-between items-start">
                          <div>
                            <h3 className="font-semibold text-gray-900">{exam.title}</h3>
                            <p className="text-gray-600 text-sm mt-1">{exam.description}</p>
                            <div className="flex items-center mt-2 text-sm text-gray-500">
                              <Clock className="h-4 w-4 mr-1" />
                              {exam.time_limit} minutes
                              <span className="mx-2">•</span>
                              Assigned: {new Date(exam.assigned_at).toLocaleDateString()}
                            </div>
                          </div>
                          <button
                            onClick={() => handleStartExam(exam)}
                            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 flex items-center"
                          >
                            <Play className="h-4 w-4 mr-2" />
                            Start Exam
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* Recent Results */}
          <div>
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-semibold text-gray-900">Recent Results</h2>
              </div>
              <div className="p-6">
                {!recent_results || recent_results.length === 0 ? (
                  <p className="text-gray-600 text-center py-4">No completed exams yet</p>
                ) : (
                  <div className="space-y-3">
                    {recent_results.map((result, index) => (
                      <div key={index} className="border-b border-gray-100 pb-3 last:border-b-0">
                        <div className="flex justify-between items-start">
                          <div>
                            <p className="font-medium text-gray-900 text-sm">{result.exam_title}</p>
                            <p className="text-xs text-gray-600">
                              {new Date(result.completed_at).toLocaleDateString()}
                            </p>
                          </div>
                          <div className="text-right">
                            <p className="font-bold text-sm text-gray-900">
                              {result.score}/{result.max_score}
                            </p>
                            <p className={`text-xs ${
                              result.percentage >= 80 ? 'text-green-600' :
                              result.percentage >= 60 ? 'text-yellow-600' : 'text-red-600'
                            }`}>
                              {result.percentage.toFixed(1)}%
                            </p>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Performance Summary */}
        {recent_results.length > 0 && (
          <div className="mt-8">
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Performance Summary</h3>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <p className="text-2xl font-bold text-blue-600">{stats.average_percentage.toFixed(1)}%</p>
                  <p className="text-sm text-blue-800">Average Score</p>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <p className="text-2xl font-bold text-green-600">{stats.completed_exams}</p>
                  <p className="text-sm text-green-800">Completed Exams</p>
                </div>
                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <p className="text-2xl font-bold text-orange-600">{stats.pending_exams}</p>
                  <p className="text-sm text-orange-800">Pending Exams</p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default StudentDashboard;