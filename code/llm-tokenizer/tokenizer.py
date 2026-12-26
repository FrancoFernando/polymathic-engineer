import re
from collections import Counter

import tiktoken


# 1. A simple tokenizer with a vocabulary built from two sentences
class SimpleTokenizer:
    def __init__(self, text):
        tokens = sorted(set(self.split(text))) + ["<|endoftext|>", "<|unk|>"]
        self.to_id = {token: i for i, token in enumerate(tokens)}
        self.to_token = {i: token for token, i in self.to_id.items()}

    def split(self, text):
        return [t for t in re.split(r'([,.:;?_!"()\']|--|\s)', text) if t.strip()]

    def encode(self, text):
        unknown = self.to_id["<|unk|>"]
        return [self.to_id.get(t, unknown) for t in self.split(text)]

    def decode(self, ids):
        text = " ".join(self.to_token[i] for i in ids)
        return re.sub(r'\s+([,.:;?!"()\'])', r'\1', text)


tokenizer = SimpleTokenizer(
    "Every morning I drink a cup of coffee. Every evening I read a book."
)
print(len(tokenizer.to_id))  # 14
print(tokenizer.encode("Every morning I drink a cup of coffee."))
# [1, 9, 2, 7, 3, 6, 10, 5, 0]
ids = tokenizer.encode("Every morning I drink a cup of cappuccino.")
print(ids)  # [1, 9, 2, 7, 3, 6, 10, 13, 0]
print(tokenizer.decode(ids))  # Every morning I drink a cup of <|unk|>.
print(tokenizer.encode("Every morning I drink a cup of tea.") == ids)  # True


# 2. The merging step of byte pair encoding on a list of words
def merge(word, pair):
    merged, i = [], 0
    while i < len(word):
        if tuple(word[i:i + 2]) == pair:
            merged.append(word[i] + word[i + 1])
            i += 2
        else:
            merged.append(word[i])
            i += 1
    return merged


words = [list(w) for w in "cup cups cupcake cut coffee cappuccino".split()]
for _ in range(3):
    pairs = Counter(pair for w in words for pair in zip(w, w[1:]))
    best, count = pairs.most_common(1)[0]
    words = [merge(w, best) for w in words]
    print(best, count)  # ('c', 'u') 4, then ('cu', 'p') 3, then ('c', 'a') 2
print(["|".join(w) for w in words])
# ['cup', 'cup|s', 'cup|ca|k|e', 'cu|t', 'c|o|f|f|e|e', 'ca|p|p|u|c|c|i|n|o']


# 3. The tokenizer of GPT-2
gpt2 = tiktoken.get_encoding("gpt2")
print(gpt2.n_vocab)  # 50257
ids = gpt2.encode("Every morning I drink a cup of cappuccino.")
print(ids)
# [6109, 3329, 314, 4144, 257, 6508, 286, 1275, 381, 18863, 2879, 13]
print([gpt2.decode([i]) for i in ids])
# ['Every', ' morning', ' I', ' drink', ' a', ' cup', ' of', ' ca', 'pp', 'ucc', 'ino', '.']
print(gpt2.decode(ids))  # Every morning I drink a cup of cappuccino.
print(len(gpt2.encode("Every morning I drink a cup of coffee.")))  # 9
print(len(gpt2.encode("Ogni mattina bevo una tazza di caffè.")))  # 17
