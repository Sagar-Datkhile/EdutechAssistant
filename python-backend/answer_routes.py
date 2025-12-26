from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, ExamAttempt, Question, Answer
from llama_verifier import verify_answer_with_llama
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import base64
import io

answer_bp = Blueprint('answer', __name__)

@answer_bp.route('/submit', methods=['POST'])
@jwt_required()
def submit_answer():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if user.role != 'student':
            return jsonify({'error': 'Only students can submit answers'}), 403
        
        data = request.get_json()
        attempt_id = data['attempt_id']
        question_id = data['question_id']
        answer_text = data['answer_text']
        
        # Verify attempt belongs to user
        attempt = ExamAttempt.query.filter_by(
            id=attempt_id, 
            student_id=user_id
        ).first()
        
        if not attempt:
            return jsonify({'error': 'Invalid attempt'}), 403
        
        if attempt.is_completed:
            return jsonify({'error': 'Exam already completed'}), 400
        
        # Check if answer already exists
        existing_answer = Answer.query.filter_by(
            attempt_id=attempt_id,
            question_id=question_id
        ).first()
        
        if existing_answer and existing_answer.is_verified:
            return jsonify({'error': 'Answer already verified and cannot be changed'}), 400
        
        question = Question.query.get(question_id)
        if not question:
            return jsonify({'error': 'Question not found'}), 404
        
        # Create or update answer
        if existing_answer:
            existing_answer.answer_text = answer_text
            existing_answer.submitted_at = datetime.utcnow()
            answer = existing_answer
        else:
            answer = Answer(
                attempt_id=attempt_id,
                question_id=question_id,
                answer_text=answer_text
            )
            db.session.add(answer)
        
        db.session.commit()
        
        # Verify answer with LLaMA-2
        try:
            verification_result = verify_answer_with_llama(
                question.question_text,
                question.correct_answer,
                answer_text,
                question.points
            )
            
            answer.score = verification_result['score']
            answer.is_verified = True
            answer.verification_feedback = verification_result['feedback']
            
            db.session.commit()
            
            return jsonify({
                'message': 'Answer submitted and verified successfully',
                'answer': answer.to_dict(),
                'verification': verification_result
            }), 200
            
        except Exception as e:
            # If LLaMA verification fails, still save the answer
            return jsonify({
                'message': 'Answer submitted but verification failed',
                'answer': answer.to_dict(),
                'verification_error': str(e)
            }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@answer_bp.route('/complete-exam', methods=['POST'])
@jwt_required()
def complete_exam():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        attempt_id = data['attempt_id']
        
        # Verify attempt belongs to user
        attempt = ExamAttempt.query.filter_by(
            id=attempt_id, 
            student_id=user_id
        ).first()
        
        if not attempt:
            return jsonify({'error': 'Invalid attempt'}), 403
        
        if attempt.is_completed:
            return jsonify({'error': 'Exam already completed'}), 400
        
        # Calculate total score
        total_score = sum(answer.score for answer in attempt.answers if answer.is_verified)
        
        attempt.total_score = total_score
        attempt.completed_at = datetime.utcnow()
        attempt.is_completed = True
        
        db.session.commit()
        
        # Generate score visualization
        score_chart = generate_score_chart(attempt)
        
        return jsonify({
            'message': 'Exam completed successfully',
            'attempt': attempt.to_dict(),
            'score_chart': score_chart
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@answer_bp.route('/attempt/<int:attempt_id>/results', methods=['GET'])
@jwt_required()
def get_attempt_results():
    try:
        user_id = get_jwt_identity()
        attempt_id = request.view_args['attempt_id']
        
        attempt = ExamAttempt.query.get(attempt_id)
        if not attempt:
            return jsonify({'error': 'Attempt not found'}), 404
        
        user = User.query.get(user_id)
        
        # Check permissions
        if user.role == 'student' and attempt.student_id != user_id:
            return jsonify({'error': 'Access denied'}), 403
        elif user.role == 'admin' and attempt.exam.created_by != user_id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get detailed results
        results = {
            'attempt': attempt.to_dict(),
            'answers': []
        }
        
        for answer in attempt.answers:
            answer_data = answer.to_dict()
            answer_data['question'] = answer.question.to_dict()
            results['answers'].append(answer_data)
        
        # Generate charts if completed
        if attempt.is_completed:
            results['score_chart'] = generate_score_chart(attempt)
            results['performance_breakdown'] = generate_performance_breakdown(attempt)
        
        return jsonify(results), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_score_chart(attempt):
    """Generate a score visualization chart"""
    try:
        # Create figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        # Score pie chart
        percentage = (attempt.total_score / attempt.max_score * 100) if attempt.max_score > 0 else 0
        remaining = 100 - percentage
        
        ax1.pie([percentage, remaining], 
                labels=[f'Scored: {percentage:.1f}%', f'Remaining: {remaining:.1f}%'],
                colors=['#4CAF50', '#f44336'],
                autopct='%1.1f%%',
                startangle=90)
        ax1.set_title('Overall Score')
        
        # Question-wise performance
        questions_data = []
        for answer in attempt.answers:
            if answer.is_verified:
                questions_data.append({
                    'Question': f'Q{answer.question.order_index + 1}',
                    'Score': answer.score,
                    'Max_Score': answer.question.points
                })
        
        if questions_data:
            df = pd.DataFrame(questions_data)
            x_pos = range(len(df))
            
            ax2.bar(x_pos, df['Score'], alpha=0.7, color='#4CAF50', label='Scored')
            ax2.bar(x_pos, df['Max_Score'] - df['Score'], bottom=df['Score'], 
                   alpha=0.7, color='#f44336', label='Lost')
            
            ax2.set_xlabel('Questions')
            ax2.set_ylabel('Points')
            ax2.set_title('Question-wise Performance')
            ax2.set_xticks(x_pos)
            ax2.set_xticklabels(df['Question'])
            ax2.legend()
        
        # Convert to base64
        buffer = io.BytesIO()
        plt.tight_layout()
        plt.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
        buffer.seek(0)
        
        chart_base64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        return chart_base64
        
    except Exception as e:
        print(f"Chart generation error: {e}")
        return None

def generate_performance_breakdown(attempt):
    """Generate performance breakdown data"""
    try:
        breakdown = {
            'total_questions': len(attempt.answers),
            'answered_questions': len([a for a in attempt.answers if a.answer_text.strip()]),
            'verified_answers': len([a for a in attempt.answers if a.is_verified]),
            'average_score_per_question': 0,
            'question_scores': []
        }
        
        if breakdown['verified_answers'] > 0:
            breakdown['average_score_per_question'] = sum(
                a.score for a in attempt.answers if a.is_verified
            ) / breakdown['verified_answers']
        
        for answer in attempt.answers:
            breakdown['question_scores'].append({
                'question_id': answer.question_id,
                'question_text': answer.question.question_text[:100] + '...',
                'score': answer.score,
                'max_score': answer.question.points,
                'percentage': (answer.score / answer.question.points * 100) if answer.question.points > 0 else 0
            })
        
        return breakdown
        
    except Exception as e:
        print(f"Performance breakdown error: {e}")
        return None