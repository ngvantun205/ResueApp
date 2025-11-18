from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, TextAreaField, HiddenField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from models import User

# RegistrationForm giữ nguyên, không thay đổi
class RegistrationForm(FlaskForm):
    username = StringField('Tên người dùng', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mật khẩu', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Xác nhận mật khẩu', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Vai trò', choices=[('citizen', 'Người dân'), ('rescue', 'Đội cứu hộ')], validators=[DataRequired()])
    submit = SubmitField('Đăng ký')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Tên người dùng đã tồn tại. Vui lòng chọn tên khác.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email đã tồn tại. Vui lòng chọn email khác.')

# --- CẬP NHẬT Ở ĐÂY ---
class LoginForm(FlaskForm):
    email = StringField('Email', 
        validators=[
            DataRequired(message='Vui lòng nhập email của bạn.'), 
            Email(message='Email không đúng định dạng. Vui lòng kiểm tra lại.')
        ])
    password = PasswordField('Mật khẩu', 
        validators=[
            DataRequired(message='Vui lòng nhập mật khẩu.')
        ])
    remember = BooleanField('Ghi nhớ đăng nhập')
    submit = SubmitField('Đăng nhập')

# RescueRequestForm giữ nguyên, không thay đổi
class RescueRequestForm(FlaskForm):
    name = StringField('Họ và tên', validators=[DataRequired()])
    phone = StringField('Số điện thoại', validators=[DataRequired()])
    address = StringField('Địa chỉ chi tiết', validators=[DataRequired()])
    description = TextAreaField('Mô tả tình hình', validators=[DataRequired()])
    latitude = HiddenField('Vĩ độ', validators=[DataRequired()])
    longitude = HiddenField('Kinh độ', validators=[DataRequired()])
    submit = SubmitField('Gửi Yêu Cầu')
