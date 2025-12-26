import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { answerAPI } from '../services/api';
import { Award, Clock, CheckCircle, XCircle, ArrowLeft } from 'lucide-react';

const ExamResults = () => {
  const { attemptId } = useParams();
  const navigate = useNavigate();
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    const loadResults = async () => {
      try {
        const response = await answerAPI.getAttemptResults(attemptId);
        setResults(response.data);
      } catch (error) {
        setError('Failed to load exam results');
      } finally {
        setLoading(false);
      }
    };

    loadResults();
  }, [attemptId]);



  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <XCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Error</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          <button
            onClick={() => navigate('/dashboard')}
            className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  if (!results) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Results not found</h2>
          <p className="text-gray-600">The requested exam results could not be loaded.</p>
        </div>
      </div>
    );
  }

  const { attempt, answers, score_chart, performance_breakdown } = results;
  const percentage = attempt.percentage || 0;

  const getScoreColor = (percentage) => {
    if (percentage >= 80) return 'text-green-600';
    if (percentage >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBgColor = (percentage) => {
    if (percentage >= 80) return 'bg-green-50 border-green-200';
    if (percentage >= 60) return 'bg-yellow-50 border-yellow-200';
    return 'bg-red-50 border-red-200';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center">
              <button
                onClick={() => navigate('/dashboard')}
                className="mr-4 text-gray-600 hover:text-gray-900"
              >
                <ArrowLeft className="h-6 w-6" />
              </button>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Exam Results</h1>
                <p className="text-gray-600">Detailed performance analysis</p>
              </div>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Overall Score Card */}
        <div className={`rounded-lg border p-6 mb-8 ${getScoreBgColor(percentage)}`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center">
              <Award className={`h-12 w-12 mr-4 ${getScoreColor(percentage)}`} />
              <div>
                <h2 className="text-2xl font-bold text-gray-900">
                  {attempt.total_score} / {attempt.max_score} Points
                </h2>
                <p className={`text-xl font-semibold ${getScoreColor(percentage)}`}>
                  {percentage.toFixed(1)}%
                </p>
              </div>
            </div>
            <div className="text-right">
              <div className="flex items-center text-gray-600 mb-2">
                <Clock className="h-4 w-4 mr-2" />
                <span>Completed: {new Date(attempt.completed_at).toLocaleString()}</span>
              </div>
              <div className="text-sm text-gray-500">
                Time taken: {
                  attempt.completed_at && attempt.started_at 
                    ? Math.round((new Date(attempt.completed_at) - new Date(attempt.started_at)) / 60000) + ' minutes'
                    : 'N/A'
                }
              </div>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Question-by-Question Results */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Question Analysis</h3>
              </div>
              <div className="p-6">
                <div className="space-y-6">
                  {answers.map((answer, index) => (
                    <div key={answer.id} className="border border-gray-200 rounded-lg p-4">
                      <div className="flex justify-between items-start mb-3">
                        <h4 className="font-medium text-gray-900">
                          Question {index + 1}
                        </h4>
                        <div className="flex items-center">
                          {answer.is_verified ? (
                            <CheckCircle className="h-5 w-5 text-green-500 mr-2" />
                          ) : (
                            <XCircle className="h-5 w-5 text-red-500 mr-2" />
                          )}
                          <span className="font-semibold">
                            {answer.score} / {answer.question.points} pts
                          </span>
                        </div>
                      </div>

                      <div className="mb-3">
                        <p className="text-gray-700 text-sm mb-2">
                          <strong>Question:</strong> {answer.question.question_text}
                        </p>
                      </div>

                      <div className="mb-3">
                        <p className="text-gray-700 text-sm mb-1">
                          <strong>Your Answer:</strong>
                        </p>
                        <div className="bg-gray-50 p-3 rounded border text-sm">
                          {answer.answer_text || 'No answer provided'}
                        </div>
                      </div>

                      {answer.verification_feedback && (
                        <div className="mb-3">
                          <p className="text-gray-700 text-sm mb-1">
                            <strong>Feedback:</strong>
                          </p>
                          <div className="bg-blue-50 p-3 rounded border border-blue-200 text-sm text-blue-800">
                            {answer.verification_feedback}
                          </div>
                        </div>
                      )}

                      {/* Score Bar */}
                      <div className="mt-3">
                        <div className="flex justify-between text-xs text-gray-600 mb-1">
                          <span>Score</span>
                          <span>{((answer.score / answer.question.points) * 100).toFixed(0)}%</span>
                        </div>
                        <div className="w-full bg-gray-200 rounded-full h-2">
                          <div 
                            className={`h-2 rounded-full ${
                              (answer.score / answer.question.points) >= 0.8 ? 'bg-green-500' :
                              (answer.score / answer.question.points) >= 0.6 ? 'bg-yellow-500' : 'bg-red-500'
                            }`}
                            style={{ width: `${(answer.score / answer.question.points) * 100}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Performance Summary */}
          <div>
            <div className="bg-white rounded-lg shadow mb-6">
              <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Performance Summary</h3>
              </div>
              <div className="p-6">
                {performance_breakdown && (
                  <div className="space-y-4">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Total Questions:</span>
                      <span className="font-semibold">{performance_breakdown.total_questions}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Answered:</span>
                      <span className="font-semibold">{performance_breakdown.answered_questions}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Verified:</span>
                      <span className="font-semibold">{performance_breakdown.verified_answers}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Avg Score/Question:</span>
                      <span className="font-semibold">
                        {performance_breakdown.average_score_per_question.toFixed(1)}
                      </span>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Grade Scale */}
            <div className="bg-white rounded-lg shadow">
              <div className="px-6 py-4 border-b border-gray-200">
                <h3 className="text-lg font-semibold text-gray-900">Grade Scale</h3>
              </div>
              <div className="p-6">
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-green-600">Excellent:</span>
                    <span>80-100%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-yellow-600">Good:</span>
                    <span>60-79%</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-red-600">Needs Improvement:</span>
                    <span>0-59%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Score Chart */}
        {score_chart && (
          <div className="mt-8 bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Score Visualization</h3>
            <img 
              src={`data:image/png;base64,${score_chart}`} 
              alt="Score Chart"
              className="w-full max-w-4xl mx-auto"
            />
          </div>
        )}

        {/* Action Buttons */}
        <div className="mt-8 flex justify-center space-x-4">
          <button
            onClick={() => navigate('/dashboard')}
            className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
          >
            Back to Dashboard
          </button>
          <button
            onClick={() => window.print()}
            className="bg-gray-600 text-white px-6 py-2 rounded-lg hover:bg-gray-700"
          >
            Print Results
          </button>
        </div>
      </div>
    </div>
  );
};

export default ExamResults;