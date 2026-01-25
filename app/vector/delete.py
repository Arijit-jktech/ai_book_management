import weaviate
import uuid


WEAVIATE_URL = "http://weaviate:8080"

def book_uuid(book_id: int) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"book-{book_id}"))

def delete_embedding_for_book(book_id: int):
    client = weaviate.Client(WEAVIATE_URL)

    try:
        client.data_object.delete(
            uuid=book_uuid(book_id),
            class_name="BookEmbedding",
        )
    except Exception:
        # Ignore if not found
        pass
