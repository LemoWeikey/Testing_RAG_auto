# 🚀 How to Run TechStore Website

## Step-by-Step Instructions

### 1. **Activate Virtual Environment**

```bash
cd testing_idea_Chatbot
source venv/bin/activate  # Mac/Linux
# or
venv\Scripts\activate  # Windows
```

### 2. **Install Dependencies**

```bash
pip install -r requirements.txt
```

### 3. **Configure API Keys**

Your `.env` file already contains:
- ✅ OpenAI API Key
- ✅ LangSmith API Key (for tracing/debugging)
- ⚠️ Add Tavily API Key for web search

Get Tavily key from: https://tavily.com/

### 4. **Run the Website**

```bash
python app.py
```

You should see:
```
* Running on http://127.0.0.1:5000
```

### 5. **Open in Browser**

Go to: **http://localhost:5000**

---

## 🎯 Testing the Chatbot

### On the Website:
1. Look for the **chatbot widget** in the bottom-right corner
2. Click on it to open
3. Type questions like:
   - "What smartphones do you have?"
   - "Can I pay in installments?"
   - "How do I return a product?"
   - "Where are your stores located?"

### In Jupyter Notebook (Optional):
```bash
jupyter notebook testing.ipynb
```

Run all cells to test routing independently.

---

## 📱 Website Pages

Your website has 5 pages:

| Page | URL | Content |
|------|-----|---------|
| Home | `/` | Welcome, features, FAQ |
| Products | `/products` | Smartphones, laptops, tablets, accessories |
| Pricing | `/pricing` | Payment methods, financing, discounts |
| Support | `/support` | Contact info, returns, warranty |
| About | `/about` | Company history, locations, mission |

---

## 💬 Chatbot Features

### Intelligent Routing:
- **Question → Page Router**: Routes to appropriate page (home, products, pricing, support, about)
- **Answer → Page Router**: Re-retrieves from different page if answer is incomplete
- **Answer Quality Checker**: Validates answer without memory context
- **Web Search Fallback**: Uses Tavily for external knowledge
- **Chitchat Handler**: Friendly conversation with memory

### Example Questions:

**Products:**
- "What smartphones do you sell?"
- "How much is the iPhone?"
- "Do you have MacBooks?"

**Pricing:**
- "Can I pay monthly?"
- "What discounts do you offer?"
- "Do you have student discounts?"

**Support:**
- "How do I return my phone?"
- "What's your warranty policy?"
- "How do I contact you?"

**About:**
- "Where are your stores?"
- "When were you founded?"
- "How many customers do you have?"

**Chitchat:**
- "Hello!"
- "Who are you?"
- "Thanks!"

---

## 🔍 LangSmith Tracing

Your chatbot is configured with LangSmith for debugging:
- View all conversations at: https://smith.langchain.com/
- See routing decisions, LLM calls, and performance metrics

---

## 🛠️ Troubleshooting

### Port 5000 already in use:
```bash
python app.py
# Change port in app.py: app.run(debug=True, port=5001)
```

### Chatbot not responding:
1. Check browser console for errors (F12)
2. Check Flask terminal for errors
3. Verify API keys in `.env`

### Import errors:
```bash
pip install -r requirements.txt --upgrade
```

---

## 📊 Tech Stack

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML, CSS, JavaScript
- **AI**: LangChain + LangGraph for routing
- **LLM**: OpenAI GPT-3.5-turbo
- **Vector Store**: ChromaDB
- **Web Search**: Tavily
- **Tracing**: LangSmith

---

## 🎨 Customization

### Add New Page:
1. Create JSON in `website/metadata/newpage.json`
2. Create HTML in `templates/newpage.html`
3. Add route in `app.py`
4. Update routing logic in `app.py`

### Modify Chatbot Style:
- Edit `static/css/style.css` (look for `.chat-widget`)

### Change Chatbot Behavior:
- Edit routing prompts in `app.py`
- Modify graph logic in `app.py`

---

**Enjoy your AI-powered TechStore website!** 🎉
