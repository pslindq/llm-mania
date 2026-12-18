# LLM-002: Parameters and Model Sizes

**Phase:** Crawl | **Date:** 2026-12-17 | **Rig:** Freya (AMD Ryzen AI Max+ 392, 48 GB GPU memory)

## Lesson summary

A model name like "7B" or "30B" is a count of **parameters**: the numbers a model
tunes during training. Every parameter is stored on disk and loaded into memory, so
the parameter count directly sets how big the file is and whether it fits on a GPU.
This lesson counts every parameter in two real Qwen2.5 models from their published
blueprints (config.json) and shows where those billions actually live.

## Topics covered

- What a parameter (weight) is, and what training does to it
- What "7B" / "30B" means, and why names are rounded (Qwen2.5-7B is really 7.62B)
- Floating point formats: FP32 (4 bytes), FP16 / BF16 (2 bytes)
- File size math: parameters x bytes per parameter
- GB (1000^3, drive makers) vs GiB (1024^3, Windows)
- The parts of a transformer: embedding, layers, attention, feed-forward (MLP), norms, output head
- Tied embeddings: small models reuse the input table as the output head to save space

## Files in this folder

| File | What it does | Concept it proves |
|------|--------------|-------------------|
| `params.py` | Counts parameters component by component for Qwen2.5-0.5B and Qwen2.5-7B, then estimates FP32 and FP16 file sizes | Where parameters live; size = params x bytes per param; real counts vs rounded names |
| `README.md` | This file | Ties the lesson together |

## How to run

From a PowerShell window with the Crawl environment active (type `llm`):

    python D:\llm-mania\repo\crawl\LLM-002-parameters-and-model-sizes\params.py

Pure Python. No downloads, no GPU, no extra packages.

## Results from Freya

| Model | Total parameters | Biggest component | FP16 file size |
|-------|------------------|-------------------|----------------|
| Qwen2.5-0.5B | 494,032,768 (0.49B) | Feed-forward 63.5%, embedding 27.6% | 0.99 GB |
| Qwen2.5-7B | 7,615,616,512 (7.62B) | Feed-forward 74.9% | 15.23 GB |

Both totals match Qwen's published parameter counts exactly.

## Key takeaways

1. **"7B" = 7 billion knobs.** Names round, so always check the real count when memory is tight.
2. **File size = parameters x bytes per parameter.** 7B at FP16 = ~14 GB. 30B at FP16 = ~60 GB, too big for 48 GB.
3. **Feed-forward holds most of the parameters** (75% of the 7B) and is thought to store most of the model's knowledge.
4. **Attention is how context gets used:** each token looks at the others ("bank" sees "river").
5. **Small models pay a big vocabulary tax.** The ~152K-token embedding table is 28% of the 0.5B model.
6. **The fix for "too big" is fewer bytes per parameter:** quantization (next lesson).

## Glossary

| Term | Plain English |
|------|---------------|
| Parameter / weight | One number the model tunes during training. Billions of them make up the model |
| Training | Showing the model text and nudging every parameter to make its guesses less wrong |
| Floating point (FP) | How computers store numbers with decimals |
| FP32 / FP16 / BF16 | 32-bit (4 bytes) vs 16-bit (2 bytes) number formats. BF16 is FP16-sized with a different tradeoff |
| Bit / byte | 8 bits = 1 byte |
| GB vs GiB | 1,000,000,000 bytes vs 1,073,741,824 bytes. Windows shows GiB but labels it "GB" |
| Embedding | Lookup table that turns each token ID into a list of numbers |
| Layer | One processing pass over all tokens. Models stack dozens of them |
| Attention | The part of a layer where tokens look at each other to pick up context |
| Feed-forward / MLP | The part of a layer that processes each token alone. Biggest chunk of parameters |
| Perceptron | The original 1950s artificial neuron: multiply inputs by weights, add them up |
| Norm | Small housekeeping step that keeps numbers from blowing up between steps |
| Output head | Turns the final list of numbers into a score for every token in the vocabulary |
| Tied embeddings | Using one table for both the embedding and the output head to save space |

## Next up

**LLM-003: Memory math.** Why running a model needs more memory than the file size,
and how quantization shrinks a model to fit.
