import os
import pandas as pd
import chromadb
import uuid
from chromadb.utils import embedding_functions


class Portfolio:
    def __init__(self):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        file_path = os.path.join(BASE_DIR, "resource", "portfolio.csv")

        if not os.path.exists(file_path):
            raise FileNotFoundError(f"portfolio.csv not found at: {file_path}")

        self.data = pd.read_csv(file_path)

        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

        self.chroma_client = chromadb.PersistentClient(path="vectorstore")

        self.collection = self.chroma_client.get_or_create_collection(
            name="portfolio",
            embedding_function=self.embedding_function
        )

    def load_portfolio(self):
        if self.collection.count() == 0:
            for _, row in self.data.iterrows():
                self.collection.add(
                    documents=[str(row["Techstack"])],
                    metadatas=[{"links": str(row["Links"])}],
                    ids=[str(uuid.uuid4())]
                )

    def query_links(self, skills):
        # FIX: Guard against empty skills list
        if not skills:
            return []

        results = self.collection.query(
            query_texts=[" ".join(skills)],
            n_results=min(2, self.collection.count())  # Don't request more than available
        )

        if results and results.get("metadatas"):
            return results["metadatas"][0]
        return []
