from __future__ import annotations

"""
Optional integration module.
This file shows how you can move to a more formal LangChain-based setup
while still using a local Hugging Face model and Neo4j vector retrieval.
"""

from config.settings import settings

try:
    from langchain_huggingface import HuggingFacePipeline, HuggingFaceEmbeddings
    from langchain_community.vectorstores import Neo4jVector
    from transformers import pipeline
except Exception:  # pragma: no cover
    HuggingFacePipeline = None
    HuggingFaceEmbeddings = None
    Neo4jVector = None
    pipeline = None


def build_langchain_components():
    if not all([HuggingFacePipeline, HuggingFaceEmbeddings, Neo4jVector, pipeline]):
        raise RuntimeError("LangChain optional dependencies are not installed.")

    llm_pipeline = pipeline(
        task="text2text-generation",
        model=settings.hf_cypher_model,
        max_new_tokens=220,
    )
    llm = HuggingFacePipeline(pipeline=llm_pipeline)
    embeddings = HuggingFaceEmbeddings(model_name=settings.hf_embedding_model)
    vector_store = Neo4jVector.from_existing_index(
        embedding=embeddings,
        url=settings.neo4j_uri,
        username=settings.neo4j_user,
        password=settings.neo4j_password,
        index_name=settings.vector_index_name,
        node_label="Session",
        text_node_property="sessionSummary",
        embedding_node_property="summaryEmbedding",
    )
    return {"llm": llm, "embeddings": embeddings, "vector_store": vector_store}
