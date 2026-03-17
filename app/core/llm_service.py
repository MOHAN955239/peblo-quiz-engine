"""LLM Integration Service - Supports OpenAI, Anthropic, and Google Gemini"""
import json
from app.core.config import settings
from app.quiz.question_evaluator import QuestionEvaluationService

class LLMService:
    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()
        self.api_key = settings.LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.evaluator = QuestionEvaluationService()
        
    def generate_questions(self, text: str, num_questions: int = 3, existing_questions: list = None) -> list:
        """Generate quiz questions from text using LLM"""
        if existing_questions is None:
            existing_questions = []
            
        if not self.api_key or self.api_key == "":
            return self._generate_mock_questions(text, num_questions)
        
        if self.provider == "openai":
            raw_questions = self._generate_with_openai(text, num_questions)
        elif self.provider == "anthropic":
            raw_questions = self._generate_with_anthropic(text, num_questions)
        elif self.provider == "gemini":
            raw_questions = self._generate_with_gemini(text, num_questions)
        else:
            raw_questions = self._generate_mock_questions(text, num_questions)
        
        # Evaluate and score all questions
        validated_questions = []
        for question in raw_questions:
            # Evaluate question
            evaluation = self.evaluator.evaluate_question(question, existing_questions)
            
            # Only keep valid questions
            if evaluation['is_valid'] and not evaluation['is_duplicate']:
                question['quality_score'] = evaluation['quality_score']
                validated_questions.append(question)
                existing_questions.append(question)  # Add to existing for next check
        
        return validated_questions if validated_questions else self._generate_mock_questions(text, num_questions)
    
    def _generate_with_openai(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using OpenAI API"""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            prompt = self._create_prompt(text, num_questions)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert educational content creator. Generate quiz questions in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            
            response_text = response.choices[0].message.content
            return self._parse_json_response(response_text)
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _generate_with_anthropic(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using Anthropic Claude API"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            prompt = self._create_prompt(text, num_questions)
            
            message = client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )
            
            response_text = message.content[0].text
            return self._parse_json_response(response_text)
        except Exception as e:
            print(f"Anthropic API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _generate_with_gemini(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using Google Gemini API"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            prompt = self._create_prompt(text, num_questions)
            
            response = model.generate_content(prompt)
            return self._parse_json_response(response.text)
        except Exception as e:
            print(f"Gemini API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _create_prompt(self, text: str, num_questions: int) -> str:
        """Create prompt for LLM"""
        return f"""Based on the following educational content, generate exactly {num_questions} quiz questions.
        
Content:
{text}

Generate a mix of:
- Multiple Choice Questions (MCQ)
- True/False questions
- Fill in the blank questions

For each question, provide a JSON object with:
- question_text: The question text
- question_type: One of "MCQ", "TRUE_FALSE", or "FILL_IN_BLANK"
- options: Array of options (for MCQ and TRUE_FALSE)
- correct_answer: The correct answer value (not index)
- difficulty: One of "easy", "medium", "hard"

Return ONLY a JSON array of questions, no additional text.

Example format:
[
  {{
    "question_text": "What is the capital of France?",
    "question_type": "MCQ",
    "options": ["Paris", "London", "Berlin", "Madrid"],
    "correct_answer": "Paris",
    "difficulty": "easy"
  }}
]"""

    def _parse_json_response(self, response_text: str) -> list:
        """Parse JSON from LLM response"""
        try:
            # Try to extract JSON from response
            start = response_text.find('[')
            end = response_text.rfind(']') + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                questions = json.loads(json_str)
                
                # Validate and format questions
                valid_questions = []
                for q in questions:
                    if self._validate_question(q):
                        valid_questions.append(q)
                return valid_questions if valid_questions else self._generate_mock_questions("", 3)
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
        
        return self._generate_mock_questions("", 3)
    
    def _validate_question(self, question: dict) -> bool:
        """Validate question structure"""
        required_fields = ["question_text", "question_type", "options", "correct_answer", "difficulty"]
        return all(field in question for field in required_fields)
    
    def _generate_mock_questions(self, text: str, num_questions: int = 3) -> list:
        """Generate mock questions when LLM is not available"""
        return [
            {
                "question_text": "What is mentioned in this text?",
                "question_type": "TRUE_FALSE",
                "options": ["True", "False"],
                "correct_answer": "True",
                "difficulty": "easy",
                "quality_score": 50
            }
        ]
    
    def _generate_with_openai(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using OpenAI API"""
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            prompt = self._create_prompt(text, num_questions)
            
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert educational content creator. Generate quiz questions in valid JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
            )
            
            response_text = response.choices[0].message.content
            return self._parse_json_response(response_text)
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _generate_with_anthropic(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using Anthropic Claude API"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            prompt = self._create_prompt(text, num_questions)
            
            message = client.messages.create(
                model=self.model,
                max_tokens=2048,
                messages=[
                    {"role": "user", "content": prompt}
                ],
            )
            
            response_text = message.content[0].text
            return self._parse_json_response(response_text)
        except Exception as e:
            print(f"Anthropic API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _generate_with_gemini(self, text: str, num_questions: int = 3) -> list:
        """Generate questions using Google Gemini API"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model)
            prompt = self._create_prompt(text, num_questions)
            
            response = model.generate_content(prompt)
            return self._parse_json_response(response.text)
        except Exception as e:
            print(f"Gemini API error: {e}")
            return self._generate_mock_questions(text, num_questions)
    
    def _create_prompt(self, text: str, num_questions: int) -> str:
        """Create prompt for LLM"""
        return f"""Based on the following educational content, generate exactly {num_questions} quiz questions.
        
Content:
{text}

Generate a mix of:
- Multiple Choice Questions (MCQ)
- True/False questions
- Fill in the blank questions

For each question, provide a JSON object with:
- question_text: The question text
- question_type: One of "MCQ", "TRUE_FALSE", or "FILL_IN_BLANK"
- options: Array of options (for MCQ and TRUE_FALSE)
- correct_answer: The correct answer value (not index)
- difficulty: One of "easy", "medium", "hard"

Return ONLY a JSON array of questions, no additional text.

Example format:
[
  {{
    "question_text": "What is the capital of France?",
    "question_type": "MCQ",
    "options": ["Paris", "London", "Berlin", "Madrid"],
    "correct_answer": "Paris",
    "difficulty": "easy"
  }}
]"""

    def _parse_json_response(self, response_text: str) -> list:
        """Parse JSON from LLM response"""
        try:
            # Try to extract JSON from response
            start = response_text.find('[')
            end = response_text.rfind(']') + 1
            if start != -1 and end > start:
                json_str = response_text[start:end]
                questions = json.loads(json_str)
                
                # Validate and format questions
                valid_questions = []
                for q in questions:
                    if self._validate_question(q):
                        valid_questions.append(q)
                return valid_questions if valid_questions else self._generate_mock_questions("", 3)
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
        
        return self._generate_mock_questions("", 3)
    
    def _validate_question(self, question: dict) -> bool:
        """Validate question structure"""
        required_fields = ["question_text", "question_type", "options", "correct_answer", "difficulty"]
        return all(field in question for field in required_fields)
    
    def _generate_mock_questions(self, text: str, num_questions: int = 3) -> list:
        """Generate mock questions when LLM is not available"""
        return [
            {
                "question_text": "What is mentioned in this text?",
                "question_type": "TRUE_FALSE",
                "options": ["True", "False"],
                "correct_answer": "True",
                "difficulty": "easy"
            }
        ]
