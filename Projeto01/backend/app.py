from flask import Flask, request, jsonify
from flask_cors import CORS
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from models import db, Mensagem, TEXTO_MAX
import os
import time

app = Flask(__name__)
CORS(app)

# Configuração do banco via variáveis de ambiente
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')
DB_NAME = os.getenv('DB_NAME', 'mensagensdb')
DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')

# Driver explícito: no SQLAlchemy 2.1+ "postgresql://" usa psycopg (v3) por padrão
app.config['SQLALCHEMY_DATABASE_URI'] = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'pool_pre_ping': True}

db.init_app(app)


def cria_tabelas(tentativas=30, intervalo=2):
    """Cria as tabelas na inicialização, esperando o banco ficar disponível."""
    for tentativa in range(1, tentativas + 1):
        try:
            with app.app_context():
                db.create_all()
            return
        except OperationalError as erro:
            print(f"Banco indisponível ({tentativa}/{tentativas}): {erro.orig}", flush=True)
            time.sleep(intervalo)
    raise RuntimeError("Não foi possível conectar ao banco de dados")


cria_tabelas()


@app.route('/api/health', methods=['GET'])
def health():
    try:
        db.session.execute(text('SELECT 1'))
        return jsonify({'status': 'ok'})
    except OperationalError:
        return jsonify({'status': 'erro', 'detalhe': 'banco indisponível'}), 503


@app.route('/api/mensagens', methods=['GET'])
def listar_mensagens():
    mensagens = Mensagem.query.order_by(Mensagem.id).all()
    return jsonify([{'id': m.id, 'texto': m.texto} for m in mensagens])


@app.route('/api/mensagens', methods=['POST'])
def adicionar_mensagem():
    dados = request.get_json(silent=True) or {}
    texto = dados.get('texto')

    if not isinstance(texto, str) or not texto.strip():
        return jsonify({'erro': "O campo 'texto' é obrigatório"}), 400
    texto = texto.strip()
    if len(texto) > TEXTO_MAX:
        return jsonify({'erro': f"O texto deve ter no máximo {TEXTO_MAX} caracteres"}), 400

    nova = Mensagem(texto=texto)
    db.session.add(nova)
    db.session.commit()
    return jsonify({'id': nova.id, 'texto': nova.texto}), 201


if __name__ == '__main__':
    # Apenas para desenvolvimento local; no container o app roda com gunicorn
    FLASK_HOST = os.getenv('API_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('API_PORT', '5000'))
    app.run(host=FLASK_HOST, port=FLASK_PORT)
