import os
import tempfile
from functools import wraps

from flask import (
    Flask, render_template, flash, redirect,
    url_for, session, request, jsonify
)
from flask_jwt_extended import (
    JWTManager, create_access_token,
    jwt_required, get_jwt_identity, get_jwt
)
from werkzeug.security import generate_password_hash

from config import Config
from models import db, User, Mahasiswa, Nilai
from forms import LoginForm, MahasiswaForm


# ==========================================
# 1. INISIALISASI APLIKASI
# ==========================================

# Menentukan lokasi instance secara otomatis
instance_dir = os.path.join(
    tempfile.gettempdir(),
    "siakad-instance"
)

# Inisialisasi Flask (cukup satu kali)
app = Flask(
    __name__,
    instance_path=instance_dir
)

os.makedirs(app.instance_path, exist_ok=True)

# Memuat konfigurasi dari config.py
app.config.from_object(Config)

# Menghubungkan database dan JWT dengan Flask
db.init_app(app)
jwt = JWTManager(app)



# ==========================================
# 2. DECORATOR AUTENTIKASI DAN OTORISASI
# ==========================================

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu.", "login_error")
            return redirect(url_for("login"))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                flash("Silakan login terlebih dahulu.", "login_error")
                return redirect(url_for("login"))

            if session.get("role") not in allowed_roles:
                flash("Anda tidak memiliki akses ke halaman ini.", "access_denied")
                return redirect(url_for("beranda"))

            return view(*args, **kwargs)

        return wrapped_view

    return decorator


# ==========================================
# 3. MEMBUAT AKUN DEMO DAN DATA AWAL
# ==========================================

def seed_database():
    # Membuat tabel jika belum tersedia
    db.create_all()

    # Membuat akun Admin
    admin_username = os.getenv("ADMIN_USERNAME", "admin")
    admin_password = os.getenv("ADMIN_PASSWORD", "Admin123!")

    admin = User.query.filter_by(username=admin_username).first()

    if not admin:
        admin = User(
            username=admin_username,
            role="Admin"
        )
        admin.set_password(admin_password)
        db.session.add(admin)

    # Membuat akun Pelanggan
    customer_username = os.getenv("CUSTOMER_USERNAME", "pelanggan")
    customer_password = os.getenv("CUSTOMER_PASSWORD", "Pelanggan123!")

    customer = User.query.filter_by(username=customer_username).first()

    if not customer:
        customer = User(
            username=customer_username,
            role="Pelanggan"
        )
        customer.set_password(customer_password)
        db.session.add(customer)

    # Membuat data mahasiswa awal
    if Mahasiswa.query.count() == 0:
        mahasiswa_awal = [
            Mahasiswa(
                nim="1482500001",
                nama="Nanda",
                email="nanda@example.com",
                prodi="Sistem Teknologi & Informasi"
            ),
            Mahasiswa(
                nim="1482500002",
                nama="Ruby",
                email="ruby@example.com",
                prodi="Sistem Teknologi & Informasi"
            ),
            Mahasiswa(
                nim="1482500004",
                nama="Aha",
                email="aha@example.com",
                prodi="Sistem Teknologi & Informasi"
            ),
            Mahasiswa(
                nim="1482500005",
                nama="Zilong",
                email="zilong@example.com",
                prodi="Sistem Teknologi & Informasi"
            )
        ]

        db.session.add_all(mahasiswa_awal)

    db.session.commit()


# ==========================================
# 4. ROUTE DASHBOARD
# ==========================================

@app.route("/")
@login_required
def beranda():
    data_mahasiswa = Mahasiswa.query.order_by(Mahasiswa.id.desc()).all()

    total_mahasiswa = Mahasiswa.query.count()
    total_matkul = db.session.query(
        db.func.count(db.distinct(Nilai.mata_kuliah))
    ).scalar() or 0

    total_nilai = Nilai.query.count()

    return render_template(
        "index.html",
        active_page="dashboard",
        total_mahasiswa=total_mahasiswa,
        total_matkul=total_matkul,
        total_nilai=total_nilai,
        data_mahasiswa=[
            {
                "NIM": m.nim,
                "Nama": m.nama,
                "Prodi": m.prodi
            }
            for m in data_mahasiswa[:5]
        ]
    )


# ==========================================
# 5. ROUTE DATA MAHASISWA
# ==========================================

@app.route("/mahasiswa", methods=["GET", "POST"])
@login_required
@role_required("Admin")
def halaman_mahasiswa():
    form = MahasiswaForm()

    if form.validate_on_submit():
        mahasiswa_baru = Mahasiswa(
            nim=form.nim.data,
            nama=form.nama.data,
            email=form.email.data,
            prodi=form.prodi.data
        )

        db.session.add(mahasiswa_baru)
        db.session.commit()

        flash("Data Mahasiswa Berhasil Ditambahkan!", "success")
        return redirect(url_for("halaman_mahasiswa"))

    data_mahasiswa = Mahasiswa.query.order_by(Mahasiswa.id.desc()).all()

    return render_template(
        "mahasiswa.html",
        active_page="mahasiswa",
        form=form,
        data_mahasiswa=data_mahasiswa
    )


# ==========================================
# 6. ROUTE DATA NILAI
# ==========================================

@app.route("/nilai")
@login_required
@role_required("Admin")
def halaman_nilai():
    data_nilai = Nilai.query.all()

    return render_template(
        "nilai.html",
        active_page="nilai",
        data_nilai=data_nilai
    )


# ==========================================
# 7. ROUTE LOGIN DAN LOGOUT
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("beranda"))

    form = LoginForm()

    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.id
            session["username"] = user.username
            session["role"] = user.role

            flash(
                f"Selamat Datang, {user.role}!",
                "welcome"
            )

            return redirect(url_for("beranda"))

        flash("Username atau password salah!", "login_error")
        return redirect(url_for("login"))

    return render_template("login.html", form=form)


@app.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    session.clear()
    flash("Anda Berhasil Logout!", "login_error")
    return redirect(url_for("login"))


# ==========================================
# 8. API LOGIN JWT
# ==========================================

@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "message": "Username dan password wajib diisi."
        }), 400

    user = User.query.filter_by(username=username).first()

    if not user or not user.check_password(password):
        return jsonify({
            "message": "Username atau password salah."
        }), 401

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
            "username": user.username
        }
    )

    return jsonify({
        "message": "Login API berhasil.",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200


# ==========================================
# 9. API YANG DILINDUNGI JWT
# ==========================================

@app.route("/api/protected", methods=["GET"])
@jwt_required()
def protected_api():
    user_id = get_jwt_identity()
    claims = get_jwt()

    return jsonify({
        "message": "Akses API berhasil. Token JWT valid.",
        "user_id": user_id,
        "username": claims.get("username"),
        "role": claims.get("role")
    }), 200


# ==========================================
# 10. MENJALANKAN APLIKASI
# ==========================================

if __name__ == "__main__":
    with app.app_context():
        seed_database()

    app.run(
        debug=os.getenv("FLASK_DEBUG", "False").lower() == "true"
    )