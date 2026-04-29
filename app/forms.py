from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TelField, SelectField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, EqualTo, Optional, Regexp, ValidationError
import re

def validate_email(form, field):
    """Валидация email: латиница + @ + домен с точкой"""
    email = field.data.strip()
    pattern = r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError('Введите email в формате: example@mail.ru')

def validate_full_name(form, field):
    """Валидация имени и фамилии: минимум 2 слова через пробел"""
    name = field.data.strip()
    parts = name.split()
    if len(parts) < 2:
        raise ValidationError('Введите имя и фамилию через пробел')
    if len(name) < 3:
        raise ValidationError('Имя и фамилия должны содержать минимум 3 символа')

def validate_phone(form, field):
    """Валидация телефона: 8 или +7 и 10 цифр"""
    phone = field.data.strip()
    if not phone:
        return
    
    # Удаляем пробелы, скобки, дефисы
    phone_clean = re.sub(r'[\s\(\)\-]', '', phone)
    
    # Проверяем форматы: 89xxxxxxxxx или +79xxxxxxxxx
    if re.match(r'^8\d{10}$', phone_clean):
        return
    if re.match(r'^\+7\d{10}$', phone_clean):
        return
    
    raise ValidationError('Телефон должен начинаться с 8 или +7 и содержать 11 цифр (например: 89123456789 или +79123456789)')

def validate_password(form, field):
    """Валидация пароля: от 8 до 20 символов"""
    password = field.data
    if len(password) < 8:
        raise ValidationError('Пароль должен содержать минимум 8 символов')
    if len(password) > 20:
        raise ValidationError('Пароль должен содержать максимум 20 символов')

def validate_card_number(form, field):
    """Валидация номера карты: 16 цифр"""
    card = re.sub(r'[\s\-]', '', field.data)
    if not re.match(r'^\d{16}$', card):
        raise ValidationError('Номер карты должен содержать 16 цифр')

def validate_card_holder(form, field):
    """Валидация имени владельца: только латиница, минимум 2 слова"""
    name = field.data.strip()
    if not re.match(r'^[A-Za-z]+\s+[A-Za-z]+$', name):
        raise ValidationError('Имя владельца должно быть на латинице (например: IVAN PETROV)')

def validate_expiry(form, field):
    """Валидация срока действия: MM/YY"""
    expiry = field.data.strip()
    if not re.match(r'^(0[1-9]|1[0-2])\/([0-9]{2})$', expiry):
        raise ValidationError('Срок действия должен быть в формате MM/YY (например: 12/25)')
    
    from datetime import datetime
    month, year = expiry.split('/')
    exp_year = 2000 + int(year)
    exp_month = int(month)
    
    now = datetime.now()
    if exp_year < now.year or (exp_year == now.year and exp_month < now.month):
        raise ValidationError('Срок действия карты истек')

def validate_cvv(form, field):
    """Валидация CVV: 3 или 4 цифры"""
    cvv = field.data.strip()
    if not re.match(r'^\d{3,4}$', cvv):
        raise ValidationError('CVV должен содержать 3 или 4 цифры')

class RegistrationForm(FlaskForm):
    full_name = StringField('Имя и Фамилия', validators=[
        DataRequired(message='Пожалуйста, введите имя и фамилию'),
        validate_full_name
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Пожалуйста, введите email'),
        validate_email
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пожалуйста, введите пароль'),
        validate_password
    ])
    confirm_password = PasswordField('Подтвердите пароль', validators=[
        DataRequired(message='Пожалуйста, подтвердите пароль'),
        EqualTo('password', message='Пароли не совпадают')
    ])
    submit = SubmitField('Зарегистрироваться')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[
        DataRequired(message='Пожалуйста, введите email'),
        validate_email
    ])
    password = PasswordField('Пароль', validators=[
        DataRequired(message='Пожалуйста, введите пароль')
    ])
    submit = SubmitField('Войти')

class ProfileForm(FlaskForm):
    first_name = StringField('Имя', validators=[
        DataRequired(message='Пожалуйста, введите имя'),
        Length(min=2, max=50, message='Имя должно быть от 2 до 50 символов'),
        Regexp(r'^[а-яА-Яa-zA-Z\s\-]+$', message='Имя может содержать только буквы, пробелы и дефисы')
    ])
    last_name = StringField('Фамилия', validators=[
        DataRequired(message='Пожалуйста, введите фамилию'),
        Length(min=2, max=50, message='Фамилия должна быть от 2 до 50 символов'),
        Regexp(r'^[а-яА-Яa-zA-Z\s\-]+$', message='Фамилия может содержать только буквы, пробелы и дефисы')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Пожалуйста, введите email'),
        validate_email
    ])
    phone = TelField('Телефон', validators=[
        Optional(),
        validate_phone
    ])
    submit = SubmitField('Сохранить')

class CheckoutForm(FlaskForm):
    phone = TelField('Телефон', validators=[
        DataRequired(message='Пожалуйста, введите номер телефона'),
        validate_phone
    ])
    email = StringField('Email', validators=[
        DataRequired(message='Пожалуйста, введите email'),
        validate_email
    ])
    address = StringField('Адрес доставки', validators=[
        Optional(),
        Length(max=200, message='Адрес не должен превышать 200 символов')
    ])
    card_number = StringField('Номер карты', validators=[
        DataRequired(message='Пожалуйста, введите номер карты'),
        validate_card_number
    ])
    card_holder = StringField('Имя владельца карты', validators=[
        DataRequired(message='Пожалуйста, введите имя владельца'),
        validate_card_holder
    ])
    expiry = StringField('Срок действия (MM/YY)', validators=[
        DataRequired(message='Пожалуйста, введите срок действия'),
        validate_expiry
    ])
    cvv = StringField('CVV/CVC-код', validators=[
        DataRequired(message='Пожалуйста, введите CVV код'),
        validate_cvv
    ])
    submit = SubmitField('Оформить заказ')

class SupportForm(FlaskForm):
    message = TextAreaField('Сообщение', validators=[
        DataRequired(message='Пожалуйста, введите сообщение'),
        Length(max=500, message='Сообщение не должно превышать 500 символов')
    ])
    submit = SubmitField('Отправить')
