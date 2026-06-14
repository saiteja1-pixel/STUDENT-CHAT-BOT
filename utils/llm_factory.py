import streamlit as st
import google.generativeai as genai
from openai import OpenAI
from langchain_core.embeddings import Embeddings
import time

# Central LLM Wrapper
def get_llm_response(prompt: str, system_instruction: str = None, json_mode: bool = False) -> str:
    """
    Sends a query to the selected LLM provider (Gemini or OpenAI) with keys retrieved from st.session_state.
    """
    provider = st.session_state.get("api_provider", "gemini")
    
    if provider == "gemini":
        api_key = st.session_state.get("gemini_api_key", "").strip()
        if not api_key:
            raise ValueError("Please provide a Google Gemini API Key in the sidebar.")
        
        genai.configure(api_key=api_key)
        
        # Determine model
        model_name = "gemini-2.5-flash"
        
        # Set config, including JSON mode if requested
        generation_config = {}
        if json_mode:
            generation_config["response_mime_type"] = "application/json"
            
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction,
            generation_config=generation_config
        )
        
        response = model.generate_content(prompt)
        return response.text
        
    elif provider == "openai":
        api_key = st.session_state.get("openai_api_key", "").strip()
        if not api_key:
            raise ValueError("Please provide an OpenAI API Key in the sidebar.")
            
        client = OpenAI(api_key=api_key)
        
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        response_format = {"type": "text"}
        if json_mode:
            response_format = {"type": "json_object"}
            
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            response_format=response_format,
            temperature=0.7
        )
        return completion.choices[0].message.content
    else:
        raise ValueError(f"Unknown API provider: {provider}")


# Custom Embeddings Wrappers for LangChain Integration
class GeminiEmbeddings(Embeddings):
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    def embed_documents(self, texts):
        genai.configure(api_key=self.api_key)
        # Use text-embedding-004 as it is standard and high quality
        embeddings = []
        # Batch to prevent rate limits
        for text in texts:
            try:
                res = genai.embed_content(
                    model="models/text-embedding-004",
                    content=text,
                    task_type="retrieval_document"
                )
                embeddings.append(res['embedding'])
            except Exception as e:
                # Fallback to models/embedding-001 if newer model isn't supported
                res = genai.embed_content(
                    model="models/embedding-001",
                    content=text,
                    task_type="retrieval_document"
                )
                embeddings.append(res['embedding'])
            time.sleep(0.05) # Tiny sleep to respect rate limits
        return embeddings
        
    def embed_query(self, text):
        genai.configure(api_key=self.api_key)
        try:
            res = genai.embed_content(
                model="models/text-embedding-004",
                content=text,
                task_type="retrieval_query"
            )
            return res['embedding']
        except Exception:
            res = genai.embed_content(
                model="models/embedding-001",
                content=text,
                task_type="retrieval_query"
            )
            return res['embedding']


class OpenAIEmbeddingsWrapper(Embeddings):
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    def embed_documents(self, texts):
        client = OpenAI(api_key=self.api_key)
        res = client.embeddings.create(
            model="text-embedding-3-small",
            input=texts
        )
        return [data.embedding for data in res.data]
        
    def embed_query(self, text):
        client = OpenAI(api_key=self.api_key)
        res = client.embeddings.create(
            model="text-embedding-3-small",
            input=[text]
        )
        return res.data[0].embedding


class LocalSentenceTransformerEmbeddings(Embeddings):
    def __init__(self):
        # Dynamically load to keep start times low if local isn't used
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer("all-MiniLM-L6-v2")
        
    def embed_documents(self, texts):
        return self.model.encode(texts, convert_to_list=True)
        
    def embed_query(self, text):
        return self.model.encode([text], convert_to_list=True)[0]


def get_embeddings_model(embedding_type: str = "api"):
    """
    Returns an instance of an Embeddings class based on selection.
    """
    if embedding_type == "api":
        provider = st.session_state.get("api_provider", "gemini")
        if provider == "gemini":
            api_key = st.session_state.get("gemini_api_key", "").strip()
            if not api_key:
                raise ValueError("Gemini API key is required for API embeddings.")
            return GeminiEmbeddings(api_key)
        elif provider == "openai":
            api_key = st.session_state.get("openai_api_key", "").strip()
            if not api_key:
                raise ValueError("OpenAI API key is required for API embeddings.")
            return OpenAIEmbeddingsWrapper(api_key)
    elif embedding_type == "local":
        return LocalSentenceTransformerEmbeddings()
    else:
        raise ValueError(f"Unknown embedding type: {embedding_type}")
