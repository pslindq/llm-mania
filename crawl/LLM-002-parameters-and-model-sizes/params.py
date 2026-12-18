r"""
LLM-002: Parameters and model sizes
Counts every parameter in two real Qwen2.5 models using only their published
architecture settings (from each model's config.json on Hugging Face).
No downloads, no GPU, no extra packages. Pure Python.

Run:  python D:\llm-mania\repo\crawl\LLM-002-parameters-and-model-sizes\params.py
"""

# Architecture settings copied from each model's config.json on Hugging Face.
MODELS = {
    "Qwen2.5-0.5B": {
        "vocab_size": 151936,          # rows in the embedding table
        "hidden_size": 896,            # length of the number-list each token becomes
        "intermediate_size": 4864,     # width of the feed-forward (MLP) block
        "num_hidden_layers": 24,       # how many stacked layers
        "num_attention_heads": 14,
        "num_key_value_heads": 2,
        "tie_word_embeddings": True,   # input and output tables share one copy
    },
    "Qwen2.5-7B": {
        "vocab_size": 152064,
        "hidden_size": 3584,
        "intermediate_size": 18944,
        "num_hidden_layers": 28,
        "num_attention_heads": 28,
        "num_key_value_heads": 4,
        "tie_word_embeddings": False,  # separate input and output tables
    },
}

BYTES_PER_PARAM = {"FP32": 4, "FP16": 2}


def count_params(c):
    """Return a dict of parameter counts by component for a Qwen2-style model."""
    h = c["hidden_size"]
    inter = c["intermediate_size"]
    head_dim = h // c["num_attention_heads"]
    kv_dim = c["num_key_value_heads"] * head_dim

    # 1. Embedding table: one row of h numbers for every token in the vocabulary.
    embed = c["vocab_size"] * h

    # 2. Attention (per layer): projections that let each token look at the others.
    #    q, k, v have weights + biases; o has weights only.
    attn = (h * h + h) + (h * kv_dim + kv_dim) * 2 + (h * h)

    # 3. Feed-forward / MLP (per layer): gate, up, and down projections.
    mlp = (h * inter) * 2 + (inter * h)

    # 4. Norms (per layer): two small scaling vectors.
    norms = 2 * h

    layers = c["num_hidden_layers"]
    final_norm = h

    # 5. Output head: turns the final number-list back into a score per token.
    head = 0 if c["tie_word_embeddings"] else c["vocab_size"] * h

    return {
        "Embedding table": embed,
        "Attention (all layers)": attn * layers,
        "Feed-forward (all layers)": mlp * layers,
        "Norms": norms * layers + final_norm,
        "Output head": head,
    }


def main():
    for name, cfg in MODELS.items():
        parts = count_params(cfg)
        total = sum(parts.values())

        print("=" * 60)
        print(f"{name}   ({cfg['num_hidden_layers']} layers, hidden size {cfg['hidden_size']})")
        print("=" * 60)
        for part, n in parts.items():
            pct = 100 * n / total
            note = "  (shared with embedding)" if part == "Output head" and n == 0 else ""
            print(f"  {part:<28}{n:>15,}  {pct:5.1f}%{note}")
        print(f"  {'TOTAL':<28}{total:>15,}")
        print(f"  = {total / 1e9:.2f} billion parameters")
        print()
        print("  Estimated file size:")
        for fmt, b in BYTES_PER_PARAM.items():
            size = total * b
            print(f"    {fmt}: {size / 1e9:6.2f} GB  ({size / 2**30:6.2f} GiB as Windows shows it)")
        print()


if __name__ == "__main__":
    main()
