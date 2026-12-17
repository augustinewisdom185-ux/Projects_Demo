# Causal Self-Attention From Scratch (PyTorch)

A PyTorch implementation of a GPT-style data pipeline, token and positional embeddings, and a **Causal Self-Attention** layer built from scratch, inspired by Chapter 3 of Sebastian Raschka's *Build a Large Language Model (From Scratch)*.

## Overview

This project walks through the complete forward pass of a single-head decoder-only attention layer:
1. **BPE Tokenization:** Encodes raw text (`the_verdict.txt`) into subword token IDs using OpenAI's `tiktoken` (`gpt2` encoding).
2. **Sliding-Window Dataset (`GPTDataset`):** Slices tokenized text into overlapping input-target chunks (`MAX_LENGTH = 500`, `STRIDE = 128`) and bundles them into batches (`BATCH_SIZE = 8`) using PyTorch's `DataLoader`.
3. **Token & Positional Embeddings:** Combines learned token embeddings and positional embeddings (`E_DIM = 4608`) into a 3D input tensor of shape `(8, 500, 4608)`.
4. **Causal Self-Attention (`SelfAttention`):**
   - Projects input embeddings into **Query**, **Key**, and **Value** spaces via `nn.Linear`.
   - Computes scaled dot-product attention scores (`query @ keys.transpose(1, 2)`).
   - Applies an upper-triangular **causal mask** (`-inf`) via `register_buffer` so tokens can only attend to current and past positions.
   - Normalizes scores across the last dimension (`dim=-1`) with `torch.softmax`, applies `Dropout` (`0.2`), and computes the final context vectors.

## Installation

1. Clone this repository:
   ```bash
   git clone https://github.com/augustinewisdom185-ux
   cd Projects_Demo/LLM_learning_phase

   ```
2. Install the required packages:
   ```bash
   pip install torch tiktoken
   ```

## Project Structure

```text
├── the_verdict.txt    # Source text file (~5,148 tokens)
├── self_attention.py       # Dataset, embeddings, and SelfAttention implementation
└── self_readme.md
```

## Usage

Make sure `the_verdict.txt` is in the same directory, then run:

```bash
python self_attention.py
```

### Expected Output

```text
5148
Input batch shape: torch.Size([8, 500])
Token embeddings shape: torch.Size([8, 500, 4608])
Positional embeddings shape: torch.Size([500, 4608])
Final input embeddings shape: torch.Size([8, 500, 4608])
Context vectors shape: torch.Size([8, 500, 4608])
```

## Configuration

| Parameter | Value | Role |
| :--- | :--- | :--- |
| `VOCAB_SIZE` | `50257` | GPT-2 tokenizer vocabulary size |
| `MAX_LENGTH` | `500` | Sequence length (context window) per sample |
| `STRIDE` | `128` | Step size between sliding-window chunks |
| `E_DIM` | `4608` | Embedding and hidden projection dimension |
| `BATCH_SIZE` | `8` | Number of sequences processed simultaneously per batch |
| `dropout` | `0.2` | Dropout probability applied to normalized attention weights |

## Roadmap

- [x] Sliding-window dataset & PyTorch `DataLoader`
- [x] Token + Positional embeddings
- [x] Single-head Causal Self-Attention with masking and dropout
- [ ] Multi-Head Causal Attention
- [ ] Full Transformer Block & GPT training loop
