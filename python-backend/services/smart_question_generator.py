import os
import requests
import json
import random
from typing import List, Dict, Any
import time

class SmartQuestionGenerator:
    """
    Intelligent question generator with multiple fallback strategies
    """
    
    def __init__(self):
        self.api_token = os.getenv('HUGGINGFACE_TOKEN')
        self.use_ai = bool(self.api_token)
        
        # Multiple AI model endpoints to try
        self.ai_endpoints = [
            "https://api-inference.huggingface.co/models/microsoft/DialoGPT-medium",
            "https://api-inference.huggingface.co/models/gpt2",
            "https://api-inference.huggingface.co/models/distilgpt2"
        ]
        
        self.headers = {"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}
        
    def generate_questions(self, topic: str, description: str = "", num_questions: int = 5, 
                         difficulty: str = "medium", question_type: str = "multiple_choice") -> List[Dict[str, Any]]:
        """
        Generate questions using AI or intelligent fallback
        """
        print(f"🎯 Generating {num_questions} {question_type} questions about '{topic}'")
        
        # Try AI generation first if available
        if self.use_ai:
            ai_questions = self._try_ai_generation(topic, description, num_questions, difficulty, question_type)
            if ai_questions:
                print("✅ AI generation successful!")
                return ai_questions
            else:
                print("⚠️ AI generation failed, using intelligent fallback")
        else:
            print("ℹ️ No AI token available, using intelligent fallback")
        
        # Use intelligent fallback system
        return self._generate_intelligent_questions(topic, description, num_questions, difficulty, question_type)
    
    def _try_ai_generation(self, topic: str, description: str, num_questions: int, 
                          difficulty: str, question_type: str) -> List[Dict[str, Any]]:
        """
        Try to generate questions using AI models
        """
        prompt = self._create_simple_prompt(topic, description, num_questions, difficulty, question_type)
        
        payload = {
            "inputs": prompt,
            "parameters": {
                "max_new_tokens": 1000,
                "temperature": 0.7,
                "do_sample": True,
                "return_full_text": False
            }
        }
        
        # Try each AI endpoint
        for endpoint in self.ai_endpoints:
            try:
                print(f"🤖 Trying AI model: {endpoint.split('/')[-1]}")
                response = requests.post(endpoint, headers=self.headers, json=payload, timeout=15)
                
                if response.status_code == 200:
                    result = response.json()
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '')
                        if generated_text:
                            questions = self._parse_ai_response(generated_text, topic, question_type, num_questions)
                            if questions:
                                return questions
                
                elif response.status_code == 503:
                    print(f"⏳ Model loading, trying next...")
                    continue
                else:
                    print(f"❌ HTTP {response.status_code}")
                    continue
                    
            except Exception as e:
                print(f"❌ Error with {endpoint}: {str(e)}")
                continue
        
        return None
    
    def _create_simple_prompt(self, topic: str, description: str, num_questions: int, 
                            difficulty: str, question_type: str) -> str:
        """
        Create a simple, effective prompt for AI models
        """
        if question_type == "multiple_choice":
            example = "Q: What is Python?\nA) A snake B) A programming language C) A movie D) A game\nAnswer: B"
        elif question_type == "true_false":
            example = "Q: Python is a programming language.\nAnswer: True"
        else:
            example = "Q: What is Python used for?\nAnswer: Programming and software development"
        
        prompt = f"""Create {num_questions} {difficulty} {question_type} questions about {topic}.

Example format:
{example}

Topic: {topic}
{description}

Questions:"""
        
        return prompt
    
    def _parse_ai_response(self, text: str, topic: str, question_type: str, num_questions: int) -> List[Dict[str, Any]]:
        """
        Parse AI response into structured questions
        """
        try:
            questions = []
            lines = text.split('\n')
            current_question = None
            current_options = []
            current_answer = None
            
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                
                # Look for question patterns
                if line.startswith('Q:') or line.startswith('Question'):
                    if current_question:
                        # Save previous question
                        q = self._create_question_object(
                            len(questions) + 1, current_question, current_options, 
                            current_answer, question_type
                        )
                        if q:
                            questions.append(q)
                    
                    current_question = line.replace('Q:', '').replace('Question:', '').strip()
                    current_options = []
                    current_answer = None
                
                elif line.startswith(('A)', 'B)', 'C)', 'D)')) and question_type == "multiple_choice":
                    current_options.append(line[2:].strip())
                
                elif line.startswith('Answer:'):
                    current_answer = line.replace('Answer:', '').strip()
            
            # Don't forget the last question
            if current_question:
                q = self._create_question_object(
                    len(questions) + 1, current_question, current_options, 
                    current_answer, question_type
                )
                if q:
                    questions.append(q)
            
            # Return up to requested number of questions
            return questions[:num_questions] if questions else None
            
        except Exception as e:
            print(f"❌ Error parsing AI response: {e}")
            return None
    
    def _create_question_object(self, id: int, question: str, options: List[str], 
                              answer: str, question_type: str) -> Dict[str, Any]:
        """
        Create a standardized question object
        """
        if not question or not answer:
            return None
        
        base_question = {
            "id": id,
            "question": question,
            "type": question_type,
            "correct_answer": answer,
            "explanation": f"This tests understanding of the topic.",
            "points": 1 if question_type != "short_answer" else 2
        }
        
        if question_type == "multiple_choice":
            if len(options) >= 4:
                base_question["options"] = options[:4]
            else:
                return None
        elif question_type == "true_false":
            base_question["options"] = ["True", "False"]
        
        return base_question
    
    def _generate_intelligent_questions(self, topic: str, description: str, num_questions: int, 
                                      difficulty: str, question_type: str) -> List[Dict[str, Any]]:
        """
        Generate intelligent questions using topic analysis and templates
        """
        print(f"🧠 Using intelligent question generation for '{topic}'")
        
        # Analyze topic to determine category
        topic_category = self._analyze_topic(topic)
        
        # Get appropriate question templates
        templates = self._get_topic_templates(topic_category, topic)
        
        questions = []
        template_pool = templates.get(question_type, [])
        
        # Generate requested number of questions
        for i in range(num_questions):
            if i < len(template_pool):
                # Use specific template
                template = template_pool[i]
            else:
                # Generate variations of existing templates
                template = self._create_variation(template_pool, topic, i)
            
            question = self._build_question_from_template(template, i + 1, topic, difficulty)
            questions.append(question)
        
        print(f"✅ Generated {len(questions)} intelligent questions")
        return questions
    
    def _analyze_topic(self, topic: str) -> str:
        """
        Analyze topic to determine its category
        """
        topic_lower = topic.lower()
        
        # Programming and Technology
        if any(keyword in topic_lower for keyword in [
            'programming', 'python', 'javascript', 'java', 'coding', 'software', 
            'web development', 'html', 'css', 'react', 'node', 'database', 'sql'
        ]):
            return 'programming'
        
        # Mathematics
        elif any(keyword in topic_lower for keyword in [
            'math', 'mathematics', 'algebra', 'calculus', 'geometry', 'statistics', 
            'trigonometry', 'arithmetic', 'probability'
        ]):
            return 'mathematics'
        
        # Science
        elif any(keyword in topic_lower for keyword in [
            'physics', 'chemistry', 'biology', 'science', 'astronomy', 'geology',
            'anatomy', 'botany', 'zoology'
        ]):
            return 'science'
        
        # History
        elif any(keyword in topic_lower for keyword in [
            'history', 'historical', 'war', 'ancient', 'medieval', 'revolution',
            'empire', 'civilization'
        ]):
            return 'history'
        
        # Language and Literature
        elif any(keyword in topic_lower for keyword in [
            'english', 'literature', 'grammar', 'writing', 'language', 'poetry',
            'novel', 'shakespeare'
        ]):
            return 'language'
        
        # Business and Economics
        elif any(keyword in topic_lower for keyword in [
            'business', 'economics', 'finance', 'marketing', 'management',
            'accounting', 'entrepreneurship'
        ]):
            return 'business'
        
        else:
            return 'general'
    
    def _get_topic_templates(self, category: str, topic: str) -> Dict[str, List[Dict]]:
        """
        Get question templates based on topic category
        """
        templates = {
            'programming': {
                'multiple_choice': [
                    {
                        "question": f"What is a fundamental concept in {topic}?",
                        "options": ["Variables and data types", "Advanced algorithms", "Network protocols", "Database design"],
                        "correct": "A",
                        "explanation": f"Variables and data types are foundational in {topic}."
                    },
                    {
                        "question": f"Which is considered a best practice in {topic}?",
                        "options": ["Code reusability", "Hardcoded values", "No documentation", "Complex nested loops"],
                        "correct": "A",
                        "explanation": "Code reusability is a key best practice in programming."
                    },
                    {
                        "question": f"What is essential for debugging in {topic}?",
                        "options": ["Systematic testing", "Random changes", "Ignoring errors", "Avoiding documentation"],
                        "correct": "A",
                        "explanation": "Systematic testing is crucial for effective debugging."
                    }
                ],
                'true_false': [
                    {
                        "question": f"{topic} requires logical thinking and problem-solving skills.",
                        "correct": "True",
                        "explanation": f"{topic} fundamentally involves logical reasoning."
                    },
                    {
                        "question": f"In {topic}, code readability is not important.",
                        "correct": "False",
                        "explanation": "Code readability is extremely important for maintenance and collaboration."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"Explain the importance of {topic} in modern technology.",
                        "answer": f"{topic} is crucial for creating software applications, automating processes, and solving complex computational problems.",
                        "explanation": f"This tests understanding of {topic}'s role in technology."
                    }
                ]
            },
            
            'mathematics': {
                'multiple_choice': [
                    {
                        "question": f"What is a key principle in {topic}?",
                        "options": ["Logical reasoning", "Random guessing", "Memorization only", "Avoiding practice"],
                        "correct": "A",
                        "explanation": f"Logical reasoning is fundamental to {topic}."
                    },
                    {
                        "question": f"How should problems in {topic} be approached?",
                        "options": ["Systematically", "Randomly", "By guessing", "Without planning"],
                        "correct": "A",
                        "explanation": f"Systematic approaches are essential in {topic}."
                    }
                ],
                'true_false': [
                    {
                        "question": f"{topic} helps develop analytical thinking skills.",
                        "correct": "True",
                        "explanation": f"{topic} significantly enhances analytical and logical thinking abilities."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"Why is {topic} important in education?",
                        "answer": f"{topic} develops critical thinking, problem-solving skills, and logical reasoning abilities essential for many fields.",
                        "explanation": f"This assesses understanding of {topic}'s educational value."
                    }
                ]
            },
            
            'science': {
                'multiple_choice': [
                    {
                        "question": f"What is the foundation of {topic}?",
                        "options": ["Scientific method", "Personal opinions", "Random theories", "Ancient beliefs"],
                        "correct": "A",
                        "explanation": f"The scientific method is the foundation of all scientific disciplines including {topic}."
                    }
                ],
                'true_false': [
                    {
                        "question": f"{topic} relies on observation and experimentation.",
                        "correct": "True",
                        "explanation": f"{topic} is based on empirical evidence gathered through observation and experimentation."
                    }
                ],
                'short_answer': [
                    {
                        "question": f"How does {topic} contribute to our understanding of the world?",
                        "answer": f"{topic} provides systematic methods to observe, analyze, and understand natural phenomena through scientific investigation.",
                        "explanation": f"This tests comprehension of {topic}'s role in scientific understanding."
                    }
                ]
            }
        }
        
        # Return category-specific templates or general ones
        return templates.get(category, self._get_general_templates(topic))
    
    def _get_general_templates(self, topic: str) -> Dict[str, List[Dict]]:
        """
        Get general question templates for any topic
        """
        return {
            'multiple_choice': [
                {
                    "question": f"What is an important aspect of studying {topic}?",
                    "options": ["Understanding key concepts", "Memorizing facts only", "Avoiding practice", "Ignoring fundamentals"],
                    "correct": "A",
                    "explanation": f"Understanding key concepts is crucial for mastering {topic}."
                },
                {
                    "question": f"How can one effectively learn {topic}?",
                    "options": ["Active engagement and practice", "Passive reading only", "Avoiding questions", "Skipping basics"],
                    "correct": "A",
                    "explanation": f"Active engagement and practice are essential for learning {topic}."
                }
            ],
            'true_false': [
                {
                    "question": f"Effective learning of {topic} requires consistent study and practice.",
                    "correct": "True",
                    "explanation": f"Consistent study and practice are key to mastering {topic}."
                }
            ],
            'short_answer': [
                {
                    "question": f"What are the main benefits of studying {topic}?",
                    "answer": f"Studying {topic} provides valuable knowledge, develops relevant skills, and enhances understanding in this important area.",
                    "explanation": f"This tests awareness of the benefits of learning {topic}."
                }
            ]
        }
    
    def _create_variation(self, templates: List[Dict], topic: str, index: int) -> Dict:
        """
        Create variations of existing templates
        """
        if not templates:
            return self._get_general_templates(topic)['multiple_choice'][0]
        
        # Use modulo to cycle through templates and create variations
        base_template = templates[index % len(templates)]
        
        # Create slight variations in wording
        variations = {
            "What is": ["What represents", "What constitutes", "What defines"],
            "important": ["crucial", "essential", "vital", "significant"],
            "fundamental": ["basic", "core", "primary", "key"],
            "concept": ["principle", "idea", "element", "aspect"]
        }
        
        # Apply variations to question text
        question = base_template["question"]
        for original, replacements in variations.items():
            if original in question:
                replacement = replacements[index % len(replacements)]
                question = question.replace(original, replacement, 1)
                break
        
        # Return modified template
        modified_template = base_template.copy()
        modified_template["question"] = question
        return modified_template
    
    def _build_question_from_template(self, template: Dict, question_id: int, 
                                    topic: str, difficulty: str) -> Dict[str, Any]:
        """
        Build a complete question object from a template
        """
        question = {
            "id": question_id,
            "question": template["question"],
            "type": template.get("type", "multiple_choice"),
            "correct_answer": template["correct"],
            "explanation": template["explanation"],
            "points": 1 if template.get("type", "multiple_choice") != "short_answer" else 2
        }
        
        # Add options for multiple choice and true/false
        if "options" in template:
            question["options"] = template["options"]
        elif question["type"] == "true_false":
            question["options"] = ["True", "False"]
        elif question["type"] == "multiple_choice":
            # Generate default options if not provided
            question["options"] = [
                f"Correct answer about {topic}",
                f"Incorrect option 1",
                f"Incorrect option 2", 
                f"Incorrect option 3"
            ]
        
        # For short answer questions
        if question["type"] == "short_answer" and "answer" in template:
            question["correct_answer"] = template["answer"]
        
        return question