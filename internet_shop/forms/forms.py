from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, FloatField, IntegerField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional, NumberRange
from internet_shop.models.models import User

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')

class RegistrationForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(), Length(min=4, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Подтвердите пароль', 
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Зарегистрироваться')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Этот email уже зарегистрирован')

class ProductForm(FlaskForm):
    name = StringField('Название товара', validators=[DataRequired(), Length(max=100)])
    description = TextAreaField('Описание', validators=[Optional()])
    price = FloatField('Цена', validators=[DataRequired(), NumberRange(min=0.01)])
    stock = IntegerField('Количество на складе', validators=[DataRequired(), NumberRange(min=0)])
    category = SelectField('Категория', choices=[
        ('Электроника', 'Электроника'),
        ('Компьютеры', 'Компьютеры'),
        ('Смартфоны', 'Смартфоны'),
        ('Аксессуары', 'Аксессуары'),
        ('Бытовая техника', 'Бытовая техника'),
        ('Другое', 'Другое')
    ])
    image = FileField('Изображение товара', validators=[
        FileAllowed(['jpg', 'png', 'jpeg', 'gif'], 'Только изображения!')
    ])
    submit = SubmitField('Сохранить')