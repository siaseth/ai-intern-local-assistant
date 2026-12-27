MODEL = "qwen2.5:1.5b"
EMBED_MODEL = "nomic-embed-text"
METHOD = "bm25"
CHUNK_WORDS = 220
OVERLAP = 40
TOP_K = 4
RUNS = {"before": {"METHOD": "bm25"}, "after": {"METHOD": "hybrid"}}
