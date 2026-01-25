from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self):
        # Lightweight, fast model
        self.model = SentenceTransformer("all-MiniLM-L6-v2")  # 384 dim

    def embed_text(self, text: str) -> list[float]:
        vector = self.model.encode(text, normalize_embeddings=True)
        return vector.tolist()
