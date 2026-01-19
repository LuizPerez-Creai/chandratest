# Chandra OCR - Ejemplos y Guía de Uso

Este repositorio contiene ejemplos y documentación para usar [Chandra OCR](https://github.com/datalab-to/chandra), un modelo avanzado de OCR que maneja documentos complejos incluyendo manuscritos, tablas, ecuaciones matemáticas y formularios.

## 📋 Tabla de Contenidos

- [Características](#características)
- [Instalación](#instalación)
- [Uso Rápido](#uso-rápido)
- [Ejemplos](#ejemplos)
- [Solución de Problemas](#solución-de-problemas)
- [Recursos](#recursos)

## ✨ Características

Chandra OCR es ideal para:

- ✍️ **Manuscritos** - Notas médicas, formularios, tareas
- 📊 **Tablas** - Con celdas combinadas (colspan/rowspan)
- 🔢 **Ecuaciones matemáticas** - Renderizadas como LaTeX
- 📋 **Formularios** - Checkboxes, radio buttons, campos de formulario
- 📄 **Diseños complejos** - Multi-columna, periódicos, libros de texto

**Idiomas soportados:** Más de 40 idiomas

## 🚀 Instalación

### Requisitos Previos

- Python 3.8 o superior
- (Opcional) GPU con CUDA para mejor rendimiento

### Instalación Básica

```bash
pip install chandra-ocr
```

### Instalación con Flash Attention (Recomendado para mejor rendimiento)

```bash
pip install chandra-ocr
pip install flash-attn --no-build-isolation
```

## ⚡ Uso Rápido

### Procesar una Imagen

```python
from PIL import Image
from chandra.model import InferenceManager
from chandra.model.schema import BatchInputItem
from chandra.settings import settings
import os
import torch

# Configurar CPU (si no tienes GPU)
settings.TORCH_DEVICE = "cpu"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

# Parche para forzar CPU
_original_to = torch.Tensor.to
def patched_to(self, *args, **kwargs):
    if args and args[0] == "cuda":
        args = ("cpu",) + args[1:]
    return _original_to(self, *args, **kwargs)
torch.Tensor.to = patched_to

# Cargar imagen
img = Image.open('imagen.jpg').convert("RGB")

# Inicializar manager
manager = InferenceManager(method='hf')

# Convertir a BatchInputItem
batch_item = BatchInputItem(
    image=img,
    prompt_type="ocr_layout"
)

# Procesar
results = manager.generate([batch_item])
print(results[0].markdown)
```

### Procesar un PDF

```python
from chandra.model import InferenceManager
from chandra.input import load_pdf_images
from chandra.model.schema import BatchInputItem
from chandra.settings import settings
import os
import torch

# Configurar CPU
settings.TORCH_DEVICE = "cpu"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

# Parche para CPU
_original_to = torch.Tensor.to
def patched_to(self, *args, **kwargs):
    if args and args[0] == "cuda":
        args = ("cpu",) + args[1:]
    return _original_to(self, *args, **kwargs)
torch.Tensor.to = patched_to

# Inicializar
manager = InferenceManager(method="hf")

# Cargar PDF
pil_images = load_pdf_images("documento.pdf", page_range=None)

# Convertir a BatchInputItem
batch_items = [
    BatchInputItem(image=img.convert("RGB"), prompt_type="ocr_layout")
    for img in pil_images
]

# Procesar
results = manager.generate(batch_items)

# Mostrar resultados
for i, result in enumerate(results, 1):
    print(f"Página {i}:")
    print(result.markdown)
```

## 📚 Ejemplos

Este repositorio incluye varios ejemplos:

### 1. `test_chandra_image.py`
Procesa una imagen JPG/PNG individual.

### 2. `test_chandra_image_progress.py`
Versión con indicadores de progreso para saber que está funcionando.

### 3. `test_chandra_fixed.py`
Procesa un PDF completo con todas las correcciones aplicadas.

### 4. `ejemplo_chandra_ocr.ipynb`
Notebook de Jupyter con ejemplos completos y explicaciones detalladas.

### 5. `fix_chandra_cpu.py`
Script para modificar permanentemente el código fuente de Chandra para usar CPU.

## 🔧 Solución de Problemas

### Error: `ModuleNotFoundError: No module named 'chandra.model'`

**Causa:** Tienes un archivo llamado `chandra.py` en tu directorio que está ocultando el paquete.

**Solución:** Renombra tu archivo a otro nombre (ej: `test_chandra.py`, `main.py`).

### Error: `TypeError: load_pdf_images() missing 1 required positional argument: 'page_range'`

**Causa:** La función requiere el parámetro `page_range`.

**Solución:**
```python
# Para todas las páginas:
images = load_pdf_images(pdf_path, page_range=None)

# Para páginas específicas:
images = load_pdf_images(pdf_path, page_range="1-5,7,9-12")
```

### Error: `AttributeError: 'Image' object has no attribute 'prompt'`

**Causa:** `generate()` espera objetos `BatchInputItem`, no objetos `Image` directamente.

**Solución:**
```python
from chandra.model.schema import BatchInputItem

batch_item = BatchInputItem(
    image=img.convert("RGB"),
    prompt_type="ocr_layout"
)
results = manager.generate([batch_item])
```

### Error: `AssertionError: Torch not compiled with CUDA enabled`

**Causa:** El código intenta usar GPU pero PyTorch no tiene soporte CUDA.

**Solución:** Usa el parche para CPU incluido en los ejemplos:

```python
from chandra.settings import settings
import os
import torch

settings.TORCH_DEVICE = "cpu"
os.environ["CUDA_VISIBLE_DEVICES"] = ""

# Parche para interceptar llamadas a CUDA
_original_to = torch.Tensor.to
def patched_to(self, *args, **kwargs):
    if args and args[0] == "cuda":
        args = ("cpu",) + args[1:]
    return _original_to(self, *args, **kwargs)
torch.Tensor.to = patched_to
```

### El programa se "congela" o tarda mucho

**Causa:** El procesamiento en CPU es muy lento (5-15 minutos por imagen).

**Solución:**
- ⏳ **Espera** - El programa NO está congelado, solo tarda mucho
- ✅ Verifica en el Administrador de Tareas que Python está usando CPU
- 💡 Considera usar la API hosted en [datalab.to](https://datalab.to) para mejor rendimiento
- 🖼️ Redimensiona imágenes grandes antes de procesarlas

## 📖 Uso desde Línea de Comandos (CLI)

También puedes usar Chandra desde la terminal:

```bash
# Procesar un PDF
chandra documento.pdf ./output --method hf

# Procesar páginas específicas
chandra documento.pdf ./output --method hf --page-range "1-5,7,9-12"

# Procesar un directorio completo
chandra ./documentos ./output --method hf
```

## ⚙️ Configuración Avanzada

### Variables de Entorno

```python
import os
from chandra.settings import settings

# Configurar modelo
os.environ["MODEL_CHECKPOINT"] = "datalab-to/chandra"
os.environ["MAX_OUTPUT_TOKENS"] = "8192"

# Forzar CPU
settings.TORCH_DEVICE = "cpu"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
```

### Formatos de Salida

Chandra puede exportar en múltiples formatos:

```python
result = results[0]

# Markdown (texto plano con formato)
print(result.markdown)

# HTML (con bounding boxes)
print(result.html)

# JSON (metadatos completos)
print(result.json)
```

## 🎯 ¿Cuándo usar Chandra vs otros métodos?

### ✅ Usa Chandra para:
- PDFs escaneados (imágenes, documentos digitalizados)
- PDFs basados en imágenes donde no puedes seleccionar texto
- Documentos con contenido complejo (manuscritos, tablas, ecuaciones)
- Layouts complejos (multi-columna, periódicos)

### ❌ NO necesitas Chandra para:
- PDFs con texto seleccionable → Usa `PyPDF2`, `pdfplumber`, o `pypdf`
- PDFs simples con solo texto → Herramientas tradicionales son más rápidas

**Test rápido:** Abre tu PDF e intenta seleccionar texto con el mouse.
- ✅ Puedes seleccionar → Usa herramientas tradicionales
- ❌ NO puedes seleccionar → Usa Chandra OCR

## 📝 Licencia

- **Código:** Apache 2.0 (gratis)
- **Modelo:** OpenRAIL-M modificado
  - Gratis para investigación, uso personal y startups < $2M
  - Ver [MODEL_LICENSE](https://github.com/datalab-to/chandra/blob/master/MODEL_LICENSE) para más detalles

## 🔗 Recursos

- [Repositorio Oficial de Chandra](https://github.com/datalab-to/chandra)
- [API Hosted](https://datalab.to) - Prueba gratuita disponible
- [Documentación](https://github.com/datalab-to/chandra#readme)
- [Discord Community](https://discord.gg/chandra) - Para soporte y discusiones

## 📊 Rendimiento

| Método | Velocidad | Requisitos |
|--------|----------|------------|
| CPU | ⚠️ Muy lento (5-15 min/imagen) | Solo CPU |
| GPU (CUDA) | ✅ Rápido (~30 seg/imagen) | GPU con CUDA |
| vLLM Server | ✅✅ Muy rápido | Servidor vLLM |
| API Hosted | ✅✅✅ Más rápido | Conexión a internet |

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Soporte

Si encuentras algún problema o tienes preguntas:

1. Revisa la sección [Solución de Problemas](#solución-de-problemas)
2. Busca en los [Issues](https://github.com/datalab-to/chandra/issues)
3. Únete al [Discord](https://discord.gg/chandra)
4. Abre un nuevo Issue con detalles del problema

## ⭐ Agradecimientos

- [Datalab](https://datalab.to) por crear y mantener Chandra OCR
- La comunidad de código abierto
- Todos los contribuidores

---

**Nota:** Este repositorio contiene ejemplos y documentación. Para el código fuente oficial de Chandra OCR, visita [github.com/datalab-to/chandra](https://github.com/datalab-to/chandra).
