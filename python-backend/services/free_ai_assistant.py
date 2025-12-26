import os
import requests
import json
from typing import List, Dict, Any
import time
import random
from .local_ai_fallback import LocalAIFallback

class FreeAIAssistant:
    def __init__(self):
        self.api_token = os.getenv('HUGGINGFACE_TOKEN')
        
        # Use completely free models that don't require authentication
        self.free_models = [
            {
                "name": "Flan-T5-Base",
                "url": "https://api-inference.huggingface.co/models/google/flan-t5-base",
                "type": "text2text"
            },
            {
                "name": "BART-Large-CNN", 
                "url": "https://api-inference.huggingface.co/models/facebook/bart-large-cnn",
                "type": "summarization"
            },
            {
                "name": "T5-Small",
                "url": "https://api-inference.huggingface.co/models/t5-small", 
                "type": "text2text"
            }
        ]
        
        # Alternative free text generation models
        self.text_gen_models = [
            {
                "name": "DistilBERT-Base",
                "url": "https://api-inference.huggingface.co/models/distilbert-base-uncased",
                "type": "fill-mask"
            }
        ]
        
        # Initialize local fallback
        self.local_fallback = LocalAIFallback()
        
        print(f"🚀 Initialized Free AI Assistant")
        print(f"🔑 Token available: {'Yes' if self.api_token else 'No'}")
        print(f"📋 Free models available: {len(self.free_models)}")
        print(f"🏠 Local fallback ready: Yes")
    
    def generate_study_content(self, topic: str, source_type: str = "topic") -> str:
        """Generate comprehensive study content from a topic"""
        try:
            print(f"📚 Generating study content for: {topic}")
            
            # Try AI generation with free models
            ai_content = self._generate_with_free_models(topic, content_type="study")
            
            if ai_content and len(ai_content.strip()) > 50:
                print("✅ Successfully generated AI content")
                return self._format_study_content(topic, ai_content, is_ai=True)
            else:
                print("⚠️ AI generation failed, using local AI fallback")
                return self.local_fallback.generate_study_content(topic)
                
        except Exception as e:
            print(f"❌ Error in generate_study_content: {str(e)}")
            return self._create_topic_specific_content(topic)
    
    def chat_response(self, message: str, context: str = "") -> str:
        """Generate a chat response"""
        try:
            print(f"💬 Generating chat response for: {message[:50]}...")
            
            # Try AI generation with free models
            ai_response = self._generate_with_free_models(message, content_type="chat", context=context)
            
            if ai_response and len(ai_response.strip()) > 15:
                print("✅ Successfully generated AI chat response")
                return self._clean_response(ai_response)
            else:
                print("⚠️ AI chat failed, using local AI fallback")
                return self.local_fallback.generate_chat_response(message, context)
                
        except Exception as e:
            print(f"❌ Error in chat_response: {str(e)}")
            return self._create_intelligent_response(message, context)
    
    def _generate_with_free_models(self, input_text: str, content_type: str = "study", context: str = "") -> str:
        """Try to generate content using free Hugging Face models"""
        
        if content_type == "study":
            prompts = self._create_study_prompts(input_text)
        else:
            prompts = self._create_chat_prompts(input_text, context)
        
        # Try each model with different prompts
        for model in self.free_models:
            for prompt in prompts:
                try:
                    result = self._call_free_api(model, prompt)
                    if result and len(result.strip()) > 20:
                        print(f"✅ Success with {model['name']}")
                        return result
                except Exception as e:
                    print(f"⚠️ Error with {model['name']}: {str(e)}")
                    continue
        
        print("❌ All free models failed")
        return ""
    
    def _create_study_prompts(self, topic: str) -> List[str]:
        """Create effective prompts for study content generation"""
        return [
            f"Explain {topic} in detail with key concepts and examples:",
            f"Create a study guide for {topic} including main points:",
            f"What are the important aspects of {topic} that students should know?",
            f"Summarize the key concepts of {topic}:",
            f"Describe {topic} and its applications:"
        ]
    
    def _create_chat_prompts(self, message: str, context: str) -> List[str]:
        """Create effective prompts for chat responses"""
        prompts = [
            f"Answer this question: {message}",
            f"Explain: {message}",
            f"Question: {message} Answer:",
            f"Help with: {message}"
        ]
        
        if context:
            prompts.insert(0, f"In the context of {context}, answer: {message}")
        
        return prompts
    
    def _call_free_api(self, model: Dict, prompt: str) -> str:
        """Call Hugging Face API with proper authentication"""
        try:
            print(f"🔄 Trying {model['name']} with prompt: {prompt[:50]}...")
            
            # Prepare payload based on model type
            if model['type'] == 'text2text':
                payload = {
                    "inputs": prompt,
                    "parameters": {
                        "max_length": 200,
                        "temperature": 0.7,
                        "do_sample": True
                    }
                }
            elif model['type'] == 'summarization':
                payload = {
                    "inputs": f"Summarize and explain: {prompt}",
                    "parameters": {
                        "max_length": 150,
                        "min_length": 50
                    }
                }
            else:
                payload = {"inputs": prompt}
            
            # Prepare headers with authentication
            headers = {
                'Content-Type': 'application/json'
            }
            
            # Add authorization header if token is available
            if self.api_token:
                headers['Authorization'] = f'Bearer {self.api_token}'
            
            # Make request with proper headers
            response = requests.post(
                model['url'],
                json=payload,
                headers=headers,
                timeout=15
            )
            
            print(f"📡 Response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                
                # Handle different response formats
                if isinstance(result, list) and len(result) > 0:
                    if isinstance(result[0], dict):
                        # For text generation models
                        generated_text = result[0].get('generated_text', '') or result[0].get('summary_text', '')
                    else:
                        generated_text = str(result[0])
                elif isinstance(result, dict):
                    generated_text = result.get('generated_text', '') or result.get('summary_text', '')
                else:
                    generated_text = str(result)
                
                if generated_text and len(generated_text.strip()) > 10:
                    return generated_text.strip()
                else:
                    print(f"⚠️ Empty or short response from {model['name']}")
                    
            elif response.status_code == 503:
                print(f"⏳ Model {model['name']} is loading...")
                time.sleep(5)
                return ""
            else:
                print(f"❌ Error {response.status_code}: {response.text[:100]}")
                
        except requests.exceptions.Timeout:
            print(f"⏰ Timeout with {model['name']}")
        except Exception as e:
            print(f"💥 Error with {model['name']}: {str(e)}")
        
        return ""
    
    def _format_study_content(self, topic: str, content: str, is_ai: bool = False) -> str:
        """Format content into proper study material"""
        
        # Clean up the content
        content = content.strip()
        
        # Remove prompt artifacts
        if content.startswith(topic):
            content = content[len(topic):].strip()
        
        # Remove common prefixes
        prefixes = ["is", "involves", "refers to", "means", ":", "-"]
        for prefix in prefixes:
            if content.startswith(prefix):
                content = content[len(prefix):].strip()
        
        ai_badge = "🤖 AI-Generated" if is_ai else "📚 Enhanced"
        
        formatted = f"""# Study Guide: {topic}

## {ai_badge} Content

{content}

---

## 📝 Key Study Areas

### Core Concepts
• Fundamental principles and definitions
• Important terminology and vocabulary
• Key relationships and connections

### Practical Applications
• Real-world uses and examples
• Problem-solving approaches
• Current trends and developments

### Study Strategies
• **Active Learning**: Engage with material through questions
• **Practice**: Apply concepts through exercises and examples
• **Review**: Regular repetition to reinforce understanding
• **Connect**: Link new information to existing knowledge

## 🎯 Learning Objectives
By studying {topic}, you should be able to:
• Understand the fundamental concepts
• Apply knowledge to solve problems
• Explain key principles to others
• Recognize real-world applications

## 📚 Additional Resources
• Textbooks and academic papers
• Online courses and tutorials
• Practice exercises and quizzes
• Discussion forums and study groups

*Generated by Free AI Study Assistant - Always verify information with authoritative sources*
"""
        return formatted
    
    def _create_topic_specific_content(self, topic: str) -> str:
        """Create intelligent topic-specific content"""
        topic_lower = topic.lower()
        
        # Machine Learning and AI
        if any(word in topic_lower for word in ['machine learning', 'ai', 'artificial intelligence', 'neural network', 'deep learning', 'data science']):
            return self._create_ml_content(topic)
        
        # Programming and Computer Science
        elif any(word in topic_lower for word in ['programming', 'python', 'javascript', 'java', 'coding', 'software', 'computer science']):
            return self._create_programming_content(topic)
        
        # Mathematics
        elif any(word in topic_lower for word in ['math', 'calculus', 'algebra', 'geometry', 'statistics', 'probability']):
            return self._create_math_content(topic)
        
        # Sciences
        elif any(word in topic_lower for word in ['physics', 'chemistry', 'biology', 'science']):
            return self._create_science_content(topic)
        
        # History and Social Sciences
        elif any(word in topic_lower for word in ['history', 'war', 'ancient', 'medieval', 'politics', 'economics']):
            return self._create_history_content(topic)
        
        # Default general content
        else:
            return self._create_general_content(topic)
    
    def _create_ml_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### What is {topic}?
{topic} is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed for every task.

### Core Concepts
• **Algorithms**: Mathematical procedures for learning patterns from data
• **Training Data**: Information used to teach machine learning models
• **Features**: Individual measurable properties of the data
• **Models**: Mathematical representations that make predictions
• **Supervised Learning**: Learning with labeled examples
• **Unsupervised Learning**: Finding patterns in unlabeled data

### Key Algorithms
• **Linear Regression**: Predicting continuous numerical values
• **Decision Trees**: Making decisions through branching logic
• **Neural Networks**: Mimicking brain-like learning processes
• **K-Means Clustering**: Grouping similar data points
• **Support Vector Machines**: Classification with optimal boundaries

### Real-World Applications
• **Image Recognition**: Identifying objects in photos and videos
• **Natural Language Processing**: Understanding and generating text
• **Recommendation Systems**: Suggesting products or content
• **Fraud Detection**: Identifying suspicious transactions
• **Autonomous Vehicles**: Self-driving car navigation
• **Medical Diagnosis**: Analyzing medical images and data

### Getting Started
1. **Mathematics Foundation**: Statistics, linear algebra, calculus
2. **Programming Skills**: Python (NumPy, Pandas, Scikit-learn)
3. **Data Handling**: Learn to clean and prepare datasets
4. **Practice Projects**: Work with real datasets
5. **Online Courses**: Coursera, edX, Udacity offerings

### Career Opportunities
• Data Scientist
• Machine Learning Engineer
• AI Researcher
• Business Intelligence Analyst
• Product Manager (AI/ML)

### Study Tips
• Start with simple algorithms before complex ones
• Practice with real datasets from Kaggle
• Join ML communities and forums
• Build a portfolio of projects
• Stay updated with latest research papers

*Machine Learning combines mathematics, statistics, and computer science to solve real-world problems*
"""
    
    def _create_programming_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### What is {topic}?
{topic} involves writing instructions for computers to solve problems, automate tasks, and create applications.

### Fundamental Concepts
• **Syntax**: Rules and structure of the programming language
• **Variables**: Storing and manipulating data
• **Functions**: Reusable blocks of code
• **Control Structures**: If statements, loops, and conditionals
• **Data Structures**: Arrays, lists, objects, and databases
• **Algorithms**: Step-by-step problem-solving procedures

### Core Programming Principles
• **Problem Decomposition**: Breaking complex problems into smaller parts
• **Abstraction**: Hiding complex implementation details
• **Modularity**: Creating reusable and maintainable code
• **Testing**: Verifying code works correctly
• **Debugging**: Finding and fixing errors

### Popular Programming Languages
• **Python**: Versatile, beginner-friendly, great for data science
• **JavaScript**: Web development, both frontend and backend
• **Java**: Enterprise applications, Android development
• **C++**: System programming, game development
• **SQL**: Database queries and management

### Development Process
1. **Planning**: Understand requirements and design solution
2. **Coding**: Write the actual program code
3. **Testing**: Check for bugs and edge cases
4. **Debugging**: Fix any issues found
5. **Documentation**: Explain how the code works
6. **Maintenance**: Update and improve over time

### Best Practices
• Write clean, readable code with meaningful names
• Comment your code to explain complex logic
• Use version control (Git) to track changes
• Test your code thoroughly
• Follow coding standards and conventions

### Career Paths
• Software Developer
• Web Developer
• Mobile App Developer
• DevOps Engineer
• Software Architect

### Learning Resources
• Online coding platforms (Codecademy, freeCodeCamp)
• Practice websites (LeetCode, HackerRank)
• Open source projects on GitHub
• Programming books and tutorials
• Coding bootcamps and courses

*Programming is learned best through hands-on practice and building real projects*
"""
    
    def _create_math_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### What is {topic}?
{topic} is a branch of mathematics that involves systematic problem-solving, logical reasoning, and abstract thinking.

### Key Components
• **Definitions**: Precise mathematical terminology and concepts
• **Theorems**: Proven mathematical statements and principles
• **Formulas**: Mathematical expressions and equations
• **Proofs**: Logical arguments demonstrating truth
• **Applications**: Real-world uses and problem-solving

### Study Approach
1. **Understand Concepts**: Focus on "why" not just "how"
2. **Practice Problems**: Work through various examples
3. **Show Your Work**: Write out all solution steps
4. **Check Answers**: Verify solutions make sense
5. **Learn from Mistakes**: Understand where errors occur

### Problem-Solving Strategies
• Read problems carefully and identify what's asked
• Draw diagrams or visual representations when helpful
• Break complex problems into smaller steps
• Look for patterns and relationships
• Use multiple methods to verify answers

### Mathematical Reasoning
• **Logical Thinking**: Following step-by-step reasoning
• **Pattern Recognition**: Identifying mathematical relationships
• **Abstract Thinking**: Working with general concepts
• **Proof Techniques**: Direct, indirect, and contradiction methods

### Real-World Applications
• Engineering and physics calculations
• Financial modeling and economics
• Computer science and algorithms
• Statistics and data analysis
• Architecture and design

### Study Tips
• Practice regularly, not just before exams
• Form study groups to discuss problems
• Use online resources and video tutorials
• Create formula sheets and reference guides
• Seek help from teachers or tutors when stuck

### Common Challenges
• **Anxiety**: Practice relaxation and confidence-building
• **Memorization**: Focus on understanding over rote learning
• **Word Problems**: Practice translating English to math
• **Abstract Concepts**: Use concrete examples and visualizations

*Mathematics builds logical thinking skills valuable in many fields*
"""
    
    def _create_science_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### What is {topic}?
{topic} is the systematic study of the natural world through observation, experimentation, and analysis.

### Scientific Method
• **Observation**: Noticing patterns in the natural world
• **Hypothesis**: Proposing explanations for observations
• **Experimentation**: Testing hypotheses through controlled studies
• **Analysis**: Interpreting data and drawing conclusions
• **Theory**: Well-supported explanations for natural phenomena

### Key Concepts
• **Laws**: Descriptions of natural phenomena that always occur
• **Theories**: Comprehensive explanations supported by evidence
• **Models**: Simplified representations of complex systems
• **Variables**: Factors that can change in experiments
• **Controls**: Standards for comparison in experiments

### Study Strategies
• **Visual Learning**: Use diagrams, charts, and models
• **Hands-on Practice**: Conduct experiments when possible
• **Real-world Connections**: Link concepts to everyday life
• **Concept Mapping**: Show relationships between ideas
• **Laboratory Skills**: Practice measurement and observation

### Critical Thinking
• Evaluate the quality of scientific evidence
• Distinguish between correlation and causation
• Understand limitations of scientific studies
• Consider multiple hypotheses and explanations
• Analyze experimental design and controls

### Applications
• Medical research and healthcare
• Environmental protection and sustainability
• Technology development and innovation
• Agriculture and food production
• Space exploration and astronomy

### Career Opportunities
• Research Scientist
• Laboratory Technician
• Science Teacher
• Environmental Consultant
• Medical Professional

### Study Resources
• Textbooks with clear explanations and examples
• Online simulations and virtual labs
• Science documentaries and videos
• Museum exhibits and science centers
• Peer-reviewed scientific journals

*Science helps us understand and improve the world around us*
"""
    
    def _create_history_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### What is {topic}?
{topic} examines past events, their causes, consequences, and significance to human civilization.

### Key Elements
• **Chronology**: Timeline of important events and developments
• **Causation**: Understanding why events occurred
• **Consequences**: Effects and long-term impacts
• **Context**: Social, political, and economic conditions
• **Perspectives**: Different viewpoints and interpretations

### Historical Thinking Skills
• **Chronological Reasoning**: Understanding sequence and change over time
• **Comparison**: Identifying similarities and differences
• **Crafting Arguments**: Using evidence to support claims
• **Historical Interpretation**: Analyzing different perspectives
• **Synthesis**: Combining information from multiple sources

### Study Methods
• Create detailed timelines of events
• Analyze primary source documents
• Compare different historical accounts
• Examine cause-and-effect relationships
• Consider multiple perspectives and biases

### Types of Sources
• **Primary Sources**: Documents, artifacts, and accounts from the time period
• **Secondary Sources**: Later analyses and interpretations
• **Archaeological Evidence**: Physical remains and artifacts
• **Oral Histories**: Spoken accounts and traditions

### Critical Analysis
• Evaluate reliability and bias of sources
• Consider the author's perspective and purpose
• Cross-reference multiple sources for accuracy
• Understand historical context and limitations
• Distinguish between fact and interpretation

### Modern Relevance
• Understanding current events and conflicts
• Learning from past mistakes and successes
• Appreciating cultural diversity and change
• Developing critical thinking skills
• Becoming informed citizens

### Research Skills
• Use library databases and archives
• Cite sources properly and avoid plagiarism
• Organize information chronologically and thematically
• Write clear arguments supported by evidence
• Present findings effectively

*History teaches us about human nature and helps us make informed decisions*
"""
    
    def _create_general_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} is an important subject that requires systematic study and critical thinking to master effectively.

### Key Learning Areas
• **Fundamental Concepts**: Core principles and foundational ideas
• **Terminology**: Essential vocabulary and precise definitions
• **Applications**: How concepts are used in practice
• **Connections**: Relationships to other subjects and broader knowledge

### Effective Study Strategies
1. **Active Learning**: Engage with material through questions and discussion
2. **Spaced Repetition**: Review information regularly over time
3. **Multiple Perspectives**: Examine topics from different angles
4. **Practical Application**: Use knowledge to solve problems
5. **Collaborative Learning**: Study with others and teach concepts

### Critical Thinking Skills
• Analyze information from multiple reliable sources
• Question assumptions and evaluate evidence
• Consider different perspectives and explanations
• Apply knowledge to solve novel problems
• Synthesize information to form conclusions

### Study Techniques
• Create detailed outlines and concept maps
• Use flashcards for key terms and facts
• Practice explaining concepts in your own words
• Seek connections to previously learned material
• Test understanding through practice problems

### Academic Success Tips
• Develop effective note-taking systems
• Manage time efficiently and avoid procrastination
• Seek help from instructors when needed
• Form study groups with motivated peers
• Maintain consistent study habits

### Real-World Applications
Understanding {topic} contributes to:
• Professional development and career advancement
• Informed decision-making in daily life
• Critical thinking and problem-solving skills
• Cultural literacy and global awareness
• Lifelong learning and intellectual growth

*Consistent effort and curiosity are keys to mastering any subject*
"""
    
    def _clean_response(self, response: str) -> str:
        """Clean and format AI responses"""
        response = response.strip()
        
        # Remove common AI artifacts
        artifacts = ["AI:", "Assistant:", "Bot:", "Response:", "Answer:", "Here's", "Here is", "The answer is"]
        for artifact in artifacts:
            if response.startswith(artifact):
                response = response[len(artifact):].strip()
        
        # Limit length for chat responses
        if len(response) > 300:
            sentences = response.split('.')
            if len(sentences) > 1:
                response = '. '.join(sentences[:2]) + '.'
            else:
                response = response[:300] + "..."
        
        return response
    
    def _create_intelligent_response(self, message: str, context: str) -> str:
        """Create intelligent fallback responses based on message analysis"""
        message_lower = message.lower()
        
        # Detect question type and provide appropriate response
        if any(word in message_lower for word in ['what is', 'what are', 'define', 'definition']):
            return self._definition_response(message, context)
        elif any(word in message_lower for word in ['how to', 'how do', 'how can']):
            return self._how_to_response(message, context)
        elif any(word in message_lower for word in ['why', 'reason', 'because']):
            return self._explanation_response(message, context)
        elif any(word in message_lower for word in ['example', 'examples']):
            return self._example_response(message, context)
        elif any(word in message_lower for word in ['difference', 'compare']):
            return self._comparison_response(message, context)
        else:
            return self._general_response(message, context)
    
    def _definition_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Great question about definitions{context_part}! For precise definitions, I recommend checking your textbook or reliable academic sources. Look for key characteristics, examples, and how the concept relates to others in the field."
    
    def _how_to_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Excellent 'how-to' question{context_part}! Break this into smaller steps: start with basics, practice with simple examples, then gradually increase complexity. Your course materials should have detailed procedures and examples."
    
    def _explanation_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Understanding the 'why'{context_part} is crucial! Look for underlying principles, cause-and-effect relationships, and connections to what you already know. This analytical thinking strengthens overall understanding."
    
    def _example_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Examples are excellent for learning{context_part}! Look for real-world applications in your materials, and try creating your own examples. This active approach helps reinforce understanding."
    
    def _comparison_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Comparing concepts{context_part} deepens understanding! Create a chart listing similarities and differences. Consider when each concept applies best and how they relate to each other."
    
    def _general_response(self, message: str, context: str) -> str:
        responses = [
            "That's a thoughtful question! For comprehensive information, consult your textbook and course materials. Breaking complex topics into smaller parts often makes them easier to understand.",
            "Great question! Start with fundamental concepts and build understanding step by step. Don't hesitate to ask your instructor for clarification on challenging topics.",
            "Interesting question! For detailed explanations, your course materials are the best starting point. Try connecting new information to what you already know.",
            "Excellent curiosity! Consider multiple sources and perspectives. Active engagement through discussion and practice enhances learning."
        ]
        return random.choice(responses)