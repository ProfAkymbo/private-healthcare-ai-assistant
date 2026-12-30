Phase 4 - Build the healthcare AI frontend
Now let's give your application a proper web interface instead of relying on curl.

We'll build a responsive chat interface with:
- A healthcare AI dashboard.
- A chat input.
- MedGemma responses.
- Retrieved document references.
- Loading indicators.
- Error handling.
We'll serve the frontend through FastAPI, so you don't need another web server.
Step 1. Create the frontend
In WSL2:
cd ~/medgemma-healthcare-ai
nano frontend/index.html


Paste this complete HTML application:

<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MedGemma Healthcare AI</title>

    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f3f6fb;
            color: #172033;
            min-height: 100vh;
        }

        header {
            background: #102a43;
            color: white;
            padding: 20px 7%;
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 15px;
        }

        .brand h1 {
            font-size: 21px;
        }

        .brand p {
            font-size: 12px;
            color: #cbd5e1;
            margin-top: 5px;
        }

        .status {
            font-size: 12px;
            background: #14532d;
            padding: 8px 12px;
            border-radius: 20px;
        }

        main {
            max-width: 1000px;
            margin: 35px auto;
            padding: 0 20px;
        }

        .intro {
            margin-bottom: 25px;
        }

        .intro h2 {
            font-size: 27px;
            margin-bottom: 8px;
        }

        .intro p {
            color: #64748b;
            line-height: 1.6;
        }

        .chat-container {
            background: white;
            border-radius: 14px;
            border: 1px solid #e2e8f0;
            overflow: hidden;
            box-shadow: 0 8px 30px rgba(0,0,0,0.04);
        }

        .chat-header {
            padding: 17px 22px;
            border-bottom: 1px solid #e2e8f0;
            display: flex;
            justify-content: space-between;
            gap: 10px;
        }

        .chat-header small {
            color: #64748b;
        }

        #messages {
            min-height: 350px;
            max-height: 520px;
            overflow-y: auto;
            padding: 25px;
        }

        .message {
            margin-bottom: 22px;
            display: flex;
            flex-direction: column;
        }

        .message.user {
            align-items: flex-end;
        }

        .message.assistant {
            align-items: flex-start;
        }

        .bubble {
            max-width: 85%;
            padding: 15px 17px;
            border-radius: 12px;
            line-height: 1.65;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .user .bubble {
            background: #dbeafe;
            color: #1e3a8a;
        }

        .assistant .bubble {
            background: #f1f5f9;
            color: #172033;
        }

        .sources {
            margin-top: 10px;
            font-size: 12px;
            color: #475569;
        }

        .sources span {
            display: inline-block;
            background: #e0f2fe;
            padding: 5px 9px;
            border-radius: 5px;
            margin: 5px 5px 0 0;
        }

        .input-area {
            border-top: 1px solid #e2e8f0;
            padding: 20px;
        }

        form {
            display: flex;
            gap: 10px;
        }

        textarea {
            flex: 1;
            min-width: 0;
            resize: vertical;
            min-height: 52px;
            max-height: 130px;
            padding: 15px;
            border: 1px solid #cbd5e1;
            border-radius: 9px;
            font-family: inherit;
            font-size: 14px;
        }

        button {
            border: none;
            background: #087e8b;
            color: white;
            padding: 0 24px;
            border-radius: 9px;
            cursor: pointer;
            font-weight: bold;
        }

        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .suggestions {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 15px;
        }

        .suggestions button {
            background: #e0f2fe;
            color: #075985;
            padding: 9px 12px;
            font-size: 12px;
        }

        .disclaimer {
            margin-top: 20px;
            background: #fff7ed;
            border-left: 4px solid #f59e0b;
            padding: 15px;
            border-radius: 6px;
            color: #7c2d12;
            font-size: 12px;
            line-height: 1.6;
        }

        .typing {
            color: #64748b;
            font-size: 13px;
            margin-bottom: 15px;
        }

        footer {
            text-align: center;
            padding: 25px;
            color: #64748b;
            font-size: 12px;
        }

        @media(max-width: 600px) {
            header {
                padding: 17px;
            }

            .brand h1 {
                font-size: 16px;
            }

            main {
                margin-top: 22px;
            }

            .intro h2 {
                font-size: 22px;
            }

            #messages {
                padding: 15px;
            }

            form {
                flex-direction: column;
            }

            button {
                min-height: 45px;
            }

            .bubble {
                max-width: 95%;
            }
        }
    </style>
</head>

<body>

<header>
    <div class="brand">
        <h1>MedGemma Healthcare AI</h1>
        <p>AI-powered healthcare education and research</p>
    </div>

    <div class="status">● AI Application</div>
</header>

<main>

    <section class="intro">
        <h2>Healthcare Knowledge Assistant</h2>
        <p>
            Ask educational questions and explore information
            retrieved from our healthcare reference documents.
        </p>
    </section>

    <section class="chat-container">

        <div class="chat-header">
            <div>
                <strong>MedGemma Assistant</strong><br>
                <small>Powered by Ollama, FastAPI and FAISS</small>
            </div>
            <small>MedGemma 4B</small>
        </div>

        <div id="messages" aria-live="polite">
            <div class="message assistant">
                <div class="bubble">
                    Hello! I am your healthcare education assistant.

                    You can ask me about topics covered in the available educational documents.
                </div>
            </div>
        </div>

        <div class="input-area">

            <form id="chatForm">
                <textarea
                    id="question"
                    placeholder="Ask a healthcare educational question..."
                    required
                    maxlength="6000"
                ></textarea>

                <button id="sendButton" type="submit">
                    Send
                </button>
            </form>

            <div class="suggestions">
                <button type="button" data-question="What are the complications of hypertension?">
                    Hypertension
                </button>

                <button type="button" data-question="What causes pneumonia?">
                    Pneumonia
                </button>

                <button type="button" data-question="What are the common symptoms of pneumonia?">
                    Symptoms
                </button>
            </div>

        </div>

    </section>

    <div class="disclaimer">
        <strong>Educational disclaimer:</strong>
        This application is an experimental AI research demonstration.
        It does not provide medical diagnosis, treatment or emergency advice.
        Always consult qualified healthcare professionals for medical decisions.
    </div>

</main>

<footer>
    MedGemma Healthcare AI | Built with FastAPI, Ollama and FAISS
</footer>

<script>
    const form = document.getElementById("chatForm");
    const questionInput = document.getElementById("question");
    const messages = document.getElementById("messages");
    const sendButton = document.getElementById("sendButton");

    function addMessage(text, type, sources = []) {
        const message = document.createElement("div");
        message.className = `message ${type}`;

        const bubble = document.createElement("div");
        bubble.className = "bubble";

        // Use textContent to avoid injecting model output as HTML.
        bubble.textContent = text;
        message.appendChild(bubble);

        if (sources.length > 0) {
            const sourceBox = document.createElement("div");
            sourceBox.className = "sources";
            sourceBox.textContent = "Retrieved references: ";

            const uniqueSources = [
                ...new Set(sources.map(item => item.document))
            ];

            uniqueSources.forEach(source => {
                const tag = document.createElement("span");
                tag.textContent = source;
                sourceBox.appendChild(tag);
            });

            message.appendChild(sourceBox);
        }

        messages.appendChild(message);
        messages.scrollTop = messages.scrollHeight;
    }

    async function askMedGemma(question) {
        addMessage(question, "user");

        sendButton.disabled = true;
        sendButton.textContent = "Thinking...";

        const loading = document.createElement("div");
        loading.className = "typing";
        loading.textContent = "MedGemma is preparing a response...";
        messages.appendChild(loading);

        messages.scrollTop = messages.scrollHeight;

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ question })
            });

            const result = await response.json();

            loading.remove();

            if (!response.ok) {
                throw new Error(
                    result.detail || "Unable to process your question."
                );
            }

            addMessage(
                result.answer,
                "assistant",
                result.sources || []
            );

        } catch (error) {
            loading.remove();

            addMessage(
                "Error: " + error.message,
                "assistant"
            );

        } finally {
            sendButton.disabled = false;
            sendButton.textContent = "Send";
            questionInput.focus();
        }
    }

    form.addEventListener("submit", async event => {
        event.preventDefault();

        const question = questionInput.value.trim();

        if (!question) return;

        questionInput.value = "";
        await askMedGemma(question);
    });

    document.querySelectorAll(".suggestions button")
        .forEach(button => {
            button.addEventListener("click", () => {
                questionInput.value = button.dataset.question;
                questionInput.focus();
            });
        });
</script>

</body>
</html>



Step 2. Connect the frontend to FastAPI
We need to serve the HTML file from the backend.

Open:
nano app/main.py


Add these imports:
from pathlib import Path
from fastapi.responses import FileResponse


Add this code after the FastAPI app is initialized:
ROOT = Path(__file__).resolve().parent.parent

@app.get("/ui", include_in_schema=False)
def frontend():
    return FileResponse(ROOT / "frontend" / "index.html")


Keep your existing /, /health and /chat endpoints.
Step 3. Start the application
If Uvicorn is already running with --reload, it should detect the changes.

Otherwise:
cd ~/medgemma-healthcare-ai

source venv/bin/activate

uvicorn app.main:app \
    --host 127.0.0.1 \
    --port 8000 \
    --reload


Make sure the SSH tunnel to EC2 is still running.
Step 4. Open your healthcare AI application
MedGemma Healthcare AI
Local demo

http://localhost:8000/ui
Open healthcare AI application Runs on WSL2 and is accessible from your Windows browser.
Try asking:
- What are the complications of hypertension?
- What causes pneumonia?
- What are the common symptoms of pneumonia?
The frontend should display MedGemma's answer and the retrieved source documents.


next: is Docker and CI/CD