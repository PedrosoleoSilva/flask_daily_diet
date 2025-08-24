from database import db
from datetime import datetime

class Diet(db.Model):
    __tablename__ = "diets"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(60), nullable=False)
    descricao = db.Column(db.String(120), nullable=False)
    date_time = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    in_diet = db.Column(db.Boolean, nullable=False, default=True)

    # vínculo com usuário
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "nome": self.nome,
            "descricao": self.descricao,
            "date_time": self.date_time.isoformat(),
            "in_diet": self.in_diet,
            "user_id": self.user_id
        }
