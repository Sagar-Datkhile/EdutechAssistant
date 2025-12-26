import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle, Loader } from 'lucide-react';

const AnswerVerification = () => {
  const navigate = useNavigate();
  const [answers, setAnswers] = useState([{ question: '', answer: '' }]);
  const [context, setContext] = useState('');
  const [isVerifying, setIsVerifying] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState('');

  const addAnswer = () => {
    setAnswers([...answers, { question: '', answer: '' }]);
  };

  const removeAnswer = (index) => {
    if (answers.length > 1) {
      setAnswers(answers.filter((_, i) => i !== index));
    }
  };

  const updateAnswer = (index, field, value) => {
    const newAnswers = [...answers];
    newAnswers[index][field] = value;
    setAnswers(newAnswers);
  };

  const verifyAnswers = async () => {
    const validAnswers = answers.filter(a => a.question.trim() && a.answer.trim());
    
    if (validAnswers.length === 0) {
      setError('Please provide at least one question and answer pair');
      return;
    }

    setIsVerifying(true);
    setError('');

    try {
      const response = await fetch(`${process.env.REACT_APP_API_URL || 'http://localhost:5000'}/api/verify-multiple-answers`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          answers: validAnswers,
          context
        }),
      });

      const data = await response.json();

      if (data.success) {
        setResults(data);
      } else {
        setError(data.error || 'Failed to verify answers');
      }
    } catch (err) {
      setError('Failed to verify answers. Please try again.');
      console.error('Error verifying answers:', err);
    } finally {
      setIsVerifying(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 8) return 'text-green-600';
    if (score >= 6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getScoreBg = (score) => {
    if (score >= 8) return 'bg-green-100';
    if (score >= 6) return 'bg-yellow-100';
    return 'bg-red-100';
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate('/')}
              className="flex items-center space-x-2 text-gray-600 hover:text-gray-900"
            >
              <ArrowLeft className="h-5 w-5" />
              <span>Back to Home</span>
            </button>
            <h1 className="text-2xl font-bold text-gray-900">Answer Verification</h1>
          </div>
        </div>
      </header>

      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {!results ? (
          <div className="bg-white rounded-lg shadow-lg p-8">
            <h2 className="text-2xl font-bold text-gray-900 mb-6">Verify Your Answers</h2>
            
            {/* Context Input */}
            <div className="mb-6">
              <label htmlFor="context" className="block text-sm font-medium text-gray-700 mb-2">
                Context (Optional)
              </label>
              <textarea
                id="context"
                value={context}
                onChange={(e) => setContext(e.target.value)}
                rows={3}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                placeholder="Provide any additional context that might help in evaluating the answers..."
              />
            </div>

            {/* Question-Answer Pairs */}
            <div className="space-y-6">
              {answers.map((answer, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4">
                  <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-semibold text-gray-900">Question {index + 1}</h3>
                    {answers.length > 1 && (
                      <button
                        onClick={() => removeAnswer(index)}
                        className="text-red-600 hover:text-red-800"
                      >
                        Remove
                      </button>
                    )}
                  </div>

                  <div className="space-y-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Question *
                      </label>
                      <textarea
                        value={answer.question}
                        onChange={(e) => updateAnswer(index, 'question', e.target.value)}
                        rows={2}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        placeholder="Enter the question..."
                        required
                      />
                    </div>

                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Your Answer *
                      </label>
                      <textarea
                        value={answer.answer}
                        onChange={(e) => updateAnswer(index, 'answer', e.target.value)}
                        rows={4}
                        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        placeholder="Enter your answer..."
                        required
                      />
                    </div>
                  </div>
                </div>
              ))}
            </div>

            {/* Add Answer Button */}
            <button
              onClick={addAnswer}
              className="mt-4 bg-gray-600 text-white px-4 py-2 rounded-lg hover:bg-gray-700"
            >
              Add Another Question
            </button>

            {error && (
              <div className="mt-6 bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-red-600">{error}</p>
              </div>
            )}

            {/* Verify Button */}
            <button
              onClick={verifyAnswers}
              disabled={isVerifying}
              className="mt-6 w-full bg-blue-600 text-white py-3 px-6 rounded-lg font-semibold hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center space-x-2"
            >
              {isVerifying ? (
                <>
                  <Loader className="h-5 w-5 animate-spin" />
                  <span>Verifying Answers...</span>
                </>
              ) : (
                <>
                  <CheckCircle className="h-5 w-5" />
                  <span>Verify Answers</span>
                </>
              )}
            </button>
          </div>
        ) : (
          /* Results Section */
          <div className="bg-white rounded-lg shadow-lg p-8">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Verification Results</h2>
              <button
                onClick={() => {
                  setResults(null);
                  setAnswers([{ question: '', answer: '' }]);
                  setContext('');
                }}
                className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700"
              >
                Verify New Answers
              </button>
            </div>

            {/* Summary */}
            <div className="mb-8 p-6 bg-gray-50 rounded-lg">
              <h3 className="text-lg font-semibold text-gray-900 mb-4">Overall Performance</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">{results.summary.total_questions}</div>
                  <div className="text-sm text-gray-600">Questions</div>
                </div>
                <div className="text-center">
                  <div className={`text-2xl font-bold ${getScoreColor(results.summary.average_score)}`}>
                    {results.summary.average_score}/10
                  </div>
                  <div className="text-sm text-gray-600">Average Score</div>
                </div>
                <div className="text-center">
                  <div className={`text-2xl font-bold ${getScoreColor(results.summary.average_score)}`}>
                    {results.summary.percentage}%
                  </div>
                  <div className="text-sm text-gray-600">Percentage</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-gray-900">{results.summary.total_score}</div>
                  <div className="text-sm text-gray-600">Total Points</div>
                </div>
              </div>
            </div>

            {/* Individual Results */}
            <div className="space-y-6">
              {results.results.map((result, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-6">
                  <div className="flex justify-between items-start mb-4">
                    <h4 className="text-lg font-semibold text-gray-900">Question {index + 1}</h4>
                    <div className={`px-3 py-1 rounded-full text-sm font-medium ${getScoreBg(result.verification.score)} ${getScoreColor(result.verification.score)}`}>
                      {result.verification.score}/10
                    </div>
                  </div>

                  <div className="space-y-4">
                    <div>
                      <h5 className="font-medium text-gray-700 mb-2">Question:</h5>
                      <p className="text-gray-900 bg-gray-50 p-3 rounded">{result.question}</p>
                    </div>

                    <div>
                      <h5 className="font-medium text-gray-700 mb-2">Your Answer:</h5>
                      <p className="text-gray-900 bg-gray-50 p-3 rounded">{result.answer}</p>
                    </div>

                    <div>
                      <h5 className="font-medium text-gray-700 mb-2">Feedback:</h5>
                      <p className="text-gray-900">{result.verification.feedback}</p>
                    </div>

                    <div>
                      <h5 className="font-medium text-gray-700 mb-2">Suggestions:</h5>
                      <p className="text-gray-600">{result.verification.suggestions}</p>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default AnswerVerification;