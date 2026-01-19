from chandra.model import InferenceManager 
from chandra.input import load_pdf_images
from pathlib import Path

# Inicializar el manager con método HuggingFace (local)
# Nota: La primera vez puede tardar mientras descarga el modelo (~3-5 GB)
print("🔄 Inicializando Chandra OCR...")
manager = InferenceManager(method="hf")
print("✓ Chandra OCR inicializado")

# Cargar imágenes de un PDF
# IMPORTANTE: Chandra convierte cada página del PDF en una imagen y luego hace OCR
# Reemplaza "documento.pdf" con la ruta a tu archivo
pdf_path = "example_pdf.pdf"  # Cambia esto por tu archivo

if Path(pdf_path).exists():
    print(f"\n📄 Cargando PDF: {pdf_path}")
    # load_pdf_images convierte el PDF a imágenes (una por página)
    images = load_pdf_images(pdf_path)
    print(f"✓ Cargadas {len(images)} páginas del PDF (convertidas a imágenes)")
    
    # Procesar todas las páginas con OCR
    # Esto puede tardar dependiendo del número de páginas y si tienes GPU
    print(f"\n🔄 Procesando {len(images)} páginas con OCR...")
    results = manager.generate(images)
    print(f"✓ Procesamiento completado\n")
    
    # Mostrar resultados
    for i, result in enumerate(results, 1):
        print(f"\n{'='*60}")
        print(f"Página {i}")
        print(f"{'='*60}")
        print("\n📝 Markdown extraído:")
        print(result.markdown[:500] + "..." if len(result.markdown) > 500 else result.markdown)
        
        # También puedes acceder a otros formatos:
        # result.html  # HTML con bounding boxes (coordenadas de cada elemento)
        # result.json  # JSON con metadatos completos (estructura completa del documento)
else:
    print(f"⚠️ Archivo no encontrado: {pdf_path}")
    print("Por favor, coloca un archivo PDF en la ruta especificada")