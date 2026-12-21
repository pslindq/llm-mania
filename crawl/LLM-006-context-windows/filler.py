# filler.py - prints boring text used to push old messages out of the context window
# Usage: python filler.py 1    (or 2, for a second, different batch)
import random
import sys

LINES = 170
batch = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rng = random.Random(batch)  # same batch number = same text every time

items = ["crates", "ladders", "buckets", "lamps", "ropes", "paint cans", "toolboxes"]
colors = ["blue", "green", "gray", "yellow", "white", "brown"]
places = ["the loading dock", "the back shelf", "the front office", "the storage cage"]

print(f"Warehouse log, batch {batch}. Do not analyze it.")
for n in range(1, LINES + 1):
    print(f"Entry {n}: moved {rng.randint(2, 9)} {rng.choice(colors)} "
          f"{rng.choice(items)} to {rng.choice(places)}.")
print("End of log. Reply with only: OK")
