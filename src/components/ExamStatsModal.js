import React, { useState, useEffect } from 'react';
import { dashboardAPI } from '../services/api';
import { X, Users, TrendingUp, Award, Clock } from 'lucide-react';

const ExamStatsModal = ({ exam, onClose }) => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadExamStats = async () => {
      try {
        const response = await dashboardAPI.getExamStats(exam.id);
        setStats(response.data);
      } catch (error) {
        setError('Failed to load exam statistics');
      } finally {
        setLoading(false);
      }
    };

    loadExamStats();
  }, [exam.id]);



  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div className="bg-white rounded-lg max-w-4xl w-full p-6">
          <div className="flex items-center justify-center py-8">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
      <div className="bg-white rounded-lg max-w-6xl w-full max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center p-6 border-b">
          <h2 className="text-xl font-semibold text-gray-900">Exam Statistics</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <X className="h-6 w-6" />
          </button>
        </div>

        <div className="p-6">
          {error ? (
            <div className="text-center py-8">
              <p className="text-red-600">{error}</p>
            </div>
          ) : stats ? (
            <>
              {/* Exam Info */}
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
                <h3 className="font-semibold text-blue-900">{stats.stats.exam_title}</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-3 text-sm">
                  <div>
                    <span className="text-blue-600">Assigned:</span>
                    <span className="ml-2 font-semibold">{stats.stats.total_assigned}</span>
                  </div>
                  <div>
                    <span className="text-blue-600">Attempted:</span>
                    <span className="ml-2 font-semibold">{stats.stats.total_attempts}</span>
                  </div>
                  <div>
                    <span className="text-blue-600">Completed:</span>
                    <span className="ml-2 font-semibold">{stats.stats.completed_attempts}</span>
                  </div>
                  <div>
                    <span className="text-blue-600">Completion Rate:</span>
                    <span className="ml-2 font-semibold">{stats.stats.completion_rate.toFixed(1)}%</span>
                  </div>
                </div>
              </div>

              {/* Stats Cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center">
                    <Users className="h-8 w-8 text-blue-600" />
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-600">Total Attempts</p>
                      <p className="text-xl font-bold text-gray-900">{stats.stats.total_attempts}</p>
                    </div>
                  </div>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center">
                    <TrendingUp className="h-8 w-8 text-green-600" />
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-600">Average Score</p>
                      <p className="text-xl font-bold text-gray-900">{stats.stats.average_score.toFixed(1)}</p>
                    </div>
                  </div>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center">
                    <Award className="h-8 w-8 text-yellow-600" />
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-600">Highest Score</p>
                      <p className="text-xl font-bold text-gray-900">{stats.stats.highest_score}</p>
                    </div>
                  </div>
                </div>

                <div className="bg-white border border-gray-200 rounded-lg p-4">
                  <div className="flex items-center">
                    <Clock className="h-8 w-8 text-red-600" />
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-600">Lowest Score</p>
                      <p className="text-xl font-bold text-gray-900">{stats.stats.lowest_score}</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* Student Results Table */}
              <div className="bg-white border border-gray-200 rounded-lg mb-6">
                <div className="px-6 py-4 border-b border-gray-200">
                  <h3 className="text-lg font-semibold text-gray-900">Student Results</h3>
                </div>
                <div className="overflow-x-auto">
                  {stats.student_results && stats.student_results.length > 0 ? (
                    <table className="min-w-full divide-y divide-gray-200">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Student
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Score
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Percentage
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Completed At
                          </th>
                          <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                            Time Taken
                          </th>
                        </tr>
                      </thead>
                      <tbody className="bg-white divide-y divide-gray-200">
                        {stats.student_results.map((result, index) => (
                          <tr key={index} className={index % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                            <td className="px-6 py-4 whitespace-nowrap">
                              <div>
                                <div className="text-sm font-medium text-gray-900">
                                  {result.student_name}
                                </div>
                                <div className="text-sm text-gray-500">
                                  {result.student_email}
                                </div>
                              </div>
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                              <div className="text-sm text-gray-900">
                                {result.score} / {result.max_score}
                              </div>
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                              <span className={`inline-flex px-2 py-1 text-xs font-semibold rounded-full ${
                                result.percentage >= 80 
                                  ? 'bg-green-100 text-green-800'
                                  : result.percentage >= 60
                                  ? 'bg-yellow-100 text-yellow-800'
                                  : 'bg-red-100 text-red-800'
                              }`}>
                                {result.percentage.toFixed(1)}%
                              </span>
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                              {new Date(result.completed_at).toLocaleString()}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                              {result.time_taken || 'N/A'}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  ) : (
                    <div className="text-center py-8">
                      <Users className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-600">No completed attempts yet</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Charts */}
              {stats.charts && (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {stats.charts.score_histogram && (
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <h4 className="text-lg font-semibold text-gray-900 mb-4">Score Distribution</h4>
                      <img 
                        src={`data:image/png;base64,${stats.charts.score_histogram}`} 
                        alt="Score Distribution"
                        className="w-full"
                      />
                    </div>
                  )}
                  
                  {stats.charts.student_performance && (
                    <div className="bg-white border border-gray-200 rounded-lg p-4">
                      <h4 className="text-lg font-semibold text-gray-900 mb-4">Student Performance Ranking</h4>
                      <img 
                        src={`data:image/png;base64,${stats.charts.student_performance}`} 
                        alt="Student Performance"
                        className="w-full"
                      />
                    </div>
                  )}
                </div>
              )}
            </>
          ) : (
            <div className="text-center py-8">
              <p className="text-gray-600">No statistics available</p>
            </div>
          )}
        </div>

        <div className="flex justify-end p-6 border-t">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default ExamStatsModal;