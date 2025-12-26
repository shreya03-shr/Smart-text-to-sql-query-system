# pipeline.py
import sqlite3
import re
from dotenv import load_dotenv
load_dotenv()

# ✅ Correct imports for LangChain 1.x
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableSequence
from langchain_huggingface import HuggingFaceEmbeddings  # updated module
#from langchain_ollama import OllamaLLM  # updated module

import chromadb
import pandas as pd

# ✅ New Chroma persistent client (new API)
client = chromadb.PersistentClient(path="./chromadb")
collection = client.get_or_create_collection("db_schema")

# ✅ Local embeddings — runs entirely offline
emb = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# ✅ Use a local model served by Ollama
# Make sure you’ve installed Ollama (https://ollama.ai) and pulled Llama 3:
#    ollama pull llama3
#from langchain_community.llms import HuggingFacePipeline
#from transformers import pipeline

# Load a small local text-generation model
#local_model = pipeline("text-generation", model="microsoft/phi-2", max_new_tokens=256)
#llm = HuggingFacePipeline(pipeline=local_model)

from langchain_openai import ChatOpenAI
import os

# Configure OpenRouter endpoint (OpenAI-compatible)
os.environ["OPENAI_API_BASE"] = "https://openrouter.ai/api/v1"
os.environ["OPENAI_API_KEY"] = os.getenv("OPENROUTER_API_KEY")

# You can pick any model from https://openrouter.ai/models
llm = ChatOpenAI(
    model="meta-llama/llama-3.3-70b-instruct:free",  # change to any supported model
    temperature=0.2,
)




# -----------------------------------------------------------------------------
# Helper: retrieve relevant schema text snippets from ChromaDB
# -----------------------------------------------------------------------------
def retrieve_schema_snippets(query, k=2):
    """Retrieve schema context most relevant to the user's question."""
    q_emb = emb.embed_query(query)
    results = collection.query(query_embeddings=[q_emb], n_results=k, include=["documents", "metadatas"])
    docs = results["documents"][0] if results["documents"] else []
    mets = results["metadatas"][0] if results["metadatas"] else []
    context_text = "\n\n".join([f"{m['table']}:\n{d}" for d, m in zip(docs, mets)])
    return context_text

# -----------------------------------------------------------------------------
# Prompt templates
# -----------------------------------------------------------------------------
sql_prompt = PromptTemplate(
    input_variables=["schema_context", "user_question", "table_list"],
    template="""
You are an expert SQL assistant. Convert the user’s question into a valid SQLite SQL query.

Use only the provided schema information.
Output only the SQL statement — no explanation, markdown, or comments.

Schema:
{schema_context}

Available tables: {table_list}

Question: {user_question}

SQL:
"""
)

explain_prompt = PromptTemplate(
    input_variables=["user_question", "sql", "results_table"],
    template="""
The user asked: {user_question}

SQL executed:
{sql}

Results:
{results_table}

Please explain what the results mean in clear English, summarizing the key insights.
"""
)

# -----------------------------------------------------------------------------
# SQL execution utilities
# -----------------------------------------------------------------------------
def validate_sql(sql_text):
    """Basic SQL safety check."""
    sql_text = sql_text.strip()
    if not sql_text.lower().startswith("select"):
        raise ValueError("Only SELECT statements are allowed.")
    return sql_text

def run_sql(db_path, sql_text, max_rows=50):
    """Run a SQL query safely on SQLite."""
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute(sql_text)
    cols = [desc[0] for desc in cur.description] if cur.description else []
    rows = cur.fetchmany(max_rows)
    conn.close()
    return cols, rows

def to_table_string(cols, rows):
    """Format SQL results as a readable table string."""
    if not cols:
        return "No results."
    df = pd.DataFrame(rows, columns=cols)
    return df.to_string(index=False)

# -----------------------------------------------------------------------------
# Main function: natural language → SQL → run → explain
# -----------------------------------------------------------------------------
def answer_question(user_question, db_path="example.db"):
    """End-to-end Text-to-SQL pipeline."""
    schema_context = retrieve_schema_snippets(user_question, k=3)

    # Get table list for schema context
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    conn.close()

    # Step 1: Generate SQL using Runnable pipeline
    sql_chain = sql_prompt | llm
    sql_response = sql_chain.invoke({
        "schema_context": schema_context,
        "user_question": user_question,
        "table_list": ", ".join(tables)
    })
    sql_text = sql_response.content.strip() if hasattr(sql_response, "content") else str(sql_response).strip()

    # Extract only the SQL portion
    match = re.search(r"(SELECT[\s\S]*?)(?:;|$)", sql_text, re.IGNORECASE)
    if match:
        sql_text = match.group(1).strip()
    sql_text = validate_sql(sql_text)

    # Step 2: Execute SQL
    cols, rows = run_sql(db_path, sql_text)
    results_table = to_table_string(cols, rows)

    # Step 3: Explain results
    explain_chain = explain_prompt | llm
    explain_response = explain_chain.invoke({
        "user_question": user_question,
        "sql": sql_text,
        "results_table": results_table
    })
    explanation = explain_response.content.strip() if hasattr(explain_response, "content") else str(explain_response).strip()

    return {
        "sql": sql_text,
        "cols": cols,
        "rows": rows,
        "explanation": explanation
    }