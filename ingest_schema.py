# ingest_schema.py
import sqlite3
from dotenv import load_dotenv
load_dotenv()

import chromadb
from langchain_community.embeddings import HuggingFaceEmbeddings # ✅ Correct import

def get_table_text(conn, table_name, sample_limit=3):
    cur = conn.cursor()
    cur.execute(f"PRAGMA table_info({table_name});")
    cols = cur.fetchall()
    cols_desc = ", ".join([f"{c[1]} ({c[2]})" for c in cols])
    cur.execute(f"SELECT * FROM {table_name} LIMIT {sample_limit}")
    rows = cur.fetchall()
    rows_text = "\n".join([str(row) for row in rows]) if rows else "No rows"
    return f"Table: {table_name}\nColumns: {cols_desc}\nSample rows:\n{rows_text}"

def ingest(db_path="example.db"):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]

    # ✅ NEW CHROMA CLIENT
    client = chromadb.PersistentClient(path="./chromadb")

    # Create or load collection
    collection = client.get_or_create_collection(name="db_schema")

    # Create embeddings
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    docs, metadatas, ids, embs = [], [], [], []
    for t in tables:
        text = get_table_text(conn, t)
        docs.append(text)
        metadatas.append({"table": t})
        ids.append(f"schema_{t}")
        embs.append(embeddings.embed_query(text))

    collection.add(ids=ids, documents=docs, metadatas=metadatas, embeddings=embs)

    print("✅ Schema successfully ingested into ChromaDB (new API).")
    conn.close()

if __name__ == "__main__":
    ingest()





