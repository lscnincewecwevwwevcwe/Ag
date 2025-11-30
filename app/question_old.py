# app/question.py
import requests
import json
from typing import Optional, List, Dict, Any
from .config import Config
from .database import run_cypher  # 复用同一个 run_cypher，避免重复连接


def get_query(question: str) -> Optional[str]:
    """调用 DeepSeek 生成 Cypher 查询"""
    headers = {
        "Authorization": f"Bearer {Config.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""你是一个Neo4j专家，请根据以下规则生成Cypher查询：

知识图谱结构：
- 节点标签：Entity
- 关键属性：name
- 关系：各种催化、影响、促进等关系

查询生成规则：
1. 从问题中提取核心实体关键词（如：选择性、活性、Ag催化剂、温度等）
2. 不要使用整个问题句子作为查询条件
3. 优先使用CONTAINS进行部分匹配，而不是精确匹配
4. 查找与关键词相关的节点和它们之间的关系
5. 重点关注影响选择性的因素

示例：
问题："怎么提高乙烯环氧化生成环氧乙烷的选择性"
生成："MATCH (n:Entity)-[r]-(m:Entity) WHERE n.name CONTAINS '选择性' OR m.name CONTAINS '选择性' RETURN n, r, m"

问题："银催化剂如何影响反应活性"
生成："MATCH (n:Entity)-[r]-(m:Entity) WHERE n.name CONTAINS '银' OR m.name CONTAINS '活性' RETURN n, r, m"

请为以下问题生成Cypher查询（仅返回代码，不要解释）：
问题：{question}"""

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个专业的Cypher查询生成助手，擅长从问题中提取关键实体。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    try:
        response = requests.post(Config.DEEPSEEK_API_URL, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        cypher_query = response.json()["choices"][0]["message"]["content"].strip()

        if '```' in cypher_query:
            cypher_query = cypher_query.split('```')[1].strip().replace('cypher\n', '')
        print("生成的Cypher查询:", cypher_query)
        return cypher_query
    except Exception as e:
        print(f"生成Cypher查询失败: {e}")
        return None

def extract_relevant_facts(records: List[Dict]) -> str:
    """从 Neo4j records 中提取简洁的三元组文本"""
    facts = set()
    for record in records:
        n = record.get("n", {})
        m = record.get("m", {})
        r = record.get("r", {})
        
        n_name = n.get("name", "未知")
        m_name = m.get("name", "未知")
        r_type = r.type if hasattr(r, 'type') else str(r.get("type", "相关"))
        
        # 构造自然语言三元组
        facts.add(f"{n_name} {r_type} {m_name}")
    
    return "\n".join(sorted(facts)) if facts else "无相关信息"

def answer_question(kg_records: List[Dict], question: str) -> Optional[str]:
    """结合 KG 结果生成自然语言回答"""
    headers = {
        "Authorization": f"Bearer {Config.DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    kg_text = extract_relevant_facts(kg_records)
    prompt = f"""请根据以下知识图谱数据，专业且简洁地回答用户问题：

[知识图谱数据]:
{kg_text}

[用户问题]:
{question}

要求：
1. 如果数据与问题相关，直接引用数据回答,但请回答详细具体，并不用展现出三元组关系
2. 保持回答客观，不要编造信息
3. 用中文回答"""

    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": "你是一个材料科学领域的知识图谱分析助手。"},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.5
    }

    try:
        response = requests.post(Config.DEEPSEEK_API_URL, headers=headers, json=data, timeout=60)
        response.raise_for_status()
        answer = response.json()["choices"][0]["message"]["content"].strip()
        print("最终回答:", answer)
        return answer
    except Exception as e:
        print(f"生成回答失败: {e}")
        return None


def answer_question_with_kg(question: str) -> str:
    """对外统一接口：输入问题，返回答案"""
    cypher = get_query(question)
    if not cypher:
        return "抱歉，无法理解您的问题。"
    
    try:
        records = run_cypher(cypher)  # ← 复用 app.database 的 run_cypher
    except Exception as e:
        print(f"Neo4j 查询失败: {e}")
        return "知识图谱查询出错，请稍后再试。"
    
    if not records:
        return "未在知识图谱中找到相关信息。"
    
    answer = answer_question(records, question)
    return answer or "模型未能生成有效回答。"