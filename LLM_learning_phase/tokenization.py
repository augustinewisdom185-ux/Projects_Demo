import torch
import torch.nn as nn
import tiktoken
from torch.utils.data import Dataset, DataLoader


ttk = tiktoken.get_encoding("gpt2")

txt_file = 'the_verdict.txt'

with open(txt_file, 'r', encoding='utf-8') as file:
    raw_text = file.read()
    
tokens = ttk.encode(raw_text)
print(len(tokens))

class GPTDataset(Dataset):
    def __init__(self, token_ids, max_length, stride):
        self.input_ids = []
        self.target_ids = []
        
        for i in range(0, len(token_ids)- max_length, stride):
            inp = token_ids[i: i + max_length]
            tgt = token_ids[i + 1: i + max_length + 1]
            
            self.input_ids.append(torch.tensor(inp, dtype=torch.long))
            self.target_ids.append(torch.tensor(tgt, dtype=torch.long))
            
    def __len__(self):
        return len(self.input_ids)
    
    def __getitem__(self, idx):
        return self.input_ids[idx], self.target_ids[idx]
    
VOCAB_SIZE = ttk.n_vocab
MAX_LENGTH = 500
STRIDE = 128
E_DIM = 4608
BATCH_SIZE = 8

dataset = GPTDataset(tokens, max_length=MAX_LENGTH, stride=STRIDE)
dataloader = DataLoader(dataset=dataset, batch_size=BATCH_SIZE, shuffle=True, drop_last=True)

#Creating the embedding table
token_embeddings = nn.Embedding(VOCAB_SIZE, E_DIM)
pos_embed = nn.Embedding(MAX_LENGTH, E_DIM)

# 5. Fetch one batch and compute the final input embeddings
inputs, targets = next(iter(dataloader))              # Shape: (8, 500)

token_embeddings = token_embeddings(inputs)      # Shape: (8, 500, 4608)
pos_indices = torch.arange(MAX_LENGTH)                # [0, 1, 2, ..., 499]
pos_embeddings = pos_embed(pos_indices)     # Shape: (500, 4608)

input_embeddings = token_embeddings + pos_embeddings  # Shape: (8, 500, 4608)

print("Input batch shape:", inputs.shape)
print("Token embeddings shape:", token_embeddings.shape)
print("Positional embeddings shape:", pos_embeddings.shape)
print("Final input embeddings shape:", input_embeddings.shape)
print(token_embeddings)
print(pos_embeddings)
