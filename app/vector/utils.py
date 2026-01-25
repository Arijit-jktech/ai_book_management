def build_combined_text(book, reviews, avg_rating: float | None):
    review_texts = " ".join([r.review_text for r in reviews[:5]])

    text = f"""
        Title: {book.title}
        Author: {book.author}
        Genre: {book.genre}

        Base Summary:
        {book.summary or ""}

        Top Reviews:
        {review_texts}

        Average Rating: {avg_rating or 0}
        """.strip()

    return text
