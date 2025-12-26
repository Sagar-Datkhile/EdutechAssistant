import React, { useState, useEffect, useCallback } from 'react';
import { useAuth } from '../contexts/SimpleAuthContext';
import { useExam } from '../contexts/ExamContext';
import { Clock, Send, AlertCircle, ArrowLeft, ArrowRight } from 'lucide-react';

const SimpleExamTaking = ({ exam, onComplete, onCancel }) => {
  const { user } = useAuth();
  const { submitAttempt } = useExam();
  
  const [answers, setAnswers] = useState({});
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [timeLeft, setTimeLeft] = useState(exam?.timeLimit * 60 || 3600); // Convert minutes to seconds
  const [submitting, setSubmitting] = useState(false);
  const [showConfirmSubmit, setShowConfirmSubmit] = useState(false);
  const [startTime] = useState(new Date());

  const handleAnswerChange = (questionId, answer) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: answer
    }));
  };

  const checkAnswer = (question, userAnswer) => {
    if (!userAnswer) return false;
    
    switch (question.type) {
      case 'multiple_choice':
        return userAnswer === question.correct_answer;
      case 'true_false':
        return userAnswer.toLowerCase() === question.correct_answer.toLowerCase();
      case 'short_answer':
        // Simple text comparison (case-insensitive)
        return userAnswer.toLowerCase().trim() === question.correct_answer.toLowerCase().trim();
      default:
        return false;
    }
  };

  const handleSubmitExam = useCallback(async (isAutoSubmit = false) => {
    if (submitting) return;
    
    setSubmitting(true);
    
    try {
      // Calculate score
      let totalScore = 0;
      let maxScore = 0;
      const questionResults = [];

      exam.questions.forEach(question => {
        const userAnswer = answers[question.id];
        const isCorrect = checkAnswer(question, userAnswer);
        const points = question.points || 1;
        
        maxScore += points;
        if (isCorrect) {
          totalScore += points;
        }

        questionResults.push({
          questionId: question.id,
          question: question.question,
          userAnswer: userAnswer || 'No answer',
          correctAnswer: question.correct_answer,
          isCorrect,
          points: isCorrect ? points : 0,
          maxPoints: points
        });
      });

      // Create attempt record
      const attempt = {
        id: Date.now().toString(),
        examId: exam.id,
        studentId: user.id,
        startedAt: startTime.toISOString(),
        completedAt: new Date().toISOString(),
        answers: questionResults,
        totalScore,
        maxScore,
        percentage: (totalScore / maxScore) * 100,
        timeSpent: (exam.timeLimit * 60) - timeLeft,
        isCompleted: true,
        isAutoSubmitted: isAutoSubmit
      };

      // Submit attempt
      submitAttempt(attempt);
      
      // Call completion handler
      if (onComplete) {
        onComplete(attempt);
      }
      
    } catch (error) {
      console.error('Error submitting exam:', error);
      alert('Error submitting exam. Please try again.');
      setSubmitting(false);
    }
  }, [submitting, exam, answers, user.id, startTime, timeLeft, submitAttempt, onComplete]);

  const handleAutoSubmit = useCallback(() => {
    if (!submitting) {
      handleSubmitExam(true);
    }
  }, [submitting, handleSubmitExam]);

  // Timer effect
  useEffect(() => {
    if (timeLeft <= 0) {
      handleAutoSubmit();
      return;
    }

    const timer = setInterval(() => {
      setTimeLeft(prev => {
        if (prev <= 1) {
          handleAutoSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [timeLeft, handleAutoSubmit]);

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = seconds % 60;
    
    if (hours > 0) {
      return `${hours}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${minutes}:${secs.toString().padStart(2, '0')}`;
  };

  const getAnsweredCount = () => {
    return Object.keys(answers).length;
  };

  const isLastQuestion = currentQuestion === exam.questions.length - 1;
  const isFirstQuestion = currentQuestion === 0;
  const currentQ = exam.questions[currentQuestion];

  if (!exam || !exam.questions || exam.questions.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="h-12 w-12 text-red-500 mx-auto mb-4" />
          <h2 className="text-xl font-semibold text-gray-900 mb-2">Exam Not Found</h2>
          <p className="text-gray-600 mb-4">The exam you're trying to access doesn't exist or has no questions.</p>
          <button
            onClick={onCancel}
            className="bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div>
              <h1 className="text-xl font-bold text-gray-900">{exam.title}</h1>
              <p className="text-sm text-gray-600">
                Question {currentQuestion + 1} of {exam.questions.length} • 
                Answered: {getAnsweredCount()}/{exam.questions.length}
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <div className={`flex items-center px-3 py-2 rounded-lg ${
                timeLeft < 300 ? 'bg-red-100 text-red-800' : 'bg-blue-100 text-blue-800'
              }`}>
                <Clock className="h-4 w-4 mr-2" />
                <span className="font-mono font-semibold">{formatTime(timeLeft)}</span>
              </div>
              <button
                onClick={onCancel}
                className="text-gray-600 hover:text-gray-900"
              >
                Exit
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-lg p-8">
          {/* Question */}
          <div className="mb-8">
            <div className="flex items-start justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-900">
                Question {currentQuestion + 1}
              </h2>
              <span className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm">
                {currentQ.points || 1} {(currentQ.points || 1) === 1 ? 'point' : 'points'}
              </span>
            </div>
            <p className="text-gray-800 text-lg leading-relaxed mb-6">
              {currentQ.question}
            </p>

            {/* Answer Options */}
            <div className="space-y-3">
              {currentQ.type === 'multiple_choice' && (
                <div className="space-y-3">
                  {currentQ.options.map((option, index) => {
                    const optionLetter = String.fromCharCode(65 + index); // A, B, C, D
                    const isSelected = answers[currentQ.id] === optionLetter;
                    
                    return (
                      <label
                        key={index}
                        className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-colors ${
                          isSelected 
                            ? 'border-blue-500 bg-blue-50' 
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <input
                          type="radio"
                          name={`question-${currentQ.id}`}
                          value={optionLetter}
                          checked={isSelected}
                          onChange={(e) => handleAnswerChange(currentQ.id, e.target.value)}
                          className="sr-only"
                        />
                        <div className={`w-6 h-6 rounded-full border-2 mr-3 flex items-center justify-center ${
                          isSelected ? 'border-blue-500 bg-blue-500' : 'border-gray-300'
                        }`}>
                          {isSelected && <div className="w-2 h-2 bg-white rounded-full" />}
                        </div>
                        <span className="font-medium text-gray-700 mr-3">{optionLetter}.</span>
                        <span className="text-gray-800">{option}</span>
                      </label>
                    );
                  })}
                </div>
              )}

              {currentQ.type === 'true_false' && (
                <div className="space-y-3">
                  {['True', 'False'].map((option) => {
                    const isSelected = answers[currentQ.id] === option;
                    
                    return (
                      <label
                        key={option}
                        className={`flex items-center p-4 border-2 rounded-lg cursor-pointer transition-colors ${
                          isSelected 
                            ? 'border-blue-500 bg-blue-50' 
                            : 'border-gray-200 hover:border-gray-300'
                        }`}
                      >
                        <input
                          type="radio"
                          name={`question-${currentQ.id}`}
                          value={option}
                          checked={isSelected}
                          onChange={(e) => handleAnswerChange(currentQ.id, e.target.value)}
                          className="sr-only"
                        />
                        <div className={`w-6 h-6 rounded-full border-2 mr-3 flex items-center justify-center ${
                          isSelected ? 'border-blue-500 bg-blue-500' : 'border-gray-300'
                        }`}>
                          {isSelected && <div className="w-2 h-2 bg-white rounded-full" />}
                        </div>
                        <span className="text-gray-800 font-medium">{option}</span>
                      </label>
                    );
                  })}
                </div>
              )}

              {currentQ.type === 'short_answer' && (
                <div>
                  <textarea
                    value={answers[currentQ.id] || ''}
                    onChange={(e) => handleAnswerChange(currentQ.id, e.target.value)}
                    placeholder="Enter your answer here..."
                    rows={4}
                    className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              )}
            </div>
          </div>

          {/* Navigation */}
          <div className="flex justify-between items-center pt-6 border-t">
            <button
              onClick={() => setCurrentQuestion(prev => Math.max(0, prev - 1))}
              disabled={isFirstQuestion}
              className="flex items-center px-4 py-2 text-gray-600 hover:text-gray-900 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ArrowLeft className="h-4 w-4 mr-2" />
              Previous
            </button>

            <div className="flex space-x-3">
              {!isLastQuestion ? (
                <button
                  onClick={() => setCurrentQuestion(prev => Math.min(exam.questions.length - 1, prev + 1))}
                  className="flex items-center px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Next
                  <ArrowRight className="h-4 w-4 ml-2" />
                </button>
              ) : (
                <button
                  onClick={() => setShowConfirmSubmit(true)}
                  disabled={submitting}
                  className="flex items-center px-6 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
                >
                  <Send className="h-4 w-4 mr-2" />
                  {submitting ? 'Submitting...' : 'Submit Exam'}
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Question Navigation */}
        <div className="mt-6 bg-white rounded-lg shadow p-6">
          <h3 className="text-sm font-medium text-gray-700 mb-3">Question Navigation</h3>
          <div className="grid grid-cols-10 gap-2">
            {exam.questions.map((_, index) => {
              const isAnswered = answers[exam.questions[index].id];
              const isCurrent = index === currentQuestion;
              
              return (
                <button
                  key={index}
                  onClick={() => setCurrentQuestion(index)}
                  className={`w-8 h-8 rounded text-sm font-medium transition-colors ${
                    isCurrent
                      ? 'bg-blue-600 text-white'
                      : isAnswered
                      ? 'bg-green-100 text-green-800 hover:bg-green-200'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                >
                  {index + 1}
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Confirm Submit Modal */}
      {showConfirmSubmit && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Submit Exam?</h3>
            <p className="text-gray-600 mb-6">
              You have answered {getAnsweredCount()} out of {exam.questions.length} questions. 
              Are you sure you want to submit your exam? This action cannot be undone.
            </p>
            <div className="flex space-x-3">
              <button
                onClick={() => setShowConfirmSubmit(false)}
                className="flex-1 px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50"
              >
                Cancel
              </button>
              <button
                onClick={() => handleSubmitExam(false)}
                disabled={submitting}
                className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
              >
                {submitting ? 'Submitting...' : 'Submit'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default SimpleExamTaking;