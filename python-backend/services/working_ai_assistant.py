import os
import requests
import json
from typing import List, Dict, Any
import time
import random

class WorkingAIAssistant:
    def __init__(self):
        self.api_token = os.getenv('HUGGINGFACE_TOKEN')
        
        # Use working Hugging Face models with correct URLs
        self.models = [
            {
                "name": "GPT-2",
                "url": "https://api-inference.huggingface.co/models/gpt2",
                "requires_auth": False
            },
            {
                "name": "DistilGPT-2", 
                "url": "https://api-inference.huggingface.co/models/distilgpt2",
                "requires_auth": False
            },
            {
                "name": "T5-Small",
                "url": "https://api-inference.huggingface.co/models/t5-small",
                "requires_auth": False
            }
        ]
        
        # Add authenticated models if token is available
        if self.api_token:
            self.models.insert(0, {
                "name": "Llama-2-7b-chat",
                "url": "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf",
                "requires_auth": True
            })
        
        self.headers = {"Authorization": f"Bearer {self.api_token}"} if self.api_token else {}
        print(f"Initialized Working AI Assistant")
        print(f"Token available: {'Yes' if self.api_token else 'No'}")
        print(f"Available models: {len(self.models)}")
    
    def generate_study_content(self, topic: str, source_type: str = "topic") -> str:
        """Generate comprehensive study content from a topic"""
        try:
            print(f"Generating study content for: {topic}")
            
            # Try AI generation first
            ai_content = self._generate_ai_content(topic)
            
            if ai_content and len(ai_content.strip()) > 100:
                print("✅ Successfully generated AI content")
                return self._format_study_content(topic, ai_content, is_ai=True)
            else:
                print("⚠️ AI generation failed, using enhanced fallback")
                return self._create_enhanced_study_content(topic)
                
        except Exception as e:
            print(f"❌ Error in generate_study_content: {str(e)}")
            return self._create_enhanced_study_content(topic)
    
    def chat_response(self, message: str, context: str = "") -> str:
        """Generate a chat response"""
        try:
            print(f"Generating chat response for: {message[:50]}...")
            
            # Try AI generation first
            ai_response = self._generate_ai_chat_response(message, context)
            
            if ai_response and len(ai_response.strip()) > 20:
                print("✅ Successfully generated AI chat response")
                return self._clean_response(ai_response)
            else:
                print("⚠️ AI chat failed, using intelligent fallback")
                return self._create_intelligent_response(message, context)
                
        except Exception as e:
            print(f"❌ Error in chat_response: {str(e)}")
            return self._create_intelligent_response(message, context)
    
    def _generate_ai_content(self, topic: str) -> str:
        """Try to generate AI content using available models"""
        prompts = [
            f"Write a comprehensive study guide about {topic}. Include key concepts, definitions, and examples:",
            f"Create educational content about {topic}:",
            f"Explain {topic} in detail with examples:",
            f"Study notes for {topic}:"
        ]
        
        for prompt in prompts:
            result = self._call_huggingface_api(prompt, max_tokens=500)
            if result and len(result.strip()) > 50:
                return result
        
        return ""
    
    def _generate_ai_chat_response(self, message: str, context: str) -> str:
        """Try to generate AI chat response"""
        prompts = [
            f"Question: {message}\nAnswer:",
            f"Student asks: {message}\nTeacher responds:",
            f"Q: {message}\nA:",
            f"{message}\nExplanation:"
        ]
        
        if context:
            prompts.insert(0, f"Context: {context}\nQuestion: {message}\nAnswer:")
        
        for prompt in prompts:
            result = self._call_huggingface_api(prompt, max_tokens=200)
            if result and len(result.strip()) > 15:
                return result
        
        return ""
    
    def _call_huggingface_api(self, prompt: str, max_tokens: int = 300) -> str:
        """Call Hugging Face API with multiple model fallbacks"""
        
        for model in self.models:
            try:
                print(f"🔄 Trying model: {model['name']}")
                
                # Skip authenticated models if no token
                if model['requires_auth'] and not self.api_token:
                    print(f"⏭️ Skipping {model['name']} - requires authentication")
                    continue
                
                # Prepare request
                headers = self.headers if model['requires_auth'] else {}
                
                payload = {
                    "inputs": prompt,
                    "parameters": {
                        "max_new_tokens": max_tokens,
                        "temperature": 0.7,
                        "do_sample": True,
                        "return_full_text": False
                    }
                }
                
                # Make request with timeout
                response = requests.post(
                    model['url'], 
                    headers=headers, 
                    json=payload, 
                    timeout=20
                )
                
                print(f"📡 Response status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Handle different response formats
                    generated_text = ""
                    if isinstance(result, list) and len(result) > 0:
                        generated_text = result[0].get('generated_text', '')
                    elif isinstance(result, dict):
                        generated_text = result.get('generated_text', '')
                    
                    if generated_text and len(generated_text.strip()) > 10:
                        print(f"✅ Success with {model['name']}")
                        return generated_text.strip()
                    else:
                        print(f"⚠️ Empty response from {model['name']}")
                
                elif response.status_code == 503:
                    print(f"⏳ Model {model['name']} is loading, waiting 10s...")
                    time.sleep(10)
                    
                    # Retry once after waiting
                    response = requests.post(
                        model['url'], 
                        headers=headers, 
                        json=payload, 
                        timeout=20
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        if isinstance(result, list) and len(result) > 0:
                            generated_text = result[0].get('generated_text', '')
                            if generated_text and len(generated_text.strip()) > 10:
                                print(f"✅ Success with {model['name']} after retry")
                                return generated_text.strip()
                
                else:
                    print(f"❌ Error {response.status_code} from {model['name']}: {response.text[:100]}")
                    
            except requests.exceptions.Timeout:
                print(f"⏰ Timeout with {model['name']}")
                continue
            except requests.exceptions.RequestException as e:
                print(f"🔌 Network error with {model['name']}: {str(e)}")
                continue
            except Exception as e:
                print(f"💥 Unexpected error with {model['name']}: {str(e)}")
                continue
        
        print("❌ All models failed")
        return ""
    
    def _format_study_content(self, topic: str, content: str, is_ai: bool = False) -> str:
        """Format content into proper study material"""
        
        # Clean up the content
        content = content.strip()
        
        # Remove common AI artifacts
        artifacts = ["AI:", "Assistant:", "Here's", "Here is", "The answer is"]
        for artifact in artifacts:
            if content.startswith(artifact):
                content = content[len(artifact):].strip()
        
        ai_badge = "🤖 AI-Generated" if is_ai else "📚 Enhanced"
        
        formatted = f"""# Study Guide: {topic}

## {ai_badge} Content

{content}

---

## 📝 Study Tips
• **Active Reading**: Take notes while studying
• **Spaced Repetition**: Review material regularly
• **Practice Application**: Use concepts in different contexts
• **Teach Others**: Explain concepts to reinforce understanding

## 🎯 Next Steps
• Create flashcards for key terms
• Find additional examples and practice problems
• Connect this topic to related subjects
• Test your knowledge with practice questions

## 🔍 Study Methods
• **Visual**: Create diagrams and mind maps
• **Auditory**: Discuss topics or listen to explanations
• **Kinesthetic**: Practice hands-on applications
• **Reading/Writing**: Summarize and take detailed notes

*Generated by AI Study Assistant - Always verify information with authoritative sources*
"""
        return formatted
    
    def _create_enhanced_study_content(self, topic: str) -> str:
        """Create intelligent fallback study content"""
        topic_lower = topic.lower()
        
        # Determine subject area
        if any(word in topic_lower for word in ['math', 'calculus', 'algebra', 'geometry', 'statistics']):
            return self._create_math_content(topic)
        elif any(word in topic_lower for word in ['physics', 'chemistry', 'biology', 'science']):
            return self._create_science_content(topic)
        elif any(word in topic_lower for word in ['history', 'war', 'ancient', 'medieval', 'revolution']):
            return self._create_history_content(topic)
        elif any(word in topic_lower for word in ['programming', 'code', 'software', 'computer', 'python', 'java']):
            return self._create_programming_content(topic)
        elif any(word in topic_lower for word in ['literature', 'english', 'writing', 'poetry', 'novel']):
            return self._create_literature_content(topic)
        elif any(word in topic_lower for word in ['economics', 'business', 'finance', 'market']):
            return self._create_economics_content(topic)
        else:
            return self._create_general_content(topic)
    
    def _create_math_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} is a fundamental mathematical concept that requires systematic understanding and practice.

### Key Components
• **Definitions**: Precise mathematical terminology and notation
• **Formulas**: Essential equations and their derivations
• **Properties**: Important characteristics and relationships
• **Applications**: Real-world uses and problem-solving contexts

### Study Approach
1. **Master Prerequisites**: Ensure you understand foundational concepts
2. **Learn Definitions**: Memorize key terms and their meanings
3. **Understand Proofs**: Follow logical reasoning step-by-step
4. **Practice Problems**: Work through various examples and exercises
5. **Apply Concepts**: Use knowledge to solve real-world problems

### Problem-Solving Strategy
• Read problems carefully and identify what's being asked
• Draw diagrams or visual representations when helpful
• Break complex problems into smaller, manageable steps
• Show all work clearly and check your answers
• Learn from mistakes by understanding where errors occurred

### Common Applications
{topic} appears in engineering, physics, computer science, economics, and many other fields.

### Practice Tips
• Start with simple examples before attempting complex problems
• Use multiple methods to solve the same problem when possible
• Create your own practice problems to test understanding
• Form study groups to discuss challenging concepts
"""
    
    def _create_science_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} is a scientific concept that helps us understand the natural world through observation and experimentation.

### Core Elements
• **Fundamental Principles**: Basic laws and theories
• **Scientific Method**: Hypothesis formation and testing
• **Key Terminology**: Essential vocabulary and definitions
• **Experimental Evidence**: Supporting data and observations

### Learning Strategy
1. **Conceptual Understanding**: Focus on "why" things happen
2. **Visual Learning**: Use diagrams, models, and animations
3. **Hands-on Experience**: Conduct experiments when possible
4. **Real-world Connections**: Link concepts to everyday phenomena
5. **Pattern Recognition**: Identify relationships and trends

### Study Methods
• Create concept maps to show relationships between ideas
• Use analogies to connect new concepts to familiar experiences
• Practice explaining concepts in your own words
• Work through example problems and case studies
• Review laboratory procedures and safety protocols

### Applications
{topic} has practical applications in medicine, technology, environmental science, and industry.

### Critical Thinking
• Evaluate the quality and reliability of scientific evidence
• Understand the difference between correlation and causation
• Consider multiple hypotheses and explanations
• Analyze experimental design and potential sources of error
"""
    
    def _create_programming_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} involves creating instructions for computers to solve problems and automate tasks efficiently.

### Core Concepts
• **Syntax**: Proper language structure and grammar rules
• **Logic**: Problem-solving and algorithmic thinking
• **Data Structures**: Ways to organize and manipulate information
• **Best Practices**: Writing clean, efficient, and maintainable code

### Learning Path
1. **Understand Basics**: Learn fundamental concepts and syntax
2. **Practice Coding**: Write programs regularly to build muscle memory
3. **Debug Systematically**: Develop skills to find and fix errors
4. **Read Code**: Study well-written examples from others
5. **Build Projects**: Apply knowledge to create real applications

### Development Skills
• Breaking complex problems into smaller, manageable parts
• Understanding program flow and control structures
• Working with variables, functions, and objects effectively
• Testing code thoroughly and handling edge cases
• Using version control and collaborative development tools

### Problem-Solving Approach
• Understand the problem requirements clearly
• Plan your solution before writing code
• Start with a simple version and add complexity gradually
• Test frequently and debug systematically
• Refactor code to improve readability and efficiency

### Career Applications
{topic} is essential in web development, mobile apps, data science, artificial intelligence, and software engineering.
"""
    
    def _create_history_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} examines past events, their causes, consequences, and lasting impact on human civilization.

### Key Elements
• **Chronology**: Timeline of important events and developments
• **Key Figures**: Influential people and their contributions
• **Causes and Effects**: Understanding why events occurred and their results
• **Historical Context**: Social, political, and economic conditions

### Study Methods
1. **Create Timelines**: Organize events in chronological order
2. **Analyze Sources**: Examine primary and secondary documents
3. **Multiple Perspectives**: Consider different viewpoints and interpretations
4. **Cause and Effect**: Trace relationships between events
5. **Historical Significance**: Evaluate long-term impact and importance

### Critical Analysis
• Evaluate the reliability and bias of historical sources
• Understand how historical accounts can vary based on perspective
• Analyze the role of geography, economics, and culture in shaping events
• Compare different historical interpretations and explanations
• Consider how past events influence present-day situations

### Research Skills
• Use primary sources like documents, letters, and artifacts
• Consult multiple secondary sources for different perspectives
• Verify information through cross-referencing reliable sources
• Understand the difference between fact and interpretation
• Develop skills in historical argumentation and evidence evaluation

### Modern Relevance
Understanding {topic} helps us comprehend current events, cultural patterns, and human behavior.
"""
    
    def _create_literature_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} explores human experience through written works, examining themes, techniques, and cultural significance.

### Literary Elements
• **Plot and Structure**: How stories are organized and developed
• **Character Development**: How authors create and evolve characters
• **Themes**: Universal ideas and messages explored in the work
• **Literary Devices**: Techniques like symbolism, metaphor, and irony

### Analysis Approach
1. **Close Reading**: Examine text carefully for meaning and technique
2. **Context Understanding**: Consider historical and cultural background
3. **Theme Identification**: Recognize major ideas and messages
4. **Style Analysis**: Examine author's writing techniques and choices
5. **Personal Response**: Develop your own interpretation and opinions

### Critical Thinking
• Analyze how literary elements work together to create meaning
• Compare different works and identify common themes or techniques
• Understand how historical context influences literary works
• Evaluate different critical interpretations and perspectives
• Develop skills in literary argumentation and textual evidence

### Writing Skills
• Practice close reading and textual analysis
• Learn to support arguments with specific evidence from texts
• Develop clear thesis statements and organized essays
• Use proper literary terminology and citation methods
• Express personal responses while maintaining academic objectivity

### Cultural Impact
{topic} reflects and shapes cultural values, social issues, and human understanding across time periods.
"""
    
    def _create_economics_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} examines how individuals, businesses, and societies make decisions about allocating scarce resources.

### Core Principles
• **Supply and Demand**: How prices are determined in markets
• **Opportunity Cost**: The value of the next best alternative
• **Market Structures**: Different types of competitive environments
• **Economic Indicators**: Measures of economic performance and health

### Key Concepts
1. **Microeconomics**: Individual and business decision-making
2. **Macroeconomics**: Economy-wide phenomena and policies
3. **Market Efficiency**: How well markets allocate resources
4. **Government Role**: Regulation, taxation, and public policy
5. **International Trade**: Global economic relationships and exchange

### Analytical Skills
• Use graphs and models to understand economic relationships
• Analyze cause-and-effect relationships in economic systems
• Evaluate the costs and benefits of different policy options
• Understand how economic theory applies to real-world situations
• Interpret economic data and statistical information

### Real-World Applications
• Personal finance and investment decisions
• Business strategy and market analysis
• Public policy evaluation and development
• Understanding current events and global trends
• Career planning in business and government sectors

### Current Relevance
{topic} helps explain contemporary issues like inflation, unemployment, trade policies, and economic growth.
"""
    
    def _create_general_content(self, topic: str) -> str:
        return f"""# Study Guide: {topic}

## 📚 Enhanced Content

### Overview
{topic} is an important subject that requires systematic study and critical thinking to master effectively.

### Key Learning Areas
• **Fundamental Concepts**: Core principles and foundational ideas
• **Terminology**: Essential vocabulary and precise definitions
• **Applications**: How concepts are used in practice and real-world contexts
• **Connections**: Relationships to other subjects and broader knowledge

### Effective Study Strategies
1. **Active Learning**: Engage with material through questions and discussion
2. **Spaced Repetition**: Review information regularly over extended periods
3. **Multiple Perspectives**: Examine topics from different angles and viewpoints
4. **Practical Application**: Use knowledge to solve problems and complete tasks
5. **Collaborative Learning**: Study with others and teach concepts to peers

### Critical Thinking Skills
• Analyze information from multiple reliable sources
• Question assumptions and evaluate evidence systematically
• Consider different perspectives and alternative explanations
• Apply knowledge to solve novel problems and situations
• Synthesize information to form well-reasoned conclusions

### Study Techniques
• Create detailed outlines and concept maps
• Use flashcards for memorization of key terms and facts
• Practice explaining concepts in your own words
• Seek connections between new and previously learned material
• Test your understanding through practice problems and self-assessment

### Academic Success
• Develop effective note-taking and organization systems
• Manage time efficiently and avoid procrastination
• Seek help from instructors and tutors when needed
• Form study groups with motivated classmates
• Maintain consistent study habits and routines

### Lifelong Learning
Understanding {topic} contributes to intellectual growth, critical thinking skills, and informed citizenship.
"""
    
    def _clean_response(self, response: str) -> str:
        """Clean and format AI responses"""
        response = response.strip()
        
        # Remove common AI artifacts
        artifacts = ["AI:", "Assistant:", "Bot:", "Response:", "Answer:", "Here's", "Here is"]
        for artifact in artifacts:
            if response.startswith(artifact):
                response = response[len(artifact):].strip()
        
        # Limit length
        if len(response) > 400:
            sentences = response.split('.')
            if len(sentences) > 1:
                response = '. '.join(sentences[:3]) + '.'
            else:
                response = response[:400] + "..."
        
        return response
    
    def _create_intelligent_response(self, message: str, context: str) -> str:
        """Create intelligent fallback responses based on message analysis"""
        message_lower = message.lower()
        
        # Detect question type and provide appropriate response
        if any(word in message_lower for word in ['what is', 'what are', 'define', 'definition', 'meaning']):
            return self._definition_response(message, context)
        elif any(word in message_lower for word in ['how to', 'how do', 'how can', 'how does']):
            return self._how_to_response(message, context)
        elif any(word in message_lower for word in ['why', 'reason', 'because', 'cause']):
            return self._explanation_response(message, context)
        elif any(word in message_lower for word in ['example', 'examples', 'instance', 'sample']):
            return self._example_response(message, context)
        elif any(word in message_lower for word in ['practice', 'exercise', 'problem', 'question']):
            return self._practice_response(message, context)
        elif any(word in message_lower for word in ['difference', 'compare', 'contrast', 'versus']):
            return self._comparison_response(message, context)
        else:
            return self._general_response(message, context)
    
    def _definition_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Great question about definitions{context_part}! To understand this concept fully, I recommend checking your textbook or course materials for the precise definition. Look for the key characteristics, how it relates to other concepts, and any important examples. Understanding the context and applications will help solidify your knowledge."
    
    def _how_to_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Excellent 'how-to' question{context_part}! For step-by-step guidance, break this down into smaller, manageable parts. Start with the basics and gradually work up to more complex aspects. Your course materials should have detailed procedures and examples. Practice with simple cases first, then apply to more challenging scenarios."
    
    def _explanation_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Understanding the 'why' behind concepts{context_part} is crucial for deep learning! Look for underlying principles, cause-and-effect relationships, and historical development. Try connecting this to what you already know and consider multiple perspectives. This type of analytical thinking will strengthen your overall understanding."
    
    def _example_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Examples are excellent for understanding{context_part}! Look for real-world applications, case studies, and practice problems in your materials. Try creating your own examples too - this active approach helps reinforce learning. Consider both typical and edge cases to develop comprehensive understanding."
    
    def _practice_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Practice is essential for mastery{context_part}! Start with basic exercises and gradually increase difficulty. Focus on understanding the process, not just getting the right answer. Review your mistakes to identify areas for improvement, and don't hesitate to seek help when you're stuck."
    
    def _comparison_response(self, message: str, context: str) -> str:
        context_part = f" in {context}" if context else ""
        return f"Comparing concepts{context_part} is a great way to deepen understanding! Create a chart or table listing similarities and differences. Consider the context where each concept applies best. Understanding these distinctions will help you choose the right approach for different situations."
    
    def _general_response(self, message: str, context: str) -> str:
        responses = [
            "That's a thoughtful question! For comprehensive information, I recommend consulting your textbook, course notes, and reliable academic sources. Breaking complex topics into smaller parts often makes them easier to understand.",
            "Excellent question! The best approach is to start with fundamental concepts and build your understanding step by step. Don't hesitate to ask your instructor for clarification on challenging topics.",
            "Great curiosity! For detailed explanations, your course materials are the best starting point. Try connecting new information to what you already know, and practice applying concepts in different contexts.",
            "Interesting question! To explore this thoroughly, consider multiple sources and perspectives. Active engagement with the material through discussion and practice will enhance your learning experience."
        ]
        return random.choice(responses)