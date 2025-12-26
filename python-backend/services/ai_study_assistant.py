import os
import requests
import json
from typing import List, Dict, Any
import time
import random

class AIStudyAssistant:
    def __init__(self):
        self.api_token = os.getenv('HUGGINGFACE_TOKEN')
        
        # Use models that are more likely to work and generate good content
        self.models = [
            {
                "name": "Llama-2-7b-chat",
                "url": "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf",
                "requires_auth": True
            },
            {
                "name": "Mistral-7B-Instruct",
                "url": "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.1",
                "requires_auth": False
            },
            {
                "name": "GPT-2",
                "url": "https://api-inference.huggingface.co/models/gpt2",
                "requires_auth": False
            },
            {
                "name": "Flan-T5-Large",
                "url": "https://api-inference.huggingface.co/models/google/flan-t5-large",
                "requires_auth": False
            }
        ]
        
        self.headers = {"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}
        print(f"Initialized AI Study Assistant with token: {'Yes' if self.api_token else 'No'}")
    
    def generate_study_content(self, topic: str, source_type: str = "topic") -> str:
        """Generate comprehensive study content from a topic"""
        try:
            print(f"Generating study content for: {topic}")
            
            # Create a focused prompt for study content
            prompt = self._create_study_prompt(topic)
            
            # Try to get AI-generated content
            ai_content = self._call_ai_api(prompt, max_tokens=1000)
            
            if ai_content and len(ai_content.strip()) > 100:
                print("Successfully generated AI content")
                # Check if the content is actually about the topic
                if topic.lower() in ai_content.lower() or any(word in ai_content.lower() for word in topic.lower().split()):
                    return self._format_study_content(topic, ai_content)
                else:
                    print("AI content not relevant to topic, using fallback")
                    return self._create_enhanced_fallback_content(topic)
            else:
                print("AI generation failed, using enhanced fallback")
                return self._create_enhanced_fallback_content(topic)
                
        except Exception as e:
            print(f"Error in generate_study_content: {str(e)}")
            return self._create_enhanced_fallback_content(topic)
    
    def chat_response(self, message: str, context: str = "") -> str:
        """Generate a chat response"""
        try:
            print(f"Generating chat response for: {message[:50]}...")
            
            # Create a focused prompt for chat
            prompt = self._create_chat_prompt(message, context)
            
            # Try to get AI-generated response
            ai_response = self._call_ai_api(prompt, max_tokens=300)
            
            if ai_response and len(ai_response.strip()) > 20:
                print("Successfully generated AI chat response")
                return self._clean_chat_response(ai_response)
            else:
                print("AI chat failed, using smart fallback")
                return self._create_smart_chat_response(message, context)
                
        except Exception as e:
            print(f"Error in chat_response: {str(e)}")
            return self._create_smart_chat_response(message, context)
    
    def _create_study_prompt(self, topic: str) -> str:
        """Create an effective prompt for study content generation"""
        # Create topic-specific prompts for better results
        topic_lower = topic.lower()
        
        if 'machine learning' in topic_lower or 'ai' in topic_lower:
            return f"""Write a comprehensive study guide about {topic}.

Include these sections:
- What is {topic} and why is it important?
- Key concepts and terminology
- Main algorithms and techniques
- Real-world applications and examples
- How to get started learning {topic}

Study Guide:

# {topic}

## Introduction
{topic} is"""
        
        elif any(word in topic_lower for word in ['programming', 'python', 'javascript', 'coding']):
            return f"""Create a detailed programming study guide for {topic}.

Cover:
- Basic concepts and syntax
- Important features and capabilities
- Common use cases and applications
- Best practices and tips
- Learning resources and next steps

Programming Guide:

# {topic}

## Getting Started
{topic} is"""
        
        else:
            return f"""Write educational content about {topic}.

Include:
- Clear explanation of what {topic} is
- Key concepts students should know
- Important facts and principles
- Practical examples
- Study tips

Educational Content:

# {topic}

## Overview
{topic} involves"""
    
    def _create_chat_prompt(self, message: str, context: str) -> str:
        """Create an effective prompt for chat responses"""
        context_part = f"Context: {context}. " if context else ""
        return f"""{context_part}Student question: {message}

Helpful answer: """
    
    def _call_ai_api(self, prompt: str, max_tokens: int = 500) -> str:
        """Call Hugging Face API with fallback models"""
        
        for model in self.models:
            try:
                print(f"Trying model: {model['name']}")
                
                # Skip models that require auth if we don't have a token
                if model['requires_auth'] and not self.api_token:
                    print(f"Skipping {model['name']} - requires authentication")
                    continue
                
                payload = {
                    "inputs": prompt,
                    "parameters": {
                        "max_new_tokens": max_tokens,
                        "temperature": 0.7,
                        "do_sample": True,
                        "return_full_text": False
                    }
                }
                
                response = requests.post(
                    model['url'], 
                    headers=self.headers, 
                    json=payload, 
                    timeout=30
                )
                
                print(f"Response status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"Response type: {type(result)}")
                    
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '')
                        if generated_text and len(generated_text.strip()) > 20:
                            print(f"Success with {model['name']}")
                            return generated_text.strip()
                    elif isinstance(result, dict):
                        generated_text = result.get('generated_text', '')
                        if generated_text and len(generated_text.strip()) > 20:
                            print(f"Success with {model['name']}")
                            return generated_text.strip()
                
                elif response.status_code == 503:
                    print(f"Model {model['name']} is loading, waiting...")
                    time.sleep(10)
                    continue
                else:
                    print(f"Error {response.status_code}: {response.text}")
                    
            except Exception as e:
                print(f"Error with {model['name']}: {str(e)}")
                continue
        
        print("All models failed")
        return ""
    
    def _format_study_content(self, topic: str, content: str) -> str:
        """Format AI-generated content into proper study material"""
        formatted = f"""# Study Guide: {topic}

## AI-Generated Content

{content}

---

## Study Tips
✓ Review these concepts regularly
✓ Create flashcards for key terms
✓ Practice with examples
✓ Connect ideas to real-world applications

## Next Steps
• Find additional resources for deeper learning
• Discuss topics with peers or instructors
• Test your understanding with practice questions
• Apply concepts through hands-on exercises

*Generated by AI Study Assistant - Always verify information with authoritative sources*
"""
        return formatted
    
    def _create_enhanced_fallback_content(self, topic: str) -> str:
        """Create intelligent fallback content based on topic analysis"""
        
        # Analyze topic to provide relevant content
        topic_lower = topic.lower()
        
        if any(word in topic_lower for word in ['machine learning', 'ai', 'artificial intelligence', 'neural network', 'deep learning', 'data science']):
            return self._ai_ml_fallback_content(topic)
        elif any(word in topic_lower for word in ['math', 'calculus', 'algebra', 'geometry']):
            return self._math_fallback_content(topic)
        elif any(word in topic_lower for word in ['science', 'physics', 'chemistry', 'biology']):
            return self._science_fallback_content(topic)
        elif any(word in topic_lower for word in ['history', 'war', 'ancient', 'medieval']):
            return self._history_fallback_content(topic)
        elif any(word in topic_lower for word in ['programming', 'code', 'software', 'computer']):
            return self._programming_fallback_content(topic)
        else:
            return self._general_fallback_content(topic)
    
    def _math_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} is a fundamental area of mathematics that involves systematic problem-solving and logical reasoning.

## Key Concepts
• **Definitions**: Understanding precise mathematical terminology
• **Formulas**: Essential equations and their applications
• **Problem-solving strategies**: Step-by-step approaches
• **Proofs**: Logical reasoning and mathematical arguments

## Study Approach
1. **Master the basics**: Ensure you understand fundamental concepts
2. **Practice regularly**: Work through various problem types
3. **Show your work**: Always write out solution steps clearly
4. **Check answers**: Verify solutions make sense in context

## Important Tips
• Start with simple examples before tackling complex problems
• Draw diagrams when applicable to visualize concepts
• Practice mental math to improve calculation speed
• Review mistakes to understand where errors occurred

## Applications
{topic} has practical applications in engineering, science, economics, and everyday problem-solving.

*Study systematically and practice consistently for best results*
"""
    
    def _science_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} explores the natural world through observation, experimentation, and analysis.

## Key Areas of Study
• **Fundamental principles**: Core laws and theories
• **Scientific method**: Hypothesis, experimentation, analysis
• **Key terminology**: Essential vocabulary and definitions
• **Real-world applications**: How concepts apply to everyday life

## Study Strategies
1. **Understand concepts**: Focus on "why" not just "what"
2. **Visual learning**: Use diagrams, charts, and models
3. **Hands-on practice**: Conduct experiments when possible
4. **Connect ideas**: Link new concepts to previous knowledge

## Important Elements
• Observe patterns and relationships in natural phenomena
• Practice problem-solving with scientific reasoning
• Learn to interpret data and draw conclusions
• Understand the historical development of key discoveries

## Applications
{topic} principles are used in technology, medicine, environmental science, and many other fields.

*Science is best learned through active engagement and curiosity*
"""
    
    def _history_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} examines past events, their causes, consequences, and significance to human civilization.

## Key Elements to Study
• **Timeline**: Chronological sequence of important events
• **Key figures**: Important people and their contributions
• **Causes and effects**: Understanding why events happened
• **Historical context**: Social, political, and economic factors

## Study Methods
1. **Create timelines**: Organize events chronologically
2. **Analyze sources**: Examine primary and secondary documents
3. **Make connections**: Link events to broader historical patterns
4. **Multiple perspectives**: Consider different viewpoints

## Critical Thinking
• Evaluate the reliability of historical sources
• Understand bias in historical accounts
• Analyze cause-and-effect relationships
• Compare different historical interpretations

## Significance
Understanding {topic} helps us comprehend current events and make informed decisions about the future.

*History teaches us about human nature and the consequences of actions*
"""
    
    def _programming_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} involves creating instructions for computers to solve problems and automate tasks.

## Core Concepts
• **Syntax**: Proper language structure and rules
• **Logic**: Problem-solving and algorithmic thinking
• **Data structures**: Ways to organize and store information
• **Best practices**: Writing clean, efficient, maintainable code

## Learning Approach
1. **Start with basics**: Understand fundamental concepts first
2. **Practice coding**: Write programs regularly to build skills
3. **Debug systematically**: Learn to find and fix errors
4. **Read others' code**: Study well-written examples

## Essential Skills
• Breaking complex problems into smaller parts
• Understanding program flow and control structures
• Working with variables, functions, and objects
• Testing and debugging code effectively

## Applications
{topic} is used in web development, mobile apps, data analysis, artificial intelligence, and countless other fields.

*Programming is learned best through hands-on practice and experimentation*
"""
    
    def _ai_ml_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} is a rapidly evolving field that enables computers to learn and make decisions from data without being explicitly programmed for every task.

## Core Concepts
• **Algorithms**: Mathematical procedures that enable learning from data
• **Training Data**: Information used to teach machine learning models
• **Models**: Mathematical representations that make predictions or decisions
• **Features**: Individual measurable properties of observed phenomena
• **Supervised vs Unsupervised Learning**: Different approaches to learning from data

## Key Areas of Study
• **Data Preprocessing**: Cleaning and preparing data for analysis
• **Model Selection**: Choosing appropriate algorithms for specific problems
• **Training Process**: How models learn patterns from data
• **Evaluation Metrics**: Measuring model performance and accuracy
• **Overfitting/Underfitting**: Understanding model complexity and generalization

## Common Algorithms
• **Linear Regression**: Predicting continuous values
• **Decision Trees**: Making decisions through branching logic
• **Neural Networks**: Mimicking brain-like learning processes
• **Clustering**: Grouping similar data points together
• **Classification**: Categorizing data into predefined classes

## Practical Applications
• **Image Recognition**: Identifying objects in photos
• **Natural Language Processing**: Understanding and generating text
• **Recommendation Systems**: Suggesting products or content
• **Predictive Analytics**: Forecasting future trends
• **Autonomous Systems**: Self-driving cars and robotics

## Study Approach
1. **Mathematical Foundation**: Understand statistics, linear algebra, and calculus
2. **Programming Skills**: Learn Python, R, or other data science languages
3. **Hands-on Practice**: Work with real datasets and implement algorithms
4. **Theory and Practice**: Balance conceptual understanding with practical application
5. **Stay Current**: Follow latest research and industry developments

## Essential Tools and Libraries
• **Python**: NumPy, Pandas, Scikit-learn, TensorFlow, PyTorch
• **R**: Comprehensive statistical computing environment
• **Jupyter Notebooks**: Interactive development and documentation
• **Cloud Platforms**: AWS, Google Cloud, Azure for scalable computing

## Career Paths
• **Data Scientist**: Extracting insights from complex datasets
• **Machine Learning Engineer**: Building and deploying ML systems
• **AI Researcher**: Advancing the theoretical foundations
• **Product Manager**: Integrating AI into business solutions

*Machine Learning combines mathematics, computer science, and domain expertise to solve real-world problems*
"""
    
    def _general_fallback_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## Overview
{topic} is an important subject that requires systematic study and understanding.

## Key Learning Areas
• **Fundamental concepts**: Core principles and ideas
• **Terminology**: Important vocabulary and definitions
• **Applications**: How concepts are used in practice
• **Connections**: Relationships to other subjects

## Effective Study Strategies
1. **Active reading**: Take notes and ask questions
2. **Spaced repetition**: Review material regularly over time
3. **Practice application**: Use concepts in different contexts
4. **Teach others**: Explain concepts to reinforce understanding

## Study Tips
• Break complex topics into manageable chunks
• Use multiple learning methods (visual, auditory, kinesthetic)
• Connect new information to what you already know
• Seek help when concepts are unclear

## Critical Thinking
• Analyze information from multiple sources
• Question assumptions and evaluate evidence
• Consider different perspectives and viewpoints
• Apply knowledge to solve real-world problems

## Next Steps
Continue exploring {topic} through additional resources, practice exercises, and real-world applications.

*Consistent effort and curiosity are keys to mastering any subject*
"""
    
    def _clean_chat_response(self, response: str) -> str:
        """Clean and format AI chat responses"""
        # Remove any unwanted prefixes or suffixes
        response = response.strip()
        
        # Remove common AI response artifacts
        prefixes_to_remove = [
            "AI:", "Assistant:", "Bot:", "Response:", "Answer:",
            "Here's", "Here is", "The answer is", "I think"
        ]
        
        for prefix in prefixes_to_remove:
            if response.startswith(prefix):
                response = response[len(prefix):].strip()
        
        # Ensure response isn't too long
        if len(response) > 400:
            sentences = response.split('.')
            response = '. '.join(sentences[:3]) + '.'
        
        return response
    
    def _create_smart_chat_response(self, message: str, context: str) -> str:
        """Create intelligent fallback chat responses"""
        message_lower = message.lower()
        
        # Question type detection
        if any(word in message_lower for word in ['what is', 'what are', 'define', 'definition']):
            return self._definition_response(message, context)
        elif any(word in message_lower for word in ['how to', 'how do', 'how can']):
            return self._how_to_response(message, context)
        elif any(word in message_lower for word in ['why', 'reason', 'because']):
            return self._explanation_response(message, context)
        elif any(word in message_lower for word in ['example', 'examples', 'instance']):
            return self._example_response(message, context)
        elif any(word in message_lower for word in ['practice', 'exercise', 'question']):
            return self._practice_response(message, context)
        else:
            return self._general_response(message, context)
    
    def _definition_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"That's a great question about definitions{context_part}! To properly explain this concept, I'd recommend checking your textbook or course materials for the precise definition. Key things to look for include the main characteristics, how it relates to other concepts, and any important examples or applications."
    
    def _how_to_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"For step-by-step guidance{context_part}, I suggest breaking this down into smaller parts. Start with the basics, practice with simple examples, and gradually work up to more complex scenarios. Your course materials should have detailed procedures and examples to follow."
    
    def _explanation_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Understanding the 'why' behind concepts{context_part} is crucial for deep learning! Look for the underlying principles and cause-and-effect relationships. Try connecting this to what you already know, and consider multiple perspectives or explanations."
    
    def _example_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Examples are excellent for understanding{context_part}! Look for real-world applications, case studies, or practice problems in your materials. Try creating your own examples too - this helps reinforce your understanding of the concept."
    
    def _practice_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Practice is key to mastering any subject{context_part}! Start with basic exercises and gradually increase difficulty. Review your mistakes to understand where you need improvement, and don't hesitate to ask for help when you're stuck."
    
    def _general_response(self, message: str, context: str) -> str:
        responses = [
            f"That's an interesting question! For the best answer, I'd recommend checking your course materials, textbook, or asking your instructor for detailed guidance.",
            f"Great question! To explore this topic thoroughly, try looking at multiple sources and examples. Breaking complex ideas into smaller parts often helps with understanding.",
            f"I appreciate your curiosity! For comprehensive information on this topic, your textbook and course notes are excellent starting points. Don't forget to practice applying the concepts too.",
            f"Excellent question! The best approach is often to start with the fundamentals and build up your understanding step by step. Practice and repetition are key to mastery."
        ]
        return random.choice(responses)