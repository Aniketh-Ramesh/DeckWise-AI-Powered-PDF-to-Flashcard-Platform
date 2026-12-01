def create_chunks(pages, max_chars=12000):

    chunks = []
    current_chunk = []
    current_length = 0

    for page in pages:

        page_number = page["page"]
        text = page["text"].strip()

        if not text:
            continue

        for start in range(0, len(text), max_chars):

            segment = text[start:start + max_chars]

            if current_length + len(segment) > max_chars:
                chunks.append(current_chunk)
                current_chunk = []
                current_length = 0

            current_chunk.append({
                "page": page_number,
                "text": segment
            })

            current_length += len(segment)

    if current_chunk:
        chunks.append(current_chunk)

    return chunks