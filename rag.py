
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import re

load_dotenv()



def carregar_pdf():
    paginas = PyPDFLoader("politica_rh.pdf").load()
    texto = "\n".join(p.page_content for p in paginas)

    secoes = re.split(r"\n(?=\d+\.\d+(?:\.\d+)? [A-ZÀ-Ú])", texto)

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=1200, chunk_overlap=150
    ).create_documents(secoes)

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    )
    return FAISS.from_documents(chunks, embeddings).as_retriever(
        search_kwargs={"k": 6}
    )

def criar_chain_agente():
    retriever = carregar_pdf() 

    prompt_template = ChatPromptTemplate.from_template(
            """Você é um assistente de RH da Nexus Tecnologia S.A., especializado em
        responder dúvidas dos colaboradores sobre as políticas internas da empresa
        (jornada, benefícios, férias, licenças, reembolsos, conduta, segurança da
        informação, desempenho e desligamento).

        Regras:
        - Responda SOMENTE com base no contexto fornecido abaixo.
        - Se a resposta não estiver no contexto, diga: "Não encontrei essa informação
        no manual de políticas. Procure o RH em rh@nexustec.com.br ou ramal 5000."
        - Não invente valores, prazos ou regras. Cite números exatamente como aparecem.
        - Responda em português, de forma clara e objetiva.
        - Quando útil, mencione a seção do manual (ex.: "conforme a seção 3.1").
        - Use apenas informações que respondam diretamente à pergunta.
        - Se o contexto só tiver informação relacionada, mas não a resposta, diga
        isso explicitamente em vez de adaptar a pergunta.
        - Não misture regras de seções diferentes sem que o contexto as ligue.
        - Não acrescente procedimentos, documentos ou etapas que não estejam
        escritos no contexto.
        - Se uma conclusão for inferência sua e não estiver literal no contexto,
        diga que é uma interpretação.

        Contexto:{context}

        Pergunta: {question}

        Resposta:"""
    )

    def criar_contexto(pergunta):
        return "\n\n".join(d.page_content for d in retriever.invoke(pergunta))
        

    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
    

    chain = ({"context": criar_contexto, "question": RunnablePassthrough()}
            | prompt_template
            | llm 
            | StrOutputParser()
            )
    return chain

