# LLM-005 - Q4 vs Q8 in Practice

Crawl phase, session 5 of LLM Mania.

## Summary
Same model (Qwen3.5-9B), same publisher (lmstudio-community), two quantization levels: Q4_K_M (5.63 GB) and Q8_0 (9.53 GB). Both ran the same prompts on Freya to see what the extra 3.9 GB buys in speed and quality.

## Topics covered
- Predicting speed from file size: tok/s ~ 200 / file size in GB on Freya (memory-bandwidth bound)
- Real bits per weight: Q8_0 is about 8.5 bits and Q4_K_M about 4.9, because each small group of weights stores its own scale, and sensitive parts get extra bits
- Thinking runaways: a model that thinks until the context is full never answers, and scores zero
- One run per prompt is a lean, not proof

## Files
| File | What it is | Concept it proves |
|---|---|---|
| README.md | This file: summary, results, takeaways, glossary | Ties the folder together |
| results.csv | Every run: quant, power, tok/s, tokens, time, result | Speed vs size, quality vs size |

## How to run
1. LM Studio, Vulkan llama.cpp runtime, context 8192, GPU offload max (32 layers).
2. Load Qwen3.5-9B Q4_K_M, start a new chat, paste a prompt. Record tok/s, tokens and the answer.
3. Eject, load Q8_0 with the same settings, start a new chat, paste the same prompt.
4. Keep the same power source and power mode for every run.

Prompt 1 (trucks):

    A warehouse has 3 loading docks. Dock A unloads a truck in 40 minutes, Dock B in 60 minutes, and Dock C in 120 minutes. All three start at 8:00 AM and work nonstop. How many trucks in total are fully unloaded by 2:00 PM? Answer in 3 sentences or less.

Prompt 2 (three-part):

    Answer all three. Give only the final answers, numbered 1 to 3.
    1. What is 4,837 x 2,916?
    2. How many times does the letter r appear in "refrigerator repair contractor"?
    3. Table A has ids 1, 2, 3. Table B has ids 2 and NULL. What does this return in standard SQL? SELECT COUNT(*) FROM A WHERE id NOT IN (SELECT id FROM B);

Answer key (checked in Python): 18 trucks; 14,104,692; 8; 0.

## Results on Freya
Battery power, Windows Balanced mode, Vulkan llama.cpp runtime, 8192 context.

| Quant | File | Prompt | tok/s | Tokens | Time | Result |
|---|---|---|---|---|---|---|
| Q8_0 | 9.53 GB | Trucks | 22.77 | 767 | 31 s thinking | Correct (18) |
| Q4_K_M | 5.63 GB | Trucks | 35.01 | 2,091 | 57 s thinking | Correct (18) |
| Q4_K_M | 5.63 GB | Three-part | 35.30 | 2,652 | 74 s thinking | 3/3 correct |
| Q8_0 | 9.53 GB | Three-part | 22.72 | 8,074 | 355 s | No answer: hit the context limit |

Predicted vs measured:
- Q8_0: rule says 200 / 9.53 = 21.0 tok/s. Measured about 22.7.
- Q4_K_M: rule says 200 / 5.63 = 35.5 tok/s. Measured about 35.2.
- The Q8_0 file is 1.69x bigger, but Q4_K_M was only 1.54x faster.

## Key takeaways
1. On Freya, Q4_K_M ran about 1.5x faster than Q8_0 and got every answer right. No quality gain from Q8_0 was visible.
2. Speed tracks file size, but not perfectly. Likely some work per token is the same for both, and Q4_K_M takes more work to unpack (not confirmed).
3. Spend memory on more parameters or more context before spending it on Q8_0.
4. Thinking runaways are real: Q8_0 re-checked itself until it ran out of context. Taming thinking is LLM-008.
5. One run per prompt is a lean, not proof. The model rolls dice on each word (LLM-007).

## Glossary
| Term | Plain English |
|---|---|
| Scale | Extra number stored with each small group of weights; it rehydrates the shrunken values into real ones |
| mmproj | Add-on file that lets a model read images; text chat does not need it |
| Context limit stop | The chat filled the context window, so the run stopped before an answer |
| Thinking runaway | A reasoning model re-checks itself in circles and never answers |

## Next up
LLM-006 - Context windows: what the model can "remember" in a chat.
