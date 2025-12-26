import React, { useState } from 'react';
import { BookOpen, Upload, Sparkles, FileText } from 'lucide-react';

const StudyMaterialGenerator = () => {
  const [studyTopic, setStudyTopic] = useState('');
  const [studyFile, setStudyFile] = useState(null);
  const [generatedContent, setGeneratedContent] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const [error, setError] = useState('');

  // Generate content based on topic or PDF
  const generateStudyContent = async () => {
    if (!studyTopic.trim() && !studyFile) {
      setError('Please enter a topic or upload a PDF file');
      return;
    }

    setIsGenerating(true);
    setError('');
    setGeneratedContent('');

    try {
      let requestBody = {};
      
      if (studyFile) {
        // For PDF files, we'll send the file name and a placeholder content
        requestBody = {
          topic: studyFile.name.replace('.pdf', ''),
          file_content: `PDF content from ${studyFile.name}`,
          source: 'pdf'
        };
      } else {
        requestBody = {
          topic: studyTopic,
          source: 'topic'
        };
      }

      console.log('Sending request:', requestBody);

      const response = await fetch('http://localhost:5000/api/generate-study-content', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(requestBody)
      });

      console.log('Response status:', response.status);
      const data = await response.json();
      console.log('Response data:', data);

      if (data.success) {
        setGeneratedContent(data.content);
      } else {
        setError('Failed to generate content: ' + (data.error || 'Unknown error'));
      }
    } catch (error) {
      console.error('Error generating content:', error);
      setError('Error connecting to server. Please make sure the backend is running.');
    } finally {
      setIsGenerating(false);
    }
  };

  // Handle file upload
  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file) {
      if (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')) {
        setStudyFile(file);
        setError('');
      } else {
        setError('Please upload a PDF file only');
        setStudyFile(null);
      }
    }
  };

  // Clear all inputs
  const clearInputs = () => {
    setStudyTopic('');
    setStudyFile(null);
    setGeneratedContent('');
    setError('');
    // Reset file input
    const fileInput = document.getElementById('study-pdf-upload');
    if (fileInput) fileInput.value = '';
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl p-8">
      <div className="flex items-center space-x-3 mb-8">
        <div className="bg-blue-100 p-3 rounded-full">
          <BookOpen className="h-8 w-8 text-blue-600" />
        </div>
        <div>
          <h4 className="text-2xl font-bold text-gray-900">Study Material Generator</h4>
          <p className="text-gray-600">Create comprehensive study materials instantly</p>
        </div>
      </div>
      
      <div className="space-y-6">
        {/* Topic Input */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-3">
            Enter Study Topic
          </label>
          <input
            type="text"
            value={studyTopic}
            onChange={(e) => setStudyTopic(e.target.value)}
            placeholder="e.g., Quantum Physics, World War II, Machine Learning..."
            className="w-full px-4 py-4 border-2 border-gray-200 rounded-xl focus:ring-4 focus:ring-blue-100 focus:border-blue-500 transition-all text-lg"
          />
        </div>
        
        {/* OR Divider */}
        <div className="relative">
          <div className="absolute inset-0 flex items-center">
            <div className="w-full border-t border-gray-300" />
          </div>
          <div className="relative flex justify-center text-sm">
            <span className="px-4 bg-white text-gray-500 font-medium">OR</span>
          </div>
        </div>
        
        {/* PDF Upload */}
        <div>
          <label className="block text-sm font-semibold text-gray-700 mb-3">
            Upload PDF Document
          </label>
          <div className="border-3 border-dashed border-gray-300 rounded-xl p-8 text-center hover:border-blue-400 hover:bg-blue-50 transition-all cursor-pointer">
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileUpload}
              className="hidden"
              id="study-pdf-upload"
            />
            <label htmlFor="study-pdf-upload" className="cursor-pointer">
              <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
              <p className="text-lg font-medium text-gray-700">
                {studyFile ? studyFile.name : 'Drop your PDF here or click to browse'}
              </p>
              <p className="text-sm text-gray-500 mt-2">
                Supports PDF files up to 10MB
              </p>
            </label>
          </div>
        </div>

        {/* Error Display */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <p className="text-red-700 text-sm">{error}</p>
          </div>
        )}
        
        {/* Action Buttons */}
        <div className="flex space-x-4">
          <button
            onClick={generateStudyContent}
            disabled={isGenerating || (!studyTopic.trim() && !studyFile)}
            className="flex-1 bg-gradient-to-r from-blue-600 to-purple-600 text-white px-8 py-4 rounded-xl text-lg font-semibold hover:from-blue-700 hover:to-purple-700 disabled:from-gray-400 disabled:to-gray-400 disabled:cursor-not-allowed transition-all transform hover:scale-105 flex items-center justify-center space-x-3"
          >
            {isGenerating ? (
              <>
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
                <span>Generating...</span>
              </>
            ) : (
              <>
                <Sparkles className="h-6 w-6" />
                <span>Generate Study Materials</span>
              </>
            )}
          </button>
          
          <button
            onClick={clearInputs}
            className="px-6 py-4 border-2 border-gray-300 text-gray-700 rounded-xl hover:bg-gray-50 transition-colors"
          >
            Clear
          </button>
        </div>
        
        {/* Generated Content Display */}
        {generatedContent && (
          <div className="mt-8 p-6 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl border border-blue-200">
            <h5 className="text-lg font-bold text-gray-900 mb-4 flex items-center">
              <FileText className="h-5 w-5 text-blue-600 mr-2" />
              Generated Study Content
            </h5>
            <div className="prose prose-lg max-w-none text-gray-700 leading-relaxed">
              <div className="whitespace-pre-wrap bg-white p-6 rounded-lg border border-blue-100 max-h-96 overflow-y-auto">
                {generatedContent}
              </div>
            </div>
            
            {/* Copy Button */}
            <button
              onClick={() => navigator.clipboard.writeText(generatedContent)}
              className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors text-sm"
            >
              Copy to Clipboard
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default StudyMaterialGenerator;