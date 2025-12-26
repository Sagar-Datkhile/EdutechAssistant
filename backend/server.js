const express = require('express');
const cors = require('cors');
const multer = require('multer');
const pdfParse = require('pdf-parse');
const axios = require('axios');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

// Middleware
app.use(cors());
app.use(express.json());

// Configure multer for file uploads
const storage = multer.memoryStorage();
const upload = multer({ 
  storage: storage,
  fileFilter: (req, file, cb) => {
    if (file.mimetype === 'application/pdf') {
      cb(null, true);
    } else {
      cb(new Error('Only PDF files are allowed'), false);
    }
  },
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB limit
  }
});

// Hugging Face configuration
const HF_API_TOKEN = process.env.HUGGINGFACE_TOKEN;
const LLAMA_MODEL_URL = 'https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf';

// Routes
app.get('/', (req, res) => {
  res.json({ message: 'Question Generator API is running!' });
});

// Process PDF and generate questions
app.post('/api/generate-questions', upload.single('pdf'), async (req, res) => {
  try {
    const { title, description } = req.body;
    const pdfFile = req.file;

    if (!title || !description || !pdfFile) {
      return res.status(400).json({ 
        error: 'Missing required fields: title, description, or PDF file' 
      });
    }

    // Step 1: Extract text from PDF
    console.log('Extracting text from PDF...');
    const pdfText = await extractTextFromPDF(pdfFile.buffer);

    // Step 2: Process text with RAG (simplified implementation)
    console.log('Processing text with RAG...');
    const processedContext = await processWithRAG(pdfText);

    // Step 3: Generate questions using LLaMA-2
    console.log('Generating questions with LLaMA-2...');
    const questions = await generateQuestionsWithLLaMA(processedContext, title, description);

    res.json({
      success: true,
      questions: questions,
      metadata: {
        title,
        description,
        pdfSize: pdfFile.size,
        textLength: pdfText.length
      }
    });

  } catch (error) {
    console.error('Error generating questions:', error);
    res.status(500).json({ 
      error: 'Failed to generate questions',
      details: error.message 
    });
  }
});

// Extract text from PDF buffer
async function extractTextFromPDF(pdfBuffer) {
  try {
    const data = await pdfParse(pdfBuffer);
    return data.text;
  } catch (error) {
    throw new Error('Failed to extract text from PDF: ' + error.message);
  }
}

// Simplified RAG implementation
async function processWithRAG(text) {
  // In a full implementation, you would:
  // 1. Split text into chunks
  // 2. Create embeddings for each chunk
  // 3. Store in vector database (like FAISS)
  // 4. Implement retrieval mechanism
  
  // For now, we'll just clean and structure the text
  const cleanedText = text
    .replace(/\s+/g, ' ')
    .replace(/[^\w\s.,!?;:()\-]/g, '')
    .trim();

  // Split into manageable chunks (simplified)
  const chunks = cleanedText.match(/.{1,1000}/g) || [cleanedText];
  
  return {
    fullText: cleanedText,
    chunks: chunks,
    summary: cleanedText.substring(0, 500) + '...'
  };
}

// Generate questions using LLaMA-2
async function generateQuestionsWithLLaMA(context, title, description) {
  try {
    const prompt = createQuestionPrompt(context, title, description);
    
    const response = await axios.post(
      LLAMA_MODEL_URL,
      {
        inputs: prompt,
        parameters: {
          max_new_tokens: 800,
          temperature: 0.7,
          do_sample: true,
          top_p: 0.9,
          repetition_penalty: 1.1
        }
      },
      {
        headers: {
          'Authorization': `Bearer ${HF_API_TOKEN}`,
          'Content-Type': 'application/json'
        },
        timeout: 30000
      }
    );

    // Parse the generated text to extract questions
    const generatedText = response.data[0]?.generated_text || '';
    const questions = parseQuestionsFromResponse(generatedText);
    
    return questions.length > 0 ? questions : generateFallbackQuestions(title, description);

  } catch (error) {
    console.error('Error with LLaMA-2 API:', error.message);
    // Fallback to rule-based question generation
    return generateFallbackQuestions(title, description);
  }
}

// Create a well-structured prompt for LLaMA-2
function createQuestionPrompt(context, title, description) {
  return `<s>[INST] You are an expert educator creating a comprehensive question paper.

Title: ${title}
Description: ${description}

Based on the following document content, generate exactly 10 diverse questions:

Document Content:
${context.summary}

Requirements:
1. Create questions of varying difficulty (easy, medium, hard)
2. Include different question types (multiple choice, short answer, essay)
3. Cover main topics from the document
4. Make questions clear and specific
5. Number each question (1., 2., etc.)

Generate the questions now: [/INST]

Here are 10 comprehensive questions based on the document:

1.`;
}

// Parse questions from LLaMA-2 response
function parseQuestionsFromResponse(text) {
  const questions = [];
  
  // Split by question numbers and clean up
  const questionMatches = text.match(/\d+\.\s*([^0-9]+?)(?=\d+\.|$)/g);
  
  if (questionMatches) {
    questionMatches.forEach(match => {
      const question = match.replace(/^\d+\.\s*/, '').trim();
      if (question.length > 10) {
        questions.push(question);
      }
    });
  }
  
  return questions.slice(0, 10); // Limit to 10 questions
}

// Fallback question generation
function generateFallbackQuestions(title, description) {
  const templates = [
    `What are the main concepts discussed in "${title}"?`,
    `Explain the key principles outlined in the document.`,
    `Compare and contrast the different approaches mentioned.`,
    `What are the practical applications of the concepts discussed?`,
    `Analyze the significance of the main topics covered.`,
    `Describe the methodology or framework presented.`,
    `What are the advantages and disadvantages discussed?`,
    `How do these concepts relate to real-world scenarios?`,
    `What conclusions can be drawn from the information?`,
    `Critically evaluate the arguments presented in the document.`
  ];

  return templates;
}

// Health check endpoint
app.get('/api/health', (req, res) => {
  res.json({ 
    status: 'healthy', 
    timestamp: new Date().toISOString(),
    huggingfaceConfigured: !!HF_API_TOKEN
  });
});

// Error handling middleware
app.use((error, req, res, next) => {
  if (error instanceof multer.MulterError) {
    if (error.code === 'LIMIT_FILE_SIZE') {
      return res.status(400).json({ error: 'File too large. Maximum size is 10MB.' });
    }
  }
  
  res.status(500).json({ error: error.message });
});

app.listen(PORT, () => {
  console.log(`Server running on port ${PORT}`);
  console.log(`Hugging Face API configured: ${!!HF_API_TOKEN}`);
});