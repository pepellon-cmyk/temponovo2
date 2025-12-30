```markdown
# Kite for Life — App de Avaliação de Desempenho (protótipo)

Este protótipo em Streamlit permite:
- Fazer upload e editar um CSV;
- Inserir avaliações via formulário com critérios separados:
  - Força, Velocidade, Flexibilidade, Comando, Controle, Contra vento
- Calcular e salvar a nota média (média simples dos critérios);
- Salvar avaliações em um banco SQLite local;
- Exportar avaliações para CSV;
- Ver estatísticas básicas (média por critério, média por cargo, etc).

Requisitos
- Python 3.8+
- Pip

Instalação e execução
1. Clone / copie os arquivos para uma pasta.
2. Crie um ambiente virtual (recomendado):
   - python -m venv .venv
   - source .venv/bin/activate (Linux/macOS) ou .venv\Scripts\activate (Windows)
3. Instale dependências:
   - pip install -r requirements.txt
4. Rode o app:
   - streamlit run app.py

Observações sobre importação de CSV
- O import tenta mapear automaticamente colunas com nomes comuns:
  - forca / força, velocidade, flexibilidade, comando, controle, contra_vento / "contra vento"
- Colunas com acento ou sem acento são aceitas.
- Se o CSV tiver apenas algumas notas, a nota média será a média das notas presentes (ignora valores ausentes).

Próximos passos que posso ajudar a implementar:
- Validação de intervalo (ex.: 0-10 em vez de 0-100) ou pesos diferentes por critério;
- Autenticação (login) e permissões por papel;
- Relatórios em PDF, exportação por data, filtros avançados;
- Interface multiusuário (backend em FastAPI + frontend React) e deploy.

Diga se quer que eu:
- Gere um repositório com esses arquivos para você baixar,
- Ou adicione mais campos/pesos/validações no app agora.
```