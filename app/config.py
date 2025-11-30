# config.py
import os

class Config:
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_API_URL = os.getenv("DEEPSEEK_API_URL", "https://api.deepseek.com/v1/chat/completions")
    NEO4J_URI = os.getenv("NEO4J_URI", "neo4j+s://aedb4f8f.databases.neo4j.io")  # 你已经用的是云版，很好！
    NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD")
    WORKSPACE_FORDER = os.getcwd()