from flask import Flask
from rag_app.routes import ragbp
from rag_eval.routes import ragasbp
from prompt_eval.routes import promptbp
from rag_visualization.routes import ragvisbp
from flask_cors import CORS
from database import db
from rag_app.models import RagTalk
from rag_eval.models import RagTask
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///rag.db'
app.config['SQLALCHEMY_BINDS']={
    'ragas':'sqlite:///ragaseval.db',
    'prompt':'sqlite:///prompt.db'
}
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False

db.init_app(app)

with app.app_context():
    db.create_all()
    db.create_all(bind_key=['ragas'])
    db.create_all(bind_key=['prompt'])

app.register_blueprint(ragasbp)
app.register_blueprint(promptbp)
app.register_blueprint(ragbp)
app.register_blueprint(ragvisbp)
# 跨域请求模块
CORS(app)

if __name__ == '__main__':
    app.run(debug=True)
