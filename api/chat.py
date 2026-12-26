from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.rag.rag_chatbot import GroceryRAGChatbot


router = APIRouter()

# Initialize chatbot once when the API module loads
chatbot = GroceryRAGChatbot()


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
async def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        result = chatbot.chat(request.message)

        return {
            "query": result["query"],
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as error:

        print(f"RAG Chatbot Error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your message."
        )