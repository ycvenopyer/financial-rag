from database import db
from sqlalchemy import PickleType


class RagTalk(db.Model):
    __tablename__='rag_talk'
    id=db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    talks=db.relationship('SimpleTurnTalk',backref='ragtalk',lazy=True,cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id':self.id,
            'name':self.name,
        }

class SimpleTurnTalk(db.Model):
    __tablename__='simple_turn_talk'
    id = db.Column(db.Integer, primary_key=True)
    rid= db.Column(db.Integer, db.ForeignKey('rag_talk.id'), nullable=False)
    talk_n=db.Column(db.Integer, nullable=False)
    log=db.Column(PickleType)