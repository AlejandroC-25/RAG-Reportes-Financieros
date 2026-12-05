from ialab.loaders import load_folder

docs = load_folder("data/docs")

print(f"Se cargaron {len(docs)} documentos/páginas\n")
for doc in docs:
    print(f" {doc.source}  ({len(doc.text)} caracteres)")
    print(f"   {doc.text[:150]}...")  # primeros 150 caracteres
    print()