# LLM-003 - Memory Math and Intro to Quantization

**Phase:** Crawl | **Rig:** Freya (AMD Ryzen AI Max+ 392, Radeon 8060S iGPU, 48 GB allocated to the GPU)

## Summary
A model file's size is only part of what it takes to run it. This lesson splits running memory into three buckets, shows how the KV cache grows with chat length, and introduces quantization: storing each weight in fewer bits so bigger models fit (and run faster) at a small cost in quality. One script builds fit tables for four model sizes against a 48 GB GPU budget.

## Topics covered
- Running memory = weights + KV cache + overhead
- KV cache: what it is and why it grows with every token
- Quantization: fewer bits per weight, and the rounding tradeoff
- GGUF files and quant level names (Q8_0, Q6_K, Q4_K_M, Q3_K_M)
- Why a "4-bit" file is bigger than 0.5 bytes per weight
- Fit tables for Qwen2.5 7B / 14B / 32B / 72B

## Files
| File | What it does | Concept it proves |
|------|--------------|-------------------|
| `memmath.py` | Computes weights, KV cache and total running memory for 4 Qwen2.5 sizes x 5 quant levels x 3 chat lengths, and flags each as fits / TIGHT / NO against 48 GB | Running memory is not file size; on long chats the KV cache can outgrow the weights |
| `README.md` | This file | Ties the lesson together |

## How to run
Pure Python, no packages, no downloads. From the repo root:

    python crawl\LLM-003-memory-math-and-quantization\memmath.py

## Results from Freya
Selected rows. Totals include 1 GB of overhead; KV cache at FP16.

    Model  Quant    Weights   @4K          @32K         @128K
    7B     Q4_K_M    4.7 GB    5.9 fits     7.5 fits    13.2 fits
    14B    Q4_K_M    9.0 GB   10.9 fits    16.5 fits    35.8 fits
    32B    Q4_K_M   20.1 GB   22.1 fits    29.7 fits    55.4 NO
    72B    Q4_K_M   44.5 GB   46.9 TIGHT   56.3 NO      88.5 NO
    72B    Q3_K_M   35.4 GB   37.8 fits    47.2 TIGHT   79.4 NO

What stood out:
- **32B at Q4_K_M:** the weights are only 20 GB, but a 128K chat adds 34.4 GB of KV cache, so it doesn't fit.
- **14B at 128K:** the KV cache (25.8 GB) is almost 3x the Q4 weights (9 GB).
- **72B at Q4_K_M** is TIGHT even on a short chat. Dropping to Q3_K_M is the cheapest fix, and big models handle squeezing better than small ones.

## Formulas

    weights (GB)       = parameters x bits per weight / 8 / 1e9
    KV cache per token = 2 (key + value) x layers x kv_heads x head_dim x 2 bytes
    Qwen2.5-7B         = 2 x 28 x 4 x 128 x 2 = 57,344 bytes (about 56 KB per token)

## Key takeaways
1. Running memory = weights + KV cache + overhead. The weights stay the same size; the KV cache grows with every token.
2. On long chats, the KV cache can cost more memory than the model itself.
3. Quantization = fewer bits per weight. The model gets smaller and faster, and a little dumber.
4. Q4_K_M is the default pick. Use Q8_0 if it fits. Avoid Q3 and below on small models.
5. Quant files run bigger than their names suggest (Q4_K_M is about 4.9 bits per weight) because of per-block scales and extra bits for sensitive parts of the model.

## Glossary
| Term | Plain English |
|------|---------------|
| Running memory | Everything a model needs while running: weights + KV cache + overhead |
| KV cache | Saved key and value lists for every token so far, so the chat isn't recomputed for each new token. Grows with chat length |
| Key / value | Per-token lists attention uses: the key is "what I am" for matching, the value is "the info I hand over" |
| Overhead | Scratch memory for math in flight; reused for every token, so it doesn't grow |
| Quantization | Storing each weight in fewer bits (8, 6, 4, 3) instead of 16 |
| GGUF | Single-file model format for llama.cpp-based tools: quantized weights, tokenizer, architecture info and chat template |
| Safetensors | Raw (usually FP16/BF16) model format on Hugging Face, used for training |
| Q4_K_M style names | Q4 = about 4 bits; K = k-quant method; S/M/L = how many sensitive parts get extra bits |
| Legacy quant (_0) | Simple method: every block treated the same. Q8_0 is still popular |
| K-quant (_K) | Newer llama.cpp method: cheaper scales plus extra bits for sensitive parts |
| Effective bits per weight | Total bits in the file divided by the number of weights, scales included |

## Next up
LLM-004: Fresh LM Studio install, first model download, first chat.
