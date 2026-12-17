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

#Transfer Learning Link: https://github.com/mrdbourke/pytorch-deep-learning/tree/main

input_embeddings = token_embeddings + pos_embeddings  # Shape: (8, 500, 4608)

print("Input batch shape:", inputs.shape)
print("Token embeddings shape:", token_embeddings.shape)
print("Positional embeddings shape:", pos_embeddings.shape)
print("Final input embeddings shape:", input_embeddings.shape)
print(token_embeddings)
print(pos_embeddings,'\n\n')


class SelfAttention(nn.Module):
    def __init__(self, d_in, d_out, con_len, dropout, qvk_bias=False):
        super().__init__()
        self.w_query = nn.Linear(d_in, d_out, bias=qvk_bias)
        self.w_key = nn.Linear(d_in, d_out, bias=qvk_bias)
        self.w_value = nn.Linear(d_in, d_out, bias=qvk_bias)
        self.dropout = nn.Dropout(dropout)
        
        # Upper-triangular causal mask to prevent tokens from attending to future positions
        self.register_buffer('mask', torch.triu(torch.ones(con_len, con_len), diagonal=1))
        
    def forward(self, x):
        b, num_tokens, d_in = x.shape
        query = self.w_query(x)
        keys = self.w_key(x)
        values = self.w_value(x)
        
        att_score = query @ keys.transpose(1, 2)
        att_score.masked_fill_(self.mask.bool()[:num_tokens, :num_tokens], -torch.inf)
        
        att_weight = torch.softmax(att_score / keys.shape[-1]**0.5, dim=-1)
        att_weight = self.dropout(att_weight)  # Added: apply dropout
        
        cont_vec = att_weight @ values
        return cont_vec                        

torch.manual_seed(42)

# Create an instance of SelfAttention and run a forward pass
sa = SelfAttention(d_in=E_DIM, d_out=E_DIM, con_len=MAX_LENGTH, dropout=0.2)
context_vectors = sa(input_embeddings)

print("Context vectors shape:", context_vectors.shape)
print(context_vectors)
