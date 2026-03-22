from langchain.text_splitter import RecursiveCharacterTextSplitter

def chunk_text(text: str, max_chars: int = 1000, overlap_chars: int = 200) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=max_chars,
        chunk_overlap=overlap_chars,
        separators=["\n\n", "\n", ".", "!", "?", " ", ""]
    )
    return splitter.split_text(text)
