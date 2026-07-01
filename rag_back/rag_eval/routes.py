from flask import Blueprint,jsonify
from rag_eval.models import EvalTurn,RagTask
from flask import jsonify,request
from rag_eval.rageval import ragasevaluateWithList,ragevalFileProcess
from rag_eval.config import UPLOAD_FOLDER
import os
from database import db

ragasbp=Blueprint('ragas',__name__)

@ragasbp.route('/ragas')
def get_all_tasks():
    '''获取所有任务'''
    tasks=RagTask.query.order_by(RagTask.id.asc()).all()
    return jsonify([task_i.to_dict() for task_i in tasks])

@ragasbp.route('/ragas/tasks',methods=['POST'])
def create_task():
    '''创建新任务'''
    # 前端报文传入创建任务名
    taskdata=request.get_json()
    name=taskdata.get('name')
    if name is None:
        return jsonify({'error':'No name'}),400
    else:
        new_task=RagTask(name=name)
        db.session.add(new_task)
        db.session.commit()
        return jsonify({
            'task_id':new_task.id,
            'name':new_task.name
        })

@ragasbp.route('/ragas/tasks/<int:task_id>/evals',methods=['POST'])
def create_turn(task_id):
    '''接受前端文件，然后创建任务轮'''
    # 检查是否有文件部分
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files.get('file')

    # 如果用户没有选择文件
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file is not None:
        # 安全地获取文件名
        filename = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filename)
    else:
        return jsonify({'error': 'File read Error'}), 400

    task_s=RagTask.query.get(task_id)
    if task_s is None:
        return jsonify({
            'error':'Task Not Found'
        }),400
    else:
        turn_num=db.session.query(db.func.max(EvalTurn.turn_n)).filter_by(task_id=task_id).scalar()
        if turn_num is None:
            turn_num=0
        
        # 此处需从文件中获取解析信息
        evaldict=ragevalFileProcess(UPLOAD_FOLDER+'\\'+file.filename)

        new_eval=EvalTurn(
            task_id=task_id,
            turn_n=turn_num+1,
            evaldict=evaldict
            )

        db.session.add(new_eval)
        db.session.commit()

        return jsonify({
            'turn_id':new_eval.id,
            'turn':new_eval.turn_n
        })
    
@ragasbp.route('/ragas/tasks/<int:task_id>',methods=['PUT'])
def update_task(task_id):
    '''修改任务'''
    task_u=RagTask.query.get(task_id)
    if task_u is None:
        return jsonify({
            'error':'Task Not Found'
        }),404
    else:
        updatedata=request.get_json()
        task_u.name=updatedata.get('name',task_u.name)
        db.session.commit()
        return jsonify({'message':'Task Updated'})

@ragasbp.route('/ragas/tasks/<int:task_id>/evals/<int:turn_id>',methods=['PUT'])
def update_turn(task_id,turn_id):
    '''接受文件，修改任务轮'''
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files.get('file')

    # 如果用户没有选择文件
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file is not None:
        # 安全地获取文件名
        filename = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filename)
    else:
        return jsonify({'error': 'File read Error'}), 400

    turn_u=EvalTurn.query.filter_by(id=turn_id,task_id=task_id).first()
    if turn_u is None:
        return jsonify({
            'error':'Turn Not Found'
        }),404
    else:
        # 从前端传入的文件解析信息
        evaldict=ragevalFileProcess(UPLOAD_FOLDER+'\\'+file.filename)
        turn_u.evaldict=evaldict
        db.session.commit()

        return jsonify({
            'message':'Turn Updated'
        })
    
@ragasbp.route('/ragas/tasks/<int:task_id>',methods=['DELETE'])
def delete_task(task_id):
    '''删除任务'''
    task_d=RagTask.query.get(task_id)
    if task_d is None:
        return jsonify({
            'error':'Task Not Found'
        })
    else:
        db.session.delete(task_d)
        db.session.commit()
        return jsonify({'message':'Task Deleted'})

@ragasbp.route('/ragas/tasks/<int:task_id>/evals/<int:turn_id>',methods=['DELETE'])
def delete_turn(task_id,turn_id):
    '''删除任务轮'''
    turn_d=EvalTurn.query.filter_by(id=turn_id,task_id=task_id).first()
    if turn_d is None:
        return jsonify({
            'error':'Turn Not Found'
        })
    else:
        db.session.delete(turn_d)
        db.session.commit()
        return jsonify({'message':'Turn deleted'})
    
@ragasbp.route('/ragas/tasks/<int:task_id>/evals/<int:turn_id>/')
def eval_result(task_id,turn_id):
    ''' 执行评估任务轮'''
    turn_e=EvalTurn.query.filter_by(id=turn_id,task_id=task_id).first()
    if turn_e is None:
        return jsonify({'error':'Turn Not Found'})
    else:
        turn_e.result=ragasevaluateWithList(turn_e.evaldict).scores
        db.session.commit()
        return jsonify(turn_e.result)

@ragasbp.route('/ragas/tasks/<int:task_id>')
def get_task(task_id):
    '''获取任务'''
    task_i=RagTask.query.get(task_id)
    if task_i is None:
        return jsonify({
            'error':'Task Not Found'
        }),404
    else:
        return jsonify(task_i.to_dict())

@ragasbp.route('/ragas/tasks/<int:task_id>/evals')
def get_turns(task_id):
    '''获取某任务的所有轮'''
    turns=EvalTurn.query.filter_by(task_id=task_id).order_by(EvalTurn.turn_n.asc()).all()
    return jsonify([turn_i.to_dict() for turn_i in turns])

@ragasbp.route('/ragas/tasks/<int:task_id>/results')
def get_results(task_id):
    '''获取所有轮的所有结果'''
    turns=EvalTurn.query.filter_by(task_id=task_id).order_by(EvalTurn.turn_n.asc()).all()
    return jsonify([turn_i.to_result() for turn_i in turns])

@ragasbp.route('/ragas/tasks/<int:task_id>/evals/<int:turn_id>')
def get_result(task_id,turn_id):
    '''获取特定轮的结果'''
    turn_i=EvalTurn.query.filter_by(id=turn_id,task_id=task_id).first()
    if turn_i is None:
        return jsonify({'error':'Turn Not Found'})
    else:
        return jsonify(turn_i.to_result())
