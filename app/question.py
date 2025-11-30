# app/question.py
import requests
import json
from .database import run_cypher  # ← 确保导入了 run_cypher
from .config import Config


def generate_cypher_query(question: str):
    """使用DeepSeek API生成Cypher查询"""
    DEEPSEEK_API_URL = Config.DEEPSEEK_API_URL
    DEEPSEEK_API_KEY = Config.DEEPSEEK_API_KEY
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""你是一个Neo4j专家，请根据以下规则生成Cypher查询：
    知识图谱结构：
    - 节点标签：Node
    - 关键属性：name
    - 关系：各种催化、影响、促进等关系
    查询生成规则：
    1. 从问题中提取核心实体关键词
    2. 查找与关键词相关的节点和它们之间的关系
    示例：
    问题："银催化剂如何影响反应活性"
    生成："MATCH (n:Node)-[r]-(m:Node) WHERE n.name CONTAINS '银' OR m.name CONTAINS '活性' RETURN n, r, m"
    请为以下问题生成Cypher查询：
    问题：{question}"""

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个专业的Cypher查询生成助手，擅长从问题中提取关键实体。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    response = requests.post(DEEPSEEK_API_URL, headers=headers, json=data)
    cypher_query = response.json().get("choices")[0]["message"]["content"]
    return cypher_query.strip().replace('```', '')

def get_answer_from_kg(kg_records, question):
    """使用DeepSeek API结合知识图谱数据生成回答"""
    headers = {
        "Authorization": f"Bearer {Config.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""请根据以下知识图谱数据，专业且简洁地回答用户问题：
    [知识图谱数据]:
    {json.dumps(kg_records, indent=2, ensure_ascii=False)}
    [用户问题]:
    {question}
    请回答："""

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个材料科学领域的知识图谱分析助手。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    response = requests.post(Config.DEEPSEEK_API_URL, headers=headers, json=data)
    answer = response.json().get("choices")[0]["message"]["content"].strip()
    return answer
    
def answer_question_with_kg(question: str) -> str:
    """端到端问答：从问题到答案"""
    cypher = generate_cypher_query(question)
    records = run_cypher(cypher)
    return get_answer_from_kg(records, question)