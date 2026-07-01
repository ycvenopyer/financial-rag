from flask import Blueprint, jsonify, request
from prompt_eval.models import db,PromptEval, PromptTask
from prompt_eval.prompteval import promptevaluate, default_metrics_used
from zhipuai import ZhipuAI
from rag_app.apikey import ZHIPU_API_KEY
from langchain.schema import HumanMessage
import json
from ragas.metrics import (
    Faithfulness,           # 答案是否忠实于上下文
    ResponseRelevancy,       # 答案是否直接回答问题
    AnswerCorrectness,     # 答案与GT的事实一致性
    AnswerSimilarity,      # 答案与GT的语义相似度
    ContextPrecision,      # 检索上下文是否精准
    ContextRecall,         # 检索上下文是否覆盖GT
    ContextRelevance,      # 上下文与问题的相关性
    ContextEntityRecall,   # 上下文是否包含GT中的关键实体
    LLMContextRecall,
    FactualCorrectness,
)

promptbp = Blueprint('prompt', __name__)

@promptbp.route('/prompt')
def get_all_tasks():
    '''获取所有任务'''
    tasks = PromptTask.query.order_by(PromptTask.id.asc()).all()
    return jsonify([task_i.to_dict() for task_i in tasks])

@promptbp.route('/prompt/tasks', methods=['POST'])
def create_task():
    '''创建新任务'''
    # 前端报文传入创建任务名
    taskdata = request.get_json()
    name = taskdata.get('name')
    if name is None:
        return jsonify({'error': 'No name'}), 400
    else:
        new_task = PromptTask(name=name)
        db.session.add(new_task)
        db.session.commit()
        return jsonify({
            'task_id': new_task.id,
            'name': new_task.name
        })

@promptbp.route('/prompt/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    '''修改任务'''
    task_u = PromptTask.query.get(task_id)
    if task_u is None:
        return jsonify({
            'error': 'Task Not Found'
        }), 404
    else:
        updatedata = request.get_json()
        task_u.name = updatedata.get('name', task_u.name)
        db.session.commit()
        return jsonify({'message': 'Task Updated'})

@promptbp.route('/prompt/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    '''删除任务'''
    task_d = PromptTask.query.get(task_id)
    if task_d is None:
        return jsonify({
            'error': 'Task Not Found'
        })
    else:
        db.session.delete(task_d)
        db.session.commit()
        return jsonify({'message': 'Task Deleted'})

@promptbp.route('/prompt/tasks/<int:task_id>/evals', methods=['POST'])
def create_turn(task_id):
    '''创建任务轮'''
    task_s = PromptTask.query.get(task_id)
    if task_s is None:
        return jsonify({
            'error': 'Task Not Found'
        }), 400
    else:
        turn_num = db.session.query(db.func.max(PromptEval.turn_n)).filter_by(task_id=task_id).scalar()
        if turn_num is None:
            turn_num = 0

        # 这里不接收前端数据，仅创建新的评估轮
        new_eval = PromptEval(
            task_id=task_id,
            turn_n=turn_num + 1,
            evaldict={},
            result=None
        )

        db.session.add(new_eval)
        db.session.commit()

        return jsonify({
            'turn_id': new_eval.id,
            'turn': new_eval.turn_n
        })

@promptbp.route('/prompt/tasks/<int:task_id>/evals/<int:turn_id>', methods=['PUT'])
def update_turn(task_id, turn_id):
    '''接受数据，修改任务轮'''
    data = request.get_json()
    prompt = data.get('prompt')
    relevant_text = data.get('reference')
    metrics_used_names = data.get('metrics_used', [])
    # 根据前端传入的指标名称创建指标列表
    metrics_mapping = {
        'LLMContextRecall': LLMContextRecall(),
        'Faithfulness': Faithfulness(),
        'FactualCorrectness': FactualCorrectness(),
        'ResponseRelevancy': ResponseRelevancy(),
        'AnswerCorrectness': AnswerCorrectness(),
        'AnswerSimilarity': AnswerSimilarity(),
        'ContextPrecision': ContextPrecision(),
        'ContextRecall': ContextRecall(),
        'ContextRelevance': ContextRelevance(),
        'ContextEntityRecall': ContextEntityRecall()
    }
    metrics_used = [metrics_mapping.get(name) for name in metrics_used_names if name in metrics_mapping]
    if not metrics_used:
        # 如果未匹配到以上指标，则为用户自定义指标
        messages = [
            {"role": "user", "content": f"提示词: {prompt}，用户自定义指标：{metrics_used_names}，问题: 你是一个prompt评估助手，对于给出的提示词，根据用户自定义指标，给出对于提示词的评估结果，请将评估结果映射到0-1之间（0代表指标很低，1代表指标很高），且只需要回答这个0-1之间的数字。"},
        ]
        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        response = client.chat.completions.create(
            model="glm-4-plus",
            messages=messages
        )
        eval_result = response.choices[0].message.content
        return jsonify({
            'result': eval_result
        })

    turn_u = PromptEval.query.filter_by(id=turn_id, task_id=task_id).first()
    if turn_u is None:
        return jsonify({
            'error': 'Turn Not Found'
        }), 404
    else:
        query = [prompt]
        relevant = [[relevant_text]]
        response = [prompt]
        reference = [relevant_text]
        eval_result = promptevaluate(query, relevant, response, reference, metrics_used).scores

        turn_u.evaldict = {
            'prompt': prompt,
            'relevant_text': relevant_text
        }
        turn_u.result = eval_result
        db.session.commit()

        return jsonify({
            'message': 'Turn Updated',
            'result': turn_u.result
        })

@promptbp.route('/prompt/tasks/<int:task_id>/evals/<int:turn_id>', methods=['DELETE'])
def delete_turn(task_id, turn_id):
    '''删除任务轮'''
    turn_d = PromptEval.query.filter_by(id=turn_id, task_id=task_id).first()
    if turn_d is None:
        return jsonify({
            'error': 'Turn Not Found'
        })
    else:
        db.session.delete(turn_d)
        db.session.commit()
        return jsonify({'message': 'Turn deleted'})


@promptbp.route('/prompt/tasks/<int:task_id>/evals/<int:turn_id>/optimize', methods=['POST'])
def optimize_prompt(task_id, turn_id):
    ''' 执行 Prompt 优化'''
    turn_e = PromptEval.query.filter_by(id=turn_id, task_id=task_id).first()
    if turn_e is None:
        return jsonify({'error': 'Turn Not Found'})
    else:
        # 从前端接收数据
        data = request.get_json()
        prompt = data.get('prompt')
        reference = data.get('reference')
        metrics_used_names = data.get('metrics_used', [])

        # 包含新指标的指标映射字典
        metrics_mapping = {
            'LLMContextRecall': LLMContextRecall(),
            'Faithfulness': Faithfulness(),
            'FactualCorrectness': FactualCorrectness(),
            'ResponseRelevancy': ResponseRelevancy(),
            'AnswerCorrectness': AnswerCorrectness(),
            'AnswerSimilarity': AnswerSimilarity(),
            'ContextPrecision': ContextPrecision(),
            'ContextRecall': ContextRecall(),
            'ContextRelevance': ContextRelevance(),
            'ContextEntityRecall': ContextEntityRecall()
        }
        metrics_used = [metrics_mapping.get(name) for name in metrics_used_names if name in metrics_mapping]
        eval_result = None
        # reference = [reference]
        if not metrics_used:
            # 如果未匹配到以上指标，则为用户自定义指标
            messages1 = [
                {"role": "user", "content": f"提示词: {prompt}，用户自定义指标：{metrics_used_names}，问题: 你是一个prompt评估助手，对于给出的提示词，请给出你在该用户自定义指标上对该prompt的打分，请将评估结果映射到0-1之间（0代表指标很低，1代表指标很高,精确到小数点后2位），且只需要回答这个0-1之间的数字。"},
            ]
            client = ZhipuAI(api_key=ZHIPU_API_KEY)
            response = client.chat.completions.create(
                model="glm-4-plus",
                messages=messages1
            )
            eval_result = response.choices[0].message.content
        else:
            client = ZhipuAI(api_key=ZHIPU_API_KEY)
            messages0 = [
                {"role": "user", "content": f"提示词: {prompt}，请根据提示词文本生成回答"},
            ]
            query = [prompt]
            relevant = [[reference]]
            response0 = client.chat.completions.create(
                model="glm-4-plus",
                messages=messages0
            )
            eval_result = promptevaluate(query, relevant, response0.choices[0].message.content, reference, metrics_used).scores  # 使用新的评估函数

        turn_e.evaldict = {
            'prompt': prompt,
            'reference': reference
        }
        turn_e.result = eval_result

        messages = [
            {"role": "user", "content": f"提示词: {prompt}，参考答案: {reference}，评估结果: {eval_result}，问题: 你是一个prompt工程师，我在前面给出了一个prompt,一个该prompt希望得到的大语言模型的回答的参考答案，以及一个该prompt在指定指标上评估后的结果，请你利用参考答案和评估结果，对提示词进行优化，并返回优化后的提示词。然后，请解释你此次优化的内容。注意：1.请输出的内容必须是纯文本，不要使用 Markdown，不要使用 **、*、_、#、`、[]() 等符号。请严格遵守，只返回自然语言文本。2.在优化的提示词部分中，仅返回优化后的提示词，不要包含任何其他内容。请使用中文进行回答。3.你的优化结果应当能尽量提高评估结果的数值。4.在回答中，不得出现任何参考答案中的内容"},
        ]


        response = client.chat.completions.create(
            model="glm-4-plus",
            messages=messages
        )
        optimized_prompt = response.choices[0].message.content

        turn_e.optimized_prompt = optimized_prompt
        turn_e.metrics_names = metrics_used_names
        db.session.commit()

        return jsonify({
            'optimized_prompt': optimized_prompt,
            'eval_result': eval_result
        })

@promptbp.route('/prompt/tasks/<int:task_id>')
def get_task(task_id):
    '''获取任务'''
    task_i = PromptTask.query.get(task_id)
    if task_i is None:
        return jsonify({
            'error': 'Task Not Found'
        })
    else:
        return jsonify(task_i.to_dict())

@promptbp.route('/prompt/tasks/<int:task_id>/evals')
def get_turns(task_id):
    '''获取某任务的所有轮'''
    turns = PromptEval.query.filter_by(task_id=task_id).order_by(PromptEval.turn_n.asc()).all()
    return jsonify([turn_i.to_dict() for turn_i in turns])

@promptbp.route('/prompt/tasks/<int:task_id>/results')
def get_results(task_id):
    '''获取所有轮的所有结果'''
    turns = PromptEval.query.filter_by(task_id=task_id).order_by(PromptEval.turn_n.asc()).all()
    return jsonify([turn_i.to_result() for turn_i in turns])

@promptbp.route('/prompt/tasks/<int:task_id>/evals/<int:turn_id>')
def get_result(task_id, turn_id):
    '''获取特定轮的结果'''
    turn_i = PromptEval.query.filter_by(id=turn_id, task_id=task_id).first()
    if turn_i is None:
        return jsonify({'error': 'Turn Not Found'})
    else:
        return jsonify(turn_i.to_result())

@promptbp.route('/prompt/tasks/<int:task_id>/visualize')
def visualize_task(task_id):
    '''获取指定任务的所有轮次的评估结果，用于可视化'''
    turns = PromptEval.query.filter_by(task_id=task_id).order_by(PromptEval.turn_n.asc()).all()
    results = []
    for turn in turns:
        result = {
            'turn_n': turn.turn_n,
            'result': turn.result
        }
        results.append(result)
    return jsonify(results)


@promptbp.route('/prompt/tasks/<int:task_id>/fill-template', methods=['POST'])
def fill_prompt_template(task_id):
    '''填充prompt模板'''
    task_i = PromptTask.query.get(task_id)
    if task_i is None:
        return jsonify({'error': 'Task Not Found'})
    else:
        data = request.get_json()
        prompt_template = data.get('prompt_template')
        variables = data.get('variables', {})

        # 构建请求消息
        messages = [
            {"role": "user", "content": f"请使用实际存在的实体替换以下prompt模板中被花括号包裹的变量，要求使用中文填充：模板 - {prompt_template}，变量 - {variables}。只返回填充后的prompt。"}
        ]

        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        response = client.chat.completions.create(
            model="glm-4-plus",
            messages=messages
        )
        filled_prompt = response.choices[0].message.content

        return jsonify({
            'filled_prompt': filled_prompt
        })


@promptbp.route('/prompt/tasks/<int:task_id>/generate-response/<int:turn_id>', methods=['POST'])
def generate_response(task_id, turn_id):
    '''接收前端传入的提示词，传给智谱大模型生成回答'''
    turn_i = PromptEval.query.filter_by(id=turn_id, task_id=task_id).first()
    if turn_i is None:
        return jsonify({
            'error': 'Task Not Found'
        }), 400
    else:
        data = request.get_json()
        prompt = data.get('prompt')

        if prompt is None:
            return jsonify({'error': 'No prompt provided'}), 400

        client = ZhipuAI(api_key=ZHIPU_API_KEY)
        messages = [
            {"role": "user", "content": f"提示词:{prompt}，请根据提示词生成回答，要求：请输出的内容必须是纯文本，不要使用 Markdown，不要使用 **、*、_、#、`、[]() 等符号。请严格遵守，只返回自然语言文本"}
        ]
        response = client.chat.completions.create(
            model="glm-4-plus",
            messages=messages
        )
        model_response = response.choices[0].message.content

        turn_i.model_response = model_response
        db.session.commit()

        return jsonify({
            'turn_id': turn_i.id,
            'turn': turn_i.turn_n,
            'model_response': model_response
        })