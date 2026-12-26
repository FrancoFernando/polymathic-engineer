import numpy as np
import torch

ids = [1, 9, 2, 7]  # "Every morning I drink" with the vocabulary of tokenizer.py

# 1. Token and positional embeddings with NumPy
rng = np.random.default_rng(0)
token_table = rng.normal(size=(14, 3))     # one row for each token
position_table = rng.normal(size=(4, 3))   # one row for each position

token_vectors = token_table[ids]
print(token_vectors.shape)                                 # (4, 3)
print(np.array_equal(token_vectors[1], token_table[9]))    # True

inputs = token_vectors + position_table
print(inputs.shape)                                        # (4, 3)

# The lookup gives the same result as one-hot encoding followed by a matrix multiplication
one_hot = np.eye(14)[ids]
print(np.allclose(one_hot @ token_table, token_vectors))   # True

# 2. The same steps with PyTorch
torch.manual_seed(0)
token_embedding = torch.nn.Embedding(14, 3)
position_embedding = torch.nn.Embedding(4, 3)

token_vectors = token_embedding(torch.tensor(ids))
print(token_vectors.shape)                                 # torch.Size([4, 3])
print(torch.equal(token_vectors[1], token_embedding.weight[9]))  # True

inputs = token_vectors + position_embedding(torch.arange(4))
print(inputs.shape)                                        # torch.Size([4, 3])
print(token_embedding.weight.requires_grad)                # True: training adjusts the table

# 3. The sizes of the smallest GPT-2
print(50257 * 768)  # 38597376 weights in the token table
print(1024 * 768)   # 786432 weights in the position table
print(4 * 768)      # 3072 numbers for the 4 tokens of "cappuccino"
