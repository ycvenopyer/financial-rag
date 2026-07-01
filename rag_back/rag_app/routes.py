from flask import Blueprint,jsonify,request,url_for,send_from_directory
from rag_app.models import RagTalk, SimpleTurnTalk
from database import db
from rag_app.ragfunc import RAGRetriever, RAGGenerator
import asyncio
from rag_app.config import REPORT_FOLDER
ragbp=Blueprint('rag',__name__)

# 初始化数据库和检索器
retriever=RAGRetriever()
generator=RAGGenerator(retriever)

@ragbp.route('/rag')
def get_all_talks():
    '''获取所有对话'''
    rags=RagTalk.query.order_by(RagTalk.id.asc()).all()
    return jsonify([rag_i.to_dict() for rag_i in rags])

@ragbp.route('/rag/talks',methods=['POST'])
def create_talk():
    '''创建新对话'''
    ragdata=request.get_json()
    name=ragdata.get('name')
    if name is None:
        return jsonify({'error':'No talk name'}),400
    else:
        newrag=RagTalk(name=name)
        db.session.add(newrag)
        db.session.commit()
        return jsonify({
            'id':newrag.id,
            'name':newrag.name
        })

@ragbp.route('/rag/talks/<int:id>',methods=['DELETE'])
def delete_talk(id):
    '''删除对话'''
    rag_d=RagTalk.query.get(id)
    if rag_d is None:
        return jsonify({
            'error':'Task Not Found'
        })
    else:
        db.session.delete(rag_d)
        db.session.commit()
        return jsonify({'message':'Talk Deleted'})

@ragbp.route('/rag/talks/<int:id>',methods=['PUT'])
def update_talk(id):
    '''修改对话名称'''
    rag_u=RagTalk.query.get(id)
    if rag_u is None:
        return jsonify({
            'error':'Talk Not Found'
        }),404
    else:
        updatedata=request.get_json()
        rag_u.name=updatedata.get('name',rag_u.name)
        db.session.commit()
        return jsonify({'message':'Task Updated'})


@ragbp.route('/rag/talks/<int:id>',methods=['POST'])
def new_query(id):
    '''对系统进行询问'''
    ragd=RagTalk.query.get(id)
    if ragd is None:
        return jsonify({
            'error':'Talk Not Found'
        }),404
    else:
        # 从前端获取用户输入
        inputdata=request.get_json()
        user_q=str(inputdata.get('user'))
        # 获取当前对话历史内容
        talks=SimpleTurnTalk.query.filter_by(rid=id).order_by(SimpleTurnTalk.talk_n.asc()).all()
        history_talks=""
        for i in talks:
            talk=i.log
            history_talks+="用户问题："+talk["user"]+"\n模型回答："+"\n".join(talk["answer"])+"\n检索的上下文："+"\n".join(talk["retrived"])+"\n"

        # 根据检索信息和问题，由大模型获取结果
        result=asyncio.run(generator.generate_response(history_talks,user_q))
        retmsg={"user":user_q,"answer":result["response"],"retrived":result["contexts"],"source":result["sources"],"report":False}
        # 为当前对话创建一个新的talk,将对话记录保存
        talk_num=db.session.query(db.func.max(SimpleTurnTalk.talk_n)).filter_by(rid=id).scalar()
        if talk_num is None:
            talk_num=0
        new_talk=SimpleTurnTalk(
            rid=id,
            talk_n=talk_num+1,
            log=retmsg
        )
        db.session.add(new_talk)
        db.session.commit()
    return jsonify(retmsg)

@ragbp.route('/rag/talks/<int:id>/report',methods=['POST'])
def new_report(id):
    '''依据用户询问生成报告'''
    # 从前端获取用户输入
    inputdata=request.get_json()
    user_q=str(inputdata.get('user'))
    # 获取当前对话历史内容
    talks=SimpleTurnTalk.query.filter_by(rid=id).order_by(SimpleTurnTalk.talk_n.asc()).all()
    history_talks=""
    for i in talks:
        talk=i.log
        history_talks+="用户问题："+talk["user"]+"\n模型回答："+"\n".join(talk["answer"])+"\n检索的上下文："+"\n".join(talk["retrived"])+"\n"
    
    result=asyncio.run(generator.generate_report(history_talks,user_q))
    pdf_name=result['response']
    pdf_url=url_for("rag.download_report",filename=pdf_name)
    retmsg={'user':user_q,'answer':pdf_url,"retrived":result["contexts"],"source":result["sources"],"report":True}

    talk_num=db.session.query(db.func.max(SimpleTurnTalk.talk_n)).filter_by(rid=id).scalar()
    if talk_num is None:
        talk_num=0
    new_talk=SimpleTurnTalk(
        rid=id,
        talk_n=talk_num+1,
        log=retmsg
    )
    db.session.add(new_talk)
    db.session.commit()
    return jsonify(retmsg)

@ragbp.route('/download/<path:filename>')
def download_report(filename):
    return send_from_directory(REPORT_FOLDER,filename,as_attachment=True)

@ragbp.route('/rag/talks/<int:id>')
def get_history(id):
    '''获取某一对话的所有内容'''
    rag_i=RagTalk.query.get(id)
    if rag_i is None:
        return jsonify({
            'error':'Talk Not Found'
        }),404
    else:
        # 获取其关联的所有talk
        talks=SimpleTurnTalk.query.filter_by(rid=id).order_by(SimpleTurnTalk.talk_n.asc()).all()
        # 将talk的记录内容输出为列表[ {"user":...,"answer":...,"retrived":...,"source":...} ,.....]
        return jsonify([talk_i.log for talk_i in talks])