from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flasgger import Swagger

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///crm_medico.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SWAGGER'] = {
    "title": "CRM Médico – API",
    "uiversion": 3
}

db = SQLAlchemy(app)
CORS(app)                 
swagger = Swagger(app)    

# Modelos
class Paciente(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    idade = db.Column(db.Integer, nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    data_nascimento = db.Column(db.String(10), nullable=False)

class Atendimento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    paciente_id = db.Column(db.Integer, db.ForeignKey('paciente.id'), nullable=False)
    data = db.Column(db.String(10), nullable=False)
    descricao = db.Column(db.String(200), nullable=False)
    medico_responsavel = db.Column(db.String(100), nullable=False)


# ROTAS PACIENTES 
@app.route('/pacientes', methods=['POST'])
def cadastrar_paciente():
    """
    Cadastrar um novo paciente
    ---
    tags: [Pacientes]
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          properties:
            nome: {type: string}
            idade: {type: integer}
            telefone: {type: string}
            email: {type: string}
            data_nascimento: {type: string, example: "1990-12-31"}
    responses:
      201:
        description: Paciente cadastrado
      400:
        description: Requisição inválida
    """
    data = request.get_json(silent=True) or {}
    required = ['nome', 'idade', 'telefone', 'email', 'data_nascimento']
    missing = [k for k in required if k not in data or data[k] in (None, '')]
    if missing:
        return jsonify({'erro': f'Campos obrigatórios faltando: {", ".join(missing)}'}), 400

    try:
        idade = int(data['idade'])
    except Exception:
        return jsonify({'erro': 'Idade inválida'}), 400

    novo = Paciente(
        nome=data['nome'].strip(),
        idade=idade,
        telefone=str(data['telefone']).strip(),
        email=str(data['email']).strip(),
        data_nascimento=str(data['data_nascimento']).strip()
    )
    db.session.add(novo)
    db.session.commit()
    return jsonify({'mensagem': 'Paciente cadastrado com sucesso!', 'id': novo.id}), 201


@app.route('/pacientes', methods=['GET'])
def listar_pacientes():
    """
    Listar todos os pacientes
    ---
    tags: [Pacientes]
    responses:
      200:
        description: Lista de pacientes
    """
    pacientes = Paciente.query.order_by(Paciente.id.desc()).all()
    return jsonify([
        {
            'id': p.id,
            'nome': p.nome,
            'idade': p.idade,
            'telefone': p.telefone,
            'email': p.email,
            'data_nascimento': p.data_nascimento
        } for p in pacientes
    ])


@app.route('/pacientes/<int:id>', methods=['GET'])
def buscar_paciente(id):
    """
    Buscar paciente por ID
    ---
    tags: [Pacientes]
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Dados do paciente
      404:
        description: Não encontrado
    """
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({'erro': 'Paciente não encontrado'}), 404
    return jsonify({
        'id': paciente.id,
        'nome': paciente.nome,
        'idade': paciente.idade,
        'telefone': paciente.telefone,
        'email': paciente.email,
        'data_nascimento': paciente.data_nascimento
    })


@app.route('/pacientes/<int:id>', methods=['PUT'])
def atualizar_paciente(id):
    """
    Atualizar dados de um paciente
    ---
    tags: [Pacientes]
    parameters:
      - name: id
        in: path
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          properties:
            nome: {type: string}
            idade: {type: integer}
            telefone: {type: string}
            email: {type: string}
            data_nascimento: {type: string}
    responses:
      200:
        description: Paciente atualizado
      404:
        description: Não encontrado
    """
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({'erro': 'Paciente não encontrado'}), 404

    data = request.get_json(silent=True) or {}
    if 'idade' in data:
        try:
            data['idade'] = int(data['idade'])
        except Exception:
            return jsonify({'erro': 'Idade inválida'}), 400

    paciente.nome = data.get('nome', paciente.nome)
    paciente.idade = data.get('idade', paciente.idade)
    paciente.telefone = data.get('telefone', paciente.telefone)
    paciente.email = data.get('email', paciente.email)
    paciente.data_nascimento = data.get('data_nascimento', paciente.data_nascimento)
    db.session.commit()
    return jsonify({'mensagem': 'Paciente atualizado com sucesso!'})


@app.route('/pacientes/<int:id>', methods=['DELETE'])
def deletar_paciente(id):
    """
    Deletar paciente por ID
    ---
    tags: [Pacientes]
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Paciente deletado
      404:
        description: Não encontrado
    """
    paciente = Paciente.query.get(id)
    if not paciente:
        return jsonify({'erro': 'Paciente não encontrado'}), 404

    Atendimento.query.filter_by(paciente_id=id).delete()
    db.session.delete(paciente)
    db.session.commit()
    return jsonify({'mensagem': 'Paciente deletado com sucesso!'})


# ROTAS ATENDIMENTOS
@app.route('/atendimentos', methods=['POST'])
def cadastrar_atendimento():
    """
    Cadastrar atendimento para um paciente
    ---
    tags: [Atendimentos]
    consumes:
      - application/json
    parameters:
      - in: body
        name: body
        required: true
        schema:
          properties:
            paciente_id: {type: integer}
            data: {type: string, example: "2025-06-30"}
            descricao: {type: string}
            medico_responsavel: {type: string}
    responses:
      201:
        description: Atendimento cadastrado
      404:
        description: Paciente não encontrado
      400:
        description: Requisição inválida
    """
    data = request.get_json(silent=True) or {}
    required = ['paciente_id', 'data', 'descricao', 'medico_responsavel']
    missing = [k for k in required if k not in data or data[k] in (None, '')]
    if missing:
        return jsonify({'erro': f'Campos obrigatórios faltando: {", ".join(missing)}'}), 400

    paciente = Paciente.query.get(data['paciente_id'])
    if not paciente:
        return jsonify({'erro': 'Paciente não encontrado'}), 404

    novo = Atendimento(
        paciente_id=paciente.id,
        data=str(data['data']).strip(),
        descricao=str(data['descricao']).strip(),
        medico_responsavel=str(data['medico_responsavel']).strip()
    )
    db.session.add(novo)
    db.session.commit()
    return jsonify({'mensagem': 'Atendimento cadastrado com sucesso!', 'id': novo.id}), 201


@app.route('/atendimentos/<int:paciente_id>', methods=['GET'])
def listar_atendimentos(paciente_id):
    """
    Listar atendimentos de um paciente (por paciente_id)
    ---
    tags: [Atendimentos]
    parameters:
      - name: paciente_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Lista de atendimentos
    """
    atendimentos = Atendimento.query.filter_by(paciente_id=paciente_id).order_by(Atendimento.id.desc()).all()
    return jsonify([
        {
            'id': a.id,
            'data': a.data,
            'descricao': a.descricao,
            'medico_responsavel': a.medico_responsavel
        } for a in atendimentos
    ])


@app.route('/atendimentos/<int:id>', methods=['PUT'])
def atualizar_atendimento(id):
    """
    Atualizar um atendimento
    ---
    tags: [Atendimentos]
    parameters:
      - name: id
        in: path
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          properties:
            data: {type: string}
            descricao: {type: string}
            medico_responsavel: {type: string}
    responses:
      200:
        description: Atendimento atualizado
      404:
        description: Não encontrado
    """
    a = Atendimento.query.get(id)
    if not a:
        return jsonify({'erro': 'Atendimento não encontrado'}), 404

    data = request.get_json(silent=True) or {}
    a.data = data.get('data', a.data)
    a.descricao = data.get('descricao', a.descricao)
    a.medico_responsavel = data.get('medico_responsavel', a.medico_responsavel)
    db.session.commit()
    return jsonify({'mensagem': 'Atendimento atualizado com sucesso!'})


@app.route('/atendimentos/<int:id>', methods=['DELETE'])
def deletar_atendimento(id):
    """
    Deletar um atendimento por ID
    ---
    tags: [Atendimentos]
    parameters:
      - name: id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Atendimento deletado
      404:
        description: Não encontrado
    """
    a = Atendimento.query.get(id)
    if not a:
        return jsonify({'erro': 'Atendimento não encontrado'}), 404
    db.session.delete(a)
    db.session.commit()
    return jsonify({'mensagem': 'Atendimento deletado com sucesso!'})

with app.app_context():
    db.create_all()

@app.route('/')
def home():
    return "API CRM Médico funcionando!"

if __name__ == '__main__':
    app.run(debug=True)
