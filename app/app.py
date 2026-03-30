import os
import time
from datetime import datetime
from flask import Flask, request, render_template, redirect
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import OperationalError

app = Flask(__name__)

# --- CONFIGURATION ---
# 'db' correspond au nom du service dans le fichier docker-compose.yml
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://devnet_user:devnet_password@db:5432/file_metadata'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = '/app/storage'

db = SQLAlchemy(app)

# --- MODÈLE DE DONNÉES (Metadata) ---
class FileInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100), nullable=False)
    filesize = db.Column(db.String(20)) # Stocké sous forme de texte (ex: "15.5 Ko")
    date_upload = db.Column(db.DateTime, default=datetime.utcnow)

# --- INITIALISATION RÉSILIENTE DE LA BASE ---
def init_db():
    """Tente de se connecter à la DB avec un système de retry (L3 RI DevNet)"""
    for i in range(10):
        try:
            with app.app_context():
                db.create_all()
            print("✅ [SUCCESS] Infrastructure de données ISI Keur Massar prête !")
            return True
        except OperationalError:
            print(f"⏳ [WAITING] La base n'est pas prête... Tentative {i+1}/10 dans 5s")
            time.sleep(5)
    return False

# --- ROUTES DE L'APPLICATION ---

@app.route('/')
def index():
    """Affiche la liste des fichiers et leurs métadonnées"""
    try:
        files = FileInfo.query.order_by(FileInfo.date_upload.desc()).all()
        return render_template('index.html', files=files)
    except Exception as e:
        return f"Erreur réseau ou base de données : {e}"

@app.route('/upload', methods=['POST'])
def upload():
    """Gère l'upload physique et l'enregistrement en base PostgreSQL"""
    if 'file' not in request.files:
        return redirect('/')
    
    file = request.files['file']
    
    if file and file.filename != '':
        # 1. Sauvegarde physique dans le volume Docker
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)
        
        # 2. Analyse du fichier (Intelligence DevNet)
        size_bytes = os.path.getsize(file_path)
        if size_bytes < 1024 * 1024:
            size_str = f"{round(size_bytes / 1024, 2)} Ko"
        else:
            size_str = f"{round(size_bytes / (1024 * 1024), 2)} Mo"
        
        # 3. Enregistrement des métadonnées en base
        new_record = FileInfo(
            filename=file.filename,
            filesize=size_str
        )
        db.session.add(new_record)
        db.session.commit()
        
    return redirect('/')

# --- LANCEMENT ---
if __name__ == '__main__':
    if init_db():
        # Écoute sur toutes les interfaces (0.0.0.0) pour Docker
        app.run(host='0.0.0.0', port=5000, debug=False)
    else:
        print("❌ [CRITICAL] Impossible de démarrer : Base de données injoignable.")