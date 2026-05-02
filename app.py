import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from dash import Dash, html, dcc
import plotly.express as px
import pandas as pd
# استيراد db والموديلات من الملف التاني
from models import db, User, Property

app = Flask(__name__)
app.config['SECRET_KEY'] = 'strategic_luxury_key_2026'

# إعداد مسار قاعدة البيانات ليكون متوافق مع السيرفر
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'strategic.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ربط قاعدة البيانات
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- إحصائيات Dash للأدمن ---
dash_app = Dash(__name__, server=app, url_base_pathname='/dashboard/')
df = pd.DataFrame({
    "المنطقة": ["التجمع", "زايد", "العاصمة"], 
    "العقارات": [120, 80, 200]
})
fig = px.bar(df, x="المنطقة", y="العقارات", template="plotly_dark", color_discrete_sequence=['#d4af37'])
dash_app.layout = html.Div(style={'backgroundColor': '#001226', 'padding': '20px'}, children=[
    html.H1("S.R.E.C Analytics", style={'color': '#d4af37', 'textAlign': 'right'}),
    dcc.Graph(figure=fig)
])

# --- المسارات (Routes) ---

@app.route('/')
def index():
    properties = Property.query.filter_by(status='Available').all()
    return render_template('index.html', properties=properties)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.password == request.form['password']:
            login_user(user)
            return redirect(url_for('admin_panel' if user.role == 'admin' else 'broker_panel'))
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin_panel():
    if current_user.role != 'admin': return "Access Denied"
    brokers = User.query.filter_by(role='broker').all()
    return render_template('admin.html', brokers=brokers)

@app.route('/broker')
@login_required
def broker_panel():
    if current_user.role != 'broker': return "Access Denied"
    my_properties = Property.query.filter_by(broker_id=current_user.id).all()
    return render_template('broker.html', properties=my_properties)

@app.route('/approve_broker/<int:id>')
@login_required
def approve_broker(id):
    if current_user.role == 'admin':
        broker = User.query.get(id)
        if broker:
            broker.is_approved = True
            db.session.commit()
    return redirect(url_for('admin_panel'))

@app.route('/add_property', methods=['POST'])
@login_required
def add_property():
    if current_user.role == 'broker' and current_user.is_approved:
        title = request.form.get('title')
        price = request.form.get('price')
        location = request.form.get('location')
        if title and price:
            new_prop = Property(title=title, price=float(price), location=location, broker_id=current_user.id)
            db.session.add(new_prop)
            db.session.commit()
    return redirect(url_for('broker_panel'))

# الجزء المطلوب للتأكد من إنشاء قاعدة البيانات وتشغيل السيرفر
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password='123', role='admin', is_approved=True)
            db.session.add(admin)
            db.session.commit()
    app.run(debug=True)