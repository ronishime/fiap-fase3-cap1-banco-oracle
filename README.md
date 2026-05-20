# FIAP - Faculdade de Informática e Administração Paulista

## FarmTech Solutions - Banco de Dados Oracle para Sensores de Irrigação

### Grupo 106

### Integrantes

- Ronaldo Nishime (RM571759) - github.com/ronishime

### Professores

Coordenador(a): Andre Godoi

---

## Descrição

Projeto desenvolvido na Fase 3, Capítulo 1, da disciplina de Banco de Dados da FIAP, no curso de Tecnologia em Inteligência Artificial. Dá continuidade ao sistema de irrigação inteligente para soja desenvolvido na Fase 2 Cap 1, persistindo as leituras dos sensores num banco relacional Oracle hospedado na infraestrutura da FIAP.

O sistema da Fase 2 simula um dispositivo ESP32 com sensores de nutrientes (NPK), pH do solo (LDR), umidade (DHT22) e relé de bomba d'água, decidindo a irrigação por uma hierarquia de quatro regras baseadas nas faixas ideais da soja segundo a EMBRAPA. A simulação no Wokwi produz leituras em tempo de execução, sem persistência. A Fase 3 atende esse gap, levando os dados a um banco Oracle estruturado.

Como o projeto da Fase 2 não exportava arquivo tabular, foi desenvolvido um gerador Python (`gera_leituras_sensores_v2.py`) que produz um dataset sintético coerente com a lógica do `sketch.ino`. O dataset reproduz fielmente a hierarquia das quatro regras de decisão da bomba e simula 30 dias de operação da fazenda, com 720 leituras horárias distribuídas em ciclos de seca, episódios de chuva prevista, períodos encharcados e zona intermediária.

O CSV gerado é importado no Oracle SQL Developer pelo assistente nativo "Importar Dados", criando a tabela `LEITURAS_SENSORES` com 10 colunas tipadas (NUMBER, DATE, VARCHAR2). Consultas SQL exploratórias validam a importação e demonstram a operação do sistema.

**Link do vídeo de demonstração:** https://youtu.be/PREENCHER_AQUI

---

## Estrutura de pastas

- **assets**: prints da conexão, da importação e das consultas SQL.
- **data**: dataset CSV importado no Oracle.
- **src**: gerador Python e script SQL com as consultas.
- **document**: relatório descritivo dos passos.
- **README.md**: este arquivo.

---

## Tabela LEITURAS_SENSORES

| Coluna | Tipo Oracle | Conteúdo |
|---|---|---|
| `id_leitura` | NUMBER(38) | Sequencial de 1 a 720 |
| `dt_leitura` | DATE | Timestamp da leitura |
| `umidade_solo` | NUMBER(4,1) | Umidade do solo em percentual |
| `ph_solo` | NUMBER(2,1) | pH derivado do LDR |
| `nitrogenio` | VARCHAR2(1) | S ou N, presença do nutriente |
| `fosforo` | VARCHAR2(1) | S ou N |
| `potassio` | VARCHAR2(1) | S ou N |
| `chuva_prevista` | VARCHAR2(1) | S ou N, vindo do `consulta_clima.py` da Fase 2 |
| `status_bomba` | VARCHAR2(3) | LIG ou DES, decisão final |
| `motivo_decisao` | VARCHAR2(60) | Texto da regra aplicada |

---

## Regras de decisão da bomba (hierarquia da Fase 2)

A coluna `motivo_decisao` reflete qual das quatro regras foi aplicada:

1. Se `chuva_prevista = 'S'`, bomba DES, motivo "Chuva prevista, irrigacao bloqueada".
2. Se `umidade_solo < 40`, bomba LIG, motivo "Umidade baixa, irrigacao acionada".
3. Se `umidade_solo > 70`, bomba DES, motivo "Umidade alta, irrigacao dispensada".
4. Zona intermediária (40 a 70 por cento):
   - Se pH em 5,5 a 6,3 E (P ou K presente), bomba LIG.
   - Se pH fora da faixa ideal, bomba DES.
   - Se pH ideal mas sem P nem K, bomba DES.

---

## Como reproduzir

### Pré-requisitos

- Oracle SQL Developer (versão atual)
- Acesso ao banco da FIAP (oracle.fiap.com.br, porta 1521, SID ORCL)
- Python 3.10 ou superior (apenas para regerar o CSV)

### Passos

1. Clonar o repositório:
   ```
   git clone https://github.com/ronishime/fiap-fase3-cap1-banco-oracle.git
   cd fiap-fase3-cap1-banco-oracle
   ```
2. Regerar o CSV (opcional, o arquivo `data/leituras_sensores_v2.csv` já está no repositório):
   ```
   python src/gera_leituras_sensores_v2.py
   ```
3. Abrir o Oracle SQL Developer e criar a conexão FIAP com seu RM.
4. Clicar com botão direito em "Tabelas (Filtrado)", "Importar Dados".
5. Apontar para `data/leituras_sensores_v2.csv`.
6. Na Etapa 1, configurar o delimitador como ponto-e-vírgula (`;`).
7. Na Etapa 2, nome da tabela: `LEITURAS_SENSORES`.
8. Na Etapa 4, ajustar:
   - `dt_leitura`: tipo DATE, formato `YYYY-MM-DD HH24:MI:SS`.
   - `umidade_solo`: NUMBER, precisão 4, escala 1.
   - `ph_solo`: NUMBER, precisão 2, escala 1.
   - Demais VARCHAR2 conforme tabela acima.
9. Finalizar. Esperado: 720 linhas inseridas.
10. Executar as consultas de `src/consultas.sql`.

---

## Decisão técnica relevante

O CSV foi gerado em padrão brasileiro, separador de campo ponto-e-vírgula e separador decimal vírgula. Em padrão norte-americano (separador `,` e decimal `.`) o assistente do SQL Developer rodando em locale pt-BR interpreta o ponto como separador de milhares e remove silenciosamente o ponto durante a importação, transformando `5.7` em `57` e provocando ORA-01438. O padrão brasileiro elimina a ambiguidade.

---

## Referências

- EMBRAPA Soja. *Tecnologias de Produção de Soja Região Central do Brasil*. Sistemas de Produção, 2009 e 2010.
- Oracle. *SQL Developer Documentation*. Disponível em https://docs.oracle.com/en/database/oracle/sql-developer.
- Repositório da Fase 2 Cap 1: https://github.com/ronishime/fiap-fase2-cap1-farmtech.

---

## Histórico de lançamentos

- 1.0.0 - 19/05/2026: versão final entregue, com CSV de 720 leituras, tabela Oracle populada, script de consultas, README documentado e vídeo de demonstração.

---

## Licença

MODELO GIT FIAP por Fiap está licenciado sobre Attribution 4.0 International.
