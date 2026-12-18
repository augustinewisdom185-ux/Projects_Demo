# Multi-Head Causal Self-Attention in PyTorch

A from-scratch PyTorch implementation of the data preprocessing, embedding, and **Multi-Head Causal Self-Attention** pipeline used in GPT-style Large Language Models (inspired by Sebastian Raschka's *Build a Large Language Model (From Scratch)*).

## Overview

`muilti_head.py` demonstrates how raw text is transformed into position-aware token embeddings and processed across multiple parallel attention heads to generate context-enriched vector representations.

### Pipeline Architecture

1. **Tokenization:** Encodes raw text (`the_verdict.txt`) into integer token IDs using OpenAI's `tiktoken` (`gpt2` BPE encoding).
2. **Sliding Window Dataset (`GPTDataset`):** Generates overlapping input-target token sequences (`max_length=500`, `stride=128`) for next-token prediction.
3. **Embeddings:** Combines learned **Token Embeddings** and **Positional Embeddings** into dense input representations of shape `(batch_size, seq_len, embed_dim)`.
4. **Multi-Head Causal Self-Attention (`MultiHeadAttention`):**
   - Projects input embeddings into **Queries (Q)**, **Keys (K)**, and **Values (V)**.
   - Splits the embedding dimension across `12` parallel attention heads (`head_dim = 384`).
   - Computes scaled dot-product attention scores (`Q @ K^T / sqrt(head_dim)`).
   - Applies an upper-triangular **causal mask** (`-inf`) to prevent tokens from attending to future positions.
   - Normalizes scores with `softmax`, applies dropout, and computes weighted sums with **Values (V)**.
   - Concatenates all 12 heads back into `4608` dimensions and passes them through a final linear projection (`out_proj`).

## Hyperparameters

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `VOCAB_SIZE` | `50,257` | GPT-2 tokenizer vocabulary size |
| `MAX_LENGTH` | `500` | Maximum context window length (tokens per sequence) |
| `STRIDE` | `128` | Step size for sliding window dataset generation |
| `E_DIM` | `4608` | Embedding vector dimensionality |
| `BATCH_SIZE` | `8` | Number of sequences processed per batch |
| `NUM_HEADS` | `12` | Number of parallel attention heads (`4608 / 12 = 384` per head) |
| `dropout` | `0.2` | Dropout probability applied to attention weights |

## Prerequisites & Installation

Ensure you have Python 3.8+ installed along with PyTorch and `tiktoken`:

```bash
pip install torch tiktoken
```

Place your training text file named `the_verdict.txt` in the same directory as `muilti_head.py`.

## Usage

Run the script directly from your terminal:

```bash
python multi_head_attention.py
```

### Expected Output

```text
Multi-Head Context vectors shape: torch.Size([8, 500, 4608])
tensor([[[ ... ]]], grad_fn=<ViewBackward0>)
```

## Tensor Shape Progression

| Stage | Tensor Shape |
| :--- | :--- |
| Input Batch (`inputs`) | `(8, 500)` |
| Token + Positional Embeddings | `(8, 500, 4608)` |
| Split Q, K, V Heads | `(8, 12, 500, 384)` |
| Attention Scores / Weights | `(8, 12, 500, 500)` |
| Merged Multi-Head Context Vectors | `(8, 500, 4608)` |
