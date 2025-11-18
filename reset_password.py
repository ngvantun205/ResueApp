# reset_password.py
# CHẠY FILE NÀY TỪ TERMINAL ĐỂ ĐẶT LẠI MẬT KHẨU CHO MỘT NGƯỜI DÙNG

from app import app, db, bcrypt, User

# --- THAY ĐỔI THÔNG TIN Ở ĐÂY ---

# 1. Điền chính xác email của tài khoản bạn muốn đặt lại mật khẩu
USER_EMAIL_TO_RESET = ""

# 2. Đặt một mật khẩu mới đơn giản để kiểm tra
NEW_PASSWORD = "password123"

# ------------------------------------

def reset_user_password():
    """Finds a user by email and resets their password."""
    with app.app_context():
        # Tìm người dùng trong database
        user = User.query.filter_by(email=USER_EMAIL_TO_RESET).first()

        if user:
            print(f"Đã tìm thấy người dùng: '{user.username}' với email '{user.email}'.")
            
            # Mã hóa mật khẩu mới
            hashed_password = bcrypt.generate_password_hash(NEW_PASSWORD).decode('utf-8')
            
            # Cập nhật mật khẩu và lưu vào database
            user.password = hashed_password
            db.session.commit()
            
            print(f"THÀNH CÔNG! Mật khẩu cho người dùng '{user.username}' đã được cập nhật thành '{NEW_PASSWORD}'.")
            print("Bây giờ hãy thử đăng nhập lại bằng mật khẩu mới này.")
        else:
            print(f"LỖI: Không tìm thấy người dùng nào với email '{USER_EMAIL_TO_RESET}'.")
            print("Vui lòng kiểm tra lại email trong file rescue.db hoặc trong file script này.")

if __name__ == '__main__':
    reset_user_password()
