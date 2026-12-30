## Phase 3: Retrieval-Augmented Generation (RAG).

So far, MedGemma model answers questions using its model knowledge. RAG will let it retrieve relevant information from a collection of healthcare educational documents and use that information when generating an answer.

We'll build this on the WSL2 machine, keeping the workload off memory-constrained EC2 instance.
What we're building
MedGemma RAG workflow
User asks a question

FastAPI receives the question

FAISS searches educational documents

FastEmbed creates query embeddings and retrieves relevant text chunks

Retrieved context + question

MedGemma generates an answer

Answer + source references returned

We'll use:
- FastEmbed: lightweight text embeddings.
- FAISS: local vector similarity search.
- MedGemma: answer generation through your EC2 Ollama API.
- FastAPI: application interface.

Step 1. Install the RAG dependencies
Open WSL2 Ubuntu:
cd ~/medgemma-healthcare-ai
source venv/bin/activate

pip install fastembed faiss-cpu numpy

FastEmbed will use the lightweight BAAI/bge-small-en-v1.5 embedding model. The first run downloads the embedding model to the local machine.

Step 2. Prepare your document collection
Create the directories:
mkdir -p ingestion/documents
mkdir -p data
touch ingestion/__init__.py

Create your first educational document:
nano ingestion/documents/hypertension.txt

Paste:
TITLE: Understanding Hypertension

SOURCE: Sample educational document for MedGemma RAG demonstration.

Hypertension is a condition in which blood pressure
remains persistently higher than normal.

Blood pressure measures the force of blood against
the walls of the arteries.

Blood pressure readings contain two numbers:

1. Systolic pressure: pressure when the heart contracts.
2. Diastolic pressure: pressure when the heart relaxes.

Common risk factors include family history, high sodium
intake, physical inactivity, tobacco use, and certain
underlying medical conditions.

Hypertension is often called a silent condition because
many people do not experience noticeable symptoms.

Possible complications of uncontrolled hypertension
include heart disease, stroke, kidney disease, and
damage to blood vessels.

Diagnosis requires appropriate blood pressure
measurements and clinical assessment by a qualified
healthcare professional.

Create another document:
nano ingestion/documents/pneumonia.txt

Paste:
TITLE: Understanding Pneumonia

SOURCE: Sample educational document for MedGemma RAG demonstration.

Pneumonia is an infection that causes inflammation
in the lungs, particularly in the air sacs.

The air sacs may fill with fluid or pus, making breathing
more difficult.

Pneumonia can be caused by bacteria, viruses, and fungi.

Common symptoms include cough, fever, chills,
difficulty breathing, and chest discomfort.

Diagnosis may involve clinical examination,
medical history, and chest imaging.

Treatment depends on the cause and severity.
A qualified healthcare professional determines
appropriate treatment.

Severe breathing difficulty requires urgent medical
assessment.

These are sample documents for testing our retrieval pipeline, not clinical guidelines.
Step 3. Build the document ingestion pipeline
Create:
nano ingestion/ingest.py
```
Paste this code:
            if chunk:                chunks.append(chunk)    return chunksdef ingest_documents():    DATA_DIR.mkdir(parents=True, exist_ok=True)    embedding_model = TextEmbedding(        model_name=MODEL_NAME    )    documents = []    for file_path in DOCUMENT_DIR.glob("*.txt"):        text = file_path.read_text(encoding="utf-8")        chunks = chunk_text(text)        for position, chunk in enumerate(chunks):            documents.append({                "text": chunk,                "source": file_path.name,                "chunk": position            })    if not documents:        raise RuntimeError("No documents found.")    passages = [        "passage: " + item["text"]        for item in documents    ]    vectors = np.asarray(        list(embedding_model.embed(passages)),        dtype="float32"    )    faiss.normalize_L2(vectors)    index = faiss.IndexFlatIP(vectors.shape[1])    index.add(vectors)    faiss.write_index(        index,        str(INDEX_FILE)    )    METADATA_FILE.write_text(        json.dumps(documents, indent=2),        encoding="utf-8"    )    print(f"Documents indexed: {len(documents)}")    print(f"Vector dimensions: {vectors.shape[1]}")    print(f"Index saved: {INDEX_FILE}")if __name__ == "__main__":    ingest_documents()
```

What this script does:
1. Reads .txt educational documents.
2. Splits documents into smaller chunks.
3. Converts chunks into numerical embeddings.
4. Normalizes the vectors.
5. Creates a FAISS similarity index.
6. Saves the index and document metadata.

Step 4. Run document ingestion
From your project root:
python -m ingestion.ingest

The first execution may take a little longer because FastEmbed needs to download its embedding model.

Expected output will look similar to:

Documents indexed: 2
Vector dimensions: 384
Index saved: .../data/medical.index

The number of chunks may differ depending on how the documents are split.

Step 5. Create the retrieval engine
Create:
nano app/rag.py


Paste:
```
MODEL_NAME = "BAAI/bge-small-en-v1.5"_embedding_model = None_index = None_metadata = Nonedef load_resources():    global _embedding_model, _index, _metadata    if not INDEX_FILE.exists():        raise RuntimeError("FAISS index not found. Run ingestion first.")    if _embedding_model is None:        _embedding_model = TextEmbedding(            model_name=MODEL_NAME        )    if _index is None:        _index = faiss.read_index(str(INDEX_FILE))    if _metadata is None:        _metadata = json.loads(            METADATA_FILE.read_text(encoding="utf-8")        )def retrieve_documents(question, top_k=3):    load_resources()    query_vector = np.asarray(        list(            _embedding_model.query_embed(                "query: " + question            )        ),        dtype="float32"    )    faiss.normalize_L2(query_vector)    scores, indices = _index.search(        query_vector,        min(top_k, len(_metadata))    )    results = []    for score, idx in zip(scores[0], indices[0]):        if idx < 0:            continue        item = _metadata[idx]        results.append({            "text": item["text"],            "source": item["source"],            "score": float(score)        })    return resultsdef build_context(results):    return "\n\n".join(        f"Source: {item['source']}\n{item['text']}"        for item in results    )
```

This retrieves the most similar document chunks for each question.

Step 6. Connect RAG to MedGemma
Now update app/medgemma.py.

Replace the existing generate_response() function with:
```
- This application is for educational and research purposes."""    user_prompt = f"""REFERENCE MATERIAL:{context if context else "No relevant reference material was found."}QUESTION:{question}Answer using the reference material where relevant.Identify the source documents you used."""    payload = {        "model": MODEL,        "messages": [            {                "role": "system",                "content": system_prompt            },            {                "role": "user",                "content": user_prompt            }        ],        "stream": False,        "keep_alive": "1m"    }    try:        response = requests.post(            f"{OLLAMA_URL}/api/chat",            json=payload,            timeout=180        )        response.raise_for_status()        result = response.json()        return {            "model": result.get("model"),            "response": result.get("message", {}).get("content", ""),            "done": result.get("done", False),            "total_duration": result.get("total_duration"),            "eval_count": result.get("eval_count")        }    except requests.Timeout:        raise RuntimeError("MedGemma request timed out.")    except requests.RequestException as error:        raise RuntimeError(            f"Unable to communicate with Ollama: {error}"        )
```

Keep the imports and configuration at the top of your existing file. We are only replacing the function.

Step 7. Update the FastAPI chat endpoint
Open:
nano app/main.py

Add this import:
from app.rag import retrieve_documents, build_context



Replace your existing /chat endpoint with:
```
@app.post("/chat")def chat(request: ChatRequest):    try:        # Retrieve relevant educational documents        retrieved = retrieve_documents(            request.question,            top_k=3        )        # Build context for MedGemma        context = build_context(retrieved)        # Generate an answer        result = generate_response(            request.question,            context        )        return {            "status": "success",            "question": request.question,            "answer": result["response"],            "model": result["model"],            "sources": [                {                    "document": item["source"],                    "similarity": round(item["score"], 4)                }                for item in retrieved            ]        }    except Exception as error:        raise HTTPException(            status_code=500,            detail=str(error)        )
```

Step 8. Test your RAG application
Make sure you have already run ingestion and that your SSH tunnel is active.

Start FastAPI:
```
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Send a question:
```
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{
  "question": "What are the major complications of hypertension?"
}'
```

Try another:
curl -X POST http://localhost:8000/chat \
-H "Content-Type: application/json" \
-d '{
  "question": "What causes pneumonia and what are its common symptoms?"
}'


The response should include:
- MedGemma's answer.
- The document names retrieved by FAISS.
- Similarity scores for the retrieved chunks.
The similarity score is a ranking signal, not a measure of medical accuracy.

Step 9. Verify your project structure
At this stage, your project should look like this:
medgemma-healthcare-ai/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── medgemma.py
│   └── rag.py
│
├── ingestion/
│   ├── __init__.py
│   ├── ingest.py
│   └── documents/
│       ├── hypertension.txt
│       └── pneumonia.txt
│
├── data/
│   ├── medical.index
│   └── metadata.json
│
├── frontend/
├── tests/
├── .github/
│   └── workflows/
│
├── requirements.txt
└── .gitignore


What comes next?
Project progress
1. Phase 1 — MedGemma deployment (completed)
   
   Complete
   
   Ollama and EC2 inference working.
2. Phase 2 — FastAPI integration (completed)
   
   Built
   
   Application API created; verify its health and chat endpoints.
3. Phase 3 — RAG pipeline (completed)
   
   FAISS, FastEmbed and document retrieval.
   
4. Phase 4 — Frontend
   
   Build a healthcare AI chat interface.
5. Phase 5 — Docker and CI/CD
   
   Containerization, GitHub Actions and automated testing.
6. Phase 6 — AWS infrastructure
   
   Terraform, deployment, monitoring and documentation.


One practical note: this implementation is deliberately small. We are not adding a second large language model, and we are not using OpenSearch yet. We'll optimize the pipeline before expanding it.