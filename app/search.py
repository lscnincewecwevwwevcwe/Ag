# app/search.py
from .database import run_cypher
from typing import List, Dict

def get_full_graph_logic(limit: int = 300) -> Dict:
    query = """
    MATCH (n)-[r]->(m)
    RETURN 
        n.name AS source,
        m.name AS target,
        type(r) AS relation
    LIMIT $limit
    """
    links = run_cypher(query, {"limit": limit})
    
    node_names = set()
    for link in links:
        node_names.add(link["source"])
        node_names.add(link["target"])
    
    nodes = [{"name": name} for name in node_names]
    return {"nodes": nodes, "links": links}


def search_subgraph_logic(q: str) -> Dict:
    query = """
    MATCH (n)-[r]->(m)
    WHERE toLower(n.name) CONTAINS toLower($q) OR toLower(m.name) CONTAINS toLower($q)
    RETURN 
        n.name AS source,
        m.name AS target,
        type(r) AS relation
    LIMIT 100
    """
    links = run_cypher(query, {"q": q})
    
    node_names = set()
    for link in links:
        node_names.add(link["source"])
        node_names.add(link["target"])
    
    nodes = [{"name": name} for name in node_names]
    return {"nodes": nodes, "links": links}