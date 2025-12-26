import os
import requests
import json
from typing import List, Dict, Any
import time

class LlamaQuestionGenerator:
    def __init__(self):
        self.api_token = os.getenv('HUGGINGFACE_TOKEN')
        # Use a more accessible model that doesn't require special access
        self.api_url = "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium"
        self.headers = {"Authorization": f"Bearer {self.api_token}"}
        
        # Fallback to a different model if the first one fails
        self.fallback_urls = [
            "https://api-inference.huggingface.co/models/gpt2",
            "https://api-inference.huggingface.co/models/distilgpt2"
        ]
    
    def generate_questions(self, topic: str, description: str, num_questions: int = 5, 
                         difficulty: str = "medium", question_type: str = "multiple_choice") -> List[Dict[str, Any]]:
        """
        Generate questions using LLaMA-2 based on topic and description
        """
        try:
            prompt = self._create_prompt(topic, description, num_questions, difficulty, question_type)
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 2000,
                    "temperature": 0.7,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            # Make API request with retry logic
            response = self._make_api_request(payload)
            
            if response and response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_text = result[0].get('generated_text', '')
                    questions = self._parse_questions(generated_text, question_type)
                    return questions
                else:
                    return self._fallback_questions(topic, description, num_questions, question_type)
            else:
                print(f"API Error: {response.status_code if response else 'No response'}")
                return self._fallback_questions(topic, description, num_questions, question_type)
                
        except Exception as e:
            print(f"Error generating questions: {str(e)}")
            return self._fallback_questions(topic, description, num_questions, question_type)
    
    def _create_prompt(self, topic: str, description: str, num_questions: int, 
                      difficulty: str, question_type: str) -> str:
        """Create a structured prompt for LLaMA-2"""
        
        if question_type == "multiple_choice":
            format_example = """
Question 1: What is the main concept of [topic]?
A) Option 1
B) Option 2
C) Option 3
D) Option 4
Correct Answer: A
Explanation: Brief explanation of why this is correct.
"""
        elif question_type == "true_false":
            format_example = """
Question 1: [Statement about the topic]
Answer: True/False
Explanation: Brief explanation.
"""
        else:  # short_answer
            format_example = """
Question 1: [Question about the topic]
Answer: [Expected answer]
Explanation: Brief explanation.
"""
        
        # Simplified prompt that works better with various models
        prompt = f"""Create {num_questions} {question_type} questions about {topic}.

Topic: {topic}
Description: {description}
Difficulty: {difficulty}

Format:
{format_example}

Questions:"""
        
        return prompt
    
    def _make_api_request(self, payload: Dict, max_retries: int = 2) -> requests.Response:
        """Make API request with retry logic and fallback models"""
        
        # Try main model first
        urls_to_try = [self.api_url] + self.fallback_urls
        
        for url in urls_to_try:
            print(f"Trying model: {url}")
            
            for attempt in range(max_retries):
                try:
                    response = requests.post(url, headers=self.headers, json=payload, timeout=20)
                    
                    if response.status_code == 200:
                        print(f"Success with model: {url}")
                        return response
                    elif response.status_code == 503:  # Model loading
                        print(f"Model loading, waiting... (attempt {attempt + 1})")
                        time.sleep(5)
                        continue
                    else:
                        print(f"HTTP {response.status_code}: {response.text}")
                        break  # Try next model
                        
                except requests.exceptions.RequestException as e:
                    print(f"Request error with {url} (attempt {attempt + 1}): {str(e)}")
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    else:
                        break  # Try next model
        
        print("All models failed, using fallback questions")
        return None
    
    def _parse_questions(self, generated_text: str, question_type: str) -> List[Dict[str, Any]]:
        """Parse the generated text into structured questions"""
        questions = []
        
        try:
            # Split by question numbers
            question_blocks = []
            lines = generated_text.split('\n')
            current_block = []
            
            for line in lines:
                if line.strip().startswith('Question ') and current_block:
                    question_blocks.append('\n'.join(current_block))
                    current_block = [line]
                elif line.strip():
                    current_block.append(line)
            
            if current_block:
                question_blocks.append('\n'.join(current_block))
            
            for i, block in enumerate(question_blocks[:5]):  # Limit to 5 questions
                question = self._parse_single_question(block, question_type, i + 1)
                if question:
                    questions.append(question)
                    
        except Exception as e:
            print(f"Error parsing questions: {str(e)}")
            
        return questions if questions else self._fallback_questions("General", "Basic questions", 3, question_type)
    
    def _parse_single_question(self, block: str, question_type: str, question_num: int) -> Dict[str, Any]:
        """Parse a single question block"""
        try:
            lines = [line.strip() for line in block.split('\n') if line.strip()]
            
            if question_type == "multiple_choice":
                question_text = ""
                options = []
                correct_answer = ""
                explanation = ""
                
                for line in lines:
                    if line.startswith('Question'):
                        question_text = line.split(':', 1)[1].strip() if ':' in line else line
                    elif line.startswith(('A)', 'B)', 'C)', 'D)')):
                        options.append(line[2:].strip())
                    elif line.startswith('Correct Answer:'):
                        correct_answer = line.split(':', 1)[1].strip()
                    elif line.startswith('Explanation:'):
                        explanation = line.split(':', 1)[1].strip()
                
                if question_text and len(options) >= 4:
                    return {
                        "id": question_num,
                        "question": question_text,
                        "type": "multiple_choice",
                        "options": options[:4],
                        "correct_answer": correct_answer,
                        "explanation": explanation,
                        "points": 1
                    }
                    
            elif question_type == "true_false":
                question_text = ""
                answer = ""
                explanation = ""
                
                for line in lines:
                    if line.startswith('Question'):
                        question_text = line.split(':', 1)[1].strip() if ':' in line else line
                    elif line.startswith('Answer:'):
                        answer = line.split(':', 1)[1].strip()
                    elif line.startswith('Explanation:'):
                        explanation = line.split(':', 1)[1].strip()
                
                if question_text and answer:
                    return {
                        "id": question_num,
                        "question": question_text,
                        "type": "true_false",
                        "options": ["True", "False"],
                        "correct_answer": answer,
                        "explanation": explanation,
                        "points": 1
                    }
                    
            else:  # short_answer
                question_text = ""
                answer = ""
                explanation = ""
                
                for line in lines:
                    if line.startswith('Question'):
                        question_text = line.split(':', 1)[1].strip() if ':' in line else line
                    elif line.startswith('Answer:'):
                        answer = line.split(':', 1)[1].strip()
                    elif line.startswith('Explanation:'):
                        explanation = line.split(':', 1)[1].strip()
                
                if question_text and answer:
                    return {
                        "id": question_num,
                        "question": question_text,
                        "type": "short_answer",
                        "correct_answer": answer,
                        "explanation": explanation,
                        "points": 2
                    }
                    
        except Exception as e:
            print(f"Error parsing single question: {str(e)}")
            
        return None
    
    def _fallback_questions(self, topic: str, description: str, num_questions: int, 
                          question_type: str) -> List[Dict[str, Any]]:
        """Generate intelligent fallback questions when AI fails"""
        
        # Topic-specific question templates
        topic_templates = self._get_topic_templates(topic.lower())
        
        fallback_questions = []
        
        for i in range(min(num_questions, 5)):
            if question_type == "multiple_choice":
                template = topic_templates.get('multiple_choice', [])
                if template and i < len(template):
                    question_data = template[i]
                else:
                    question_data = {
                        "question": f"What is a fundamental concept in {topic}?",
                        "options": [
                            f"Basic principles of {topic}",
                            f"Advanced applications of {topic}",
                            f"Historical development of {topic}",
                            f"Future trends in {topic}"
                        ],
                        "correct": 0,
                        "explanation": f"Understanding basic principles is essential for {topic}."
                    }
                
                fallback_questions.append({
                    "id": i + 1,
                    "question": question_data["question"],
                    "type": "multiple_choice",
                    "options": question_data["options"],
                    "correct_answer": chr(65 + question_data["correct"]),  # A, B, C, D
                    "explanation": question_data["explanation"],
                    "points": 1
                })
                
            elif question_type == "true_false":
                template = topic_templates.get('true_false', [])
                if template and i < len(template):
                    question_data = template[i]
                else:
                    question_data = {
                        "question": f"{topic} requires systematic study and practice.",
                        "correct": True,
                        "explanation": f"Systematic approach is important for mastering {topic}."
                    }
                
                fallback_questions.append({
                    "id": i + 1,
                    "question": question_data["question"],
                    "type": "true_false",
                    "options": ["True", "False"],
                    "correct_answer": "True" if question_data["correct"] else "False",
                    "explanation": question_data["explanation"],
                    "points": 1
                })
                
            else:  # short_answer
                template = topic_templates.get('short_answer', [])
                if template and i < len(template):
                    question_data = template[i]
                else:
                    question_data = {
                        "question": f"Describe the key characteristics of {topic}.",
                        "answer": f"Key characteristics include fundamental principles, practical applications, and systematic methodology in {topic}.",
                        "explanation": f"This tests comprehensive understanding of {topic}."
                    }
                
                fallback_questions.append({
                    "id": i + 1,
                    "question": question_data["question"],
                    "type": "short_answer",
                    "correct_answer": question_data["answer"],
                    "explanation": question_data["explanation"],
                    "points": 2
                })
        
        return fallback_questions
    
    def _get_topic_templates(self, topic: str) -> Dict[str, List[Dict]]:
        """Get topic-specific question templates"""
        
        # Programming topics
        if any(keyword in topic for keyword in ['programming', 'python', 'javascript', 'java', 'coding', 'software']):
            return {
                'multiple_choice': [
                    {
                        "question": "What is a fundamental concept in programming?",
                        "options": ["Variables and data types", "Advanced algorithms", "Database design", "Network protocols"],
                        "correct": 0,
                        "explanation": "Variables and data types are foundational concepts in programming."
                    },
                    {
                        "question": "Which is a key programming principle?",
                        "options": ["Code reusability", "Hardware optimization", "Network security", "Database normalization"],
                        "correct": 0,
                        "explanation": "Code reusability is a fundamental programming principle."
                    }
                ],
                'true_false': [
                    {
                        "question": "Programming requires logical thinking and problem-solving skills.",
                        "correct": True,
                        "explanation": "Programming fundamentally involves logical thinking and systematic problem-solving."
                    }
                ],
                'short_answer': [
                    {
                        "question": "Explain what programming is and its main purpose.",
                        "answer": "Programming is the process of creating instructions for computers to solve problems and automate tasks.",
                        "explanation": "This tests understanding of programming fundamentals."
                    }
                ]
            }
        
        # Mathematics topics
        elif any(keyword in topic for keyword in ['math', 'mathematics', 'algebra', 'calculus', 'geometry', 'statistics']):
            return {
                'multiple_choice': [
                    {
                        "question": f"What is a core concept in {topic}?",
                        "options": ["Problem-solving methods", "Historical dates", "Famous mathematicians", "Calculator usage"],
                        "correct": 0,
                        "explanation": f"Problem-solving methods are central to {topic}."
                    }
                ],
                'true_false': [
                    {
                        "question": f"{topic} involves logical reasoning and systematic approaches.",
                        "correct": True,
                        "explanation": f"Mathematical thinking requires logical reasoning and systematic methods."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"Why is {topic} important in education?",
                        "answer": f"{topic} develops logical thinking, problem-solving skills, and analytical reasoning abilities.",
                        "explanation": f"This tests understanding of the educational value of {topic}."
                    }
                ]
            }
        
        # Science topics
        elif any(keyword in topic for keyword in ['science', 'physics', 'chemistry', 'biology', 'astronomy']):
            return {
                'multiple_choice': [
                    {
                        "question": f"What is the scientific method's importance in {topic}?",
                        "options": ["Systematic investigation", "Random experimentation", "Theoretical speculation", "Historical analysis"],
                        "correct": 0,
                        "explanation": "The scientific method provides systematic approaches to investigation."
                    }
                ],
                'true_false': [
                    {
                        "question": f"{topic} relies on observation and experimentation.",
                        "correct": True,
                        "explanation": f"Scientific disciplines like {topic} are based on empirical evidence."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"How does {topic} contribute to our understanding of the world?",
                        "answer": f"{topic} provides systematic methods to observe, analyze, and understand natural phenomena.",
                        "explanation": f"This tests understanding of the role of {topic} in knowledge acquisition."
                    }
                ]
            }
        
        # Default template for any topic
        else:
            return {
                'multiple_choice': [
                    {
                        "question": f"What is an important aspect of studying {topic}?",
                        "options": ["Understanding key concepts", "Memorizing facts only", "Avoiding practice", "Ignoring fundamentals"],
                        "correct": 0,
                        "explanation": f"Understanding key concepts is crucial for mastering {topic}."
                    }
                ],
                'true_false': [
                    {
                        "question": f"Effective learning of {topic} requires active engagement and practice.",
                        "correct": True,
                        "explanation": f"Active learning and practice are essential for mastering {topic}."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"What are the benefits of studying {topic}?",
                        "answer": f"Studying {topic} develops knowledge, skills, and understanding in this important area.",
                        "explanation": f"This tests awareness of the value of learning {topic}."
                    }
                ]
            }
    
    def generate_study_content_from_topic(self, topic: str) -> str:
        """Generate comprehensive study content from a topic"""
        try:
            # Simplified prompt that works better with various models
            prompt = f"""Create comprehensive study materials for: {topic}

Include:
- Introduction and overview
- Key concepts and definitions  
- Important points to remember
- Examples and applications
- Summary for review

Study Materials:"""

            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 800,
                    "temperature": 0.7,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            response = self._make_api_request(payload)
            
            if response and response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    content = result[0].get('generated_text', '').strip()
                    if content and len(content) > 50:  # Ensure we got meaningful content
                        return self._format_study_content(topic, content)
            
            print("API response was empty or invalid, using fallback")
            return self._fallback_study_content(topic)
            
        except Exception as e:
            print(f"Error generating study content: {str(e)}")
            return self._fallback_study_content(topic)
    
    def generate_study_content_from_pdf(self, file_content: str) -> str:
        """Generate study content from PDF content"""
        try:
            # For now, we'll treat PDF content as a topic since we don't have actual PDF parsing
            # Extract a topic from the file content or use a generic approach
            topic = "Document Analysis"
            if "content from" in file_content.lower():
                # Extract topic from filename if available
                parts = file_content.split("content from ")
                if len(parts) > 1:
                    topic = parts[1].split(".pdf")[0].replace("_", " ").title()
            
            prompt = f"""Create study materials from document about: {topic}

Generate comprehensive study notes including:
- Main topics and themes
- Key concepts and definitions
- Important points to remember
- Summary and takeaways

Study Materials:"""

            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 800,
                    "temperature": 0.7,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            response = self._make_api_request(payload)
            
            if response and response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    content = result[0].get('generated_text', '').strip()
                    if content and len(content) > 50:
                        return self._format_study_content(topic, content)
            
            return self._fallback_study_content(topic)
            
        except Exception as e:
            print(f"Error generating study content from PDF: {str(e)}")
            return self._fallback_study_content("Document Content")
    
    def chat_with_llama(self, message: str, context: str = "", previous_messages: List[Dict] = None) -> str:
        """Chat with AI for study assistance"""
        try:
            # Simplified prompt for better compatibility
            context_info = f"Context: {context}. " if context else ""
            
            prompt = f"""{context_info}Student asks: {message}

Provide a helpful educational response:"""

            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 300,
                    "temperature": 0.8,
                    "do_sample": True,
                    "return_full_text": False
                }
            }
            
            response = self._make_api_request(payload)
            
            if response and response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    chat_response = result[0].get('generated_text', '').strip()
                    if chat_response and len(chat_response) > 10:
                        return self._format_chat_response(chat_response)
            
            return self._fallback_chat_response(message)
            
        except Exception as e:
            print(f"Error in chat: {str(e)}")
            return self._fallback_chat_response(message)
    
    def _fallback_study_content(self, topic: str) -> str:
        """Fallback study content when AI fails"""
        return f"""# Study Guide: {topic}

## Introduction
{topic} is an important subject that requires systematic study and understanding.

## Key Concepts
- Fundamental principles and theories
- Core definitions and terminology
- Important relationships and connections

## Study Points
1. Start with basic concepts and build understanding gradually
2. Practice with examples and applications
3. Review regularly to reinforce learning
4. Connect new information to existing knowledge

## Summary
Understanding {topic} requires dedication and consistent study. Focus on grasping the fundamental concepts before moving to advanced topics.

## Next Steps
- Review the main concepts regularly
- Practice with exercises and examples
- Seek additional resources for deeper understanding
- Apply knowledge through practical exercises

This study guide provides a foundation for learning {topic}. Continue exploring and practicing to deepen your understanding."""
    
    def _fallback_chat_response(self, message: str) -> str:
        """Fallback chat response when AI fails"""
        responses = [
            f"That's an interesting question about your studies! While I'm having some technical difficulties right now, I'd recommend breaking down your question into smaller parts and researching each component.",
            f"I understand you're asking about your study topic. Even though I'm experiencing some connectivity issues, I suggest reviewing your course materials and notes for relevant information.",
            f"Great question! Although I'm having some technical challenges at the moment, I encourage you to explore reliable educational resources and discuss this topic with your peers or instructors.",
            f"I appreciate your curiosity about this topic! While I'm currently experiencing some technical issues, I recommend checking your textbooks or educational websites for detailed explanations."
        ]
        
        import random
        return random.choice(responses)
    
    def _format_study_content(self, topic: str, content: str) -> str:
        """Format and enhance the generated study content"""
        formatted_content = f"""# Study Guide: {topic}

## AI-Generated Content

{content}

---

## Study Tips
- Review the key concepts regularly
- Practice with examples and exercises  
- Connect new information to what you already know
- Test your understanding with practice questions

## Next Steps
- Create flashcards for important terms
- Find additional resources for deeper learning
- Discuss topics with peers or instructors
- Apply concepts through practical exercises

*Generated by AI Study Assistant - Review and verify information from authoritative sources*"""
        
        return formatted_content
    
    def _format_chat_response(self, response: str) -> str:
        """Format and clean up chat responses"""
        # Clean up the response
        response = response.strip()
        
        # Remove any incomplete sentences at the end
        sentences = response.split('.')
        if len(sentences) > 1 and len(sentences[-1].strip()) < 10:
            response = '.'.join(sentences[:-1]) + '.'
        
        # Ensure it's not too long
        if len(response) > 500:
            response = response[:500] + "..."
        
        return response