from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import time
from dotenv import load_dotenv
from services.free_ai_assistant import FreeAIAssistant
from services.llama_question_generator import LlamaQuestionGenerator

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app, origins=["http://localhost:3000"])

# Initialize the AI assistants
question_generator = LlamaQuestionGenerator()
study_assistant = FreeAIAssistant()

@app.route('/api/generate-questions', methods=['POST'])
def generate_questions():
    """Generate questions using LLaMA-2 based on topic and description"""
    try:
        data = request.get_json()
        
        # Extract parameters
        topic = data.get('topic', '').strip()
        description = data.get('description', '').strip()
        num_questions = int(data.get('num_questions', 5))
        difficulty = data.get('difficulty', 'medium').lower()
        question_type = data.get('question_type', 'multiple_choice').lower()
        
        # Validate inputs
        if not topic:
            return jsonify({'error': 'Topic is required'}), 400
            
        if num_questions < 1 or num_questions > 10:
            return jsonify({'error': 'Number of questions must be between 1 and 10'}), 400
            
        if difficulty not in ['easy', 'medium', 'hard']:
            difficulty = 'medium'
            
        if question_type not in ['multiple_choice', 'true_false', 'short_answer']:
            question_type = 'multiple_choice'
        
        # Generate questions
        print(f"Generating {num_questions} {question_type} questions about '{topic}'")
        questions = question_generator.generate_questions(
            topic=topic,
            description=description,
            num_questions=num_questions,
            difficulty=difficulty,
            question_type=question_type
        )
        
        if not questions:
            return jsonify({'error': 'Failed to generate questions'}), 500
        
        return jsonify({
            'success': True,
            'questions': questions,
            'metadata': {
                'topic': topic,
                'description': description,
                'num_questions': len(questions),
                'difficulty': difficulty,
                'question_type': question_type
            }
        })
        
    except Exception as e:
        print(f"Error in generate_questions: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AI Study Assistant',
        'version': '1.0.0',
        'endpoints': [
            '/api/generate-study-content',
            '/api/chat-with-llama',
            '/api/generate-questions'
        ]
    })

@app.route('/api/test-connection', methods=['GET'])
def test_connection():
    """Simple test endpoint"""
    return jsonify({
        'success': True,
        'message': 'Backend is running successfully!',
        'timestamp': str(time.time())
    })

@app.route('/api/debug-ai', methods=['POST'])
def debug_ai():
    """Debug endpoint to test AI functionality"""
    try:
        data = request.get_json() or {}
        test_type = data.get('type', 'study')
        
        if test_type == 'study':
            # Test study content generation
            topic = data.get('topic', 'Python Programming')
            print(f"Debug: Testing study content for {topic}")
            content = study_assistant.generate_study_content(topic)
            
            return jsonify({
                'success': True,
                'type': 'study_content',
                'topic': topic,
                'content': content,
                'content_length': len(content),
                'is_ai_generated': 'AI-Generated Content' in content
            })
            
        elif test_type == 'chat':
            # Test chat functionality
            message = data.get('message', 'What is programming?')
            context = data.get('context', 'Computer Science')
            print(f"Debug: Testing chat with message: {message}")
            response = study_assistant.chat_response(message, context)
            
            return jsonify({
                'success': True,
                'type': 'chat',
                'message': message,
                'context': context,
                'response': response,
                'response_length': len(response)
            })
        
        else:
            return jsonify({'error': 'Invalid test type'}), 400
            
    except Exception as e:
        print(f"Debug error: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/test-ml', methods=['GET'])
def test_ml():
    """Quick test for machine learning content"""
    try:
        print("Testing ML content generation...")
        content = study_assistant.generate_study_content("Machine Learning")
        
        return jsonify({
            'success': True,
            'content': content,
            'length': len(content),
            'is_ml_specific': 'algorithms' in content.lower() and 'data' in content.lower(),
            'is_ai_generated': 'AI-Generated Content' in content
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/generate-study-content', methods=['POST'])
def generate_study_content():
    """Generate comprehensive study content from topic or PDF"""
    try:
        data = request.get_json()
        print(f"Received request data: {data}")
        
        topic = data.get('topic', '').strip()
        file_content = data.get('file_content', '')
        source = data.get('source', 'topic')
        
        if not topic and not file_content:
            return jsonify({'error': 'Topic or file content is required'}), 400
        
        # Use the new AI study assistant
        if file_content and file_content != topic:
            # Generate content from PDF/file
            print(f"Generating content from file for topic: {topic}")
            content = study_assistant.generate_study_content(topic, source_type="pdf")
        else:
            # Generate content from topic
            print(f"Generating content for topic: {topic}")
            content = study_assistant.generate_study_content(topic, source_type="topic")
        
        if not content:
            return jsonify({'error': 'Failed to generate study content'}), 500
        
        print(f"Generated content length: {len(content)}")
        
        return jsonify({
            'success': True,
            'content': content,
            'source': 'pdf' if file_content else 'topic',
            'topic': topic
        })
        
    except Exception as e:
        print(f"Error in generate_study_content: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/chat-with-llama', methods=['POST'])
def chat_with_llama():
    """Chat with AI model for study assistance"""
    try:
        data = request.get_json()
        print(f"Received chat request: {data}")
        
        message = data.get('message', '').strip()
        context = data.get('context', '')
        previous_messages = data.get('previous_messages', [])
        
        if not message:
            return jsonify({'error': 'Message is required'}), 400
        
        print(f"Processing chat message: {message}")
        print(f"Context: {context}")
        
        # Use the new AI study assistant
        response = study_assistant.chat_response(message=message, context=context)
        
        if not response:
            return jsonify({'error': 'Failed to generate response'}), 500
        
        print(f"Generated response: {response[:100]}...")
        
        return jsonify({
            'success': True,
            'response': response,
            'context': context
        })
        
    except Exception as e:
        print(f"Error in chat_with_llama: {str(e)}")
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/test-llama', methods=['POST'])
def test_llama():
    """Test LLaMA-2 connection"""
    try:
        # Generate a simple test question
        questions = question_generator.generate_questions(
            topic="Mathematics",
            description="Basic arithmetic operations",
            num_questions=1,
            difficulty="easy",
            question_type="multiple_choice"
        )
        
        return jsonify({
            'success': True,
            'message': 'LLaMA-2 connection successful',
            'sample_question': questions[0] if questions else None
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    print(f"Starting LLaMA Question Generator API on port {port}")
    print(f"Debug mode: {debug}")
    
    app.run(host='0.0.0.0', port=port, debug=debug)