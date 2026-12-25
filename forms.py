from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import (
    DataRequired,
    Length,
    Email,
    Regexp
)


# Form Login
class LoginForm(FlaskForm):
    username = StringField(
        "Username",
        validators=[
            DataRequired(message="Username wajib diisi!")
        ]
    )

    password = PasswordField(
        "Password",
        validators=[
            DataRequired(message="Password wajib diisi!"),
            Length(
                min=6,
                message="Password minimal 6 karakter!"
            )
        ]
    )

    submit = SubmitField("Login")


# Form Tambah Mahasiswa
class MahasiswaForm(FlaskForm):
    nim = StringField(
        "NIM",
        validators=[
            DataRequired(message="NIM wajib diisi!"),
            Length(
                min=10,
                max=10,
                message="NIM harus terdiri dari 10 karakter!"
            ),
            Regexp(
                r"^\d{10}$",
                message="NIM hanya boleh berisi 10 angka!"
            )
        ]
    )

    nama = StringField(
        "Nama",
        validators=[
            DataRequired(message="Nama mahasiswa wajib diisi!"),
            Length(
                min=3,
                message="Nama minimal 3 karakter!"
            )
        ]
    )

    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Email wajib diisi!"),
            Email(message="Format email tidak valid!")
        ]
    )

    prodi = StringField(
        "Prodi",
        validators=[
            DataRequired(message="Program studi wajib diisi!")
        ]
    )

    submit = SubmitField("Tambah Mahasiswa")