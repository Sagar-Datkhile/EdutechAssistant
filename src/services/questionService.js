import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

export const generateQuestions = async (formData, pdfFile) => {
  try {
    // Create FormData for file upload
    const formDataToSend = new FormData();
    formDataToSend.append('title', formData.title);
    formDataToSend.append('description', formData.description);
    formDataToSend.append('pdf', pdfFile);

    // Send request to backend API
    const response = await axios.post(
      `${API_BASE_URL}/api/generate-questions`,
      formDataToSend,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        timeout: 60000, // 60 second timeout for processing
      }
    );

    if (response.data.success) {
      return response.data.questions;
    } else {
      throw new Error('Failed to generate questions');
    }
  } catch (error) {
    console.error('Error in question generation:', error);
    
    // Fallback to mock questions if API fails
    if (error.code === 'ECONNREFUSED' || error.response?.status >= 500) {
      console.log('API unavailable, using fallback questions');
      return generateMockQuestions(formData);
    }
    
    throw error;
  }
};

// Removed unused functions - all logic is now handled by the backend

const generateMockQuestions = (formData) => {
  // Mock questions based on the title and description
  const baseQuestions = [
    `What are the main concepts discussed in "${formData.title}"?`,
    `Explain the key principles outlined in the document.`,
    `Compare and contrast the different approaches mentioned in the text.`,
    `What are the practical applications of the concepts discussed?`,
    `Analyze the significance of the main topics covered.`,
    `Describe the methodology or framework presented in the document.`,
    `What are the advantages and disadvantages of the approaches discussed?`,
    `How do the concepts relate to real-world scenarios?`,
    `What conclusions can be drawn from the information presented?`,
    `Critically evaluate the arguments made in the document.`
  ];

  // Customize questions based on the description
  if (formData.description.toLowerCase().includes('math')) {
    return [
      'Solve the following equation and show your work.',
      'Prove the given theorem using mathematical induction.',
      'Calculate the derivative of the given function.',
      'Find the area under the curve for the specified interval.',
      'Determine the limit of the function as x approaches infinity.',
      'Solve the system of linear equations.',
      'Graph the function and identify its key features.',
      'Apply the fundamental theorem of calculus to solve the problem.',
      'Find the maximum and minimum values of the function.',
      'Verify the solution using an alternative method.'
    ];
  }

  if (formData.description.toLowerCase().includes('science')) {
    return [
      'Explain the scientific method and its importance.',
      'Describe the structure and function of the given system.',
      'What are the chemical reactions involved in this process?',
      'Analyze the experimental data and draw conclusions.',
      'Compare the properties of different materials discussed.',
      'Explain the cause and effect relationship in the phenomenon.',
      'Design an experiment to test the given hypothesis.',
      'What are the environmental implications of this process?',
      'Describe the molecular mechanisms involved.',
      'Evaluate the accuracy and reliability of the research findings.'
    ];
  }

  return baseQuestions;
};

// Additional utility functions for RAG implementation
export const createEmbeddings = async (text) => {
  // In a real implementation, you would use embedding models
  // to create vector representations of the text for RAG
  return null;
};

export const retrieveRelevantContext = async (query, embeddings) => {
  // In a real implementation, you would use vector similarity search
  // to find the most relevant context for the query
  return null;
};