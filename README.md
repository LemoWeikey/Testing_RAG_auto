# TechStore Website with AI Chatbot

A complete e-commerce website with an intelligent chatbot that routes customer questions using LangChain and LangGraph.

---

## 📁 Project Structure

```
testing_idea_Chatbot/
├── .env                          # Environment variables (API keys)
├── requirements.txt              # Python dependencies
├── app.py                        # Flask web application ⭐
├── testing.ipynb                 # Chatbot testing notebook
├── templates/                    # HTML templates
│   ├── base.html                # Base template with chatbot widget
│   ├── home.html
│   ├── products.html
│   ├── pricing.html
│   ├── support.html
│   └── about.html
├── static/
│   ├── css/
│   │   └── style.css            # Website & chatbot styles
│   └── js/
│       └── chatbot.js           # Chatbot JavaScript
├── venv/                        # Python virtual environment
└── website/
    └── metadata/                # Website page metadata (JSON files)
        ├── home.json
        ├── products.json
        ├── pricing.json
        ├── support.json
        └── about.json
```

---

## 🚀 Quick Start

### 1. **Install Dependencies**

```bash
# Activate virtual environment
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows

# Install packages
pip install -r requirements.txt
```

### 2. **Configure API Keys**

Edit `.env` file and add your API keys:

```
OPENAI_API_KEY=your_openai_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

### 3. **Run the Chatbot**

Open `testing.ipynb` in Jupyter Notebook or VS Code:

```bash
jupyter notebook testing.ipynb
```

Run all cells in order.

---

## 🧠 How It Works

### **LangChain Routing Architecture**

The chatbot uses **5 intelligent routing mechanisms**:

#### 1️⃣ **Question → Page Router**
Routes customer questions to the appropriate website page:

| Route | When to Use | Examples |
|-------|-------------|----------|
| `home` | General TechStore questions | "What do you offer?", "Tell me about TechStore" |
| `products` | Product inquiries | "What smartphones do you have?", "iPhone price?" |
| `pricing` | Payment questions | "Can I pay in installments?", "Do you offer discounts?" |
| `support` | Help & support | "How do I return?", "Contact number?", "Warranty info?" |
| `about` | Company information | "Where are you located?", "When were you founded?" |
| `web_search` | External knowledge | "What's the weather?", "Latest tech news?" |
| `chitchat` | Casual conversation | "Hello!", "Thanks!", "Who are you?" |

#### 2️⃣ **Answer → Page Retriever Router**
After generating an answer, checks if it needs information from a **different page**:
- If answer is incomplete → retrieves from suggested page
- Example: "iPhone price with financing" might need both `products` AND `pricing`

#### 3️⃣ **Answer → Question Quality Checker (NO Memory)**
Validates answer quality **without** considering chat history:
- Pure question-answer comparison
- Ensures answer directly addresses the question

#### 4️⃣ **Web Search Route**
Falls back to Tavily web search for questions not answerable by website pages

#### 5️⃣ **Chitchat Route**
Friendly conversation handling with conversation memory

---

## 📊 Routing Flow

```
User Question
     ↓
Question → Page Router
     ↓
     ├─→ home/products/pricing/support/about
     │        ↓
     │   Retrieve page metadata
     │        ↓
     │   Generate answer
     │        ↓
     │   Answer → Page Router (need different page?)
     │        ↓
     │   YES → Retrieve different page → Generate
     │   NO  → Check quality (NO MEMORY) → Return
     │
     ├─→ web_search
     │        ↓
     │   Tavily search → Generate → Quality check → Return
     │
     └─→ chitchat
              ↓
         Friendly response → Return
```

---

## 📝 Test Examples

### Test 1: Product Question
```python
chat("What smartphones do you have and how much?")
```
**Routes to:** `products` page
**Expected:** List of iPhones, Samsung, etc. with prices

### Test 2: Pricing Question
```python
chat("Can I pay in installments?")
```
**Routes to:** `pricing` page
**Expected:** Info about 6-month/12-month 0% APR plans

### Test 3: Support Question
```python
chat("How do I return a defective phone?")
```
**Routes to:** `support` page
**Expected:** 30-day return policy, free return shipping info

### Test 4: About Question
```python
chat("Where are your stores located?")
```
**Routes to:** `about` page
**Expected:** Store locations (NY, LA, Chicago, Houston)

### Test 5: Chitchat
```python
chat("Hello! Who are you?")
```
**Routes to:** `chitchat`
**Expected:** Friendly introduction as TechStore AI assistant

### Test 6: Web Search
```python
chat("What's the weather in New York today?")
```
**Routes to:** `web_search`
**Expected:** Current weather from Tavily search

---

## 🔧 Customization

### Add New Website Pages

1. Create new JSON file in `website/metadata/`:

```json
{
  "page_id": "blog",
  "page_name": "Blog",
  "url": "/blog",
  "description": "TechStore blog and news",
  "keywords": ["blog", "news", "articles", "tech news"],
  "content": {
    "posts": [...]
  },
  "faq": [...]
}
```

2. Update the notebook:
   - Add `"blog"` to `page_files` list (cell: "Load Website Page Metadata")
   - Add `"blog"` to `RouteToPage` Literal type (cell: "Routing Models")
   - Add routing logic to `route_to_page_prompt` (cell: "Router Chains")

### Modify Routing Logic

Edit the `route_to_page_prompt` in the **Router Chains** cell to customize routing behavior.

---

## 🛠️ Requirements

```txt
langchain
langchain-openai
langchain-community
langgraph
chromadb
tavily-python
python-dotenv
```

---

## 🔑 API Keys Required

1. **OpenAI API Key**: For LLM (GPT-3.5-turbo) and embeddings
   - Get from: https://platform.openai.com/api-keys

2. **Tavily API Key**: For web search functionality
   - Get from: https://tavily.com/

---

## ⚙️ Key Features

✅ **Pure LangChain implementation** - All routing uses LangChain chains and structured outputs
✅ **Question-to-page routing** - Routes to correct website page based on keywords/intent
✅ **Answer-to-page routing** - Re-retrieves from different page if needed
✅ **Quality checking without memory** - Validates answers without conversation context
✅ **Web search fallback** - Handles external knowledge questions
✅ **Conversation memory** - Maintains context for follow-up questions
✅ **Clean architecture** - Only essential files, no bloat

---

## 📚 Notebook Structure

The `testing.ipynb` notebook is organized in this order:

1. **Imports** - All required libraries
2. **Load Website Metadata** - Read JSON files from `website/metadata/`
3. **Convert to Documents** - Create searchable documents
4. **Create Vector Store** - Chroma DB for semantic search
5. **Initialize LLMs** - OpenAI models and tools
6. **Graph State** - Define state structure
7. **Routing Models** - Pydantic models for structured routing
8. **Router Chains** - LangChain chains for decision-making
9. **Generation Chains** - Answer generation chains
10. **Node Functions** - Graph node operations
11. **Edge Functions** - Routing decision functions
12. **Build Graph** - LangGraph workflow compilation
13. **Helper Functions** - Chat history management
14. **Main Chat Function** - Entry point for conversations
15. **Test Cases** - Example questions

---

## 🎯 Next Steps

1. **Add more pages**: Create JSON files for FAQ, careers, partners, etc.
2. **Improve routing**: Fine-tune prompts for better accuracy
3. **Add analytics**: Track which pages are most queried
4. **Deploy**: Convert to FastAPI or Streamlit app
5. **Enhance memory**: Use summary memory for longer conversations

---

## 📞 Support

For issues or questions about this chatbot, refer to:
- LangChain docs: https://python.langchain.com/
- LangGraph docs: https://langchain-ai.github.io/langgraph/

---

**Built with ❤️ using LangChain, LangGraph, and OpenAI**
