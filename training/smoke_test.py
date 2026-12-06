import torch

from model.transformer import (
    LolopoloTransformer,
    count_parameters
)

torch.set_num_threads(4)

print("Initializing Lolopolo AI...")

model = LolopoloTransformer()

print("Parameters:", f"{count_parameters(model):,}")

# Create a small batch of experimental token IDs.
tokens = torch.randint(0, 256, (4, 64))

# Predict the next token.
targets = torch.randint(0, 256, (4, 64))

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=0.0003
)

# Forward pass.
logits, loss = model(tokens, targets)

print("Output shape:", tuple(logits.shape))
print("Initial loss:", round(loss.item(), 4))

# Backpropagation.
optimizer.zero_grad()
loss.backward()
optimizer.step()

print("Training step completed!")
print("LOLOPOLO BRAIN V0.1 IS WORKING!")
