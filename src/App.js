import React, { useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/SimpleAuthContext';
import { ExamProvider } from './contexts/ExamContext';
import LandingPage from './components/LandingPage';
import Login from './components/Login';
import Register from './components/Register';
import Dashboard from './components/Dashboard';
import ExamTaking from './components/ExamTaking';
import ExamResults from './components/ExamResults';
import QuestionGenerator from './components/QuestionGenerator';
import AnswerVerification from './components/AnswerVerification';
import { initializeSampleData } from './utils/sampleData';
import './App.css';

// Protected Route Component
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }
  
  return isAuthenticated ? children : <Navigate to="/login" />;
};

// Public Route Component (redirect to dashboard if authenticated)
const PublicRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-blue-600"></div>
      </div>
    );
  }
  
  return isAuthenticated ? <Navigate to="/dashboard" /> : children;
};

function AppRoutes() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/" element={<PublicRoute><LandingPage /></PublicRoute>} />
      <Route path="/login" element={<PublicRoute><Login /></PublicRoute>} />
      <Route path="/register" element={<PublicRoute><Register /></PublicRoute>} />
      
      {/* Protected Routes */}
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/exam/:examId" element={<ProtectedRoute><ExamTaking /></ProtectedRoute>} />
      <Route path="/results/:attemptId" element={<ProtectedRoute><ExamResults /></ProtectedRoute>} />
      
      {/* Legacy Routes (keep for backward compatibility) */}
      <Route path="/generate" element={<ProtectedRoute><QuestionGenerator /></ProtectedRoute>} />
      <Route path="/verify" element={<ProtectedRoute><AnswerVerification /></ProtectedRoute>} />
      
      {/* Catch all route */}
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

function App() {
  useEffect(() => {
    // Initialize sample data on app start
    initializeSampleData();
  }, []);

  return (
    <AuthProvider>
      <ExamProvider>
        <Router>
          <div className="App">
            <AppRoutes />
          </div>
        </Router>
      </ExamProvider>
    </AuthProvider>
  );
}

export default App;