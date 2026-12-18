"""
LLM-003: Memory math. Will a model + a chat fit in GPU memory?

Running memory = weights + KV cache + overhead
  weights  = parameters x bits per weight / 8
  KV cache = 2 (key + value) x layers x kv_heads x head_dim x bytes x tokens
  overhead = scratch space for the math in flight (ballpark, 1 GB here)

Model shapes are copied from each model's public config.json.
"kv_heads" is lower than the attention head count on these models:
several attention heads share one key/value set, which shrinks the KV cache.

Pure Python, no packages, no downloads.
"""

GPU_BUDGET_GB = 48.0   # Freya: 48 GB allocated to the GPU in AMD Adrenalin
OVERHEAD_GB = 1.0      # ballpark scratch space
KV_BYTES = 2           # KV cache stored at FP16 (2 bytes per number)

# Approximate effective bits per weight for common GGUF quant levels.
# More than the name because of per-block scales and K-quants giving
# some sensitive tensors extra bits.
QUANTS = [
    ("FP16",   16.0),
    ("Q8_0",    8.5),
    ("Q6_K",    6.6),
    ("Q4_K_M",  4.9),
    ("Q3_K_M",  3.9),
]

# name, parameters, layers, kv_heads, head_dim
MODELS = [
    ("Qwen2.5-7B",   7.62e9, 28, 4, 128),
    ("Qwen2.5-14B", 14.77e9, 48, 8, 128),
    ("Qwen2.5-32B", 32.76e9, 64, 8, 128),
    ("Qwen2.5-72B", 72.71e9, 80, 8, 128),
]

CONTEXTS = [4096, 32768, 131072]   # tokens: 4K, 32K, 128K


def weights_gb(params, bits):
    return params * bits / 8 / 1e9


def kv_bytes_per_token(layers, kv_heads, head_dim):
    return 2 * layers * kv_heads * head_dim * KV_BYTES


def kv_gb(layers, kv_heads, head_dim, tokens):
    return kv_bytes_per_token(layers, kv_heads, head_dim) * tokens / 1e9


def verdict(total):
    if total <= GPU_BUDGET_GB * 0.9:
        return "fits"
    if total <= GPU_BUDGET_GB:
        return "TIGHT"
    return "NO"


def ctx_label(tokens):
    return str(tokens // 1024) + "K"


def main():
    print("GPU budget: %.0f GB | overhead: %.1f GB | KV cache at FP16" % (GPU_BUDGET_GB, OVERHEAD_GB))
    print("fits = under 90% of budget, TIGHT = 90-100%, NO = over")
    for name, params, layers, kv_heads, head_dim in MODELS:
        per_tok = kv_bytes_per_token(layers, kv_heads, head_dim)
        print()
        print("=" * 72)
        print("%s  (%.2fB params, %d layers, KV cache %d KB per token)"
              % (name, params / 1e9, layers, per_tok // 1024))
        print("=" * 72)
        kv_line = "  ".join("%s=%.1f GB" % (ctx_label(c), kv_gb(layers, kv_heads, head_dim, c))
                            for c in CONTEXTS)
        print("KV cache: " + kv_line)
        print()
        header = "%-8s %9s" % ("Quant", "Weights")
        for c in CONTEXTS:
            header += "   %-14s" % ("total @ " + ctx_label(c))
        print(header)
        for qname, bits in QUANTS:
            w = weights_gb(params, bits)
            row = "%-8s %6.1f GB" % (qname, w)
            for c in CONTEXTS:
                total = w + kv_gb(layers, kv_heads, head_dim, c) + OVERHEAD_GB
                row += "   %5.1f GB %-5s" % (total, verdict(total))
            print(row)


if __name__ == "__main__":
    main()
