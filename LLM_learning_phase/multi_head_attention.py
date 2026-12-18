# Importing neccesary libraries
import torch
import torch.nn as nn
import tiktoken
from torch.utils.data import Dataset, DataLoader

ttk = tiktoken.get_encoding("gpt2")

VOCAB_SIZE = ttk.n_vocab
MAX_LENGTH = 500
STRIDE = 128
E_DIM = 4608
BATCH_SIZE = 8
NUM_HEADS = 12  # Must divide E_DIM evenly (4608 / 12 = 384)

with open('the_verdict.txt', 'r', encoding='utf-8') as file:
    raw_text = file.read()

tokens = ttk.encode(raw_text)


class GPTDataset(Dataset):
    def __init__(self, token_ids, max_length, stride):
        self.input_ids = []
        self.target_ids = []
        for i in range(0, len(token_ids) - max_length, stride):
            inp = token_ids[i : i + max_length]
            tgt = token_ids[i + 1 : i + max_length + 1]
            self.input_ids.append(torch.tensor(inp, dtype=torch.long))
            self.target_ids.append(torch.tensor(tgt, dtype=torch.long))

    def __len__(self):
        return len(self.input_ids)

    def __getitem__(self, idx):
        return self.input_ids[idx], self.target_ids[idx]


dataset = GPTDataset(tokens, max_length=MAX_LENGTH, stride=STRIDE)
dataloader = DataLoader(dataset=dataset, batch_size=BATCH_SIZE, shuffle=True, drop_last=True)

token_embed_layer = nn.Embedding(VOCAB_SIZE, E_DIM)
pos_embed_layer = nn.Embedding(MAX_LENGTH, E_DIM)

inputs, targets = next(iter(dataloader))
token_embeddings = token_embed_layer(inputs)
pos_embeddings = pos_embed_layer(torch.arange(MAX_LENGTH))

input_embeddings = token_embeddings + pos_embeddings  # Shape: (8, 500, 4608)


class MultiHeadAttention(nn.Module):
    def __init__(self, d_in, d_out, con_len, dropout, num_heads, qkv_bias=False):
        super().__init__()
        # Ensure d_out can be split evenly across num_heads
        assert (d_out % num_heads == 0), "d_out must be divisible by num_heads"

        self.d_out = d_out
        self.num_heads = num_heads
        self.head_dim = d_out // num_heads  # Dimension per head (4608 // 12 = 384)

        self.w_query = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.w_key = nn.Linear(d_in, d_out, bias=qkv_bias)
        self.w_value = nn.Linear(d_in, d_out, bias=qkv_bias)
        
        # Final linear layer to combine outputs from all heads
        self.out_proj = nn.Linear(d_out, d_out)
        self.dropout = nn.Dropout(dropout)
        self.register_buffer('mask', torch.triu(torch.ones(con_len, con_len), diagonal=1))

    def forward(self, x):
        b, num_tokens, d_in = x.shape

        # Linear projections: shape (8, 500, 4608)
        keys = self.w_key(x)
        queries = self.w_query(x)
        values = self.w_value(x)

        # Split 4608 into (num_heads=12, head_dim=384) -> shape (8, 500, 12, 384)
        keys = keys.view(b, num_tokens, self.num_heads, self.head_dim)
        values = values.view(b, num_tokens, self.num_heads, self.head_dim)
        queries = queries.view(b, num_tokens, self.num_heads, self.head_dim)

        # Move num_heads before num_tokens -> shape (8, 12, 500, 384)
        keys = keys.transpose(1, 2)
        queries = queries.transpose(1, 2)
        values = values.transpose(1, 2)

        # Dot product across dims 2 & 3 -> shape (8, 12, 500, 500)
        attn_scores = queries @ keys.transpose(2, 3)

        # Causal mask broadcasts automatically across all 8 batches and 12 heads
        mask_bool = self.mask.bool()[:num_tokens, :num_tokens]
        attn_scores.masked_fill_(mask_bool, -torch.inf)

        # Scale by head_dim (384**0.5) and normalize across last dim
        attn_weights = torch.softmax(attn_scores / keys.shape[-1]**0.5, dim=-1)
        attn_weights = self.dropout(attn_weights)

        # Multiply weights by values -> (8, 12, 500, 384), then transpose back to (8, 500, 12, 384)
        context_vec = (attn_weights @ values).transpose(1, 2)

        # Merge all 12 heads back into 4608 -> shape (8, 500, 4608)
        context_vec = context_vec.contiguous().view(b, num_tokens, self.d_out)
        
        # Pass through final output projection
        context_vec = self.out_proj(context_vec)

        return context_vec


torch.manual_seed(42)
mha = MultiHeadAttention(
    d_in=E_DIM,
    d_out=E_DIM,
    con_len=MAX_LENGTH,
    dropout=0.2,
    num_heads=NUM_HEADS
)

context_vectors = mha(input_embeddings)
print("Multi-Head Context vectors shape:", context_vectors.shape)
print(context_vectors)
