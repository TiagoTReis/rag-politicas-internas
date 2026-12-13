# Assistente RAG - Políticas Internas

Chatbot que responde dúvidas de colaboradores sobre o manual de políticas de RH de uma empresa, usando RAG (Retrieval-Augmented Generation). As respostas são geradas apenas com base nos trechos recuperados do manual. Quando a informação não está no documento, o assistente diz que não encontrou.

O manual usado (`politica_rh.pdf`) é um documento fictício, criado para fins de estudo.

## Como funciona

1. O PDF é carregado e dividido por seção numerada (1.1, 2.2, 3.6 etc.), mantendo título e conteúdo juntos.
2. Cada trecho é transformado em vetor com um modelo de embeddings local e multilíngue.
3. Os vetores são indexados no FAISS.
4. A cada pergunta, os 6 trechos mais parecidos são recuperados.
5. Os trechos e a pergunta são enviados ao LLM, com um prompt que restringe a resposta ao contexto.
6. A resposta é exibida em um chat feito com Streamlit.

## Tecnologias

- Python
- Streamlit (interface de chat)
- LangChain (orquestração)
- FAISS (banco de vetores)
- HuggingFace `paraphrase-multilingual-MiniLM-L12-v2` (embeddings locais)
- Groq `openai/gpt-oss-120b` (LLM)
- PyPDF (leitura do PDF)

## Estrutura do projeto

```
RAG/
├── app_basic.py       # interface do chat (Streamlit)
├── rag.py             # lógica do RAG (carregamento, busca e chain)
├── teste_busca.py     # script para inspecionar os trechos recuperados
├── politica_rh.pdf    # manual de políticas (exemplo)
├── requirements.txt
├── .env.example
└── .gitignore
```

## Como rodar

### 1. Clonar o repositório

```powershell
git clone https://github.com/TiagoTReis/rag-politicas-internas.git
cd rag-politicas-internas
```

### 2. Criar e ativar o ambiente virtual

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 3. Instalar as dependências

```powershell
python -m pip install -r requirements.txt
```

Na primeira execução, o modelo de embeddings é baixado automaticamente (algumas centenas de MB).

### 4. Configurar a chave da Groq

Crie uma chave em https://console.groq.com, copie `.env.example` para `.env` e preencha:

```
GROQ_API_KEY=sua_chave_aqui
```

### 5. Iniciar o app

```powershell
python -m streamlit run app_basic.py
```

O app abre em http://localhost:8501.

## Exemplos de perguntas

- Qual é o valor do auxílio creche?
- Quantos dias de licença paternidade?
- Quantos dias posso tirar de férias?
- Posso trabalhar de uma cafeteria em home office?
- Qual o telefone do canal de denúncias?

Perguntas fora do escopo do manual (por exemplo, bônus de fim de ano) devem receber a resposta de que a informação não foi encontrada.

## Testando a busca

Para ver quais trechos o retriever devolve para uma pergunta, sem usar a interface:

```powershell
python teste_busca.py
```

## Problemas conhecidos

- Em perguntas muito amplas, o modelo de embeddings pequeno pode não recuperar o trecho certo, resultando em um falso "não encontrei".
- Em casos raros, o modelo pode acrescentar detalhes que não estão no manual. Vale conferir a seção citada na resposta.
- No Windows, o PyTorch pode exigir o Microsoft Visual C++ Redistributable (x64) instalado.

## Próximos passos

- Exibir na interface a seção e a página de origem de cada resposta.
- Reforçar o prompt contra acréscimos que não estão no manual.
- Suporte a mais de um documento.
