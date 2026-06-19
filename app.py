from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import random
import string

app = Flask(__name__)
app.secret_key = 'resolvex_pixel_perfect_secret'

# MySQL Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@localhost/resolvex_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Models
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default='Member')
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))
    avatar_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    tasks = db.relationship('Task', backref='assignee_rel', lazy=True)
    team = db.relationship('Team', backref='members_rel', lazy=True)

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    team_code = db.Column(db.String(10), unique=True, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    projects = db.relationship('Project', backref='team_rel', lazy=True)

class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)

    description = db.Column(db.Text)
    objective = db.Column(db.Text)
    technologies = db.Column(db.Text)
    outcome = db.Column(db.Text)

    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))

    status = db.Column(
        db.Enum('Planning', 'In Progress', 'Completed'),
        default='Planning'
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    tasks = db.relationship(
        'Task',
        backref='project_rel',
        lazy=True
    )

class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.Enum('Todo', 'In Progress', 'In Review', 'Done'), default='Todo')
    priority = db.Column(db.Enum('Low', 'Medium', 'High'), default='Medium')
    due_date = db.Column(db.Date)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'))
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    comments = db.relationship('TaskComment', backref='task_rel', lazy=True, cascade="all, delete-orphan")
    activities = db.relationship('TaskActivity', backref='task_rel', lazy=True, cascade="all, delete-orphan")

class TaskComment(db.Model):
    __tablename__ = 'task_comments'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='task_comments_list')

class TaskActivity(db.Model):
    __tablename__ = 'task_activities'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='task_activities_list')

class Conflict(db.Model):
    __tablename__ = 'conflicts'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.Enum('Workload', 'Communication', 'Leadership', 'Attendance', 'Code Quality', 'Deadlines', 'Other'), nullable=False)
    severity = db.Column(db.Enum('Low', 'Medium', 'High'), default='Low')
    status = db.Column(db.Enum('Pending Validation', 'Validated', 'Discussion', 'Solutions', 'Voting', 'Resolved', 'Archived'), default='Pending Validation')
    reported_by = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'))
    is_anonymous = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    reporter = db.relationship('User', backref='reported_conflicts')
    validations = db.relationship('ConflictValidation', backref='conflict', lazy=True, cascade="all, delete-orphan")
    solutions = db.relationship('ConflictSolution', backref='conflict', lazy=True, cascade="all, delete-orphan")
    comments = db.relationship('ConflictComment', backref='conflict', lazy=True, cascade="all, delete-orphan")
    history = db.relationship('ConflictHistory', backref='conflict', lazy=True, cascade="all, delete-orphan")
    resolution = db.relationship('ConflictResolution', backref='conflict', uselist=False, cascade="all, delete-orphan")

class ConflictValidation(db.Model):
    __tablename__ = 'conflict_validations'
    id = db.Column(db.Integer, primary_key=True)
    conflict_id = db.Column(db.Integer, db.ForeignKey('conflicts.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('conflict_id', 'user_id', name='unique_validation'),)
    
    user = db.relationship('User', backref='validations')

class ConflictSolution(db.Model):
    __tablename__ = 'conflict_solutions'
    id = db.Column(db.Integer, primary_key=True)
    conflict_id = db.Column(db.Integer, db.ForeignKey('conflicts.id', ondelete='CASCADE'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    solution_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship(
        'User',
        foreign_keys=[author_id],
        backref='solutions'
    )
    votes = db.relationship('ConflictSolutionVote', backref='solution', lazy=True, cascade="all, delete-orphan")

class ConflictSolutionVote(db.Model):
    __tablename__ = 'conflict_solution_votes'

    id = db.Column(db.Integer, primary_key=True)

    solution_id = db.Column(
        db.Integer,
        db.ForeignKey('conflict_solutions.id', ondelete='CASCADE'),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.id'),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            'solution_id',
            'user_id',
            name='unique_vote'
        ),
    )

    user = db.relationship(
        'User',
        backref='solution_votes'
    )
class ConflictComment(db.Model):
    __tablename__ = 'conflict_comments'
    id = db.Column(db.Integer, primary_key=True)
    conflict_id = db.Column(db.Integer, db.ForeignKey('conflicts.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='conflict_comments_list')

class ConflictResolution(db.Model):
    __tablename__ = 'conflict_resolutions'
    id = db.Column(db.Integer, primary_key=True)
    conflict_id = db.Column(db.Integer, db.ForeignKey('conflicts.id', ondelete='CASCADE'), nullable=False)
    resolved_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resolution_notes = db.Column(db.Text, nullable=False)
    resolved_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    resolver = db.relationship('User', backref='resolved_conflicts')

class ConflictHistory(db.Model):
    __tablename__ = 'conflict_history'

    id = db.Column(db.Integer, primary_key=True)
    conflict_id = db.Column(db.Integer, db.ForeignKey('conflicts.id', ondelete='CASCADE'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref='conflict_activities')

# Helper for Team Code
def generate_team_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

# Context Processor
@app.context_processor
def inject_user():
    user = None
    if 'user_id' in session:
        user = db.session.get(User, session['user_id'])
    return dict(current_user=user)

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        team_code = request.form.get('team_code')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            if team_code and not user.team_id:
                team = Team.query.filter_by(team_code=team_code).first()
                if team:
                    user.team_id = team.id
                    user.role = 'Member'
                    db.session.commit()
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        flash('Invalid email or password', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    action = request.args.get('action', 'choice')
    code = request.args.get('code', '')
    if request.method == 'POST':
        action = request.form.get('action')
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = generate_password_hash(request.form.get('password'))
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'danger')
            return redirect(url_for('register', action=action))
            
        if action == 'create':
            team_name = request.form.get('team_name')
            project_name = request.form.get('project_name')
            new_team = Team(name=team_name, team_code=generate_team_code())
            db.session.add(new_team)
            db.session.flush()
            new_project = Project(name=project_name, team_id=new_team.id)
            db.session.add(new_project)
            new_user = User(full_name=full_name, email=email, password=password, role='Team Lead', team_id=new_team.id)
            db.session.add(new_user)
            db.session.commit()
            session['user_id'] = new_user.id
            flash('Team and account created successfully!', 'success')
            return redirect(url_for('dashboard'))
        elif action == 'join':
            team_code = request.form.get('team_code')
            team = Team.query.filter_by(team_code=team_code).first()
            if not team:
                flash('Invalid team code', 'danger')
                return redirect(url_for('register', action='join'))
            new_user = User(full_name=full_name, email=email, password=password, role='Member', team_id=team.id)
            db.session.add(new_user)
            db.session.commit()
            session['user_id'] = new_user.id
            flash(f'Joined team {team.name} successfully!', 'success')
            return redirect(url_for('dashboard'))
    return render_template('register.html', action=action, prefill_code=code)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db.session.get(User, session['user_id'])
    project = Project.query.filter_by(team_id=user.team_id).first()

    if not user.team_id:
        stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'pending_tasks': 0,
            'team_members': 0,
            'open_conflicts': 0,
            'progress': 0
        }
        activities = []

    else:
        total_tasks = Task.query.join(Project).filter(
            Project.team_id == user.team_id
        ).count()

        completed_tasks = Task.query.join(Project).filter(
            Project.team_id == user.team_id,
            Task.status == 'Done'
        ).count()

        pending_tasks = Task.query.join(Project).filter(
            Project.team_id == user.team_id,
            Task.status != 'Done'
        ).count()

        progress = int((completed_tasks / total_tasks * 100)) if total_tasks > 0 else 0
        resolved_conflicts = Conflict.query.join(
            User,
            Conflict.reported_by == User.id
        ).filter(
            User.team_id == user.team_id,
            Conflict.status == 'Resolved'
        ).count()

        open_conflicts = Conflict.query.join(
            User,
            Conflict.reported_by == User.id
        ).filter(
            User.team_id == user.team_id,
            Conflict.status != 'Resolved',
            Conflict.status != 'Archived'
        ).count()

        conflict_health = 100 if (resolved_conflicts + open_conflicts) == 0 else int(
            (resolved_conflicts / (resolved_conflicts + open_conflicts)) * 100
        )

        stats = {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'pending_tasks': pending_tasks,
            'team_members': User.query.filter_by(team_id=user.team_id).count(),
            'open_conflicts': open_conflicts,
            'progress': progress,
            'conflict_health': conflict_health
        }

        activities = []

        task_activities = (
            TaskActivity.query
            .join(User, TaskActivity.user_id == User.id)
            .filter(User.team_id == user.team_id)
            .all()
        )

        for item in task_activities:
            activities.append({
                'user': item.user.full_name,
                'action': item.action,
                'time': item.created_at
            })

        conflict_activities = (
            ConflictHistory.query
            .join(User, ConflictHistory.user_id == User.id)
            .filter(User.team_id == user.team_id)
            .all()
        )

        for item in conflict_activities:
            activities.append({
                'user': item.user.full_name,
                'action': item.action,
                'time': item.created_at
            })

        activities.sort(
            key=lambda x: x['time'],
            reverse=True
        )

        activities = activities[:3]

    return render_template(
        'dashboard.html',
        stats=stats,
        activities=activities,
        project=project
    )

@app.route('/project/<int:project_id>')
def project_details(project_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    project = Project.query.get_or_404(project_id)

    return render_template(
        'project.html',
        project=project
    )

@app.route('/project/<int:project_id>/edit', methods=['POST'])
def edit_project(project_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db.session.get(User, session['user_id'])

    if user.role != 'Team Lead':
        flash('Only Team Lead can edit project details')
        return redirect(url_for('project_details', project_id=project_id))

    project = Project.query.get_or_404(project_id)

    project.name = request.form.get('name')
    project.description = request.form.get('description')
    project.objective = request.form.get('objective')
    project.technologies = request.form.get('technologies')
    project.outcome = request.form.get('outcome')

    db.session.commit()

    flash('Project details updated successfully')
    return redirect(url_for('project_details', project_id=project.id))

@app.route('/tasks')
def tasks():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if not user.team_id:
        return render_template('tasks.html', todo=[], in_progress=[], in_review=[], done=[], team_members=[])
    
    sort_by = request.args.get('sort', 'newest')
    filter_member = request.args.get('member')
    filter_priority = request.args.get('priority')
    filter_status = request.args.get('status')
    view_type = request.args.get('view', 'board')
    
    query = Task.query.join(Project).filter(Project.team_id == user.team_id)
    
    if filter_member:
        query = query.filter(Task.assigned_to == filter_member)
    if filter_priority:
        query = query.filter(Task.priority == filter_priority)
    if filter_status:
        if filter_status == 'Pending':
            query = query.filter(Task.status != 'Done')
        else:
            query = query.filter(Task.status == filter_status)

    if sort_by == 'priority':
        from sqlalchemy import case
        priority_order = case(
            (Task.priority == 'High', 1),
            (Task.priority == 'Medium', 2),
            (Task.priority == 'Low', 3),
            else_=4
        )
        query = query.order_by(priority_order)
    elif sort_by == 'due_date':
        query = query.order_by(Task.due_date.asc())
    elif sort_by == 'status':
        from sqlalchemy import case
        status_order = case(
            (Task.status == 'Todo', 1),
            (Task.status == 'In Progress', 2),
            (Task.status == 'In Review', 3),
            (Task.status == 'Done', 4),
            else_=5
        )
        query = query.order_by(status_order)
    elif sort_by == 'oldest':
        query = query.order_by(Task.created_at.asc())
    else: # newest
        query = query.order_by(Task.created_at.desc())

    all_tasks = query.all()
    team_members = User.query.filter_by(team_id=user.team_id).all()

    return render_template('tasks.html', 
                           todo=[t for t in all_tasks if t.status == 'Todo'],
                           in_progress=[t for t in all_tasks if t.status == 'In Progress'],
                           in_review=[t for t in all_tasks if t.status == 'In Review'],
                           done=[t for t in all_tasks if t.status == 'Done'],
                           all_tasks=all_tasks,
                           team_members=team_members,
                           current_sort=sort_by,
                           current_view=view_type,
                           filters={'member': filter_member, 'priority': filter_priority, 'status': filter_status})

@app.route('/tasks/add', methods=['POST'])
def add_task():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if user.role != 'Team Lead':
        flash('Only Team Leads can create tasks.', 'danger')
        return redirect(url_for('tasks'))
        
    project = Project.query.filter_by(team_id=user.team_id).first()
    if not project:
        flash('No project found for your team.', 'danger')
        return redirect(url_for('tasks'))
    
    due_date = None
    if request.form.get('due_date'):
        due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d').date()
        
    new_task = Task(title=request.form.get('title'),
                    description=request.form.get('description'),
                    priority=request.form.get('priority'),
                    due_date=due_date,
                    status='Todo',
                    project_id=project.id,
                    assigned_to=request.form.get('assigned_to'))
    db.session.add(new_task)
    db.session.flush()
    
    activity = TaskActivity(task_id=new_task.id, user_id=user.id, action='Created the task')
    db.session.add(activity)
    
    db.session.commit()
    flash('Task added successfully!', 'success')
    return redirect(url_for('tasks'))

@app.route('/tasks/edit/<int:id>', methods=['POST'])
def edit_task(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    task = Task.query.get_or_404(id)
    
    if user.role != 'Team Lead':
        flash('Only Team Leads can edit task details.', 'danger')
        return redirect(url_for('tasks'))
    
    old_status = task.status
    task.title = request.form.get('title')
    task.description = request.form.get('description')
    task.priority = request.form.get('priority')
    task.status = request.form.get('status')
    task.assigned_to = request.form.get('assigned_to')
    if request.form.get('due_date'):
        task.due_date = datetime.strptime(request.form.get('due_date'), '%Y-%m-%d').date()
        
    if old_status != task.status:
        activity = TaskActivity(task_id=task.id, user_id=user.id, action=f'Changed status from {old_status} to {task.status}')
        db.session.add(activity)
    
    db.session.commit()
    flash('Task updated!', 'success')
    return redirect(url_for('tasks'))

@app.route('/tasks/move/<int:id>/<string:status>')
def move_task(id, status):
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    task = Task.query.get_or_404(id)
    
    # Strictly Enforced Workflow
    allowed = False
    action_desc = ""
    
    if user.role == 'Team Lead':
        # Team Lead has full control over state transitions
        allowed = True
        if task.status == 'In Review' and status == 'Done':
            action_desc = "Approved task"
        elif task.status == 'In Review' and status == 'In Progress':
            action_desc = "Sent task back for revisions"
        else:
            action_desc = f"Moved task to {status}"
    else: # Member
        if task.assigned_to != user.id:
            flash('You can only update tasks assigned to you.', 'danger')
            return redirect(url_for('tasks'))
            
        # Member can only move: Todo -> In Progress, In Progress -> In Review
        if task.status == 'Todo' and status == 'In Progress':
            allowed = True
            action_desc = "Started working on task"
        elif task.status == 'In Progress' and status == 'In Review':
            allowed = True
            action_desc = "Submitted task for review"
        else:
            flash(f'Members cannot move tasks from {task.status} to {status}. Only Team Leads can approve or send back tasks.', 'danger')
            return redirect(url_for('tasks'))

    if allowed:
        old_status = task.status
        task.status = status
        activity = TaskActivity(task_id=task.id, user_id=user.id, action=action_desc)
        db.session.add(activity)
        db.session.commit()
        flash(f'Task updated: {action_desc}', 'success')
        
    return redirect(url_for('tasks'))

@app.route('/tasks/delete/<int:id>')
def delete_task(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if user.role != 'Team Lead':
        flash('Only Team Leads can delete tasks.', 'danger')
        return redirect(url_for('tasks'))
        
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    flash('Task deleted!', 'warning')
    return redirect(url_for('tasks'))

@app.route('/task/<int:id>')
def task_details(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    task = Task.query.get_or_404(id)
    team_members = User.query.filter_by(team_id=user.team_id).all()
    return render_template('task_details.html', task=task, team_members=team_members)

@app.route('/task/<int:id>/comment/add', methods=['POST'])
def add_task_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    content = request.form.get('content')
    if content:
        comment = TaskComment(content=content, user_id=session['user_id'], task_id=id)
        db.session.add(comment)
        db.session.commit()
    return redirect(url_for('task_details', id=id))

@app.route('/task/comment/edit/<int:id>', methods=['POST'])
def edit_task_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    comment = TaskComment.query.get_or_404(id)
    if comment.user_id != session['user_id']:
        flash('You can only edit your own comments.', 'danger')
        return redirect(url_for('task_details', id=comment.task_id))
    
    comment.content = request.form.get('content')
    db.session.commit()
    return redirect(url_for('task_details', id=comment.task_id))

@app.route('/task/comment/delete/<int:id>', methods=['POST'])
def delete_task_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    comment = TaskComment.query.get_or_404(id)
    task_id = comment.task_id
    if comment.user_id != session['user_id']:
        flash('You can only delete your own comments.', 'danger')
        return redirect(url_for('task_details', id=task_id))
    
    db.session.delete(comment)
    db.session.commit()
    return redirect(url_for('task_details', id=task_id))

@app.route('/tasks/api/<int:id>')
def get_task_api(id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    task = Task.query.get_or_404(id)
    return jsonify({
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'assigned_to': task.assignee_rel.full_name if task.assignee_rel else 'Unassigned',
        'assigned_to_id': task.assigned_to,
        'due_date': task.due_date.strftime('%Y-%m-%d') if task.due_date else None
    })

@app.route('/team')
def team():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    team_data = db.session.get(Team, user.team_id) if user.team_id else None
    members = User.query.filter_by(team_id=user.team_id).all() if user.team_id else []
    return render_template('team.html', members=members, team=team_data)

@app.route('/team/remove/<int:id>')
def remove_member(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    current_user = db.session.get(User, session['user_id'])
    if current_user.role != 'Team Lead':
        flash('Only Team Leads can remove members', 'danger')
        return redirect(url_for('team'))
    
    user_to_remove = db.session.get(User, id)
    if user_to_remove and user_to_remove.team_id == current_user.team_id:
        user_to_remove.team_id = None
        user_to_remove.role = 'Member'
        db.session.commit()
        flash(f'{user_to_remove.full_name} removed from team', 'warning')
    return redirect(url_for('team'))

@app.route('/team/promote/<int:id>')
def promote_member(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    current_user = db.session.get(User, session['user_id'])
    if current_user.role != 'Team Lead':
        flash('Only Team Leads can promote members', 'danger')
        return redirect(url_for('team'))
    
    user_to_promote = db.session.get(User, id)
    if user_to_promote and user_to_promote.team_id == current_user.team_id:
        user_to_promote.role = 'Team Lead'
        db.session.commit()
        flash(f'{user_to_promote.full_name} promoted to Team Lead', 'success')
    return redirect(url_for('team'))

@app.route('/team/export')
def export_team():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    members = User.query.filter_by(team_id=user.team_id).all()
    
    import io
    import csv
    from flask import make_response
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Name', 'Email', 'Role', 'Joined At'])
    for m in members:
        writer.writerow([m.id, m.full_name, m.email, m.role, m.created_at])
    
    response = make_response(output.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=team_members.csv"
    response.headers["Content-type"] = "text/csv"
    return response

def log_conflict_activity(conflict_id, user_id, action, details=None):
    log = ConflictHistory(conflict_id=conflict_id, user_id=user_id, action=action)
    db.session.add(log)
    db.session.commit()

@app.route('/conflicts')
def conflicts():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if not user.team_id:
        return render_template('conflicts.html', conflicts=[], stats={})
    
    all_conflicts = Conflict.query.join(User, Conflict.reported_by == User.id).filter(User.team_id == user.team_id).all()
    
    # Analytics
    total = len(all_conflicts)
    open_c = Conflict.query.join(User).filter(User.team_id == user.team_id, Conflict.status != 'Resolved', Conflict.status != 'Archived').count()
    resolved_c = Conflict.query.join(User).filter(User.team_id == user.team_id, Conflict.status == 'Resolved').count()
    
    # Most common category
    from sqlalchemy import func
    common_cat = db.session.query(Conflict.category, func.count(Conflict.category)).join(User).filter(User.team_id == user.team_id).group_by(Conflict.category).order_by(func.count(Conflict.category).desc()).first()
    common_cat = common_cat[0] if common_cat else "None"
    
    # Avg Resolution Time (in days)
    resolutions = ConflictResolution.query.join(Conflict).join(User, Conflict.reported_by == User.id).filter(User.team_id == user.team_id).all()
    avg_time = "0 days"
    if resolutions:
        total_time = 0
        for r in resolutions:
            delta = r.resolved_at - r.conflict.created_at
            total_time += delta.total_seconds()
        avg_days = (total_time / len(resolutions)) / 86400
        avg_time = f"{avg_days:.1f} days"
        
    success_rate = int((resolved_c / total * 100)) if total > 0 else 0
    
    stats = {
        'total': total,
        'open': open_c,
        'resolved': resolved_c,
        'avg_time': avg_time,
        'common_category': common_cat,
        'success_rate': success_rate
    }
    
    return render_template('conflicts.html', conflicts=all_conflicts, stats=stats)

@app.route('/conflicts/add', methods=['POST'])
def add_conflict():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    
    new_conflict = Conflict(
        title=request.form.get('title'),
        description=request.form.get('description'),
        category=request.form.get('category'),
        severity=request.form.get('severity'),
        is_anonymous=True if request.form.get('is_anonymous') else False,
        reported_by=user.id,
        status='Pending Validation'
    )
    db.session.add(new_conflict)
    db.session.commit()
    
    log_conflict_activity(new_conflict.id, user.id, 'Reported the conflict', f"Category: {new_conflict.category}, Severity: {new_conflict.severity}")
    
    flash('Conflict reported and pending validation!', 'warning')
    return redirect(url_for('conflicts'))

@app.route('/conflict/<int:id>')
def conflict_details(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    conflict = Conflict.query.get_or_404(id)
    # Find the most voted solution
    best_solution = None
    max_votes = -1
    for sol in conflict.solutions:
        vote_count = len(sol.votes)
        if vote_count > max_votes:
            max_votes = vote_count
            best_solution = sol
    
    # If multiple solutions have 0 votes, don't pick one as "best" unless there's at least one vote?
    # Actually, the requirement says "highlight the solution with highest votes".
    if max_votes <= 0:
        best_solution = None

    return render_template('conflict_details.html', conflict=conflict, best_solution=best_solution)

@app.route('/conflict/<int:id>/solution/add', methods=['POST'])
def add_solution(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    conflict = Conflict.query.get_or_404(id)
    if conflict.status == 'Resolved':
        flash('Cannot add solutions to a resolved conflict.', 'danger')
        return redirect(url_for('conflict_details', id=id))
        
    solution_text = request.form.get('solution_text')
    if solution_text:
        new_solution = ConflictSolution(conflict_id=id, solution_text=solution_text, author_id=session['user_id'])
        db.session.add(new_solution)
        history = ConflictHistory(conflict_id=id, action='Proposed a solution', user_id=session['user_id'])
        db.session.add(history)
        db.session.commit()
        flash('Solution proposed!', 'success')
    return redirect(url_for('conflict_details', id=id))

@app.route('/conflict/solution/edit/<int:id>', methods=['POST'])
def edit_solution(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    solution = ConflictSolution.query.get_or_404(id)
    if solution.author_id != session['user_id']:
        flash('You can only edit your own solutions.', 'danger')
        return redirect(url_for('conflict_details', id=solution.conflict_id))
    
    solution.solution_text = request.form.get('solution_text')
    db.session.commit()
    flash('Solution updated!', 'success')
    return redirect(url_for('conflict_details', id=solution.conflict_id))

@app.route('/conflict/solution/delete/<int:id>', methods=['POST'])
def delete_solution(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    solution = ConflictSolution.query.get_or_404(id)
    conflict_id = solution.conflict_id
    if solution.author_id != session['user_id']:
        flash('You can only delete your own solutions.', 'danger')
        return redirect(url_for('conflict_details', id=conflict_id))
    
    db.session.delete(solution)
    db.session.commit()
    flash('Solution deleted!', 'warning')
    return redirect(url_for('conflict_details', id=conflict_id))

@app.route('/conflict/solution/vote/<int:id>')
def vote_solution(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    solution = ConflictSolution.query.get_or_404(id)
    if solution.conflict.status == 'Resolved':
        flash('Voting is closed for resolved conflicts.', 'danger')
        return redirect(url_for('conflict_details', id=solution.conflict_id))
        
    existing_vote = ConflictSolutionVote.query.filter_by(user_id=session['user_id'], solution_id=id).first()
    if existing_vote:
        db.session.delete(existing_vote)
    else:
        new_vote = ConflictSolutionVote(user_id=session['user_id'], solution_id=id)
        db.session.add(new_vote)
    db.session.commit()
    return redirect(url_for('conflict_details', id=solution.conflict_id))

@app.route('/conflict/<int:id>/comment/add', methods=['POST'])
def add_conflict_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    conflict = Conflict.query.get_or_404(id)
    if conflict.status == 'Resolved':
        flash('Discussion is closed for resolved conflicts.', 'danger')
        return redirect(url_for('conflict_details', id=id))
        
    content = request.form.get('content')
    if content:
        comment = ConflictComment(content=content, user_id=session['user_id'], conflict_id=id)
        db.session.add(comment)
        history = ConflictHistory(conflict_id=id, action='Added a comment', user_id=session['user_id'])
        db.session.add(history)
        db.session.commit()
    return redirect(url_for('conflict_details', id=id))

@app.route('/conflict/comment/edit/<int:id>', methods=['POST'])
def edit_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    comment = ConflictComment.query.get_or_404(id)
    if comment.user_id != session['user_id']:
        flash('You can only edit your own comments.', 'danger')
        return redirect(url_for('conflict_details', id=comment.conflict_id))
    
    comment.content = request.form.get('content')
    db.session.commit()
    flash('Comment updated!', 'success')
    return redirect(url_for('conflict_details', id=comment.conflict_id))

@app.route('/conflict/comment/delete/<int:id>', methods=['POST'])
def delete_comment(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    comment = ConflictComment.query.get_or_404(id)
    conflict_id = comment.conflict_id
    if comment.user_id != session['user_id']:
        flash('You can only delete your own comments.', 'danger')
        return redirect(url_for('conflict_details', id=conflict_id))
    
    db.session.delete(comment)
    db.session.commit()
    flash('Comment deleted!', 'warning')
    return redirect(url_for('conflict_details', id=conflict_id))

@app.route('/conflicts/resolve/<int:id>')
def resolve_conflict(id):
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    if user.role != 'Team Lead':
        flash('Only Team Leads can resolve conflicts.', 'danger')
        return redirect(url_for('conflict_details', id=id))
        
    conflict = Conflict.query.get_or_404(id)
    conflict.status = 'Resolved'
    history = ConflictHistory(conflict_id=id, action='Resolved the conflict', user_id=session['user_id'])
    db.session.add(history)
    db.session.commit()
    flash('Conflict resolved!', 'success')
    return redirect(url_for('conflict_details', id=id))

@app.route('/conflicts/api/<int:id>')
def get_conflict_api(id):
    if 'user_id' not in session: return jsonify({'error': 'Unauthorized'}), 401
    conflict = Conflict.query.get_or_404(id)
    comments = [{
        'user': c.user.full_name,
        'content': c.content,
        'time': c.created_at.strftime('%b %d, %H:%M')
    } for c in conflict.comments]
    history = [{
        'user': h.user.full_name,
        'action': h.action,
        'time': h.created_at.strftime('%b %d, %H:%M')
    } for h in conflict.history]
    
    return jsonify({
        'id': conflict.id,
        'title': conflict.title,
        'description': conflict.description,
        'status': conflict.status,
        'comments': comments,
        'history': history
    })

@app.route('/profile')
def profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    user = db.session.get(User, session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/activity')
def activity():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user = db.session.get(User, session['user_id'])

    if not user.team_id:
        return render_template('activity.html', activities=[])

    activities = []

    # Task Activities
    task_activities = (
        TaskActivity.query
        .join(User, TaskActivity.user_id == User.id)
        .filter(User.team_id == user.team_id)
        .all()
    )

    for item in task_activities:
        activities.append({
            'user': item.user.full_name,
            'action': item.action,
            'time': item.created_at,
            'type': 'task'
        })

    # Conflict Activities
    conflict_activities = (
        ConflictHistory.query
        .join(User, ConflictHistory.user_id == User.id)
        .filter(User.team_id == user.team_id)
        .all()
    )

    for item in conflict_activities:
        activities.append({
            'user': item.user.full_name,
            'action': item.action,
            'time': item.created_at,
            'type': 'conflict'
        })

    # newest first
    activities.sort(key=lambda x: x['time'], reverse=True)

    return render_template(
        'activity.html',
        activities=activities
    )

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
