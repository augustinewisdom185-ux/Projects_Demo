import tiktoken
import torch
import torch.nn as nn

# =====================================================================
# CONFIGURATION
# =====================================================================
GPT_CONFIG = {
    "vocab_size": 50257,
    "context_length": 1024,
    "emb_dim": 768,
    "n_heads": 12,
    "n_layers": 12,
    "drop_rate": 0.1,
    "qkv_bias": False,
}

txt = "the_verdict.txt"

# =====================================================================
# RAW TEXT -> TOKENIZATION
# =====================================================================
tokenizer = tiktoken.get_encoding("gpt2")
with open(txt, "r", encoding="utf-8") as file:
  raw_text = file.read()

token_ids = tokenizer.encode(raw_text)
# Slice to context_length and add batch dimension: shape (1, 500)
input_ids = torch.tensor(
    token_ids[: GPT_CONFIG["context_length"]], dtype=torch.long
).unsqueeze(0)

# =====================================================================
# TOKEN EMBEDDING + POSITIONAL EMBEDDING (STEP-BY-STEP DEMO)
# =====================================================================
token_embed_layer = nn.Embedding(
    GPT_CONFIG["vocab_size"], GPT_CONFIG["emb_dim"]
)
pos_embed_layer = nn.Embedding(
    GPT_CONFIG["context_length"], GPT_CONFIG["emb_dim"]
)
emb_dropout = nn.Dropout(GPT_CONFIG["drop_rate"])

batch_size, seq_len = input_ids.shape
token_embeddings = token_embed_layer(input_ids)
pos_embeddings = pos_embed_layer(torch.arange(seq_len))
x = emb_dropout(
    token_embeddings + pos_embeddings
)  # Shape: (1, seq_len, 768)

# =====================================================================
# MULTI-HEAD ATTENTION -> CONTEXT VECTOR
# =====================================================================
class MultiHeadAttention(nn.Module):

  def __init__(
      self, d_in, d_out, context_length, dropout, num_heads, qkv_bias=False
  ):
    super().__init__()
    assert d_out % num_heads == 0, "d_out must be divisible by num_heads"
    self.d_out = d_out
    self.num_heads = num_heads
    self.head_dim = d_out // num_heads

    self.w_query = nn.Linear(d_in, d_out, bias=qkv_bias)
    self.w_key = nn.Linear(d_in, d_out, bias=qkv_bias)
    self.w_value = nn.Linear(d_in, d_out, bias=qkv_bias)
    self.out_proj = nn.Linear(d_out, d_out)
    self.dropout = nn.Dropout(dropout)
    self.register_buffer(
        "mask", torch.triu(torch.ones(context_length, context_length), diagonal=1)
    )

  def forward(self, x):
    b, num_tokens, _ = x.shape
    keys = (
        self.w_key(x)
        .view(b, num_tokens, self.num_heads, self.head_dim)
        .transpose(1, 2)
    )
    queries = (
        self.w_query(x)
        .view(b, num_tokens, self.num_heads, self.head_dim)
        .transpose(1, 2)
    )
    values = (
        self.w_value(x)
        .view(b, num_tokens, self.num_heads, self.head_dim)
        .transpose(1, 2)
    )

    attn_scores = queries @ keys.transpose(2, 3)
    mask_bool = self.mask.bool()[:num_tokens, :num_tokens]
    attn_scores.masked_fill_(mask_bool, -torch.inf)

    attn_weights = torch.softmax(attn_scores / keys.shape[-1] ** 0.5, dim=-1)
    attn_weights = self.dropout(attn_weights)

    context_vec = (attn_weights @ values).transpose(1, 2)
    context_vec = context_vec.contiguous().view(b, num_tokens, self.d_out)
    context_vec = self.out_proj(context_vec)
    return context_vec

# =====================================================================
# LAYER NORMALIZATION
# =====================================================================
class LayerNorm(nn.Module):

  def __init__(self, emb_dim):
    super().__init__()
    self.eps = 1e-5
    self.scale = nn.Parameter(torch.ones(emb_dim))
    self.shift = nn.Parameter(torch.zeros(emb_dim))

  def forward(self, x):
    mean = x.mean(dim=-1, keepdim=True)
    var = x.var(dim=-1, keepdim=True, unbiased=False)
    norm_x = (x - mean) / torch.sqrt(var + self.eps)
    return self.scale * norm_x + self.shift

# =====================================================================
# ACTIVATION (GELU) & FEED-FORWARD NETWORK
# =====================================================================
class GELU(nn.Module):

  def __init__(self):
    super().__init__()

  def forward(self, x):
    return (
        0.5
        * x
        * (
            1
            + torch.tanh(
                torch.sqrt(torch.tensor(2.0 / torch.pi))
                * (x + 0.044715 * torch.pow(x, 3))
            )
        )
    )

class FeedForward(nn.Module):

  def __init__(self, cfg):
    super().__init__()
    self.layers = nn.Sequential(
        nn.Linear(cfg["emb_dim"], 4 * cfg["emb_dim"]),
        GELU(),
        nn.Linear(4 * cfg["emb_dim"], cfg["emb_dim"]),
    )

  def forward(self, x):
    return self.layers(x)

# =====================================================================
# TRANSFORMER BLOCK
# =====================================================================
class TransformerBlock(nn.Module):

  def __init__(self, cfg):
    super().__init__()
    self.norm1 = LayerNorm(cfg["emb_dim"])
    self.att = MultiHeadAttention(
        d_in=cfg["emb_dim"],
        d_out=cfg["emb_dim"],
        context_length=cfg["context_length"],
        num_heads=cfg["n_heads"],
        dropout=cfg["drop_rate"],
        qkv_bias=cfg["qkv_bias"],
    )
    self.norm2 = LayerNorm(cfg["emb_dim"])
    self.ff = FeedForward(cfg)
    self.drop_shortcut = nn.Dropout(cfg["drop_rate"])

  def forward(self, x):
    shortcut = x
    x = self.norm1(x)
    x = self.att(x)
    x = self.drop_shortcut(x)
    x = x + shortcut

    shortcut = x
    x = self.norm2(x)
    x = self.ff(x)
    x = self.drop_shortcut(x)
    x = x + shortcut

    return x

# =====================================================================
# FULL GPT MODEL IMPLEMENTATION
# =====================================================================
class GPTModel(nn.Module):

  def __init__(self, cfg):
    super().__init__()
    self.tok_emb = nn.Embedding(cfg["vocab_size"], cfg["emb_dim"])
    self.pos_emb = nn.Embedding(cfg["context_length"], cfg["emb_dim"])
    self.drop_emb = nn.Dropout(cfg["drop_rate"])

    self.trf_blocks = nn.Sequential(
        *[TransformerBlock(cfg) for _ in range(cfg["n_layers"])]
    )

    self.final_norm = LayerNorm(cfg["emb_dim"])
    self.out_head = nn.Linear(cfg["emb_dim"], cfg["vocab_size"], bias=False)

  def forward(self, in_idx):
    batch_size, seq_len = in_idx.shape
    tok_embeds = self.tok_emb(in_idx)
    pos_embeds = self.pos_emb(torch.arange(seq_len, device=in_idx.device))

    x = tok_embeds + pos_embeds
    x = self.drop_emb(x)
    x = self.trf_blocks(x)
    x = self.final_norm(x)
    logits = self.out_head(x)
    return logits

# =====================================================================
# RUN PIPELINE & COUNT PARAMETERS
# =====================================================================
torch.manual_seed(42)
gpt = GPTModel(GPT_CONFIG)
logits = gpt(input_ids)

total_params = sum(p.numel() for p in gpt.parameters())
print("Input shape :", input_ids.shape)       # torch.Size([1, 500])
print("Output shape:", logits.shape)          # torch.Size([1, 500, 50257])
print(f"Total parameters: {total_params:,}")  # 162,607,104
