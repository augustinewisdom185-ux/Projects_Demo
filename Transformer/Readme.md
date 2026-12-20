# GPT Transformer LLM from Scratch in PyTorch

A modular, from-scratch PyTorch implementation of a decoder-only GPT Transformer architecture (**163,009,536** trainable parameters). Every core building block—from BPE tokenization and causal multi-head self-attention to pre-norm residual transformer blocks—is implemented step-by-step with explanations in `transformer_ll.ipynb`.

## Architecture Overview

1. **Tokenization (`tiktoken`)**: Encodes raw text from `the_verdict.txt` using OpenAI's `gpt2` BPE vocabulary (`50,257` tokens) and slices sequences to `context_length` (`1,024`).
2. **Token & Positional Embeddings**: Maps token IDs and sequence positions into `768`-dimensional continuous vectors with dropout regularization (`0.1`).
3. **Causal Multi-Head Self-Attention**: Splits embeddings across `12` attention heads (`head_dim = 64`) and applies an upper-triangular causal mask (`-inf`) so each token attends only to current and earlier positions.
4. **Layer Normalization & GELU Feed-Forward Network**: Implements custom `LayerNorm` and a `GELU`-activated position-wise MLP (`768 -> 3072 -> 768`).
5. **Pre-Norm Transformer Blocks (`×12`)**: Chains LayerNorm, Multi-Head Attention, Feed-Forward layers, dropout, and residual shortcut connections across `12` stacked layers.
6. **Output Projection Head**: Normalizes final hidden states and projects them onto vocabulary logits (`50,257` classes) for next-token prediction.

## Model Configuration & Parameter Count

| Hyperparameter | Value |
| :--- | :--- |
| `vocab_size` | `50,257` |
| `context_length` | `1,024` |
| `emb_dim` | `768` |
| `n_heads` | `12` |
| `n_layers` | `12` |
| `drop_rate` | `0.1` |
| `qkv_bias` | `False` |

### Parameter Breakdown

| Layer / Component | Shape / Formula | Parameters |
| :--- | :--- | ---: |
| Token Embeddings (`tok_emb`) | `50,257 × 768` | `38,597,376` |
| Positional Embeddings (`pos_emb`) | `1,024 × 768` | `786,432` |
| 12× Transformer Blocks (`trf_blocks`) | `12 × 7,085,568` | `85,026,816` |
| Final LayerNorm (`final_norm`) | `768 + 768` | `1,536` |
| Output Head (`out_head`) | `768 × 50,257` | `38,597,376` |
| **Total Trainable Parameters** | | **163,009,536** |

*(Note: Sharing weights between `tok_emb` and `out_head` reduces the parameter count to `124,412,160`.)*

## Repository Structure

```text
├── transformer.py   # Step-by-step notebook with explanations and PyTorch code
├── the_verdict.txt        # Input text corpus used for tokenization
└── README.md              # Project documentation
```

## Getting Started

### Prerequisites
```bash
pip install torch tiktoken jupyter
```

### Running the Notebook
1. Clone this repository and ensure `the_verdict.txt` is in the same folder as `transformer.py`.
2. Open and run `transformer_ll.ipynb` in Jupyter Notebook, VS Code, or Google Colab:
   ```bash
   python transformer.py
   ```
3. Expected output:
   ```text
   Input shape : torch.Size([1, 1024])
   Output shape: torch.Size([1, 1024, 50257])
   Total parameters: 163,009,536
   ```
