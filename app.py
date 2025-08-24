from flask import Flask, request, jsonify
from models.user import User
from database import db
from flask_login import LoginManager, login_user, current_user, logout_user, login_required

app = Flask(__name__)
app.config['SECRET_KEY'] = "your_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///database.db"
login_manager = LoginManager()


db.init_app(app)
login_manager.init_app(app)
login_manager.login_view = 'login' #pega rota login para auth user

@login_manager.user_loader
def load_user(user_id):  #metodo esencial para recuperar id user que fez auth
    return User.query.get(user_id)

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password= data.get("password")
    
    if username and password:
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user) #auth usuario
            return jsonify({"message": "Login realizado com sucesso!"})
    return jsonify({"message": "Credenciais inválidas"}), 400

@app.route("/logout", methods=["GET"])
@login_required
def logout():
    logout_user()
    return jsonify({"message": "Logout realizado com sucesso!"})

@app.route("/user", methods=["POST"])
def create_user():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if username and password:
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        return jsonify({"message": "Cadastro efetuado com sucesso!"})
    return jsonify({"message": "Dados inválidas"}), 400

@app.route("/user/<int:id_user>", methods=["GET"])
def read_user(id_user):
    user = User.query.get(id_user)

    if user:
        return {"username": user.username}
    return jsonify({"message": "User não encontrado"}), 400

@app.route("/user/<int:id_user>", methods=["PUT"])
def update_user(id_user):
    data = request.json
    user = User.query.get(id_user)
    if user and data.get("password"):
        user.password = data.get("password")
        db.session.commit()
        return jsonify({"message": "Atualizado com sucesso!"})
    return jsonify({"message": "User não encontrado"}), 400

@app.route("/user/<int:id_user>", methods=["DELETE"])
@login_required
def delete_user(id_user):
    user = User.query.get(id_user)
    if user and id_user != current_user.id:
         db.session.delete(user)
         db.session.commit()
         return jsonify({"message": "Deletado com sucesso!"})
    return jsonify({"message": "User não encontrado"}), 400

from models.diet import Diet

@app.route("/diet", methods=["POST"])
@login_required
def create_diet():
    data = request.json
    diet = Diet(
        nome=data.get("nome"),
        descricao=data.get("descricao"),
        in_diet=data.get("in_diet", True),
        user_id=current_user.id
    )
    db.session.add(diet)
    db.session.commit()
    return jsonify(diet.to_dict()), 201

@app.route("/diet", methods=["GET"])
@login_required
def list_diets():
    diets = Diet.query.filter_by(user_id=current_user.id).all()
    return jsonify([d.to_dict() for d in diets])

@app.route("/diet/<int:id_diet>", methods=["GET"])
@login_required
def get_diet(id_diet):
    diet = Diet.query.filter_by(id=id_diet, user_id=current_user.id).first()
    if not diet:
        return jsonify({"message": "Refeição não encontrada"}), 404
    return jsonify(diet.to_dict())

@app.route("/diet/<int:id_diet>", methods=["PUT"])
@login_required
def update_diet(id_diet):
    diet = Diet.query.filter_by(id=id_diet, user_id=current_user.id).first()
    if not diet:
        return jsonify({"message": "Refeição não encontrada"}), 404

    data = request.json
    diet.nome = data.get("nome", diet.nome)
    diet.descricao = data.get("descricao", diet.descricao)
    diet.in_diet = data.get("in_diet", diet.in_diet)

    db.session.commit()
    return jsonify(diet.to_dict())

@app.route("/diet/<int:id_diet>", methods=["DELETE"])
@login_required
def delete_diet(id_diet):
    diet = Diet.query.filter_by(id=id_diet, user_id=current_user.id).first()
    if not diet:
        return jsonify({"message": "Refeição não encontrada"}), 404

    db.session.delete(diet)
    db.session.commit()
    return jsonify({"message": "Refeição deletada com sucesso!"})


if __name__ == '__main__':
    app.run(debug=True)