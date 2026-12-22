# Analisador de Gastos | Python

Projeto de portfólio de Luis Carlos: uma aplicação de terminal para simular o orçamento mensal pessoal com precisão de centavos, validação de entradas e revisão de consistência. Utiliza exclusivamente a biblioteca padrão do Python.

## O que demonstra

- Python, funções puras, validação, tipos, `Decimal`, testes e separação de responsabilidades.
- Sete categorias: aluguel, alimentação, transporte, internet, energia elétrica, água e lazer.
- Total, saldo, percentuais, maiores gastos (incluindo empate), alertas ilustrativos e identificação de déficit.
- Fluxo com três papéis determinísticos locais: **validador → analista → revisor**. São módulos de lógica, não agentes LLM ou serviços externos. O revisor bloqueia resultados inconsistentes.
- Sem cadastro, rede, API, banco de dados ou envio de dados; nenhum token é consumido.

## Executar

Requisito: Python 3.10+; nenhuma dependência adicional.

```bash
git clone https://github.com/luiscarlos15987-maker/ps2025.git
cd ps2025
python main.py
```

Digite 1 para analisar ou 2 para sair. Entradas: `1.234,56`, `R$ 1.234,56`, `1234.56`, `0` (despesas); salário deve ser positivo. Ponto com três dígitos representa agrupamento de milhares; com um ou dois representa centavos quando não há vírgula. Entradas ambíguas/malformadas, negativos, notação exponencial, NaN, infinito e valores acima de R$ 999.999.999.999,99 são rejeitados. Não informe CPF, conta bancária ou outros dados pessoais.

Exemplo fictício: renda de R$ 2.000,00, aluguel de R$ 600,00 e alimentação de R$ 400,00, demais categorias zero; total R$ 1.000,00, saldo R$ 1.000,00 e comprometimento de 50%.

## Testes

```bash
python -m unittest discover -v
```

O conjunto verifica arredondamento exato por centavos, formatos brasileiros, entradas inválidas, ausência de gastos, empate, déficit, salário zero, consistência do relatório, importação sem efeitos e a interação via terminal.

## Estrutura

- `main.py` — validação, análise, revisão e CLI.
- `test_main.py` — testes unitários e de CLI.

## Limitações

Projeto didático e local, sem armazenamento, integração bancária, autenticação ou aconselhamento financeiro individual. As faixas de alerta são referências ilustrativas, não regras universais de finanças. Para uso empresarial seriam necessários requisitos de privacidade, histórico, categorias ajustáveis e revisão adicional.
