"""Adaptive Difficulty Service - Adjusts quiz difficulty based on student performance"""

class AdaptiveDifficultyService:
    """Service to manage and adjust quiz difficulty based on student performance"""
    
    DIFFICULTY_LEVELS = ["easy", "medium", "hard"]
    CORRECT_ANSWER_THRESHOLD = 0.75  # 75% correct to increase difficulty
    WRONG_ANSWER_THRESHOLD = 0.50    # 50% or less correct to decrease difficulty
    
    def calculate_difficulty(self, student_accuracy: float, current_difficulty: str) -> str:
        """
        Calculate next difficulty level based on student accuracy.
        
        Rules:
        - easy: moves to medium if accuracy >= 75%
        - medium: moves to hard if accuracy >= 75%, back to easy if accuracy < 50%
        - hard: stays hard if accuracy >= 75%, back to medium if accuracy < 50%
        """
        
        if current_difficulty not in self.DIFFICULTY_LEVELS:
            return "easy"
        
        current_index = self.DIFFICULTY_LEVELS.index(current_difficulty)
        
        if student_accuracy >= self.CORRECT_ANSWER_THRESHOLD:
            # Increase difficulty
            if current_index < len(self.DIFFICULTY_LEVELS) - 1:
                return self.DIFFICULTY_LEVELS[current_index + 1]
            return current_difficulty
        elif student_accuracy < self.WRONG_ANSWER_THRESHOLD:
            # Decrease difficulty
            if current_index > 0:
                return self.DIFFICULTY_LEVELS[current_index - 1]
            return current_difficulty
        
        # Stay at current difficulty
        return current_difficulty
    
    def get_default_difficulty_for_student(self, student_correct: int, student_total: int) -> str:
        """Determine initial difficulty based on student history"""
        if student_total == 0:
            return "easy"
        
        accuracy = (student_correct / student_total) * 100
        
        if accuracy >= self.CORRECT_ANSWER_THRESHOLD * 100:
            return "hard"
        elif accuracy >= self.CORRECT_ANSWER_THRESHOLD * 100 * 0.5:
            return "medium"
        else:
            return "easy"
    
    def update_student_stats(self, student, is_correct: bool):
        """Update student statistics after answering a question"""
        student.total_attempted += 1
        if is_correct:
            student.total_correct += 1
        
        # Calculate accuracy as percentage
        student.accuracy = (student.total_correct / student.total_attempted) * 100
        
        # Update difficulty based on new accuracy
        student.current_difficulty = self.calculate_difficulty(student.accuracy, student.current_difficulty)
    
    def filter_questions_by_difficulty(self, questions, student_difficulty: str) -> list:
        """Filter and prioritize questions based on student's current difficulty level"""
        return [q for q in questions if q.difficulty == student_difficulty]
