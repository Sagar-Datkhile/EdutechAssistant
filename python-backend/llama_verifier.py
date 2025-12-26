import os
import requests
import re

class LlamaVerifier:
    def __init__(self):
        self.hf_token = os.getenv('HUGGINGFACE_TOKEN')
        self.model = None
        self.tokenizer = None
        self.pipe = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the LLaMA model for answer verification"""
        try:
            # Try to use LLaMA-2 if token is available
            if self.hf_token:
                try:
                    # Use Hugging Face API for LLaMA-2
                    self.api_url = "https://api-inference.huggingface.co/models/meta-llama/Llama-2-7b-chat-hf"
                    self.headers = {"Authorization": f"Bearer {self.hf_token}"}
                    print("Using Hugging Face API for LLaMA-2")
                    return
                except Exception as e:
                    print(f"Failed to initialize LLaMA-2 API: {e}")
            
            # Try to load transformers only if needed
            try:
                from transformers import AutoTokenizer, AutoModelForCausalLM
                import torch
                
                # Use a smaller, more accessible model for answer verification
                model_name = "microsoft/DialoGPT-medium"  # Fallback model
                
                print(f"Loading local model: {model_name}")
                self.tokenizer = AutoTokenizer.from_pretrained(model_name)
                self.model = AutoModelForCausalLM.from_pretrained(model_name)
                
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                    
            except ImportError as e:
                print(f"Transformers not available: {e}")
                print("Falling back to simple keyword verification")
                self.model = None
                self.tokenizer = None
            
        except Exception as e:
            print(f"Model initialization error: {e}")
            self.model = None
            self.tokenizer = None

    def verify_with_api(self, prompt):
        """Use Hugging Face API for verification"""
        try:
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": 200,
                    "temperature": 0.3,
                    "return_full_text": False
                }
            }
            
            response = requests.post(self.api_url, headers=self.headers, json=payload)
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '')
            
            return None
            
        except Exception as e:
            print(f"API verification error: {e}")
            return None

    def verify_with_local_model(self, prompt):
        """Use local model for verification"""
        try:
            if not self.model or not self.tokenizer:
                return None
            
            # Import torch here to avoid import errors if not available
            import torch
            
            inputs = self.tokenizer.encode(prompt, return_tensors='pt', truncate=True, max_length=512)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_new_tokens=150,
                    temperature=0.3,
                    pad_token_id=self.tokenizer.eos_token_id,
                    do_sample=True
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # Remove the input prompt from response
            response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            print(f"Local model verification error: {e}")
            return None

    def parse_verification_response(self, response, max_points):
        """Parse the model response to extract score and feedback"""
        try:
            if not response:
                return {"score": 0, "feedback": "Verification failed"}
            
            # Look for score patterns
            score_patterns = [
                r'score[:\s]*(\d+(?:\.\d+)?)',
                r'(\d+(?:\.\d+)?)[/\s]*(?:out of|/)?\s*\d+',
                r'(\d+(?:\.\d+)?)%',
                r'rating[:\s]*(\d+(?:\.\d+)?)'
            ]
            
            score = 0
            for pattern in score_patterns:
                match = re.search(pattern, response.lower())
                if match:
                    found_score = float(match.group(1))
                    # Normalize score to max_points
                    if found_score <= 1:  # Assume it's a ratio
                        score = found_score * max_points
                    elif found_score <= 10:  # Assume it's out of 10
                        score = (found_score / 10) * max_points
                    elif found_score <= 100:  # Assume it's a percentage
                        score = (found_score / 100) * max_points
                    else:
                        score = min(found_score, max_points)
                    break
            
            # Extract feedback (first sentence or up to 200 chars)
            feedback = response.split('.')[0] + '.' if '.' in response else response
            feedback = feedback[:200] + '...' if len(feedback) > 200 else feedback
            
            return {
                "score": min(max(score, 0), max_points),  # Clamp between 0 and max_points
                "feedback": feedback.strip()
            }
            
        except Exception as e:
            print(f"Response parsing error: {e}")
            return {"score": 0, "feedback": "Error parsing verification response"}

# Global verifier instance
verifier = LlamaVerifier()

def verify_answer_with_llama(question_text, correct_answer, student_answer, max_points):
    """
    Verify student answer using LLaMA model
    
    Args:
        question_text: The original question
        correct_answer: The expected/correct answer
        student_answer: The student's submitted answer
        max_points: Maximum points for this question
    
    Returns:
        dict: Contains 'score' and 'feedback'
    """
    try:
        # Create verification prompt
        prompt = f"""
You are an expert teacher evaluating student answers. Please evaluate the following:

Question: {question_text}

Expected Answer: {correct_answer}

Student Answer: {student_answer}

Please provide:
1. A score from 0 to {max_points} points
2. Brief feedback explaining the score

Evaluation criteria:
- Accuracy and correctness
- Completeness of the answer
- Understanding demonstrated
- Partial credit for partially correct answers

Response format: Score: X/{max_points}. Feedback: [your feedback]
"""

        # Try API first, then local model
        response = None
        if verifier.hf_token:
            response = verifier.verify_with_api(prompt)
        
        if not response:
            response = verifier.verify_with_local_model(prompt)
        
        if not response:
            # Fallback: Simple keyword matching
            return simple_keyword_verification(correct_answer, student_answer, max_points)
        
        # Parse the response
        result = verifier.parse_verification_response(response, max_points)
        
        return result
        
    except Exception as e:
        print(f"LLaMA verification error: {e}")
        # Fallback to simple verification
        return simple_keyword_verification(correct_answer, student_answer, max_points)

def simple_keyword_verification(correct_answer, student_answer, max_points):
    """
    Simple fallback verification using keyword matching
    """
    try:
        if not student_answer.strip():
            return {"score": 0, "feedback": "No answer provided"}
        
        # Convert to lowercase for comparison
        correct_lower = correct_answer.lower()
        student_lower = student_answer.lower()
        
        # Exact match
        if correct_lower == student_lower:
            return {"score": max_points, "feedback": "Exact match with expected answer"}
        
        # Keyword matching
        correct_words = set(correct_lower.split())
        student_words = set(student_lower.split())
        
        if len(correct_words) == 0:
            return {"score": max_points * 0.5, "feedback": "Answer provided but cannot verify accuracy"}
        
        # Calculate overlap
        overlap = len(correct_words.intersection(student_words))
        overlap_ratio = overlap / len(correct_words)
        
        score = max_points * overlap_ratio
        
        if overlap_ratio >= 0.8:
            feedback = "Very good answer with most key concepts"
        elif overlap_ratio >= 0.6:
            feedback = "Good answer covering main points"
        elif overlap_ratio >= 0.4:
            feedback = "Partial answer with some correct elements"
        elif overlap_ratio >= 0.2:
            feedback = "Limited correct content"
        else:
            feedback = "Answer does not match expected content"
        
        return {"score": score, "feedback": feedback}
        
    except Exception as e:
        return {"score": 0, "feedback": f"Verification error: {str(e)}"}