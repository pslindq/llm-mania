# LLM-006 - Crawl - Context Windows

**Goal:** make a model forget something on purpose, and know exactly why it did.

## The lesson

A model has no memory between messages. Each time you send one, the app hands
the model the whole chat again. The context window is how many tokens of that
chat fit. Your messages, the replies, the current thinking and the answer being
written all share the space.

When the chat outgrows the window, something has to go. With a rolling window,
the oldest text drops out and the chat keeps going, with no warning from the
model.

## Files in this folder

| File | What it does | Concept it proves |
|------|--------------|-------------------|
| [filler.py](filler.py) | Prints a batch of boring log text (roughly 2,300 to 2,500 tokens, estimated) | Two batches overflow a 4,096-token window and push out older messages |
| [results.csv](results.csv) | Window size, memory and answer for each test | Forgetting depends on the window, and a bigger window costs memory |

## How to run it

1. In LM Studio, load a model with Context Length 4096 and Context Overflow set
   to Rolling Window.
2. Tell it a secret codeword, then ask for it back. It should know it.
3. Copy each filler batch, then paste and send it in the same chat:

        python filler.py 1 | Set-Clipboard
        python filler.py 2 | Set-Clipboard

4. Ask for the codeword again.
5. Reload the model with Context Length 32768 and ask once more in the same chat.

## Results on Freya

Qwen3.5-9B Q4_K_M, LM Studio, Vulkan, Radeon 8060S. One run each.

| Window | When | Codeword recalled? | GPU memory |
|--------|------|--------------------|------------|
| 4,096 | Before filler | Yes | 7.5 GB |
| 4,096 | After filler | No: it said there was no secret codeword | 7.5 GB |
| 32,768 | Same chat, reloaded | Yes | 8.3 GB |

## Key takeaways

- The app keeps the chat. The model does not. A freshly loaded model still knew
  the codeword because the app sent the whole chat again.
- The model cannot tell "you never told me" from "it fell out of my window."
- On this model, 8x the window cost about 0.8 GB, or roughly 0.03 GB per extra
  1,000 tokens. Other models will differ.
- If a long chat drifts, repeat the key facts, or reload with a bigger window.

## Glossary

- **Context window:** how many tokens the model can see at once.
- **Context overflow policy:** the setting for what happens when the chat no
  longer fits.
- **Rolling window:** the policy that drops the oldest text first.
- **KV cache:** saved notes on every token in the window. It is why a bigger
  window uses more memory.

## Next up

LLM-007: sampling settings (temperature and top-p).
