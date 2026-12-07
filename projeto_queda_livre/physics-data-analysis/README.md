
## Como Recuperar os Dados (Clone Limpo)

Por boas práticas de versionamento, os dados brutos (`data/raw/`) são ignorados pelo Git e **não estão incluídos neste repositório**. Para reproduzir as análises após clonar o projeto:

1. **Clone o repositório e acesse a pasta do projeto:**
   ```bash
   git clone https://github.com
   cd projetos_ds/physics-data-analysis
   ```

2. **Baixe o dataset original no Zenodo:**
   * Acesse o registro oficial via DOI: **[https://doi.org](https://doi.org)** (Versão `2.0.0` ou superior).
   * Extraia o arquivo `data/free_fall_measurements.csv`.

3. **Coloque o CSV no caminho esperado pelos scripts:**
   ```bash
   mkdir -p data/raw
   # Mova o arquivo baixado para: physics-data-analysis/data/raw/free_fall_measurements.csv
   ```
