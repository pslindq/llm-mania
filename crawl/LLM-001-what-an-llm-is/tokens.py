from tokenizers import Tokenizer

# Pulls just the tokenizer for Qwen2.5 (a popular open model family), ~7 MB, not the model
tok = Tokenizer.from_pretrained("Qwen/Qwen2.5-0.5B")
print(f"Vocabulary size: {tok.get_vocab_size():,} tokens\n")

samples = [
    "Hello world",
    " Hello world",
    "antidisestablishmentarianism",
    "SELECT * FROM claims WHERE risk_score > 1.5;",
    "The year 1993 cost $12,345.67",
]

def show(text):
    enc = tok.encode(text)
    print(f"{len(enc.ids):>3} tokens | {text!r}")
    print(f"      pieces: {enc.tokens}")
    print(f"      ids:    {enc.ids}\n")

for s in samples:
    show(s)

print("Your turn. Type anything (blank line to quit).")
while (line := input("> ")):
    show(line)
