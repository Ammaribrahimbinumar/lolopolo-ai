import torch
import torch.nn as nn
import torch.nn.functional as F


class TransformerBlock(nn.Module):
    def __init__(self, embedding_size, heads, dropout=0.1):
        super().__init__()

        self.norm1 = nn.LayerNorm(embedding_size)
        self.norm2 = nn.LayerNorm(embedding_size)

        self.attention = nn.MultiheadAttention(
            embed_dim=embedding_size,
            num_heads=heads,
            dropout=dropout,
            batch_first=True
        )

        self.feed_forward = nn.Sequential(
            nn.Linear(embedding_size, 4 * embedding_size),
            nn.GELU(),
            nn.Linear(4 * embedding_size, embedding_size),
            nn.Dropout(dropout)
        )

    def forward(self, x):
        sequence_length = x.size(1)

        causal_mask = torch.triu(
            torch.ones(
                sequence_length,
                sequence_length,
                device=x.device,
                dtype=torch.bool
            ),
            diagonal=1
        )

        normalized = self.norm1(x)

        attention_output, _ = self.attention(
            normalized,
            normalized,
            normalized,
            attn_mask=causal_mask,
            need_weights=False
        )

        x = x + attention_output
        x = x + self.feed_forward(self.norm2(x))

        return x


class LolopoloTransformer(nn.Module):
    def __init__(
        self,
        vocab_size=256,
        embedding_size=128,
        heads=4,
        layers=2,
        context_length=128
    ):
        super().__init__()

        self.context_length = context_length

        self.token_embedding = nn.Embedding(
            vocab_size, embedding_size
        )

        self.position_embedding = nn.Embedding(
            context_length, embedding_size
        )

        self.blocks = nn.Sequential(
            *[
                TransformerBlock(embedding_size, heads)
                for _ in range(layers)
            ]
        )

        self.final_norm = nn.LayerNorm(embedding_size)

        self.output_head = nn.Linear(
            embedding_size, vocab_size, bias=False
        )

        # Initialize weights from scratch.
        self.apply(self.initialize_weights)

    @staticmethod
    def initialize_weights(module):
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)

            if module.bias is not None:
                nn.init.zeros_(module.bias)

        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def forward(self, tokens, targets=None):
        batch_size, sequence_length = tokens.shape

        if sequence_length > self.context_length:
            raise ValueError("Input exceeds context length.")

        positions = torch.arange(
            sequence_length, device=tokens.device
        )

        x = (
            self.token_embedding(tokens)
            + self.position_embedding(positions)
        )

        x = self.blocks(x)
        x = self.final_norm(x)

        logits = self.output_head(x)

        loss = None

        if targets is not None:
            loss = F.cross_entropy(
                logits.reshape(-1, logits.size(-1)),
                targets.reshape(-1)
            )

        return logits, loss


def count_parameters(model):
    return sum(
        parameter.numel()
        for parameter in model.parameters()
        if parameter.requires_grad
    )


if __name__ == "__main__":
    model = LolopoloTransformer()

    print("LOLOPOLO AI - TRANSFORMER")
    print("=========================")
    print("Parameters:", f"{count_parameters(model):,}")
    print("Layers:", len(model.blocks))
    print("Heads per layer: 4")
    print("Embedding size: 128")
    print("Context length:", model.context_length)
    print("Initialization: Random")
