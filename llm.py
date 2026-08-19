from langchain_groq import ChatGroq
from langchain_mistralai import ChatMistralAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()  # CLAUDE CHANGE: Ensure env vars available when module is imported directly

#----------x----------x----------x----------x---------x---------x---------x---------x------------x----------x------x
# Groq — fastest, low-latency: routing/classification/query rewriting
llm_fast = ChatGroq(model="openai/gpt-oss-20b", temperature=0)

# Gemini — large context: RAG/DB analysis, evidence merging
# CLAUDE CHANGE: Try Gemini, fall back to Groq if model/API unavailable (avoids import hang)
try:
    llm_analysis = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
except Exception:
    # CLAUDE CHANGE: Gemini models unavailable for this API key; use Groq as fallback
    llm_analysis = llm_fast

# Mistral — strong reasoning: risk analysis, final report generation
llm_reasoning = ChatMistralAI(model="mistral-large-latest", temperature=0)