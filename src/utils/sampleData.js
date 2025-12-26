// Sample exam data for testing
export const sampleExams = [
  {
    id: 1,
    title: "JavaScript Basics",
    description: "Test your knowledge of JavaScript fundamentals",
    timeLimit: 30,
    questions: [
      {
        id: 1,
        question: "What is the correct way to declare a variable in JavaScript?",
        type: "multiple_choice",
        options: [
          "var myVar = 5;",
          "variable myVar = 5;",
          "v myVar = 5;",
          "declare myVar = 5;"
        ],
        correct_answer: "A",
        points: 1
      },
      {
        id: 2,
        question: "JavaScript is a compiled language.",
        type: "true_false",
        options: ["True", "False"],
        correct_answer: "False",
        points: 1
      },
      {
        id: 3,
        question: "What does DOM stand for?",
        type: "short_answer",
        correct_answer: "Document Object Model",
        points: 2
      }
    ],
    createdBy: 1,
    createdAt: new Date().toISOString(),
    isActive: true
  },
  {
    id: 2,
    title: "Math Quiz",
    description: "Basic mathematics questions",
    timeLimit: 20,
    questions: [
      {
        id: 4,
        question: "What is 2 + 2?",
        type: "multiple_choice",
        options: ["3", "4", "5", "6"],
        correct_answer: "B",
        points: 1
      },
      {
        id: 5,
        question: "The square root of 16 is 4.",
        type: "true_false",
        options: ["True", "False"],
        correct_answer: "True",
        points: 1
      }
    ],
    createdBy: 1,
    createdAt: new Date().toISOString(),
    isActive: true
  }
];

export const initializeSampleData = () => {
  // Only add sample data if no exams exist
  const existingExams = localStorage.getItem('exam_data');
  if (!existingExams || JSON.parse(existingExams).length === 0) {
    localStorage.setItem('exam_data', JSON.stringify(sampleExams));
    
    // Add sample assignments for testing
    const sampleAssignments = [
      {
        id: 1,
        examId: 1,
        studentId: 2, // Assuming student user has id 2
        assignedAt: new Date().toISOString(),
        isCompleted: false
      },
      {
        id: 2,
        examId: 2,
        studentId: 2,
        assignedAt: new Date().toISOString(),
        isCompleted: false
      }
    ];
    
    localStorage.setItem('exam_assignments', JSON.stringify(sampleAssignments));
  }
};