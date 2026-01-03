import os
import uuid  # For unique ticket codes
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, request, flash, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

def to_float_or_none(val):
    if val is None:
        return None
    val = str(val).strip()
    if val == '':
        return None
    try:
        return float(val)
    except ValueError:
        return None

def to_int_or_none(val):
    if val is None:
        return None
    val = str(val).strip()
    if val == '':
        return None
    try:
        return int(val)
    except ValueError:
        return None

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database', 'events.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_PATH}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

ALLOWED_SOCIETIES = {
    "society1": "General Society Head",
    "hult_prize": "Hult Prize Society",
    "ai_society": "Artificial Intelligence Society",
    "cultural_soc": "Cultural Society",
    "sports_club": "Sports Club",
    "business_club": "Business Club",
    "arts_drama": "Arts & Drama Society",
    "music_soc": "Music Society",
    "debate_club": "Debate & Declamation Club",
    "media_club": "Media & Photography Club",
    "ieee_branch": "IEEE Student Branch",
    "gdsc": "Google DSC",
    "adventure_club": "Adventure & Hiking Club",
    "literature_soc": "Literature Society",
    "gaming_guild": "Gaming Guild",
    "social_work": "Social Welfare Society",
}

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(50), nullable=False)
    security_key = db.Column(db.String(150), nullable=False)

class SocietyInfo(db.Model):
    __tablename__ = 'society_info'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    display_name = db.Column(db.String(200), nullable=False)
    advisor_name = db.Column(db.String(200))
    judges_list = db.Column(db.Text)
    cabinet_limit = db.Column(db.Integer, default=30)
    team_limit = db.Column(db.Integer, default=30)
    legal_status = db.Column(db.String(50), default='Good')
    admin_notes = db.Column(db.Text)

    logo_path = db.Column(db.Text)
    description = db.Column(db.Text)
    social_links = db.Column(db.Text)
    contact_email = db.Column(db.Text)
    office_location = db.Column(db.Text)

class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    full_name = db.Column(db.String(200))
    email = db.Column(db.String(200))
    roll_number = db.Column(db.String(100))
    department = db.Column(db.String(150))
    batch = db.Column(db.String(50))
    phone = db.Column(db.String(50))

class AdvisorApproval(db.Model):
    __tablename__ = 'advisor_approvals'
    id = db.Column(db.Integer, primary_key=True)
    society_username = db.Column(db.String(150), unique=True, nullable=False)
    advisor_username = db.Column(db.String(150))
    status = db.Column(db.String(50), default='Not Requested')
    requested_at = db.Column(db.String(50))
    decided_at = db.Column(db.String(50))
    advisor_notes = db.Column(db.Text)

class AdminStaffPermission(db.Model):
    __tablename__ = 'admin_staff_permissions'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    can_approve_events = db.Column(db.Integer, default=0)
    can_manage_societies = db.Column(db.Integer, default=0)
    can_view_reports = db.Column(db.Integer, default=0)

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    society = db.Column(db.String(150), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    date = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text)
    event_type = db.Column(db.String(100))
    budget_request = db.Column(db.Float)
    expected_audience = db.Column(db.Integer)
    resources_needed = db.Column(db.Text)
    status = db.Column(db.String(50), default='Pending')
    risk_level = db.Column(db.String(50), default='Low')
    resources_allocated = db.Column(db.Text)
    admin_feedback = db.Column(db.Text)
    ticket_price = db.Column(db.Float, default=0)
    revenue_collected = db.Column(db.Float, default=0)
    start_at = db.Column(db.String(50))     # 'YYYY-MM-DD HH:MM'
    end_at = db.Column(db.String(50))
    timezone = db.Column(db.String(50), default='UTC')

    capacity = db.Column(db.Integer)
    seats_sold = db.Column(db.Integer, default=0)
    rsvp_count = db.Column(db.Integer, default=0)

    registration_mode = db.Column(db.String(20), default='Paid')  # Paid or RSVP
    publish_status = db.Column(db.String(20), default='Draft')    # Draft/Published/Unpublished
    publish_at = db.Column(db.String(50))
    unpublish_at = db.Column(db.String(50))

    visibility = db.Column(db.String(20), default='Public')
    allowed_department = db.Column(db.String(150))
    allowed_year = db.Column(db.String(50))

    is_featured = db.Column(db.Integer, default=0)
    featured_rank = db.Column(db.Integer, default=0)

    venue_id = db.Column(db.Integer)
    poster_path = db.Column(db.Text)
    banner_path = db.Column(db.Text)

class Ticket(db.Model):
    __tablename__ = 'tickets'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_username = db.Column(db.String(150), nullable=False)
    ticket_type = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    unique_code = db.Column(db.String(20), nullable=False)
    purchase_date = db.Column(db.String(50), nullable=False)
    event = db.relationship('Event', backref='tickets')

class CompetitionTeam(db.Model):
    __tablename__ = 'competition_teams'
    id = db.Column(db.Integer, primary_key=True)
    society_username = db.Column(db.String(150), nullable=False)
    team_name = db.Column(db.String(150), nullable=False)
    member_names = db.Column(db.Text, nullable=False)
    idea_pitch = db.Column(db.Text)
    score = db.Column(db.Integer, default=0)
    is_winner = db.Column(db.Boolean, default=False)

class CabinetPosition(db.Model):
    __tablename__ = 'cabinet_positions'
    id = db.Column(db.Integer, primary_key=True)
    society_username = db.Column(db.String(150), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), default='Open')

class Application(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    position_id = db.Column(db.Integer, db.ForeignKey('cabinet_positions.id'), nullable=False)
    student_username = db.Column(db.String(150), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    skills = db.Column(db.Text, nullable=False)
    experience = db.Column(db.Text)
    education = db.Column(db.Text)
    status = db.Column(db.String(50), default='Applied')
    interview_date = db.Column(db.String(50))
    interview_location = db.Column(db.String(150))
    interview_feedback = db.Column(db.Text)
    position = db.relationship('CabinetPosition', backref='applications')
class Venue(db.Model):
    __tablename__ = 'venues'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), unique=True, nullable=False)
    location = db.Column(db.String(200))
    capacity = db.Column(db.Integer)
    notes = db.Column(db.Text)

class EventCategory(db.Model):
    __tablename__ = 'event_categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)

class EventCategoryMap(db.Model):
    __tablename__ = 'event_category_map'
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey('event_categories.id'), primary_key=True)

class EventTag(db.Model):
    __tablename__ = 'event_tags'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

class EventTagMap(db.Model):
    __tablename__ = 'event_tag_map'
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), primary_key=True)
    tag_id = db.Column(db.Integer, db.ForeignKey('event_tags.id'), primary_key=True)

class EventGallery(db.Model):
    __tablename__ = 'event_gallery'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    image_path = db.Column(db.Text, nullable=False)
    uploaded_at = db.Column(db.String(50))

class RSVP(db.Model):
    __tablename__ = 'rsvps'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_username = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default='Registered')
    created_at = db.Column(db.String(50), nullable=False)

class Waitlist(db.Model):
    __tablename__ = 'waitlist'
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    student_username = db.Column(db.String(150), nullable=False)
    status = db.Column(db.String(50), default='Waiting')
    created_at = db.Column(db.String(50), nullable=False)
    promoted_at = db.Column(db.String(50))    

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def staff_can(permission_field: str) -> bool:
    if current_user.role == 'admin':
        return True
    if current_user.role != 'admin_staff':
        return False
    perm = AdminStaffPermission.query.filter_by(username=current_user.username).first()
    if not perm:
        return False
    return bool(getattr(perm, permission_field, 0))

@app.route('/')
def index():
    featured = [e for e in Event.query.all() if is_event_published(e) and e.is_featured]
    featured.sort(key=lambda x: (x.featured_rank or 0), reverse=True)
    return render_template('index.html', featured_events=featured)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            if user.role in ['admin', 'admin_staff']:
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'society_head':
                return redirect(url_for('society_dashboard'))
            elif user.role == 'advisor':
                return redirect(url_for('advisor_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role in ['admin', 'admin_staff']:
        return redirect(url_for('admin_dashboard'))
    elif current_user.role == 'society_head':
        return redirect(url_for('society_dashboard'))
    elif current_user.role == 'advisor':
        return redirect(url_for('advisor_dashboard'))
    return redirect(url_for('student_dashboard'))

@app.route('/create-event', methods=['GET', 'POST'])
@login_required
def create_event():
    if current_user.role != 'society_head':
        return redirect(url_for('index'))

    if request.method == 'POST':
        new_event = Event(
            name=request.form.get('name'),
            society=current_user.username,
            location=request.form.get('location'),
            date=request.form.get('date'),
            description=request.form.get('description'),
            event_type=request.form.get('event_type'),

            # FIX: convert '' to None
            budget_request=to_float_or_none(request.form.get('budget_request')),
            expected_audience=to_int_or_none(request.form.get('expected_audience')),

            resources_needed=request.form.get('resources_needed'),
            status='Pending',

            # FIX: convert '' to 0 safely
            ticket_price=to_float_or_none(request.form.get('ticket_price')) or 0.0
        )

        db.session.add(new_event)
        db.session.commit()
        flash('Event created successfully! Waiting for admin approval.', 'success')
        return redirect(url_for('society_dashboard'))

    return render_template('create_event.html')
@app.route('/society')
@login_required
def society_dashboard():
    if current_user.role != 'society_head':
        return redirect(url_for('index'))

    events = Event.query.filter_by(society=current_user.username).all()

    # ✅ FIX: treat NULL revenue as 0
    total_rev = sum((e.revenue_collected or 0.0) for e in events)

    return render_template('society_dashboard.html', events=events, total_revenue=total_rev)

@app.route('/buy-ticket/<int:event_id>', methods=['GET', 'POST'])
@login_required
def buy_ticket(event_id):
    if current_user.role != 'student':
        flash('Only students can purchase tickets.', 'danger')
        return redirect(url_for('dashboard'))

    event = Event.query.get_or_404(event_id)

    if event.status != 'Approved':
        flash('This event is not available for ticket purchase yet.', 'danger')
        return redirect(url_for('student_dashboard'))

    try:
        event_date = datetime.strptime(event.date, '%Y-%m-%d')
        if event_date.date() < datetime.now().date():
            flash('This event has already passed.', 'danger')
            return redirect(url_for('student_dashboard'))
    except ValueError:
        flash('Warning: Event date format is invalid. Proceed with caution.', 'warning')

    # -------------------- CAPACITY CHECK --------------------
    if event.capacity:
        remaining = remaining_capacity(event)
        if remaining is not None and remaining <= 0:
            existing_w = Waitlist.query.filter_by(
                event_id=event.id,
                student_username=current_user.username
            ).first()

            if not existing_w:
                db.session.add(Waitlist(
                    event_id=event.id,
                    student_username=current_user.username,
                    status='Waiting',
                    created_at=datetime.now().strftime('%Y-%m-%d %H:%M')
                ))
                db.session.commit()

            flash('Event is sold out. You have been added to the waitlist.', 'info')
            return redirect(url_for('student_dashboard'))
    # --------------------------------------------------------

    existing_ticket = Ticket.query.filter_by(
        event_id=event.id,
        student_username=current_user.username
    ).first()

    if existing_ticket:
        flash('You have already purchased a ticket for this event.', 'danger')
        return redirect(url_for('student_dashboard'))

    if request.method == 'POST':
        ticket_type = request.form.get('ticket_type')

        valid_ticket_types = ['Single', 'Group-3', 'Group-5']
        if not ticket_type or ticket_type not in valid_ticket_types:
            flash('Please select a valid ticket type.', 'danger')
            return redirect(url_for('buy_ticket', event_id=event_id))

        base_price = float(event.ticket_price or 0.0)
        quantity = 1
        total_cost = 0.0

        if ticket_type == 'Single':
            quantity = 1
            total_cost = base_price
        elif ticket_type == 'Group-3':
            quantity = 3
            total_cost = (base_price * 3) * 0.90
        elif ticket_type == 'Group-5':
            quantity = 5
            total_cost = (base_price * 5) * 0.85

        total_cost = float(total_cost)

        if total_cost < 0:
            flash('Invalid pricing for this event.', 'danger')
            return redirect(url_for('buy_ticket', event_id=event_id))

        new_ticket = Ticket(
            event_id=event.id,
            student_username=current_user.username,
            ticket_type=ticket_type,
            quantity=quantity,
            total_price=total_cost,
            unique_code=str(uuid.uuid4())[:8].upper(),
            purchase_date=datetime.now().strftime('%Y-%m-%d %H:%M')
        )

        try:
            db.session.add(new_ticket)

            # ✅ UPDATE SEATS SOLD
            event.seats_sold = (event.seats_sold or 0) + quantity

            # ✅ UPDATE REVENUE (FIX)
            event.revenue_collected = float(event.revenue_collected or 0.0) + total_cost

            # (Optional but safe) ensure event update is tracked
            db.session.add(event)

            db.session.commit()
            flash(f'Ticket purchased successfully! Your ticket code: {new_ticket.unique_code}', 'success')
            return redirect(url_for('student_dashboard'))

        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred while processing your purchase: {str(e)}', 'danger')
            return redirect(url_for('buy_ticket', event_id=event_id))

    return render_template('buy_ticket.html', event=event)


@app.route('/print-ticket/<int:ticket_id>')
@login_required
def print_ticket(ticket_id):
    ticket = Ticket.query.get_or_404(ticket_id)
    allowed = False
    if ticket.student_username == current_user.username:
        allowed = True
    elif current_user.role in ['admin', 'admin_staff']:
        allowed = True
    elif current_user.role == 'society_head' and current_user.username == ticket.event.society:
        allowed = True

    if not allowed:
        flash('You are not authorized to view this ticket.', 'danger')
        return redirect(url_for('dashboard'))

    return render_template('ticket_print.html', ticket=ticket)

@app.route('/student-dashboard')
@login_required
def student_dashboard():
    if current_user.role != 'student':
        return redirect(url_for('dashboard'))

    my_apps = Application.query.filter_by(student_username=current_user.username).all()
    my_tickets = Ticket.query.filter_by(student_username=current_user.username).all()

    # --- NEW FILTER / SEARCH / SORT LOGIC ---
    q = request.args.get('q', '').strip()
    sort = request.args.get('sort', 'date_desc')
    soc = request.args.get('society', '').strip()
    etype = request.args.get('type', '').strip()
    mode = request.args.get('mode', '').strip()

    events_q = Event.query
    events = []

    for ev in events_q.all():
        # only approved & published events
        if not is_event_published(ev):
            continue

        if ev.visibility == 'Private':
            continue

        # filters
        if soc and ev.society != soc:
            continue
        if etype and (ev.event_type or '') != etype:
            continue
        if mode and (ev.registration_mode or '') != mode:
            continue
        if q and q.lower() not in (ev.name or '').lower() and q.lower() not in (ev.description or '').lower():
            continue

        events.append(ev)

    # sorting
    if sort == 'date_asc':
        events.sort(key=lambda x: (x.date or ''))
    elif sort == 'price_asc':
        events.sort(key=lambda x: (x.ticket_price or 0))
    elif sort == 'price_desc':
        events.sort(key=lambda x: (x.ticket_price or 0), reverse=True)
    else:
        events.sort(key=lambda x: (x.date or ''), reverse=True)

    if not events:
        flash('No approved events available for ticket purchase.', 'info')

    return render_template(
        'student_dashboard.html',
        applications=my_apps,
        events=events,
        tickets=my_tickets
    )

@app.route('/student-profile', methods=['GET', 'POST'])
@login_required
def student_profile():
    if current_user.role != 'student':
        return redirect(url_for('dashboard'))

    profile = StudentProfile.query.filter_by(username=current_user.username).first()
    if not profile:
        profile = StudentProfile(username=current_user.username)
        db.session.add(profile)
        db.session.commit()

    if request.method == 'POST':
        profile.full_name = request.form.get('full_name')
        profile.email = request.form.get('email')
        profile.roll_number = request.form.get('roll_number')
        profile.department = request.form.get('department')
        profile.batch = request.form.get('batch')
        profile.phone = request.form.get('phone')
        db.session.commit()
        flash('Profile updated.', 'success')
        return redirect(url_for('student_profile'))

    return render_template('student_profile.html', profile=profile)

@app.route('/society-profile/<society_username>')
def society_profile_public(society_username):
    info = SocietyInfo.query.filter_by(username=society_username).first_or_404()
    approval = AdvisorApproval.query.filter_by(society_username=society_username).first()
    return render_template('society_profile.html', info=info, approval=approval)

@app.route('/admin')
@login_required
def admin_dashboard():
    if current_user.role not in ['admin', 'admin_staff']:
        return redirect(url_for('index'))
    events = Event.query.order_by(Event.date.desc()).all()
    return render_template('adminDashboard.html', events=events)

@app.route('/manage-event/<int:event_id>', methods=['GET', 'POST'])
@login_required
def manage_event(event_id):
    if current_user.role == 'admin_staff' and not staff_can('can_approve_events'):
        return redirect(url_for('dashboard'))
    if current_user.role not in ['admin', 'admin_staff']:
        return redirect(url_for('dashboard'))

    event = Event.query.get_or_404(event_id)
    if request.method == 'POST':
        action = request.form.get('action')
        event.risk_level = request.form.get('risk_level')
        event.resources_allocated = request.form.get('resources_allocated')
        event.admin_feedback = request.form.get('admin_feedback')
        if action == 'approve':
            event.status = 'Approved'
            flash(f'Event "{event.name}" approved for ticket sales.', 'success')
        elif action == 'reject':
            event.status = 'Rejected'
            flash(f'Event "{event.name}" rejected.', 'danger')
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('manage_event.html', event=event)

@app.route('/view-event/<int:event_id>')
@login_required
def view_event(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template('view.html', event=event)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role')
        security_key = request.form.get('security_key')

        # BLOCK public registration for sensitive roles
        if role in ['advisor', 'admin_staff', 'admin']:
            flash('You are not allowed to register this role. Please contact admin.', 'danger')
            return redirect(url_for('register'))

        # Check if username already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('register'))
        
        # Validate society_head role
        if role == 'society_head':
            if username not in ALLOWED_SOCIETIES:
                flash('Invalid society username. Please use one of the predefined society accounts.', 'danger')
                return redirect(url_for('register'))

        # Create the new user
        new_user = User(
            username=username,
            password=generate_password_hash(password),
            role=role,
            security_key=security_key
        )
        db.session.add(new_user)
        db.session.commit()

        # Additional setups based on role
        if role == 'society_head':
            info = SocietyInfo.query.filter_by(username=username).first()
            if not info:
                display_name = ALLOWED_SOCIETIES.get(username, username)
                db.session.add(SocietyInfo(username=username, display_name=display_name))
                db.session.commit()

            appr = AdvisorApproval.query.filter_by(society_username=username).first()
            if not appr:
                db.session.add(AdvisorApproval(society_username=username, status='Not Requested'))
                db.session.commit()

        elif role == 'student':
            prof = StudentProfile.query.filter_by(username=username).first()
            if not prof:
                db.session.add(StudentProfile(username=username))
                db.session.commit()

        elif role == 'admin_staff':
            perm = AdminStaffPermission.query.filter_by(username=username).first()
            if not perm:
                db.session.add(AdminStaffPermission(username=username))
                db.session.commit()

        flash('Account created successfully.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and user.security_key == request.form.get('security_key'):
            user.password = generate_password_hash(request.form.get('new_password'))
            db.session.commit()
            flash('Reset', 'success')
            return redirect(url_for('login'))
        else:
            flash('Invalid', 'danger')
    return render_template('forgot_password.html')

@app.route('/manage-cabinet', methods=['GET', 'POST'])
@login_required
def manage_cabinet():
    if current_user.role != 'society_head': return redirect(url_for('index'))
    if request.method == 'POST' and 'create_position' in request.form:
        new_pos = CabinetPosition(
            society_username=current_user.username,
            title=request.form.get('title'),
            seats=request.form.get('seats'),
            status='Open'
        )
        db.session.add(new_pos)
        db.session.commit()
        flash('Position Open', 'success')
        return redirect(url_for('manage_cabinet'))
    positions = CabinetPosition.query.filter_by(society_username=current_user.username).all()
    ids = [p.id for p in positions]
    apps = Application.query.filter(Application.position_id.in_(ids)).all() if ids else []
    return render_template('manage_cabinet.html', positions=positions, applications=apps)

@app.route('/recruitment-hub')
@login_required
def recruitment_hub():
    positions = CabinetPosition.query.filter_by(status='Open').all()
    return render_template('recruitment_hub.html', positions=positions)

@app.route('/apply/<int:pos_id>', methods=['GET', 'POST'])
@login_required
def apply_position(pos_id):
    pos = CabinetPosition.query.get(pos_id)
    if request.method == 'POST':
        db.session.add(Application(
            position_id=pos_id,
            student_username=current_user.username,
            full_name=request.form.get('full_name'),
            skills=request.form.get('skills'),
            experience=request.form.get('experience'),
            education=request.form.get('education')
        ))
        db.session.commit()
        flash('Applied', 'success')
        return redirect(url_for('student_dashboard'))
    return render_template('apply_form.html', position=pos)

@app.route('/process-application/<int:app_id>', methods=['POST'])
@login_required
def process_application(app_id):
    app_obj = Application.query.get(app_id)
    if request.form.get('action') == 'schedule':
        app_obj.status = 'Interview Scheduled'
        app_obj.interview_date = request.form.get('date')
        app_obj.interview_location = request.form.get('location')
    elif request.form.get('action') == 'select':
        app_obj.status = 'Selected'
    elif request.form.get('action') == 'reject':
        app_obj.status = 'Rejected'
    db.session.commit()
    return redirect(url_for('manage_cabinet'))

@app.route('/society-settings', methods=['GET', 'POST'])
@login_required
def society_settings():
    info = SocietyInfo.query.filter_by(username=current_user.username).first()

    if not info and current_user.role == 'society_head':
        display_name = ALLOWED_SOCIETIES.get(current_user.username, current_user.username)
        info = SocietyInfo(username=current_user.username, display_name=display_name)
        db.session.add(info)
        db.session.commit()

    # Ensure approval row exists (self heal)
    approval = AdvisorApproval.query.filter_by(society_username=current_user.username).first()
    if not approval and current_user.role == 'society_head':
        approval = AdvisorApproval(society_username=current_user.username, status='Not Requested')
        db.session.add(approval)
        db.session.commit()

    if request.method == 'POST':
        if not info:
            flash('Society profile not found. Please contact admin.', 'danger')
            return redirect(url_for('society_dashboard'))

        action = request.form.get('action', 'save_settings')

        # 1) Save settings (existing + new fields)
        if action == 'save_settings':
            info.advisor_name = request.form.get('advisor_name')
            info.judges_list = request.form.get('judges_list')

            info.logo_path = request.form.get('logo_path')
            info.description = request.form.get('description')
            info.social_links = request.form.get('social_links')
            info.contact_email = request.form.get('contact_email')
            info.office_location = request.form.get('office_location')

            db.session.commit()
            flash('Saved', 'success')
            return redirect(url_for('society_settings'))

        # 2) Request advisor approval (same page, no nested form)
        if action == 'request_advisor_approval':
            advisor_username = request.form.get('advisor_username')

            if not advisor_username:
                flash('Please enter an advisor username.', 'danger')
                return redirect(url_for('society_settings'))

            advisor = User.query.filter_by(username=advisor_username, role='advisor').first()
            if not advisor:
                flash('Invalid advisor username (must be an advisor account).', 'danger')
                return redirect(url_for('society_settings'))

            if not approval:
                approval = AdvisorApproval(society_username=current_user.username)
                db.session.add(approval)

            approval.advisor_username = advisor_username
            approval.status = 'Pending'
            approval.requested_at = datetime.now().strftime('%Y-%m-%d %H:%M')
            approval.decided_at = None
            approval.advisor_notes = None
            db.session.commit()

            flash('Advisor approval requested.', 'success')
            return redirect(url_for('society_settings'))

        flash('Invalid action.', 'danger')
        return redirect(url_for('society_settings'))

    return render_template('society_settings.html', info=info, approval=approval)

@app.route('/request-advisor-approval', methods=['POST'])
@login_required
def request_advisor_approval():
    # Keep this route (not removing any feature); it can still be used elsewhere.
    if current_user.role != 'society_head':
        return redirect(url_for('dashboard'))

    advisor_username = request.form.get('advisor_username')
    advisor = User.query.filter_by(username=advisor_username, role='advisor').first()
    if not advisor:
        flash('Invalid advisor username (must be an advisor account).', 'danger')
        return redirect(url_for('society_settings'))

    appr = AdvisorApproval.query.filter_by(society_username=current_user.username).first()
    if not appr:
        appr = AdvisorApproval(society_username=current_user.username)
        db.session.add(appr)

    appr.advisor_username = advisor_username
    appr.status = 'Pending'
    appr.requested_at = datetime.now().strftime('%Y-%m-%d %H:%M')
    appr.decided_at = None
    appr.advisor_notes = None
    db.session.commit()

    flash('Advisor approval requested.', 'success')
    return redirect(url_for('society_settings'))

@app.route('/advisor')
@login_required
def advisor_dashboard():
    if current_user.role != 'advisor':
        return redirect(url_for('dashboard'))
    pending = AdvisorApproval.query.filter_by(advisor_username=current_user.username, status='Pending').all()
    return render_template('advisor_dashboard.html', approvals=pending)

@app.route('/advisor/decide/<int:approval_id>', methods=['POST'])
@login_required
def advisor_decide(approval_id):
    if current_user.role != 'advisor':
        return redirect(url_for('dashboard'))

    appr = AdvisorApproval.query.get_or_404(approval_id)
    if appr.advisor_username != current_user.username:
        flash('Unauthorized', 'danger')
        return redirect(url_for('advisor_dashboard'))

    action = request.form.get('action')
    notes = request.form.get('advisor_notes')

    if action == 'approve':
        appr.status = 'Approved'
    elif action == 'reject':
        appr.status = 'Rejected'
    else:
        flash('Invalid action', 'danger')
        return redirect(url_for('advisor_dashboard'))

    appr.advisor_notes = notes
    appr.decided_at = datetime.now().strftime('%Y-%m-%d %H:%M')
    db.session.commit()
    flash('Decision saved.', 'success')
    return redirect(url_for('advisor_dashboard'))

@app.route('/manage-competition', methods=['GET', 'POST'])
@login_required
def manage_competition():
    info = SocietyInfo.query.filter_by(username=current_user.username).first()
    if not info or info.legal_status == 'Suspended':
        return redirect(url_for('society_dashboard'))

    if request.method == 'POST' and 'add_team' in request.form:
        db.session.add(CompetitionTeam(
            society_username=current_user.username,
            team_name=request.form.get('team_name'),
            member_names=request.form.get('member_names'),
            idea_pitch=request.form.get('idea_pitch')
        ))
        db.session.commit()

    elif request.method == 'POST' and 'update_score' in request.form:
        tm = CompetitionTeam.query.get(request.form.get('team_id'))
        if not tm:
            return "Team not found", 404

        tm.score = request.form.get('score')

        if 'is_winner' in request.form:
            CompetitionTeam.query.filter_by(society_username=current_user.username).update({'is_winner': False})
            tm.is_winner = True
        else:
            tm.is_winner = False

        db.session.commit()

    return render_template('manage_competition.html', info=info,
                           teams=CompetitionTeam.query.filter_by(society_username=current_user.username).all())

@app.route('/admin-societies', methods=['GET', 'POST'])
@login_required
def admin_societies():
    if current_user.role == 'admin_staff' and not staff_can('can_manage_societies'):
        return redirect(url_for('dashboard'))
    if current_user.role not in ['admin', 'admin_staff']:
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        s = SocietyInfo.query.get(request.form.get('society_id'))
        s.legal_status = request.form.get('legal_status')
        s.admin_notes = request.form.get('admin_notes')
        s.cabinet_limit = request.form.get('cabinet_limit')
        s.team_limit = request.form.get('team_limit')
        db.session.commit()
    return render_template('admin_societies.html', societies=SocietyInfo.query.all())
@app.route('/create-staff', methods=['GET', 'POST'])
@login_required
def create_staff():
    # Only main admin can create staff accounts
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        role = request.form.get('role', '').strip()  # advisor or admin_staff
        security_key = request.form.get('security_key', '').strip()

        if not username or not password or not security_key:
            flash('All fields are required.', 'danger')
            return redirect(url_for('create_staff'))

        if role not in ['advisor', 'admin_staff']:
            flash('Invalid role selection.', 'danger')
            return redirect(url_for('create_staff'))

        if User.query.filter_by(username=username).first():
            flash('User already exists.', 'danger')
            return redirect(url_for('create_staff'))

        new_user = User(
            username=username,
            password=generate_password_hash(password),
            role=role,
            security_key=security_key
        )
        db.session.add(new_user)
        db.session.commit()

        # If admin_staff, create permissions row
        if role == 'admin_staff':
            perm = AdminStaffPermission.query.filter_by(username=username).first()
            if not perm:
                db.session.add(AdminStaffPermission(username=username))
                db.session.commit()

        flash(f'{role} account created successfully: {username}', 'success')
        return redirect(url_for('create_staff'))

    # List current staff for admin view
    advisors = User.query.filter_by(role='advisor').all()
    staff = User.query.filter_by(role='admin_staff').all()
    perms = {p.username: p for p in AdminStaffPermission.query.all()}

    return render_template('create_staff.html', advisors=advisors, staff=staff, perms=perms)

@app.route('/admin-staff', methods=['GET', 'POST'])
@login_required
def admin_staff_manage():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        username = request.form.get('username')
        staff = User.query.filter_by(username=username, role='admin_staff').first()
        if not staff:
            flash('Admin staff user not found.', 'danger')
            return redirect(url_for('admin_staff_manage'))

        perm = AdminStaffPermission.query.filter_by(username=username).first()
        if not perm:
            perm = AdminStaffPermission(username=username)
            db.session.add(perm)

        perm.can_approve_events = 1 if request.form.get('can_approve_events') else 0
        perm.can_manage_societies = 1 if request.form.get('can_manage_societies') else 0
        perm.can_view_reports = 1 if request.form.get('can_view_reports') else 0
        db.session.commit()
        flash('Permissions updated.', 'success')
        return redirect(url_for('admin_staff_manage'))

    staff_users = User.query.filter_by(role='admin_staff').all()
    perms = {p.username: p for p in AdminStaffPermission.query.all()}
    return render_template('admin_staff.html', staff_users=staff_users, perms=perms)
@app.route('/rsvp/<int:event_id>', methods=['POST'])
@login_required
def rsvp_event(event_id):
    if current_user.role != 'student':
        return redirect(url_for('dashboard'))

    event = Event.query.get_or_404(event_id)
    if not is_event_published(event):
        flash('Event not available.', 'danger')
        return redirect(url_for('student_dashboard'))

    if (event.registration_mode or 'Paid') != 'RSVP':
        flash('This event is not RSVP-based.', 'danger')
        return redirect(url_for('student_dashboard'))

    # capacity check for RSVP
    if event.capacity:
        rem = remaining_capacity(event)
        if rem is not None and rem <= 0:
            w = Waitlist.query.filter_by(event_id=event.id, student_username=current_user.username).first()
            if not w:
                db.session.add(Waitlist(event_id=event.id, student_username=current_user.username,
                                        status='Waiting', created_at=now_str()))
                db.session.commit()
            flash('RSVP is full. Added to waitlist.', 'info')
            return redirect(url_for('student_dashboard'))

    existing = RSVP.query.filter_by(event_id=event.id, student_username=current_user.username).first()
    if existing and existing.status == 'Registered':
        flash('You are already registered.', 'info')
        return redirect(url_for('student_dashboard'))

    if not existing:
        existing = RSVP(event_id=event.id, student_username=current_user.username, status='Registered', created_at=now_str())
        db.session.add(existing)
    else:
        existing.status = 'Registered'

    event.rsvp_count = (event.rsvp_count or 0) + 1
    db.session.commit()
    flash('RSVP successful!', 'success')
    return redirect(url_for('student_dashboard'))

def promote_waitlist(event):
    """
    Moves the first waiting user to confirmed status when a seat becomes available.
    """
    # Get the earliest waiting user
    waiting = Waitlist.query.filter_by(
        event_id=event.id,
        status='Waiting'
    ).order_by(Waitlist.created_at.asc()).first()

    if not waiting:
        return

    # Create a free RSVP / ticket slot
    new_rsvp = RSVP(
        event_id=event.id,
        student_username=waiting.student_username,
        status='Registered'
    )

    db.session.add(new_rsvp)

    # Remove from waitlist
    db.session.delete(waiting)

    # Update event counter
    if event.rsvp_count is not None:
        event.rsvp_count += 1

    db.session.commit()
def promote_waitlist(event: Event):
    if not event.capacity:
        return
    rem = remaining_capacity(event)
    if rem is None or rem <= 0:
        return

    next_w = Waitlist.query.filter_by(event_id=event.id, status='Waiting').order_by(Waitlist.created_at.asc()).first()
    if not next_w:
        return

    if (event.registration_mode or 'Paid') == 'RSVP':
        existing = RSVP.query.filter_by(event_id=event.id, student_username=next_w.student_username).first()
        if not existing:
            existing = RSVP(event_id=event.id, student_username=next_w.student_username,
                            status='Registered', created_at=now_str())
            db.session.add(existing)
        else:
            existing.status = 'Registered'
        event.rsvp_count = (event.rsvp_count or 0) + 1
    else:
        # For paid mode, promotion means giving user access; real systems send payment link.
        # Here we mark promoted; student can attempt buy again when seat opens.
        pass

    next_w.status = 'Promoted'
    next_w.promoted_at = now_str()
    db.session.commit()

def now_str():
    return datetime.now().strftime('%Y-%m-%d %H:%M')

def parse_dt(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d %H:%M')
    except ValueError:
        return None

def is_event_published(event: Event) -> bool:
    # maintain your existing admin approval requirement
    if event.status != 'Approved':
        return False

    if event.publish_status != 'Published':
        # allow scheduled publishing
        if event.publish_status == 'Draft':
            return False

    # handle publish_at/unpublish_at windows
    now = datetime.now()
    pub_at = parse_dt(event.publish_at)
    unpub_at = parse_dt(event.unpublish_at)
    if pub_at and now < pub_at:
        return False
    if unpub_at and now >= unpub_at:
        return False
    return True

def remaining_capacity(event: Event) -> int | None:
    if not event.capacity:
        return None
    used = event.seats_sold if event.registration_mode == 'Paid' else event.rsvp_count
    return max(event.capacity - used, 0)

def venue_conflicts(venue_id: int, start_at: str, end_at: str, exclude_event_id: int | None = None) -> bool:
    if not venue_id or not start_at or not end_at:
        return False
    s = parse_dt(start_at)
    e = parse_dt(end_at)
    if not s or not e:
        return False

    q = Event.query.filter_by(venue_id=venue_id).filter(Event.status != 'Rejected')
    if exclude_event_id:
        q = q.filter(Event.id != exclude_event_id)

    # naive overlap check: existing.start < new.end AND existing.end > new.start
    for ev in q.all():
        es = parse_dt(ev.start_at)
        ee = parse_dt(ev.end_at)
        if not es or not ee:
            continue
        if es < e and ee > s:
            return True
    return False
@app.route('/edit-event/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    if current_user.role != 'society_head' or event.society != current_user.username:
        return redirect(url_for('dashboard'))

    venues = Venue.query.order_by(Venue.name.asc()).all()

    if request.method == 'POST':
        event.start_at = request.form.get('start_at')
        event.end_at = request.form.get('end_at')
        event.timezone = request.form.get('timezone') or event.timezone or 'UTC'

        event.capacity = request.form.get('capacity') or None
        try:
            event.capacity = int(event.capacity) if event.capacity is not None else None
        except ValueError:
            event.capacity = None

        event.registration_mode = request.form.get('registration_mode') or event.registration_mode or 'Paid'
        event.publish_status = request.form.get('publish_status') or event.publish_status or 'Draft'
        event.publish_at = request.form.get('publish_at') or None
        event.unpublish_at = request.form.get('unpublish_at') or None

        event.visibility = request.form.get('visibility') or event.visibility or 'Public'
        event.allowed_department = request.form.get('allowed_department')
        event.allowed_year = request.form.get('allowed_year')

        # ✅ FIX: normalize paths so images always load
        event.poster_path = normalize_media_path(request.form.get('poster_path'))
        event.banner_path = normalize_media_path(request.form.get('banner_path'))

        venue_id = request.form.get('venue_id') or None
        try:
            venue_id = int(venue_id) if venue_id else None
        except ValueError:
            venue_id = None

        if venue_id and venue_conflicts(venue_id, event.start_at, event.end_at, exclude_event_id=event.id):
            flash('Venue conflict detected for selected time slot.', 'danger')
            return redirect(url_for('edit_event', event_id=event.id))

        event.venue_id = venue_id

        db.session.commit()
        flash('Event updated.', 'success')
        return redirect(url_for('society_dashboard'))

    return render_template('edit_event.html', event=event, venues=venues)

@app.route('/admin-featured', methods=['GET', 'POST'])
@login_required
def admin_featured():
    if current_user.role not in ['admin', 'admin_staff']:
        return redirect(url_for('dashboard'))
    if current_user.role == 'admin_staff' and not staff_can('can_view_reports'):
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        ev = Event.query.get(request.form.get('event_id'))
        if ev:
            ev.is_featured = 1 if request.form.get('is_featured') else 0
            try:
                ev.featured_rank = int(request.form.get('featured_rank') or 0)
            except ValueError:
                ev.featured_rank = 0
            db.session.commit()
        return redirect(url_for('admin_featured'))

    events = Event.query.order_by(Event.date.desc()).all()
    return render_template('admin_featured.html', events=events)
@app.route('/event/<int:event_id>.ics')
def event_ics(event_id):
    event = Event.query.get_or_404(event_id)
    if not is_event_published(event):
        abort(404)

    # Basic ICS formatting (no external libs)
    uid = f"{event.id}@campuseventhub"
    dtstart = parse_dt(event.start_at) or parse_dt(f"{event.date} 00:00")
    dtend = parse_dt(event.end_at) or dtstart
    if not dtstart:
        abort(404)

    def fmt(dt):
        return dt.strftime("%Y%m%dT%H%M%S")

    ics = "\r\n".join([
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//CampusEventHub//EN",
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{fmt(datetime.utcnow())}Z",
        f"DTSTART:{fmt(dtstart)}",
        f"DTEND:{fmt(dtend)}",
        f"SUMMARY:{event.name}",
        f"LOCATION:{event.location}",
        "END:VEVENT",
        "END:VCALENDAR",
        ""
    ])
def normalize_media_path(p):
    """
    Normalizes poster/banner input so it always becomes a valid browser URL.
    Supports:
      - https://... external URLs
      - /static/... absolute static URLs
      - static/img/.. or img/.. or just filename
      - Windows backslashes
      - accidental filesystem paths containing /static/
    """
    if not p:
        return None

    p = str(p).strip()
    if p == "":
        return None

    # External URLs remain unchanged
    if p.startswith("http://") or p.startswith("https://"):
        return p

    # Normalize slashes
    p = p.replace("\\", "/")

    # If someone pasted a filesystem path containing /static/, keep from /static/ onwards
    if "/static/" in p:
        p = p[p.index("/static/"):]
        return p

    # If starts with static/, make it /static/
    if p.startswith("static/"):
        return "/" + p

    # If starts with img/, assume it is under /static/img/
    if p.startswith("img/"):
        return "/static/" + p

    # If only filename provided, assume /static/img/<filename>
    if "/" not in p:
        return "/static/img/" + p

    # Otherwise, ensure absolute URL path
    if not p.startswith("/"):
        p = "/" + p

    return p    

    return app.response_class(ics, mimetype="text/calendar")
if __name__ == "__main__":
    app.run(debug=True)