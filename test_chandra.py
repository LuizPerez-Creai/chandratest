from PIL import Image
from chandra.model import InferenceManager
from chandra.model.schema import BatchInputItem
from chandra.settings import settings
import os
import torch

# Forzar CPU
settings.TORCH_DEVICE = "cpu"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

# Parche para CPU (si es necesario)
_original_to = torch.Tensor.to
def patched_to(self, *args, **kwargs):
    if args and args[0] == "cuda":
        args = ("cpu",) + args[1:]
    elif "device" in kwargs and kwargs["device"] == "cuda":
        kwargs["device"] = "cpu"
    return _original_to(self, *args, **kwargs)
torch.Tensor.to = patched_to

# Cargar imagen
img = Image.open('Transformer-python.jpg').convert("RGB")

# Inicializar manager
manager = InferenceManager(method='hf')

# ⚠️ IMPORTANTE: Convertir a BatchInputItem
batch_item = BatchInputItem(
    image=img,
    prompt_type="ocr_layout"
)

# ⚠️ IMPORTANTE: generate() espera una LISTA
results = manager.generate([batch_item])  # Lista con un elemento

# results es una lista, obtener el primer resultado
result = results[0]
print(result.markdown)