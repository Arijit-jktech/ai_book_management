import weaviate

def create_schema():
    client = weaviate.Client("http://weaviate:8080")
    class_name = "BookEmbedding"
    if client.schema.exists(class_name):
        return  # already created
    

    schema = {
        "class": class_name,
        "vectorizer": "none",  # we provide vectors
        "properties": [
            {"name": "book_id", "dataType": ["int"]},
            {"name": "title", "dataType": ["text"]},
            {"name": "genre", "dataType": ["text"]},
            {"name": "avg_rating", "dataType": ["number"]},
            {"name": "review_count", "dataType": ["int"]},
            {"name": "combined_text", "dataType": ["text"]},
        ],
    }

    if not client.schema.contains(schema):
        client.schema.create_class(schema)
