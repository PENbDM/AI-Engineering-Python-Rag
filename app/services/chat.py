from app.repositories.chunks import search_chunks
from app.ai.embedding import embed, EmbeddingTaskType
from app.ai.prompts import SYSTEM_PROMPT
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from sqlalchemy.orm import Session


# Generate an answer using retrieved context
def answer(db: Session, question: str, llm: ChatGoogleGenerativeAI):
    context = get_context(db, question)

    # Create a reusable prompt template
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "Context: {context}\nQuestion: {question}")
    ])

    # Connect the prompt template to the LLM
    chain = prompt | llm

    return chain.invoke({
        "context": context,
        "question": question
    }).text


def get_context(db: Session, question: str):
    vector = embed(
        [question],
        EmbeddingTaskType.RETRIEVAL_QUERY
    )[0]

    chunks = search_chunks(db, vector)

    return [
        {"id": id, "content": content}
        for id, content, _ in chunks
    ]