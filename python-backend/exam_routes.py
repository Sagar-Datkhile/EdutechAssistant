from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Exam, Question, ExamAssignment, ExamAttempt, Answer
from llama_verifier import verify_answer_with_llama
import json

exam_bp = Blueprint('exam', __name__)

@exam_bp.route('/create', methods=['POST'])
@jwt_required()
def create_exam():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        # Create exam
        exam = Exam(
            title=data['title'],
            description=data.get('description', ''),
            created_by=user_id,
            time_limit=data.get('time_limit', 60)
        )
        
        db.session.add(exam)
        db.session.flush()  # Get exam ID
        
        # Add questions
        for i, q_data in enumerate(data.get('questions', [])):
            question = Question(
                exam_id=exam.id,
                question_text=q_data['question_text'],
                question_type=q_data.get('question_type', 'text'),
                options=json.dumps(q_data.get('options')) if q_data.get('options') else None,
                correct_answer=q_data.get('correct_answer', ''),
                points=q_data.get('points', 1),
                order_index=i
            )
            db.session.add(question)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Exam created successfully',
            'exam': exam.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exam_bp.route('/assign', methods=['POST'])
@jwt_required()
def assign_exam():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        exam_id = data['exam_id']
        student_ids = data['student_ids']
        
        exam = Exam.query.get(exam_id)
        if not exam:
            return jsonify({'error': 'Exam not found'}), 404
        
        assignments = []
        for student_id in student_ids:
            student = User.query.get(student_id)
            if student and student.role == 'student' and student.is_online:
                # Check if already assigned
                existing = ExamAssignment.query.filter_by(
                    exam_id=exam_id, 
                    student_id=student_id
                ).first()
                
                if not existing:
                    assignment = ExamAssignment(
                        exam_id=exam_id,
                        student_id=student_id
                    )
                    db.session.add(assignment)
                    assignments.append(assignment)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Exam assigned to {len(assignments)} students',
            'assignments': len(assignments)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@exam_bp.route('/my-exams', methods=['GET'])
@jwt_required()
def get_my_exams():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if user.role == 'admin':
            exams = Exam.query.filter_by(created_by=user_id).all()
        else:
            # Get assigned exams for students
            assignments = ExamAssignment.query.filter_by(student_id=user_id).all()
            exams = [assignment.exam for assignment in assignments]
        
        return jsonify({
            'exams': [exam.to_dict() for exam in exams]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@exam_bp.route('/<int:exam_id>', methods=['GET'])
@jwt_required()
def get_exam_details():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        exam_id = request.view_args['exam_id']
        
        exam = Exam.query.get(exam_id)
        if not exam:
            return jsonify({'error': 'Exam not found'}), 404
        
        # Check access permissions
        if user.role == 'student':
            assignment = ExamAssignment.query.filter_by(
                exam_id=exam_id, 
                student_id=user_id
            ).first()
            if not assignment:
                return jsonify({'error': 'Access denied'}), 403
        
        exam_data = exam.to_dict()
        exam_data['questions'] = [q.to_dict() for q in exam.questions]
        
        # For students, don't include correct answers
        if user.role == 'student':
            for question in exam_data['questions']:
                question.pop('correct_answer', None)
        
        return jsonify({'exam': exam_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@exam_bp.route('/<int:exam_id>/start', methods=['POST'])
@jwt_required()
def start_exam():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        exam_id = request.view_args['exam_id']
        
        if user.role != 'student':
            return jsonify({'error': 'Only students can take exams'}), 403
        
        # Check if exam is assigned
        assignment = ExamAssignment.query.filter_by(
            exam_id=exam_id, 
            student_id=user_id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'Exam not assigned to you'}), 403
        
        # Check if already attempted
        existing_attempt = ExamAttempt.query.filter_by(
            exam_id=exam_id, 
            student_id=user_id
        ).first()
        
        if existing_attempt:
            return jsonify({'error': 'Exam already attempted'}), 400
        
        # Create new attempt
        exam = Exam.query.get(exam_id)
        max_score = sum(q.points for q in exam.questions)
        
        attempt = ExamAttempt(
            exam_id=exam_id,
            student_id=user_id,
            max_score=max_score
        )
        
        db.session.add(attempt)
        db.session.commit()
        
        return jsonify({
            'message': 'Exam started successfully',
            'attempt': attempt.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500