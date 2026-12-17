# LLM-001 - What an LLM Is (Crawl)

**Date:** 2026-12-16 | **Phase:** Crawl | **Result:** Pass

## Lesson summary
An LLM does one thing: it looks at the text so far and predicts the next token, then appends that token and does it again. Everything else - chat, code, essays - is that loop running hundreds of times. This lesson breaks that idea into two pieces and proves each one with a script:

1. **What the model actually reads** (tokens) - proven by [tokens.py](tokens.py)
2. **How it picks what comes next** (next-token prediction) - proven by [bigram.py](bigram.py)

## Topics covered
- **Next-token prediction:** the model scores every possible next token and picks one. Usually the favorite, not always.
- **Autoregressive generation:** pick a token, append it, feed the whole thing back in, repeat.
- **Hallucination:** the model writes what *sounds likely*, not what is *true*. It never looks anything up. When "likely" and "true" split apart, you get a confident wrong answer.
- **Tokens, token IDs, vocabulary:** text is chopped into chunks (tokens), each mapped to an integer ID. The model only ever sees the integers. Qwen2.5's vocabulary is 151,665 tokens.
- **Token math:** ~1 token = 3/4 of a word, so 8,000 tokens is ~6,000 English words. Numbers cost the most: every digit is its own token.
- **Context window:** how much text the model can see when it picks the next token. More context = smarter output, but every token costs memory and compute.

## Files in this folder
| File | What it does | Concept it proves |
|------|--------------|-------------------|
| [tokens.py](tokens.py) | Downloads only the Qwen2.5 tokenizer (~7 MB, not the model) and shows how sample text splits into tokens and IDs. Ends with an interactive prompt to tokenize your own text. | Models read tokens, not words. Spaces, rare words and digits change the count. |
| [bigram.py](bigram.py) | A from-scratch "language model" that trains by counting which word follows which in 8 sentences, then generates text with weighted dice. Standard library only. | Next-token prediction and the autoregressive loop - and why a 1-word context window produces garbage. |
| [../../requirements-crawl.txt](../../requirements-crawl.txt) | Pinned package versions for the Crawl phase (`tokenizers==0.23.3`). | Reproducible setup. |

## How to run

    llm    # activates D:\llm-mania\envs\crawl and jumps to the repo
    Set-Location D:\llm-mania\repo\crawl\LLM-001-what-an-llm-is
    python tokens.py    # press Enter at the > prompt to quit
    python bigram.py    # run it a few times; output changes every run

Fresh machine: `pip install -r D:\llm-mania\repo\requirements-crawl.txt` first.

## Results on Freya

### tokens.py: guess vs actual
| Text | Guessed | Actual | Why |
|------|---------|--------|-----|
| `Hello world` | 3 | 2 | Common words are one token each; the space glues onto `world` |
| ` Hello world` | 4 | 2 | Leading space becomes part of the token: `Hello` (9707) vs ` Hello` (21927) |
| `antidisestablishmentarianism` | 6 | 6 | Rare word built from 6 known pieces |
| `SELECT * FROM claims WHERE risk_score > 1.5;` | 19 | 13 | SQL keywords are single tokens; `risk_score` splits into `risk` + `_score` |
| `The year 1993 cost $12,345.67` | 13 | 18 | Every digit is its own token |

### bigram.py: sample output

    After 'the', the model predicts: {'dog': 0.19, 'cat': 0.19, 'kid': 0.19, 'skateboard': 0.19, 'pizza': 0.12, 'fish': 0.06, 'curb': 0.06}
    Generated: the cat chased the kid ate the pizza . the dog ate the dog rode the dog chased the cat ate

Every word-to-word step is legal, but the sentence is nonsense: when it picks the word after "the," it can't see that "ate" came before.

## Key takeaways
1. An LLM is a next-token guesser running in a loop. Same loop in this 40-line bigram and in a frontier model.
2. Bigram -> real LLM takes two upgrades: a much bigger context window, and billions of learned **parameters** in place of a count table.
3. Models see digits as symbols, not quantities - part of why they fumble arithmetic and invent plausible numbers.
4. Number-heavy text (IDs, codes, dollar amounts) burns tokens fast: slower, more memory, fuller context. Design tip: aggregate data in SQL first and send the model summaries, not raw rows.
5. A stray space in a prompt changes the tokens, which can change the output.

## Glossary
| Term | Plain English |
|------|---------------|
| Token | A chunk of text (word, word piece, punctuation) the model works in |
| Tokenizer | Chops text into tokens and maps them to IDs |
| Vocabulary | Fixed list of every token a model knows |
| Token ID | The integer a token maps to; all the model actually sees |
| Next-token prediction | The model's only job: score what comes next |
| Autoregressive | Generate a token, append it, feed it back, repeat |
| Hallucination | Confident, plausible, wrong output |
| Context window | How much text the model can see when picking the next token |
| Bigram model | Toy model that predicts the next word from only the previous word |

## Next up
[LLM-002 - Parameters and model sizes](../LLM-002-parameters-and-model-sizes/): what "7B" actually means and why it decides what fits on this machine.
