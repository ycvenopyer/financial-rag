from database import db
from sqlalchemy import PickleType

class PromptTask(db.Model):
    __bind_key__='prompt'
    __tablename__ = 'prompt_task'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    evals = db.relationship('PromptEval', backref='prompttask', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'task_id': self.id,
            'name': self.name
        }

# 单轮评估
class PromptEval(db.Model):
    __bind_key__='prompt'
    __tablename__ = 'prompt_eval'
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('prompt_task.id'), nullable=False)
    turn_n = db.Column(db.Integer, nullable=False)
    # 存储指标评估相关数据
    evaldict = db.Column(PickleType)
    # 存储评估结果
    result = db.Column(PickleType)
    # 存储优化后的 Prompt
    optimized_prompt = db.Column(db.Text)
    # 新增一列用于存储前端传入的指标名称
    metrics_names = db.Column(PickleType)
    # 新增字段用于存储大模型的回复
    model_response = db.Column(db.Text)

    def to_dict(self):
        return {
            'turn_id': self.id,
            'task_id': self.task_id,
            'turn_n': self.turn_n,
            'result': self.result,
            'optimized_prompt': self.optimized_prompt,
            'metrics_names': self.metrics_names,
            'model_response': self.model_response
        }

    def to_result(self):
        return {
            'turn_n': self.turn_n,
            'result': self.result,
            'metrics_names': self.metrics_names,
            'optimized_prompt': self.optimized_prompt,
            'model_response': self.model_response
        }