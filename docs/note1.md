# Phase 1 - Install Ollama and run Medgemma model on Remote server
Step 1: Install Ollama
Ollama is a lightweight runtime that handles downloading, quantizing, and serving open models through a simple CLI and a local REST API.

On Linux:
```
curl -fsSL https://ollama.com/install.sh | sh
```
Once installed, verify it works:
```
ollama --version
```
You should see a version number printed. Ollama also starts a background service that listens on http://localhost:11434. This is the API that Open WebUI will talk to later. You can confirm the server is up with:
```
curl http://localhost:11434
```
which should return Ollama is running.

Step 2: Pull MedGemma
MedGemma is available directly in the official Ollama model library, so downloading it is one command:
```
ollama pull medgemma
```
This pulls the default 4B multimodal variant, about a 3.3 GB download.

If you want to be explicit about the size (useful when you later experiment with the 27B model):
```
ollama pull medgemma:4b     # 3.3 GB — multimodal, runs on most laptops
ollama pull medgemma:27b    # 17 GB — multimodal, needs serious hardware
```
When the download finishes, confirm the model is installed:
```
ollama list
```
You should see medgemma in the output along with its size.

Step 3: Test MedGemma
Before adding a UI, let's make sure the model actually works. Start an interactive session:
```
ollama run medgemma
```
You'll get a >>> prompt. Try a medical question:

>>> What are the classic radiographic signs of pneumonia on a chest X-ray?
MedGemma should respond with a structured answer covering findings like consolidation, air bronchograms, and silhouette signs — the kind of answer that shows its radiology training.
