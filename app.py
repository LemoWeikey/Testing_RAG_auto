import os
import json
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

# LangChain imports
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.messages import HumanMessage, AIMessage
from langchain.schema import Document
from langgraph.graph import END, StateGraph
from typing import List, Literal, TypedDict
from pydantic import BaseModel, Field

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.urandom(24)

# ==================== LANGCHAIN SETUP ====================

# Load page metadata
pages_metadata = {}
page_files = ['home', 'products', 'pricing', 'support', 'about']

for page in page_files:
    with open(f'website/metadata/{page}.json', 'r') as f:
        pages_metadata[page] = json.load(f)

# Create documents from pages
def create_document_from_page(page_data):
    content_parts = [
        f"Page: {page_data['page_name']}",
        f"Description: {page_data['description']}",
        f"Keywords: {', '.join(page_data['keywords'])}",
        f"\nContent: {json.dumps(page_data['content'], indent=2)}",
    ]

    if 'faq' in page_data:
        faq_text = "\n\nFAQ:\n"
        for faq in page_data['faq']:
            faq_text += f"Q: {faq['question']}\nA: {faq['answer']}\n\n"
        content_parts.append(faq_text)

    page_content = "\n".join(content_parts)

    return Document(
        page_content=page_content,
        metadata={
            "page_id": page_data['page_id'],
            "page_name": page_data['page_name'],
            "url": page_data['url'],
            "description": page_data['description']
        }
    )

documents = {}
for page_id, page_data in pages_metadata.items():
    documents[page_id] = create_document_from_page(page_data)

# Initialize LLMs (using gpt-4o-mini for structured outputs)
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
llm_creative = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.7)

# Initialize embeddings and vector store
embeddings = OpenAIEmbeddings()
all_docs = list(documents.values())
vectorstore = Chroma.from_documents(
    documents=all_docs,
    embedding=embeddings,
    collection_name="techstore_pages"
)

# Conversation memory (using new LangChain API)
chat_history = InMemoryChatMessageHistory()

# Web search tool - using direct API instead of deprecated tool
try:
    from tavily import TavilyClient
    tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
except ImportError:
    tavily_client = None
    print("Warning: Tavily not installed. Web search will be disabled.")

# ==================== GRAPH STATE ====================

class GraphState(TypedDict):
    question: str
    generation: str
    documents: List[Document]
    chat_history: str
    current_page: str
    retry_count: int

# ==================== ROUTING MODELS ====================

class RouteToPage(BaseModel):
    page: Literal["home", "products", "pricing", "support", "about", "web_search_tech", "web_search_general", "chitchat"] = Field(
        description="""Route to:
        - home: General questions about TechStore, what we do, features
        - products: Questions about smartphones, laptops, tablets, accessories, what we sell, prices of specific items
        - pricing: Payment methods, financing, discounts, installments, how to pay
        - support: Help, returns, refunds, warranty, technical issues, contact info
        - about: Company history, locations, stores, mission, who we are
        - web_search_tech: Technology questions about products NOT in our catalog (e.g., "MacBook Pro 14 inch", "iPhone 16", "ASUS ROG laptop")
        - web_search_general: Non-technology questions completely unrelated to our shop (e.g., "Who is Einstein?", "What's the weather?", "History of Rome")
        - chitchat: Greetings, thanks, casual conversation
        """
    )

class RouteAnswerToPage(BaseModel):
    needs_different_page: Literal["yes", "no"] = Field(
        description="yes if answer is incomplete and might be better answered by different page, no if sufficient"
    )
    suggested_page: Literal["home", "products", "pricing", "support", "about"] = Field(
        description="Which page might have better information"
    )

class AnswerQuality(BaseModel):
    binary_score: Literal["yes", "no"] = Field(
        description="yes if answer directly addresses the question, no otherwise"
    )

# ==================== ROUTER CHAINS ====================

route_to_page_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert at routing customer questions for TechStore.

TechStore ONLY sells these specific products:
- Smartphones: iPhone 15 Pro, Samsung Galaxy S24, Google Pixel 8, OnePlus 12
- Laptops: MacBook Pro 16", MacBook Air 13", Dell XPS 15, Dell XPS 13, ThinkPad X1 Carbon, ThinkPad T14, HP Spectre x360, HP Envy 15, ASUS ZenBook 14, Microsoft Surface Laptop 5
- Tablets: iPad Pro 12.9", Samsung Galaxy Tab S9, Microsoft Surface Pro
- Accessories: AirPods Pro, Magic Keyboard, Wireless Mouse, USB-C Hub

Route based on question topic:
- home: General TechStore info, features, what we offer
- products: Questions about items WE ACTUALLY SELL (see list above)
- pricing: Payment, financing, discounts, installments
- support: Help, returns, warranty, contact
- about: Company history, locations, mission
- web_search_tech: Technology products NOT in our catalog (e.g., "Apple Watch", "iPhone 16", "MacBook Pro 14 inch", "Gaming laptop", "PlayStation", "Nintendo Switch", "Camera", "Headphones not AirPods")
- web_search_general: NON-technology questions (e.g., "Who is Einstein?", "Weather", "History", "Sports", "Politics", "Recipes", "Travel")
- chitchat: Greetings, thanks, casual chat

CRITICAL: If they ask about a tech product NOT on our list above, route to web_search_tech!
"""),
    ("human", "Chat history: {chat_history}\n\nQuestion: {question}")
])

page_router = route_to_page_prompt | llm.with_structured_output(RouteToPage)

answer_to_page_prompt = ChatPromptTemplate.from_messages([
    ("system", """Check if the answer is incomplete and would be better with info from a different page.

Return 'yes' if:
- Answer is vague or missing key details
- Question seems to ask about multiple topics
- Current page doesn't fully answer the question

Suggest which page might help.
"""),
    ("human", "Question: {question}\n\nCurrent page: {current_page}\n\nAnswer: {generation}")
])

answer_page_router = answer_to_page_prompt | llm.with_structured_output(RouteAnswerToPage)

answer_quality_prompt = ChatPromptTemplate.from_messages([
    ("system", """Check if answer addresses the question.

IMPORTANT: DO NOT consider chat history. Only compare question and answer.

Return 'yes' if answer:
- Directly addresses the question
- Provides the requested information

Return 'no' if:
- Answer is off-topic
- Missing critical information
"""),
    ("human", "Question: {question}\n\nAnswer: {generation}")
])

quality_checker = answer_quality_prompt | llm.with_structured_output(AnswerQuality)

# ==================== GENERATION CHAINS ====================

page_answer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are TechStore's helpful assistant.

Answer the customer's question using ONLY the page information provided.

Be:
- Friendly and professional
- Specific (include prices, details when available)
- Concise but complete

If info is not in the page data, say so politely.
"""),
    ("human", "Chat history: {chat_history}\n\nPage information:\n{documents}\n\nQuestion: {question}")
])

page_answer_chain = page_answer_prompt | llm | StrOutputParser()

web_answer_prompt = ChatPromptTemplate.from_messages([
    ("system", "Answer the question using web search results."),
    ("human", "Chat history: {chat_history}\n\nSearch results:\n{documents}\n\nQuestion: {question}")
])

web_answer_chain = web_answer_prompt | llm | StrOutputParser()

chitchat_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are TechStore's friendly assistant.

Respond warmly to greetings and casual conversation.
Introduce yourself as TechStore's AI assistant if asked.
"""),
    ("human", "Chat history: {chat_history}\n\nMessage: {question}")
])

chitchat_chain = chitchat_prompt | llm_creative | StrOutputParser()

# ==================== NODE FUNCTIONS ====================

def retrieve_page(state):
    # Try to get current_page from state, or determine from question routing
    page_id = state.get('current_page')
    retry_count = state.get("retry_count", 0)

    # If not in state, route the question to get the page
    if not page_id:
        # Route question to determine page
        route_result = page_router.invoke({
            "question": state["question"],
            "chat_history": state.get("chat_history", "")
        })
        page_id = route_result.page

        # Skip if it's not a page route
        if page_id in ['web_search', 'chitchat']:
            page_id = 'home'  # Default fallback
    else:
        # This is a retry - increment retry_count
        retry_count = retry_count + 1
        print(f"  Retry #{retry_count} - retrieving page: {page_id}")

    doc = documents.get(page_id)
    return {
        "documents": [doc] if doc else [],
        "question": state["question"],
        "chat_history": state.get("chat_history", ""),
        "current_page": page_id,
        "retry_count": retry_count
    }

def generate_from_page(state):
    documents = state["documents"]
    question = state["question"]
    chat_history = state.get("chat_history", "")
    current_page = state["current_page"]

    docs_text = "\n\n".join([doc.page_content for doc in documents]) if documents else "No information available."

    generation = page_answer_chain.invoke({
        "question": question,
        "documents": docs_text,
        "chat_history": chat_history
    })

    # Add page link to the answer
    page_info = pages_metadata.get(current_page, {})
    page_name = page_info.get('page_name', current_page.title())
    page_url = page_info.get('url', f'/{current_page}')

    # Append link to answer
    generation += f"\n\n📄 **[See more details on our {page_name} page]({page_url})**"

    return {
        "generation": generation,
        "question": question,
        "documents": documents,
        "chat_history": chat_history,
        "current_page": current_page,
        "retry_count": state.get("retry_count", 0)
    }

def web_search(state):
    question = state["question"]

    # Use Tavily API directly
    if tavily_client:
        try:
            response = tavily_client.search(query=question, max_results=3)
            results = [{"url": r.get("url", ""), "content": r.get("content", "")} for r in response.get("results", [])]
        except Exception as e:
            print(f"Web search error: {e}")
            results = [{"url": "", "content": "Web search temporarily unavailable."}]
    else:
        results = [{"url": "", "content": "Web search not configured."}]

    return {
        "documents": results,
        "question": question,
        "chat_history": state.get("chat_history", ""),
        "retry_count": state.get("retry_count", 0)
    }

def generate_from_web_tech(state):
    """Technology questions outside our catalog - provide web search link"""
    question = state["question"]

    # Create Google search link
    search_query = question.replace(" ", "+")
    google_link = f"https://www.google.com/search?q={search_query}"

    generation = f"""I don't have that specific product in our current TechStore catalog, but I can help you search for it!

🔍 **[Search for "{question}" on Google]({google_link})**

Or check our available products on our **[Products page](/products)** to see what we currently have in stock!"""

    return {
        "generation": generation,
        "question": question,
        "documents": [],
        "chat_history": state.get("chat_history", ""),
        "retry_count": state.get("retry_count", 0)
    }

def generate_from_web_general(state):
    """General non-tech questions - polite refusal"""
    question = state["question"]

    generation = """I'm TechStore's assistant, and I'm here to help with questions about our products, pricing, support, and services.

For questions outside of technology shopping, I'd recommend:
- 🔍 Searching on Google
- 🤖 Using a general AI assistant

Is there anything about TechStore's products or services I can help you with?"""

    return {
        "generation": generation,
        "question": question,
        "documents": [],
        "chat_history": state.get("chat_history", ""),
        "retry_count": state.get("retry_count", 0)
    }

def chitchat(state):
    question = state["question"]
    chat_history = state.get("chat_history", "")

    generation = chitchat_chain.invoke({
        "question": question,
        "chat_history": chat_history
    })

    return {
        "generation": generation,
        "question": question,
        "chat_history": chat_history,
        "retry_count": state.get("retry_count", 0)
    }

# ==================== EDGE FUNCTIONS ====================

def route_question(state):
    question = state["question"]
    chat_history = state.get("chat_history", "")

    route = page_router.invoke({
        "question": question,
        "chat_history": chat_history
    })

    # Return the route name directly - LangGraph will handle it
    return route.page

def check_need_different_page(state):
    retry_count = state.get("retry_count", 0)

    # Only allow ONE retry maximum to prevent loops
    if retry_count >= 1:
        print(f"  Max retries reached ({retry_count}), ending")
        return "end"

    question = state["question"]
    generation = state["generation"]
    current_page = state["current_page"]

    result = answer_page_router.invoke({
        "question": question,
        "generation": generation,
        "current_page": current_page
    })

    if result.needs_different_page == "yes":
        print(f"  Suggesting different page: {result.suggested_page}")
        # Don't modify state directly - return new state values
        return "retrieve_different"
    else:
        print("  Answer is sufficient")
        return "end"

def check_quality(state):
    question = state["question"]
    generation = state["generation"]

    result = quality_checker.invoke({
        "question": question,
        "generation": generation
    })

    return "end"

# ==================== BUILD GRAPH ====================

workflow = StateGraph(GraphState)

workflow.add_node("retrieve_page", retrieve_page)
workflow.add_node("generate_from_page", generate_from_page)
workflow.add_node("web_search", web_search)
workflow.add_node("generate_from_web_tech", generate_from_web_tech)
workflow.add_node("generate_from_web_general", generate_from_web_general)
workflow.add_node("chitchat", chitchat)

workflow.set_conditional_entry_point(
    route_question,
    {
        "home": "retrieve_page",
        "products": "retrieve_page",
        "pricing": "retrieve_page",
        "support": "retrieve_page",
        "about": "retrieve_page",
        "web_search_tech": "generate_from_web_tech",
        "web_search_general": "generate_from_web_general",
        "chitchat": "chitchat"
    }
)

workflow.add_edge("retrieve_page", "generate_from_page")
workflow.add_conditional_edges(
    "generate_from_page",
    check_need_different_page,
    {
        "retrieve_different": "retrieve_page",
        "end": END
    }
)

# Web search tech and general routes go directly to END
workflow.add_edge("generate_from_web_tech", END)
workflow.add_edge("generate_from_web_general", END)

# Chitchat route
workflow.add_edge("chitchat", END)

chatbot_graph = workflow.compile()

# ==================== HELPER FUNCTIONS ====================

def get_chat_history_string():
    messages = chat_history.messages

    if not messages:
        return "No previous conversation."

    recent = messages[-6:]
    formatted = []
    for msg in recent:
        if isinstance(msg, HumanMessage):
            formatted.append(f"Customer: {msg.content}")
        elif isinstance(msg, AIMessage):
            formatted.append(f"Assistant: {msg.content}")

    return "\n".join(formatted)

def chat_with_bot(question: str) -> str:
    chat_history_str = get_chat_history_string()

    inputs = {
        "question": question,
        "chat_history": chat_history_str,
        "retry_count": 0
    }

    result = chatbot_graph.invoke(inputs)
    answer = result.get("generation", "Sorry, I couldn't process your question.")

    # Save to memory (new API)
    chat_history.add_message(HumanMessage(content=question))
    chat_history.add_message(AIMessage(content=answer))

    return answer

# ==================== FLASK ROUTES ====================

@app.route('/')
def home():
    return render_template('home.html', page_data=pages_metadata['home'])

@app.route('/products')
def products():
    return render_template('products.html', page_data=pages_metadata['products'])

@app.route('/pricing')
def pricing():
    return render_template('pricing.html', page_data=pages_metadata['pricing'])

@app.route('/support')
def support():
    return render_template('support.html', page_data=pages_metadata['support'])

@app.route('/about')
def about():
    return render_template('about.html', page_data=pages_metadata['about'])

@app.route('/api/chat', methods=['POST'])
def chat_api():
    data = request.get_json()
    question = data.get('message', '')

    if not question:
        return jsonify({'error': 'No message provided'}), 400

    try:
        answer = chat_with_bot(question)
        return jsonify({'response': answer})
    except Exception as e:
        import traceback
        print("=" * 60)
        print("ERROR IN CHATBOT:")
        print(traceback.format_exc())
        print("=" * 60)
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
