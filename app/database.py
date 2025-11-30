# app/database.py
from neo4j import GraphDatabase
from typing import List, Dict, Any
from .config import Config

NEO4J_URI = Config.NEO4J_URI
NEO4J_USER = Config.NEO4J_USER
NEO4J_PASSWORD = Config.NEO4J_PASSWORD

# 全局 driver（与原 main.py 一致）
driver = GraphDatabase.driver(
    NEO4J_URI,
    auth=(NEO4J_USER, NEO4J_PASSWORD)
)

def run_cypher(query: str, params: Dict[str, Any] = None) -> List[Dict]:
    """执行 Cypher 查询并返回字典列表"""
    with driver.session() as session:
        result = session.run(query, params or {})
        return [record.data() for record in result]

# 提供关闭函数（用于 shutdown）
def close_driver():
    driver.close()