import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { examAPI, answerAPI } from '../services/api';
import { Clock, Send, CheckCircle, AlertCircle } from 'lucide-react';

const ExamTaking = ({ exam: propExam, onComplete, onCancel }) => {
  const { examId } = useParams();
  const navigate = useNavigate();
  
  const [exam, setExam] = useState(propExam || null);
  const [attempt, setAttempt] = useState(null);
  const [answers, setAnswers] = useState({});
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [timeLeft, setTimeLeft] = useState(0);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [verificationStatus, setVerificationStatus] = useState({});
  const [error, setError] = useState('');

  const startExam = useCallback(async (examIdToStart) => {
    try {
      const response = await examAPI.startExam(examIdToStart);
      const attemptData = response.data.attempt;
      setAttempt(attemptData);
      setTimeLeft(exam?.time_limit * 60 || 3600); // Convert minutes to seconds
      setLoading(false);
    } catch (error) {
      setError(error.response?.data?.error || 'Failed to start exam');
      setLoading(false);
    }
  }, [exam?.time_limit]);

  const loadExamAndStart = useCallback(async () => {
    try {
      const examResponse = await examAPI.getExamDetails(examId);
      const examData = examResponse.data.exam;
      setExam(examData);
      await startExam(examData.id);
    } catch (error) {
      setError('Failed to load exam');
      setLoading(false);
    }
  }, [examId, startExam]);

  const handleCompleteExam = useCallback(async () => {
    try {
      await answerAPI.completeExam(attempt.id);
      
      if (onComplete) {
        onComplete();
      } else {
        navigate(`/results/${attempt.id}`);
      }
    } catch (error) {
      setError('Failed to complete exam');
    }
  }, [attempt?.id, onComplete, navigate]);

  useEffect(() => {
    if (propExam) {
      startExam(propExam.exam_id);
    } else if (examId) {
      loadExamAndStart();
    }
  }, [examId, propExam, startExam, loadExamAndStart]);

  useEffect(() => {
    if (timeLeft > 0) {
      const timer = setTimeout(() => setTimeLeft(timeLeft - 1), 1000);
      return () => clearTimeout(timer);
    } else if (timeLeft === 0 && attempt) {
      handleCompleteExam();
    }
  }, [timeLeft, attempt, handleCompleteExam]);

  const handleAnswerChange = (questionId, value) => {
    setAnswers({
      ...answers,
      [questionId]: value
    });
  };

  const handleSubmitAnswer = async (questionId) => {
    if (!answers[questionId]?.trim()) {
      return;
    }

    setSubmitting(true);
    try {
      const response = await answerAPI.submitAnswer({
        attempt_id: attempt.id,
        question_id: questionId,
        answer_text: answers[questionId]
      });

      setVerificationStatus({
        ...verificationStatus,
        [questionId]: {
          verified: true,
          score: response.data.verification?.score || 0,
          feedback: response.data.verification?.feedback || 'Answer submitted successfully'
        }
      });

    } catch (error) {
      setVerificationStatus({
        ...verificationStatus,
        [questionId]: {
          verified: false,
          error: error.response?.data?.error || 'Failed to submit answer'
        }
      });
    } finally {
      setSubmitting(false);
    }
  };

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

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
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Error</h2>
          <p className="text-gray-600 mb-4">{error}</p>
          {onCancel && (
            <button
              onClick={onCancel}
              className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700"
            >
              Go Back
            </button>
          )}
        </div>
      </div>
    );
  }

  if (!exam || !attempt) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Exam not found</h2>
          <p className="text-gray-600">The requested exam could not be loaded.</p>
        </div>
      </div>
    );
  }

  const questions = exam.questions || [];
  const question = questions[currentQuestion];

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-xl font-bold text-gray-900">{exam.title}</h1>
              <p className="text-gray-600">Question {currentQuestion + 1} of {questions.length}</p>
            </div>
            <div className="flex items-center space-x-4">
              <div className={`flex items-center px-3 py-1 rounded-lg ${
                timeLeft < 300 ? 'bg-red-100 text-red-700' : 'bg-blue-100 text-blue-700'
              }`}>
                <Clock className="h-4 w-4 mr-2" />
                {formatTime(timeLeft)}
              </div>
              {onCancel && (
                <button
                  onClick={onCancel}
                  className="text-gray-600 hover:text-gray-900"
                >
                  Exit
                </button>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Progress Bar */}
        <div className="mb-8">
          <div className="flex justify-between text-sm text-gray-600 mb-2">
            <span>Progress</span>
            <span>{Math.round(((currentQuestion + 1) / questions.length) * 100)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}
            ></div>
          </div>
        </div>

        {/* Question */}
        {question && (
          <div className="bg-white rounded-lg shadow p-6 mb-6">
            <div className="mb-4">
              <h2 className="text-lg font-semibold text-gray-900 mb-2">
                Question {currentQuestion + 1}
              </h2>
              <p className="text-gray-700 whitespace-pre-wrap">{question.question_text}</p>
              <div className="mt-2 text-sm text-gray-500">
                Points: {question.points}
              </div>
            </div>

            {/* Answer Input */}
            <div className="mb-4">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Your Answer
              </label>
              <textarea
                value={answers[question.id] || ''}
                onChange={(e) => handleAnswerChange(question.id, e.target.value)}
                rows="6"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Type your answer here..."
                disabled={verificationStatus[question.id]?.verified}
              />
            </div>

            {/* Verification Status */}
            {verificationStatus[question.id] && (
              <div className={`mb-4 p-4 rounded-lg ${
                verificationStatus[question.id].verified 
                  ? 'bg-green-50 border border-green-200' 
                  : 'bg-red-50 border border-red-200'
              }`}>
                {verificationStatus[question.id].verified ? (
                  <div className="flex items-start">
                    <CheckCircle className="h-5 w-5 text-green-500 mr-2 mt-0.5" />
                    <div>
                      <p className="text-green-700 font-medium">Answer Verified</p>
                      <p className="text-green-600 text-sm">
                        Score: {verificationStatus[question.id].score}/{question.points}
                      </p>
                      {verificationStatus[question.id].feedback && (
                        <p className="text-green-600 text-sm mt-1">
                          {verificationStatus[question.id].feedback}
                        </p>
                      )}
                    </div>
                  </div>
                ) : (
                  <div className="flex items-start">
                    <AlertCircle className="h-5 w-5 text-red-500 mr-2 mt-0.5" />
                    <div>
                      <p className="text-red-700 font-medium">Verification Failed</p>
                      <p className="text-red-600 text-sm">
                        {verificationStatus[question.id].error}
                      </p>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* Submit Answer Button */}
            {!verificationStatus[question.id]?.verified && (
              <button
                onClick={() => handleSubmitAnswer(question.id)}
                disabled={submitting || !answers[question.id]?.trim()}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
              >
                <Send className="h-4 w-4 mr-2" />
                {submitting ? 'Verifying...' : 'Submit Answer'}
              </button>
            )}
          </div>
        )}

        {/* Navigation */}
        <div className="flex justify-between">
          <button
            onClick={() => setCurrentQuestion(Math.max(0, currentQuestion - 1))}
            disabled={currentQuestion === 0}
            className="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>

          <div className="flex space-x-3">
            {currentQuestion < questions.length - 1 ? (
              <button
                onClick={() => setCurrentQuestion(currentQuestion + 1)}
                className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
              >
                Next
              </button>
            ) : (
              <button
                onClick={handleCompleteExam}
                className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700"
              >
                Complete Exam
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ExamTaking;