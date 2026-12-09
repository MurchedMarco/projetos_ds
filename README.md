# Projetos de Data Science

Repositório dedicado a projetos de análise de dados, modelagem estatística e computação científica com foco em reprodutibilidade, rigor metodológico e implementação tanto com bibliotecas padrão quanto do zero (*from scratch*).

---

## 1. Análise Cinemática de Queda Livre com Fotoportas (`physics-data-analysis`)

Investigação experimental e numérica da aceleração da gravidade ($g$) e dos efeitos de velocidade inicial ($v_0 > 0$) na primeira fotoporta a partir de 119 medições reais divididas em dois blocos sequenciais (`Block 1` e `Block 2`).

### Principais Resultados Obtidos
* **Viés do estimador simplificado ($g = 2h/t^2$):** Assume $v_0 = 0$ na primeira fotoporta e superestima severamente a aceleração nas menores alturas (chegando a $> 25\text{ m/s}^2$ em $h = 0{,}022\text{ m}$).
* **Ajuste cinemático completo ($h(t) = c_0 + v_0 t + \frac{a}{2}t^2$):** Reduz o erro residual para a faixa milimétrica ($\text{RMSE} = 2{,}46\text{ mm}$ no conjunto completo), revelando velocidade de entrada não nula ($v_0 \approx 0{,}456\text{ m/s}$ com $c_0$ livre; $v_0 \approx 0{,}371\text{ m/s}$ com $c_0 = 0$).
* **Sensibilidade e condicionamento:** Demonstra o forte acoplamento entre $v_0$ e $a$ ($\text{Corr}(v_0, a) \approx -0{,}98$) e a diferença entre blocos experimentais ($g = 9{,}131\text{ m/s}^2$ no `Block 1` vs. $g = 9{,}940\text{ m/s}^2$ no `Block 2`), explicando por que os dados não devem ser forçados a $9{,}8\text{ m/s}^2$.

### Estrutura e Navegação Rápida

| Componente | Caminho | Descrição |
| :--- | :--- | :--- |
| **Documentação do Projeto** | [`README.md` do Projeto](projeto_queda_livre/physics-data-analysis/README.md) | Metadados, DOI (`10.5281/zenodo.24180985`), unidades e instruções para clone limpo. |
| **Track A — EDA** | [`01_eda.ipynb`](projeto_queda_livre/physics-data-analysis/analysis_libs/01_eda.ipynb) | Inspeção de integridade, blocos, ordem de aquisição e visualização com `pandas` e `matplotlib`. |
| **Track A — Análise** | [`02_analysis.ipynb`](projeto_queda_livre/physics-data-analysis/analysis_libs/02_analysis.ipynb) | Regressão polinomial com `numpy`, análise de resíduos por bloco e condicionamento numérico. |
| **Track B — Python Puro** | [`analysis_scratch/`](projeto_queda_livre/physics-data-analysis/analysis_scratch/) | Implementação *from scratch* sem bibliotecas externas (`read_data.py`, `stats.py`, `regression.py`, `plot.py`, `main.py`). |
| **Relatório Comparativo** | [`comparison.pdf`](projeto_queda_livre/physics-data-analysis/results/comparison.pdf) | Confronto técnico e numérico entre o Track A e o Track B ([código LaTeX](projeto_queda_livre/physics-data-analysis/results/comparison.tex)). |

### Como Executar Localmente

1. **Clone o repositório e configure o ambiente virtual:**
   ```bash
   git clone https://github.com/MurchedMarco/projetos_ds.git
   cd projetos_ds
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Recupere os dados brutos (ignorados pelo Git):**
   * Baixe o dataset `free_fall_measurements.csv` no Zenodo via DOI **[10.5281/zenodo.24180985](https://doi.org/10.5281/zenodo.24180985)** (v2.0.0+) e salve-o em `projeto_queda_livre/physics-data-analysis/data/raw/free_fall_measurements.csv`.

3. **Execute o Track B (Python Puro) e os testes:**
   ```bash
   cd projeto_queda_livre/physics-data-analysis/analysis_scratch
   python3 main.py
   python3 run_tests.py
   ```

---

## Licenças
* **Código-fonte:** [MIT License](projeto_queda_livre/physics-data-analysis/LICENSE)
* **Dados experimentais originais:** [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (A. Brito, M. X. Amorim, E. N. Lima — UFMT)
