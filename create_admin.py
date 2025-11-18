from app import app, db, bcrypt, User

# Hàm để tạo admin
def create_admin_user():
    with app.app_context():
        # Kiểm tra xem admin đã tồn tại chưa
        admin_exists = User.query.filter_by(username='admin').first()
        if not admin_exists:
            hashed_password = bcrypt.generate_password_hash('adminpassword').decode('utf-8')
            admin_user = User(username='admin', email='admin@example.com', password=hashed_password, role='admin')
            db.session.add(admin_user)
            db.session.commit()
            print("Admin user created successfully!")
        else:
            print("Admin user already exists.")

# Chạy hàm khi file được thực thi
if __name__ == '__main__':
    create_admin_user()