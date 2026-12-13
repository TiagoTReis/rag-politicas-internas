from rag import carregar_pdf

retriever = carregar_pdf()
resultado = retriever.invoke("Qual é o valor do auxílio creche?")
print("Trechos encontrados:", len(resultado))
for d in resultado:
    print("PÁGINA:", d.metadata.get("page"))
    print(d.page_content[:300])
    print("-" * 40)