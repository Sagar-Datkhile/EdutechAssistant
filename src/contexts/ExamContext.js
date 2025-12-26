import React, { createContext, useContext, useState, useEffect } from 'react';
import { useAuth } from './SimpleAuthContext';

const ExamContext = createContext();

export const useExam = () => {
  const context = useContext(ExamContext);
  if (!context) {
    throw new Error('useExam must be used within an ExamProvider');
  }
  return context;
};

// Mock exam data management
const getExams = () => {
  const exams = localStorage.getItem('exam_data');
  return exams ? JSON.parse(exams) : [];
};

const saveExams = (exams) => {
  localStorage.setItem('exam_data', JSON.stringify(exams));
};

const getAttempts = () => {
  const attempts = localStorage.getItem('exam_attempts');
  return attempts ? JSON.parse(attempts) : [];
};

const saveAttempts = (attempts) => {
  localStorage.setItem('exam_attempts', JSON.stringify(attempts));
};

const getAssignments = () => {
  const assignments = localStorage.getItem('exam_assignments');
  return assignments ? JSON.parse(assignments) : [];
};

const saveAssignments = (assignments) => {
  localStorage.setItem('exam_assignments', JSON.stringify(assignments));
};

export const ExamProvider = ({ children }) => {
  const { user } = useAuth();
  const [exams, setExams] = useState([]);
  const [attempts, setAttempts] = useState([]);
  const [assignments, setAssignments] = useState([]);

  useEffect(() => {
    // Load data from localStorage
    setExams(getExams());
    setAttempts(getAttempts());
    setAssignments(getAssignments());
  }, []);

  const createExam = async (examData) => {
    try {
      const newExam = {
        id: Date.now(),
        title: examData.title,
        description: examData.description,
        timeLimit: examData.time_limit || 60,
        questions: examData.questions.map((q, index) => ({
          id: Date.now() + index,
          question: q.question_text || q.question,
          type: q.question_type || q.type || 'multiple_choice',
          correct_answer: q.correct_answer,
          options: q.options || [],
          points: q.points || 1,
          orderIndex: index
        })),
        createdBy: user.id,
        createdAt: new Date().toISOString(),
        isActive: true
      };

      const updatedExams = [...exams, newExam];
      setExams(updatedExams);
      saveExams(updatedExams);

      return { success: true, exam: newExam };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const assignExam = async (examId, studentIds) => {
    try {
      const newAssignments = studentIds.map(studentId => ({
        id: Date.now() + Math.random(),
        examId,
        studentId,
        assignedAt: new Date().toISOString(),
        isCompleted: false
      }));

      const updatedAssignments = [...assignments, ...newAssignments];
      setAssignments(updatedAssignments);
      saveAssignments(updatedAssignments);

      return { success: true, assignments: newAssignments.length };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const getMyExams = () => {
    if (user.role === 'admin') {
      return exams.filter(exam => exam.createdBy === user.id);
    } else {
      // Get assigned exams for students
      const myAssignments = assignments.filter(a => a.studentId === user.id);
      return myAssignments.map(assignment => {
        const exam = exams.find(e => e.id === assignment.examId);
        return exam ? { ...exam, assignmentId: assignment.id } : null;
      }).filter(Boolean);
    }
  };

  const startExam = async (examId) => {
    try {
      const exam = exams.find(e => e.id === examId);
      if (!exam) {
        return { success: false, error: 'Exam not found' };
      }

      // Check if already attempted
      const existingAttempt = attempts.find(a => 
        a.examId === examId && a.studentId === user.id
      );

      if (existingAttempt) {
        return { success: false, error: 'Exam already attempted' };
      }

      const newAttempt = {
        id: Date.now(),
        examId,
        studentId: user.id,
        startedAt: new Date().toISOString(),
        completedAt: null,
        totalScore: 0,
        maxScore: exam.questions.reduce((sum, q) => sum + q.points, 0),
        isCompleted: false,
        answers: []
      };

      const updatedAttempts = [...attempts, newAttempt];
      setAttempts(updatedAttempts);
      saveAttempts(updatedAttempts);

      return { success: true, attempt: newAttempt };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const submitAnswer = async (attemptId, questionId, answerText) => {
    try {
      const attemptIndex = attempts.findIndex(a => a.id === attemptId);
      if (attemptIndex === -1) {
        return { success: false, error: 'Attempt not found' };
      }

      const attempt = attempts[attemptIndex];
      const exam = exams.find(e => e.id === attempt.examId);
      const question = exam.questions.find(q => q.id === questionId);

      if (!question) {
        return { success: false, error: 'Question not found' };
      }

      // Simple scoring: check if answer contains key words from correct answer
      const correctWords = question.correctAnswer.toLowerCase().split(' ');
      const answerWords = answerText.toLowerCase().split(' ');
      const matchingWords = correctWords.filter(word => 
        answerWords.some(answerWord => answerWord.includes(word) || word.includes(answerWord))
      );
      
      const score = Math.min(
        question.points,
        Math.round((matchingWords.length / correctWords.length) * question.points)
      );

      const newAnswer = {
        id: Date.now(),
        questionId,
        answerText,
        score,
        isVerified: true,
        verificationFeedback: score === question.points 
          ? 'Excellent answer!' 
          : score > 0 
          ? 'Good answer, covers main points.' 
          : 'Answer needs improvement.',
        submittedAt: new Date().toISOString()
      };

      // Update attempt with new answer
      const updatedAttempt = {
        ...attempt,
        answers: [...attempt.answers.filter(a => a.questionId !== questionId), newAnswer]
      };

      const updatedAttempts = [...attempts];
      updatedAttempts[attemptIndex] = updatedAttempt;
      setAttempts(updatedAttempts);
      saveAttempts(updatedAttempts);

      return { 
        success: true, 
        answer: newAnswer,
        verification: {
          score,
          feedback: newAnswer.verificationFeedback
        }
      };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const completeExam = async (attemptId) => {
    try {
      const attemptIndex = attempts.findIndex(a => a.id === attemptId);
      if (attemptIndex === -1) {
        return { success: false, error: 'Attempt not found' };
      }

      const attempt = attempts[attemptIndex];
      const totalScore = attempt.answers.reduce((sum, answer) => sum + answer.score, 0);

      const updatedAttempt = {
        ...attempt,
        totalScore,
        completedAt: new Date().toISOString(),
        isCompleted: true
      };

      const updatedAttempts = [...attempts];
      updatedAttempts[attemptIndex] = updatedAttempt;
      setAttempts(updatedAttempts);
      saveAttempts(updatedAttempts);

      return { success: true, attempt: updatedAttempt };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const submitAttempt = (attemptData) => {
    try {
      const updatedAttempts = [...attempts, attemptData];
      setAttempts(updatedAttempts);
      saveAttempts(updatedAttempts);
      return { success: true, attempt: attemptData };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const getAttemptResults = (attemptId) => {
    const attempt = attempts.find(a => a.id === attemptId);
    if (!attempt) return null;

    const exam = exams.find(e => e.id === attempt.examId);
    const answersWithQuestions = attempt.answers.map(answer => ({
      ...answer,
      question: exam.questions.find(q => q.id === answer.questionId)
    }));

    return {
      attempt: {
        ...attempt,
        percentage: attempt.maxScore > 0 ? (attempt.totalScore / attempt.maxScore * 100) : 0
      },
      answers: answersWithQuestions
    };
  };

  const value = {
    exams,
    attempts,
    assignments,
    createExam,
    assignExam,
    getMyExams,
    startExam,
    submitAnswer,
    submitAttempt,
    completeExam,
    getAttemptResults
  };

  return (
    <ExamContext.Provider value={value}>
      {children}
    </ExamContext.Provider>
  );
};