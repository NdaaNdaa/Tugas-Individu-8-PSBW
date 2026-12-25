from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

# Membuat objek database
db = SQLAlchemy()


# Model User untuk akun pengguna
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    # Mengubah password biasa menjadi hash
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    # Memeriksa password saat login
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# Model Mahasiswa
class Mahasiswa(db.Model):
    __tablename__ = "mahasiswa"

    id = db.Column(db.Integer, primary_key=True)
    nim = db.Column(db.String(10), unique=True, nullable=False)
    nama = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    prodi = db.Column(db.String(100), nullable=False)

    # Relasi dengan tabel Nilai
    nilai = db.relationship(
        "Nilai",
        backref="mahasiswa",
        lazy=True,
        cascade="all, delete-orphan"
    )


# Model Nilai
class Nilai(db.Model):
    __tablename__ = "nilai"

    id = db.Column(db.Integer, primary_key=True)
    mahasiswa_id = db.Column(
        db.Integer,
        db.ForeignKey("mahasiswa.id"),
        nullable=False
    )
    mata_kuliah = db.Column(db.String(100), nullable=False)
    nilai = db.Column(db.Float, nullable=False)