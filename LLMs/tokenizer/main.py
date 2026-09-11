import tiktoken

enc = tiktoken.encoding_for_model("gpt-4o")
text = "General Pre-Trained Transformers"
tokens = enc.encode(text)
print("Tokens", tokens)

decoded = enc.decode([20051, 4659, 61607, 3883, 156303])
print("Decoded", decoded)
