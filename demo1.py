import os
import json
from collections import defaultdict
import chromadb
from dotenv import load_dotenv
from langchain.embeddings import init_embeddings
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

llm = init_chat_model(
    model="google_genai:gemini-3.5-flash-lite",
    api_key=api_key
)

emb_model = init_embeddings(
    model="google_genai:gemini-embedding-2",
    api_key=api_key
)

VECDB_PATH = "./knowledge_base"
db = chromadb.PersistentClient(VECDB_PATH)
VECDB_COLLECTION = "resumes"
collection = db.get_or_create_collection(VECDB_COLLECTION)

# Load and merge pages per PDF file if database is empty
if collection.count() == 0:
    dirpath = "./fake-resumes"
    loader = DirectoryLoader(
        dirpath,
        glob="**/*.pdf",
        loader_cls=PyPDFLoader
    )
    docs = loader.load()

    # Combine all pages belonging to the same PDF file
    grouped_resumes = defaultdict(str)
    for doc in docs:
        if doc.page_content and doc.page_content.strip():
            source_file = os.path.basename(doc.metadata.get("source", "unknown.pdf"))
            grouped_resumes[source_file] += "\n" + doc.page_content.strip()

    if grouped_resumes:
        ids = [f"RES-{i+1}" for i in range(len(grouped_resumes))]
        texts = list(grouped_resumes.values())
        metadatas = [{"source": fname} for fname in grouped_resumes.keys()]
        embeddings = emb_model.embed_documents(texts)
        collection.add(
            ids=ids,
            documents=texts,
            metadatas=metadatas,
            embeddings=embeddings
        )

print(f"Total resumes in database: {collection.count()}")

@tool
def retrieve_resumes(question: str, n_records: int = 3) -> str:
    """
    This tool retrieves resumes matching the given question or job description.
    By default it returns top 3 matching resumes in JSON format.
    """
    print(f"retrieve_resumes() called with question: {question}")
    
    if collection.count() == 0:
        return "No resumes found in the database. Please add resumes first."

    question_emb_vector = emb_model.embed_query(question)
    results = collection.query(query_embeddings=[question_emb_vector], n_results=n_records)
    
    resumes = zip(results["ids"][0], results["metadatas"][0], results["documents"][0])
    retrieved_resumes = [
        {"doc_id": resume_id, "doc_metadata": resume_info, "doc_text": resume_text}
        for resume_id, resume_info, resume_text in resumes
    ]
    return json.dumps(retrieved_resumes)

agent = create_agent(
    llm,
    tools=[retrieve_resumes],
    system_prompt="""
        You are an experienced HR professional in an IT company.
        Choose the best resume from the list of available resumes for the given job description or user question.
        To retrieve the list of resumes, always use the tool 'retrieve_resumes'.
        If the database has no resumes, tell the user immediately instead of retrying.
        Tell me the name of the selected candidate with their resume id and the reason why you chose the candidate.
    """
)

question = input("Enter job description: ")
result = agent.invoke({
    "messages": [{
        "role": "user",
        "content": question
    }]
})

last_msg = result["messages"][-1]
answer = last_msg.text if hasattr(last_msg, "text") else last_msg.content
print(f"\nAnswer:\n{answer}")
