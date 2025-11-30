# main.py
from dotenv import load_dotenv
load_dotenv() 
from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from typing import List, Dict, Any
# 导入 app 模块
from app.config import Config
from app.database import run_cypher, close_driver
from app.search import get_full_graph_logic, search_subgraph_logic
from app.question import answer_question_with_kg

app = FastAPI(
    title="乙烯环氧化催化剂知识图谱",
    description="基于 Neo4j 的科研知识图谱可视化系统"
)

# ========== 静态资源 ==========
app.mount("/static", StaticFiles(directory="static"), name="static")

# ========== 页面路由 ==========
@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/search.html", response_class=HTMLResponse)
async def get_search_page():
    with open("templates/search.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/question.html", response_class=HTMLResponse)
async def get_question_page():
    with open("templates/question.html", "r", encoding="utf-8") as f:
        return f.read()

# ========== 图谱 API ==========
@app.get("/api/graph")
async def get_full_graph(limit: int = 300):
    return get_full_graph_logic(limit)

@app.get("/api/search")
async def search_subgraph(q: str = Query(..., min_length=1)):
    return search_subgraph_logic(q)

# ========== 智能问答 API ==========
# 智能问答接口
@app.post("/api/ask_question")
async def ask_question(request: Request):
    try:
        body = await request.json()
        question = body.get("question", "").strip()
        if not question:
            return JSONResponse(content={"answer": "问题不能为空"}, status_code=400)
        # 生成回答
        answer = answer_question_with_kg(question)
        return JSONResponse(content={"answer": answer})
    except Exception as e:
        return JSONResponse(content={"answer": f"Error: {str(e)}"}, status_code=500)

# ========== 生命周期 ==========
@app.on_event("shutdown")
def shutdown_event():
    close_driver()