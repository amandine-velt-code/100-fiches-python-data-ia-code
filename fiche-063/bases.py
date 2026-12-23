import torch

# Un tenseur : un tableau, comme NumPy
a = torch.tensor([[1.0, 2.0], [3.0, 4.0]])
print(a.shape, a.dtype)
# Le processeur graphique (GPU) s'il existe
dev = (torch.accelerator.current_accelerator(
    check_available=True) or torch.device("cpu"))
a = a.to(dev)                       # déplacer

# Autograd : la dérivée calculée pour vous
x = torch.tensor(3.0, requires_grad=True)
y = x**2 + 2 * x                    # y = 15
y.backward()                        # dy/dx = 2x + 2
print(y.item(), x.grad.item())
