# LLM-004: LM Studio Setup and First Chat

**Phase:** Crawl | **Goal:** run a model on the GPU of an AMD laptop, and prove the GPU is doing the work.

## What this lesson covers

- The three parts of a local setup: app, runtime, model file
- Setting up LM Studio on AMD with the Vulkan runtime (no NVIDIA, no CUDA)
- Proving GPU use with memory numbers instead of trusting a settings page
- Measuring speed plugged in and on battery
- Why memory bandwidth sets the speed limit

## Files in this folder

| File | What it does | Concept it proves |
|------|--------------|-------------------|
| [README.md](README.md) | This lesson | Everything below |
| [speed-log.csv](speed-log.csv) | Raw numbers from both speed runs | Memory bandwidth, not processor power, set the speed |

## The setup

| Part | Used here |
|------|-----------|
| Machine | "Freya": Legion 7 laptop, Ryzen AI Max+ 392, Radeon 8060S, 64 GB shared memory (48 GB for the GPU) |
| App | LM Studio 0.4.32 |
| Runtime | Vulkan llama.cpp 2.89.0 |
| Model | Qwen3.5-9B, Q4_K_M, 5.63 GB |
| Load settings | 8,192-token context, all 32 layers on the GPU |

Think of a game console: the app is the console, the runtime is the chip inside, and the model file is the cartridge.

## How to run it

1. Install LM Studio and point its models folder at a drive with space.
2. Runtime page (Ctrl+Shift+R): set GGUF to **Vulkan llama.cpp**.
3. Hardware page (Ctrl+Shift+H): switch the GPU **on**. LM Studio leaves built-in GPUs off by default under Vulkan.
4. Download Qwen3.5-9B at Q4_K_M.
5. Note Dedicated GPU memory in Task Manager, load the model with every layer on the GPU, then check it again.
6. Run this prompt in a new chat, once plugged in and once on battery:

        In 3 sentences, explain what a KV cache is in a language model,
        like you're talking to a 90s skateboarder.

## Results on Freya

**GPU memory:** 1.1 GB before loading, 7.7 GB after. The 6.6 GB jump is the 5.63 GB file plus about 1 GB for the KV cache and overhead.

| Power | Mode | Speed | Tokens written |
|-------|------|-------|----------------|
| AC | Performance | 35.31 tok/s | 5,708 |
| Battery | Balanced | 34.86 tok/s | 3,200 |

Battery was only about 1% slower. The reason is in the math:

    35.31 tok/s x 5.63 GB = about 199 GB read per second

The chip reads the whole model from memory for every token. This machine's memory tops out at 256 GB/s on paper, so memory is the bottleneck, and it kept up on battery.

**Caution:** this is one short run per power mode, on one model. Long sessions, long documents and battery drain are not tested yet.

## Key takeaways

1. Prove GPU use with the memory jump. Do not trust the settings page alone.
2. Speed estimate for models that read the whole file per token: about 200 divided by the file size in GB. A 17 GB file should run near 12 tok/s here.
3. Reasoning models can burn thousands of tokens on a small question. This one spent about 2 min 40 sec on a three-sentence answer and used about 70% of the chat's room.
4. Always write down the power mode next to a speed number.

## Glossary

| Term | Plain English |
|------|---------------|
| Runtime | The engine that loads the model and does the math |
| Vulkan | A standard way for software to use a GPU of any brand |
| ROCm | AMD's own GPU software, its answer to NVIDIA's CUDA |
| GPU offload | How many of the model's layers run on the GPU |
| tok/s | Tokens per second: how fast the model writes |
| Reasoning model | A model that writes out scratch work before it answers |
| Memory bandwidth | How much data the chip can read from memory each second |

## Next up

LLM-005: the same model at Q4 and Q8, compared for size, speed and quality.
