import random
from collections import defaultdict, Counter

# Our entire "training data": 8 tiny sentences
text = """
the dog ate the pizza . the dog chased the cat . the cat ate the fish .
the kid rode the skateboard . the kid ate the pizza . the skateboard hit the curb .
the cat chased the kid . the dog rode the skateboard .
"""

words = text.split()

# "Training": count which word follows which
follows = defaultdict(Counter)
for current, nxt in zip(words, words[1:]):
    follows[current][nxt] += 1

def next_word_probs(word):
    counts = follows[word]
    total = sum(counts.values())
    return {w: round(c / total, 2) for w, c in counts.most_common()}

print("After 'the', the model predicts:", next_word_probs("the"))
print("After 'ate', the model predicts:", next_word_probs("ate"))
print()

def generate(start="the", max_words=20):
    out = [start]
    for _ in range(max_words):
        counts = follows[out[-1]]
        if not counts:
            break
        # Roll weighted dice: likelier words get picked more often
        nxt = random.choices(list(counts), weights=list(counts.values()))[0]
        out.append(nxt)
    return " ".join(out)

for i in range(3):
    print(f"Generated {i+1}: {generate()}")
