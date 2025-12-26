# AI Question Generator Integration

This project now includes **LLaMA-2 powered question generation** that can create contextual questions based on any topic and description.

## 🚀 Features

- **AI-Powered**: Uses Meta's LLaMA-2 model via Hugging Face API
- **Topic-Based**: Generate questions for any subject or topic
- **Multiple Types**: Multiple choice, True/False, and Short answer questions
- **Difficulty Levels**: Easy, Medium, and Hard difficulty options
- **Smart Fallback**: Provides backup questions if AI service is unavailable
- **Seamless Integration**: Works directly within the admin dashboard

## 🛠️ Setup Instructions

### 1. Get Hugging Face API Token
1. Go to [Hugging Face](https://huggingface.co/settings/tokens)
2. Create a new token with "Read" permissions
3. Copy your token (starts with `hf_`)

### 2. Configure Environment
The token is already configured in:
- `python-backend/.env`
- `backend/.env`

Current token: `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`

### 3. Start the AI Backend
```bash
# Option 1: Use the complete fix script
COMPLETE_FIX.bat
# Choose option 4: Start AI Backend

# Option 2: Manual start
cd python-backend
python app.py
```

### 4. Use AI Generation in React App
1. Start your React app: `npm start`
2. Login as admin (admin/admin123)
3. Click "AI Generator" button in admin dashboard
4. Enter topic and description
5. Configure question settings
6. Generate questions with AI!

## 📋 API Endpoints

The Python backend provides these endpoints:

- `POST /api/generate-questions` - Generate questions with LLaMA-2
- `GET /api/health` - Health check
- `POST /api/test-llama` - Test LLaMA connection

## 🎯 How to Use

### In the Admin Dashboard:
1. Click the **"AI Generator"** button (purple button with brain icon)
2. Fill in the form:
   - **Topic**: e.g., "Machine Learning", "World War II", "Calculus"
   - **Description**: Optional context or specific focus areas
   - **Number of Questions**: 1-10 questions
   - **Difficulty**: Easy, Medium, or Hard
   - **Question Type**: Multiple Choice, True/False, or Short Answer
3. Click **"Generate Questions with AI"**
4. Questions are automatically created and added to your exam library

### Example Topics:
- **Science**: "Photosynthesis", "Quantum Physics", "DNA Structure"
- **History**: "American Revolution", "Ancient Rome", "Cold War"
- **Math**: "Algebra", "Calculus", "Statistics"
- **Technology**: "Machine Learning", "Web Development", "Cybersecurity"
- **Literature**: "Shakespeare", "Poetry Analysis", "Novel Structure"

## 🔧 Technical Details

### Architecture:
- **Frontend**: React component (`AIQuestionGenerator.js`)
- **Backend**: Python Flask API (`python-backend/app.py`)
- **AI Service**: LLaMA-2 via Hugging Face Inference API
- **Question Parser**: Smart text parsing to extract structured questions

### Question Format:
The AI generates questions in this structure:
```json
{
  "id": 1,
  "question": "What is the main concept of machine learning?",
  "type": "multiple_choice",
  "options": ["Supervised learning", "Data analysis", "Pattern recognition", "All of the above"],
  "correct_answer": "D",
  "explanation": "Machine learning encompasses all these concepts...",
  "points": 1
}
```

## 🚨 Troubleshooting

### "Endpoint not found" error:
- Make sure Python backend is running on port 5000
- Check that `python-backend/app.py` is started
- Verify the Hugging Face token is valid

### AI generation fails:
- The system automatically provides fallback questions
- Check your internet connection
- Verify Hugging Face API token permissions

### Python backend won't start:
- Install Python 3.8+
- Install required packages: `pip install flask flask-cors python-dotenv requests`
- Check port 5000 is not in use

## 🎉 Success!

Once everything is set up, you can:
- Generate unlimited questions on any topic
- Create diverse question types automatically
- Save time on exam creation
- Ensure consistent question quality
- Focus on teaching while AI handles question generation

The AI integration makes your exam system incredibly powerful and flexible!