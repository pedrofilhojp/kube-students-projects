from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

TEXTO_MAX = 200


class Mensagem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.String(TEXTO_MAX), nullable=False)
