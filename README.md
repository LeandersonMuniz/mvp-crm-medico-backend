CRM Médico - Back-end API

Este é o back-end da aplicação CRM Médico, desenvolvida como parte do projeto de MVP para a Pós-Graduação em Desenvolvimento Full Stack da PUC-Rio.

Descrição
Esta API foi construída utilizando Python + Flask com banco de dados SQLite, seguindo os princípios REST. Ela permite gerenciar dados de pacientes e seus atendimentos médicos.

Tecnologias utilizadas
- Python 3
- Flask
- Flask-SQLAlchemy
- Flask-CORS
- Flasgger (Swagger UI)
- SQLite                 
	
Endpoints disponíveis

Pacientes
- POST /pacientes — Cadastrar paciente
- GET /pacientes — Listar pacientes
- GET /pacientes/<id> — Buscar por ID
- PUT /pacientes/<id> — Atualizar paciente
- DELETE /pacientes/<id> — Excluir paciente

Atendimentos
- POST /atendimentos — Cadastrar atendimento
- GET /atendimentos/<paciente_id> — Listar atendimentos de um paciente
- PUT /atendimentos/<id> — Atualizar atendimento
- DELETE /atendimentos/<id> — Excluir atendimento

Testes com Swagger

A documentação da API pode ser acessada em:

[http://127.0.0.1:5000/apidocs](http://127.0.0.1:5000/apidocs)

Como rodar o projeto localmente

1. Clonar o repositório e abrir no VS Code
git clone https://github.com/LeandersonMuniz/mvp-crm-medico-backend
cd mvp-crm-medico-backend

2. Criar e ativar o ambiente virtual
python -m venv venv
   Ativar no Windows:
.env\Scriptsctivate

3. Instalar as dependências
python -m pip install --upgrade pip
pip install -r requirements.txt

4. Rodar a aplicação
python app.py

Autor

Desenvolvido por Leanderson Muniz iniciada em 02/09/2025
