"""
Question Quality Engine
- Question validation
- Quality scoring
- Duplicate detection
- Similarity analysis
"""

from difflib import SequenceMatcher
import re
from typing import List, Tuple, Optional
from app.core.models import QuizQuestion
from sqlalchemy.orm import Session

class QuestionValidator:
    """Validates question structure and content"""
    
    def validate_question(self, question: dict) -> Tuple[bool, List[str]]:
        """
        Validate question structure and content
        Returns: (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required fields
        required_fields = ['question_text', 'question_type', 'correct_answer', 'difficulty']
        for field in required_fields:
            if field not in question or not question[field]:
                errors.append(f"Missing required field: {field}")
        
        # Validate question type
        valid_types = ['MCQ', 'TRUE_FALSE', 'FILL_IN_BLANK']
        if question.get('question_type') not in valid_types:
            errors.append(f"Invalid question_type. Must be one of: {valid_types}")
        
        # Validate difficulty
        valid_difficulties = ['easy', 'medium', 'hard']
        if question.get('difficulty') not in valid_difficulties:
            errors.append(f"Invalid difficulty. Must be one of: {valid_difficulties}")
        
        # Validate question text
        q_text = question.get('question_text', '')
        if len(q_text) < 10:
            errors.append("Question text too short (minimum 10 characters)")
        if len(q_text) > 1000:
            errors.append("Question text too long (maximum 1000 characters)")
        
        # Validate options for MCQ and TRUE_FALSE
        if question.get('question_type') in ['MCQ', 'TRUE_FALSE']:
            options = question.get('options', [])
            
            if not options:
                errors.append(f"{question.get('question_type')} requires options")
            elif len(options) < 2:
                errors.append(f"{question.get('question_type')} requires at least 2 options")
            elif len(options) > 10:
                errors.append(f"{question.get('question_type')} has too many options (max 10)")
            
            # Check if correct answer is in options
            correct_answer = question.get('correct_answer', '')
            if options and correct_answer not in options:
                errors.append(f"Correct answer '{correct_answer}' not in options: {options}")
        
        # Validate correct answer presence
        if not question.get('correct_answer'):
            errors.append("Correct answer cannot be empty")
        
        return len(errors) == 0, errors


class QuestionQualityScorer:
    """Calculate quality score for questions"""
    
    def calculate_quality_score(self, question: dict) -> int:
        """
        Calculate quality score (0-100)
        Based on:
        - Text clarity (length, grammar indicators)
        - Option diversity
        - Difficulty level balance
        - Question structure
        """
        score = 100
        
        q_text = question.get('question_text', '')
        options = question.get('options', [])
        
        # Text quality (up to 40 points)
        text_score = 40
        
        # Penalize very short questions
        if len(q_text) < 20:
            text_score -= 10
        elif len(q_text) < 30:
            text_score -= 5
        
        # Bonus for detailed questions
        if len(q_text) > 100:
            text_score += 5
        
        # Penalize questions with multiple question marks
        if q_text.count('?') > 1:
            text_score -= 5
        
        score += text_score - 40  # Adjust from base
        
        # Option quality (up to 30 points)
        options_score = 30
        
        if options:
            # Check option diversity (length variation)
            option_lengths = [len(str(opt)) for opt in options]
            length_range = max(option_lengths) - min(option_lengths)
            
            if length_range < 2:
                options_score -= 10  # Options too similar in length
            
            # Check for duplicate options
            if len(set(str(opt).lower() for opt in options)) < len(options):
                options_score -= 15  # Has duplicate options
        
        score += options_score - 30  # Adjust from base
        
        # Difficulty level distribution (up to 15 points)
        difficulty = question.get('difficulty', 'medium')
        diff_score = 15
        
        # All difficulties are equally valid
        score += diff_score - 15  # Adjust from base
        
        # Structure completeness (up to 15 points)
        struct_score = 15
        
        required_fields = ['question_text', 'question_type', 'correct_answer', 'difficulty', 'options']
        field_count = sum(1 for field in required_fields if field in question and question[field])
        struct_score = int((field_count / len(required_fields)) * 15)
        
        score += struct_score - 15  # Adjust from base
        
        # Ensure score is between 0 and 100
        return max(0, min(100, score))


class DuplicateQuestionDetector:
    """Detect duplicate and similar questions"""
    
    SIMILARITY_THRESHOLD = 0.75  # 75% similar = considered duplicate
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """
        Calculate text similarity using SequenceMatcher
        Returns: 0.0 to 1.0 (1.0 = identical)
        """
        # Normalize text
        text1 = self._normalize_text(text1)
        text2 = self._normalize_text(text2)
        
        # Calculate similarity ratio
        matcher = SequenceMatcher(None, text1, text2)
        return matcher.ratio()
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation
        text = re.sub(r'[^\w\s]', '', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def find_similar_questions(
        self, 
        new_question: dict, 
        existing_questions: List[dict],
        threshold: float = SIMILARITY_THRESHOLD
    ) -> List[Tuple[dict, float]]:
        """
        Find similar questions in existing questions
        Returns: List of (question, similarity_score) tuples
        """
        similar = []
        new_text = new_question.get('question_text', '')
        
        for existing in existing_questions:
            existing_text = existing.get('question_text', '')
            
            # Calculate similarity
            similarity = self.calculate_similarity(new_text, existing_text)
            
            if similarity >= threshold:
                similar.append((existing, similarity))
        
        # Sort by similarity (highest first)
        return sorted(similar, key=lambda x: x[1], reverse=True)
    
    def is_duplicate(
        self, 
        new_question: dict, 
        existing_questions: List[dict],
        threshold: float = SIMILARITY_THRESHOLD
    ) -> Tuple[bool, Optional[Tuple[dict, float]]]:
        """
        Check if question is a duplicate
        Returns: (is_duplicate, (most_similar_question, similarity_score))
        """
        similar = self.find_similar_questions(new_question, existing_questions, threshold)
        
        if similar:
            return True, similar[0]
        return False, None


class QuestionEvaluationService:
    """Complete question evaluation service"""
    
    def __init__(self):
        self.validator = QuestionValidator()
        self.scorer = QuestionQualityScorer()
        self.duplicate_detector = DuplicateQuestionDetector()
    
    def evaluate_question(
        self, 
        question: dict,
        existing_questions: Optional[List[dict]] = None
    ) -> dict:
        """
        Comprehensive question evaluation
        Returns: {
            'is_valid': bool,
            'errors': [],
            'quality_score': int,
            'is_duplicate': bool,
            'duplicate_info': {...}
        }
        """
        if existing_questions is None:
            existing_questions = []
        
        # Validate structure
        is_valid, errors = self.validator.validate_question(question)
        
        # Calculate quality score
        quality_score = self.scorer.calculate_quality_score(question) if is_valid else 0
        
        # Check for duplicates
        is_duplicate, duplicate_info = self.duplicate_detector.is_duplicate(
            question, 
            existing_questions
        )
        
        return {
            'is_valid': is_valid,
            'errors': errors,
            'quality_score': quality_score,
            'is_duplicate': is_duplicate,
            'duplicate_info': {
                'duplicate_question': duplicate_info[0].get('question_text') if duplicate_info else None,
                'similarity_score': duplicate_info[1] if duplicate_info else None
            } if is_duplicate else None
        }
    
    def batch_evaluate_questions(
        self,
        questions: List[dict],
        existing_questions: Optional[List[dict]] = None
    ) -> List[dict]:
        """
        Evaluate multiple questions
        """
        if existing_questions is None:
            existing_questions = []
        
        results = []
        for question in questions:
            result = self.evaluate_question(question, existing_questions)
            results.append(result)
            
            # Add newly validated questions to existing for duplicate checking
            if result['is_valid']:
                existing_questions.append(question)
        
        return results


class DatabaseQuestionAnalyzer:
    """Analyze questions in database"""
    
    @staticmethod
    def get_all_questions_as_dicts(db: Session) -> List[dict]:
        """Get all questions from database as dicts"""
        questions = db.query(QuizQuestion).all()
        return [
            {
                'id': q.id,
                'question_text': q.question_text,
                'question_type': q.question_type,
                'options': q.options,
                'correct_answer': q.correct_answer,
                'difficulty': q.difficulty,
                'quality_score': q.quality_score
            }
            for q in questions
        ]
    
    @staticmethod
    def detect_duplicates_in_db(db: Session, threshold: float = 0.75) -> List[dict]:
        """Find duplicate questions in database"""
        detector = DuplicateQuestionDetector()
        questions = DatabaseQuestionAnalyzer.get_all_questions_as_dicts(db)
        
        duplicates = []
        checked = set()
        
        for i, q1 in enumerate(questions):
            if q1['id'] in checked:
                continue
            
            for q2 in questions[i+1:]:
                if q2['id'] in checked:
                    continue
                
                similarity = detector.calculate_similarity(
                    q1['question_text'],
                    q2['question_text']
                )
                
                if similarity >= threshold:
                    duplicates.append({
                        'question_1': q1['id'],
                        'question_2': q2['id'],
                        'similarity': similarity,
                        'text_1': q1['question_text'][:50] + '...',
                        'text_2': q2['question_text'][:50] + '...'
                    })
                    checked.add(q2['id'])
        
        return duplicates
    
    @staticmethod
    def get_quality_statistics(db: Session) -> dict:
        """Get quality statistics for all questions"""
        questions = db.query(QuizQuestion).all()
        
        if not questions:
            return {
                'total_questions': 0,
                'average_quality': 0,
                'min_quality': 0,
                'max_quality': 0,
                'low_quality_count': 0
            }
        
        quality_scores = [q.quality_score or 50 for q in questions]
        
        return {
            'total_questions': len(questions),
            'average_quality': sum(quality_scores) / len(quality_scores),
            'min_quality': min(quality_scores),
            'max_quality': max(quality_scores),
            'low_quality_count': len([s for s in quality_scores if s < 60])
        }
