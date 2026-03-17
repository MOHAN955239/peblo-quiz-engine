
from app.core.llm_service import LLMService

class QuizGenerator:
    def __init__(self):
        self.llm = LLMService()
    
    def generate(self, text, num_questions=3):
        """Generate quiz questions from text using LLM"""
        return self.llm.generate_questions(text, num_questions)
