import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from forms import RegistrationForm, LoginForm, RescueRequestForm
from models import db, User, RescueRequest

# --- CẤU HÌNH ỨNG DỤNG ---
app = Flask(__name__)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SECRET_KEY'] = 'a_very_secret_key_that_you_should_change'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'rescue.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# --- KHỞI TẠO CÁC EXTENSION ---
db.init_app(app)
bcrypt = Bcrypt(app)
csrf = CSRFProtect(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = "Vui lòng đăng nhập để truy cập trang này."
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- ROUTES CHUNG ---
@app.route("/")
def index():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif current_user.role == 'rescue':
            return redirect(url_for('rescue_map'))
        elif current_user.role == 'citizen':
            return redirect(url_for('citizen_dashboard'))
    return render_template('index.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password, role=form.role.data)
        db.session.add(user)
        db.session.commit()
        flash('Tài khoản đã được tạo! Bạn có thể đăng nhập.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', title='Đăng Ký', form=form)

@app.route("/login", methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated: return redirect(url_for('index'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            flash('Đăng nhập thành công!', 'success')
            return redirect(next_page) if next_page else redirect(url_for('index'))
        else:
            flash('Thông tin đăng nhập không chính xác. Vui lòng thử lại.', 'danger')
    return render_template('login.html', title='Đăng Nhập', form=form)

@app.route("/logout")
def logout():
    logout_user()
    return redirect(url_for('index'))

# --- ROUTES CỦA CÔNG DÂN ---
@app.route("/dashboard")
@login_required
def citizen_dashboard():
    if current_user.role != 'citizen':
        flash('Bạn không có quyền truy cập trang này.', 'danger')
        return redirect(url_for('index'))
    form = RescueRequestForm()
    my_requests = db.session.query(RescueRequest).filter_by(citizen_id=current_user.id).order_by(RescueRequest.date_posted.desc()).all()
    return render_template('citizen_dashboard.html', title='Bảng điều khiển', form=form, requests=my_requests)

@app.route("/request/new", methods=['POST'])
@login_required
def new_request():
    form = RescueRequestForm()
    if form.validate_on_submit():
        req = RescueRequest(name=form.name.data, phone=form.phone.data, address=form.address.data,
                            description=form.description.data, latitude=form.latitude.data,
                            longitude=form.longitude.data, citizen_id=current_user.id)
        db.session.add(req)
        db.session.commit()
        flash('Yêu cầu cứu hộ của bạn đã được gửi!', 'success')
    else:
        for field, errors in form.errors.items():
            for error in errors:
                flash(f"Lỗi ở trường '{getattr(form, field).label.text}': {error}", 'danger')
    return redirect(url_for('citizen_dashboard'))
    
# --- ROUTES CỦA ĐỘI CỨU HỘ ---
@app.route("/rescue/map")
@login_required
def rescue_map():
    if current_user.role != 'rescue':
        flash('Bạn không có quyền truy cập trang này.', 'danger')
        return redirect(url_for('index'))
    return render_template('rescue_map.html', title='Bản đồ cứu hộ')

@app.route("/api/requests")
@login_required
def get_requests():
    if current_user.role not in ['rescue', 'admin']:
        return jsonify({'error': 'Unauthorized'}), 403
    requests_query = db.session.query(RescueRequest).filter(RescueRequest.status != 'Completed').all()
    requests_data = [{'id': req.id, 'name': req.name, 'phone': req.phone, 'address': req.address,
                      'description': req.description, 'latitude': req.latitude, 'longitude': req.longitude,
                      'status': req.status, 'date_posted': req.date_posted.strftime('%d/%m/%Y %H:%M')}
                     for req in requests_query]
    return jsonify(requests_data)

@app.route("/rescue/confirm/<int:request_id>", methods=['POST'])
@csrf.exempt
@login_required
def confirm_rescue(request_id):
    if current_user.role != 'rescue': return jsonify({'status': 'error', 'message': 'Không được phép'}), 403
    req = db.session.get(RescueRequest, request_id)
    if req and req.status == 'Pending':
        req.status = 'In Progress'
        req.rescue_team_id = current_user.id
        db.session.commit()
        return jsonify({'status': 'success', 'message': f'Đã nhận yêu cầu #{req.id}.'})
    return jsonify({'status': 'error', 'message': 'Yêu cầu này đã được đội khác nhận.'})

@app.route("/rescue/complete/<int:request_id>", methods=['POST'])
@csrf.exempt
@login_required
def complete_rescue(request_id):
    if current_user.role != 'rescue': return jsonify({'status': 'error', 'message': 'Không được phép'}), 403
    req = db.session.get(RescueRequest, request_id)
    if req and req.rescue_team_id == current_user.id:
        req.status = 'Completed'
        db.session.commit()
        return jsonify({'status': 'success', 'message': f'Đã hoàn thành yêu cầu #{req.id}.'})
    return jsonify({'status': 'error', 'message': 'Bạn không phải đội cứu hộ phụ trách.'})
        
# --- ROUTES CỦA ADMIN ---
@app.route("/admin/dashboard")
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        flash('Bạn không có quyền truy cập trang này.', 'danger')
        return redirect(url_for('index'))
    stats = {
        'total': db.session.query(RescueRequest).count(),
        'pending': db.session.query(RescueRequest).filter_by(status='Pending').count(),
        'in_progress': db.session.query(RescueRequest).filter_by(status='In Progress').count(),
        'completed': db.session.query(RescueRequest).filter_by(status='Completed').count()
    }
    users = db.session.query(User).order_by(User.id).all()
    return render_template('admin_dashboard.html', title='Quản Trị', stats=stats, users=users)

@app.route("/admin/user/delete/<int:user_id>", methods=['POST'])
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Hành động không được phép.', 'danger')
        return redirect(url_for('index'))
    user_to_delete = db.session.get(User, user_id)
    if user_to_delete and user_to_delete.id == current_user.id:
        flash('Bạn không thể xóa chính mình.', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    if user_to_delete:
        db.session.query(RescueRequest).filter_by(citizen_id=user_id).delete()
        db.session.delete(user_to_delete)
        db.session.commit()
        flash('Đã xóa người dùng thành công.', 'success')
    return redirect(url_for('admin_dashboard'))

# --- CHẠY ỨNG DỤNG ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

