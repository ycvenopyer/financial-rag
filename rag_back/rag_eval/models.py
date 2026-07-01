from database import db
from sqlalchemy import PickleType

# 评估任务
class RagTask(db.Model):
    __tablename__ = 'rag_task'
    __bind_key__='ragas'
    id=db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    evals = db.relationship('EvalTurn', backref='ragtask', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'task_id':self.id,
            'name':self.name
        }

# 单轮评估
class EvalTurn(db.Model):
    __tablename__ = 'eval_turn'
    __bind_key__='ragas'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('rag_task.id'), nullable=False)
    turn_n = db.Column(db.Integer, nullable=False)
    # 存储指标评估相关数据
    evaldict=db.Column(PickleType)
    # 存储评估结果
    result=db.Column(PickleType)

    def to_dict(self):
        return {
            'turn_id':self.id,
            'task_id':self.task_id,
            'turn_n':self.turn_n,
            'result':self.result
        }
    
    def to_result(self):
        return {
            'turn_n':self.turn_n,
            'result':self.result
        }
