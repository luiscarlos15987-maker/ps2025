"""Analisador mensal de despesas, local e sem dependências externas."""
from dataclasses import dataclass
from decimal import Decimal
import re

CATEGORIAS = ('Aluguel', 'Alimentação', 'Transporte', 'Internet',
              'Energia elétrica', 'Água', 'Lazer')
CENTAVO = Decimal('0.01')
MAXIMO = Decimal('999999999999.99')

def ler_dinheiro(texto: str) -> Decimal:
    """Validador: aceita reais em PT-BR ou decimal simples com ponto."""
    if not isinstance(texto, str):
        raise ValueError('Informe um valor monetário em texto.')
    texto = texto.strip()
    if texto.startswith('R$'):
        texto = texto[2:].strip()
    if len(texto) > 24:
        raise ValueError('Valor fora do limite suportado.')
    if re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{3})+(?:,[0-9]{1,2})?', texto):
        normalizado = texto.replace('.', '').replace(',', '.')
    elif re.fullmatch(r'[0-9]+(?:[,.][0-9]{1,2})?', texto):
        normalizado = texto.replace(',', '.')
    else:
        raise ValueError('Use um valor não negativo (ex.: 1.234,56).')
    valor = Decimal(normalizado)
    if not valor.is_finite() or valor < 0 or valor > MAXIMO:
        raise ValueError('Valor fora do limite suportado.')
    return valor.quantize(CENTAVO)

def calcular_percentual(valor: Decimal, salario: Decimal) -> Decimal:
    return (valor / salario) * 100

@dataclass(frozen=True)
class Relatorio:
    salario: Decimal
    despesas: tuple
    total: Decimal
    saldo: Decimal
    percentual: Decimal
    maiores: tuple
    indicador: str

def analisar(salario: str, gastos: dict) -> Relatorio:
    """Analista: calcula o orçamento, sem rede nem chamadas de IA."""
    renda = ler_dinheiro(salario)
    if renda <= 0:
        raise ValueError('Salário deve ser maior que zero.')
    if set(gastos) - set(CATEGORIAS):
        raise ValueError('Categoria não reconhecida.')
    despesas = tuple((nome, ler_dinheiro(gastos.get(nome, '0'))) for nome in CATEGORIAS)
    total = sum((valor for _, valor in despesas), Decimal('0.00'))
    saldo = renda - total
    percentual = calcular_percentual(total, renda)
    maior = max(valor for _, valor in despesas)
    maiores = tuple(nome for nome, valor in despesas if valor == maior and maior > 0)
    indicador = classificar(saldo, percentual)
    relatorio = Relatorio(renda, despesas, total, saldo, percentual, maiores, indicador)
    if not revisar(relatorio):
        raise RuntimeError('Revisão de consistência falhou; resultado bloqueado.')
    return relatorio

def classificar(saldo, percentual):
    # Faixas ilustrativas herdadas do projeto, não recomendações personalizadas.
    if saldo < 0:
        return 'Déficit'
    if percentual > 70:
        return 'Atenção (>70%)'
    if percentual >= 50:
        return 'Acompanhamento (50–70%)'
    return 'Abaixo de 50%'

def revisar(relatorio: Relatorio) -> bool:
    """Revisor: verifica totais, consistência e categorias antes da saída."""
    try:
        r = relatorio
        valores = tuple(valor for _, valor in r.despesas)
        return (tuple(nome for nome, _ in r.despesas) == CATEGORIAS
                and all(v.is_finite() and 0 <= v <= MAXIMO and v == v.quantize(CENTAVO) for v in valores)
                and r.salario.is_finite() and 0 < r.salario <= MAXIMO
                and r.total == sum(valores)
                and r.saldo + r.total == r.salario
                and r.percentual == calcular_percentual(r.total, r.salario)
                and r.maiores == tuple(n for n, v in r.despesas if v == max(valores) and v > 0)
                and r.indicador == classificar(r.saldo, r.percentual))
    except (ArithmeticError, TypeError, ValueError, AttributeError):
        return False

def moeda(valor):
    return 'R$ ' + format(valor, ',.2f').translate(str.maketrans(',.', '.,'))

def percentual_texto(valor):
    return f'{valor:.1f}'.replace('.', ',') + '%'

def ler_valor(mensagem, permitir_zero=False):
    while True:
        try:
            valor = ler_dinheiro(input(mensagem))
            if valor == 0 and not permitir_zero:
                raise ValueError('Valor deve ser maior que zero.')
            return str(valor)
        except ValueError as erro:
            print(f'ERRO: {erro}')

def apresentar(r):
    print('\n===== RESULTADO =====')
    print(f'Total de gastos: {moeda(r.total)}')
    print(f'Saldo restante: {moeda(r.saldo)}')
    print(f'Percentual comprometido: {percentual_texto(r.percentual)}')
    print(f'Percentual disponível: {percentual_texto(calcular_percentual(r.saldo, r.salario))}')
    print('Indicador:', r.indicador)
    print('Maior gasto:', ', '.join(r.maiores) if r.maiores else 'Nenhum')
    print('\n--- POR CATEGORIA ---')
    for nome, valor in r.despesas:
        print(f'{nome}: {moeda(valor)} ({percentual_texto(calcular_percentual(valor, r.salario))})')
    limites = {'Aluguel':30, 'Alimentação':20, 'Transporte':15, 'Energia elétrica':10, 'Água':10, 'Lazer':15}
    print('\n--- SINAIS ILUSTRATIVOS ---')
    for nome, valor in r.despesas:
        p = calcular_percentual(valor, r.salario)
        if nome in limites and (p >= limites[nome] if nome == 'Alimentação' else p > limites[nome]):
            print(f'{nome}: atingiu ou excedeu o limite de referência ({limites[nome]}%).')
    if r.saldo < 0:
        print('Despesas superiores à renda informada.')
    print('Faixas didáticas, não representam orientação financeira individual.')
    print('Revisão: OK')

def main():
    print('===== ANALISADOR DE GASTOS =====')
    try:
        while True:
            print('\n1 - Analisar gastos\n2 - Sair')
            opcao = input('Escolha uma opção: ').strip()
            if opcao == '2':
                break
            if opcao == '1':
                salario = ler_valor('Salário: R$ ')
                despesas = {nome: ler_valor(f'{nome}: R$ ', True) for nome in CATEGORIAS}
                apresentar(analisar(salario, despesas))
            else:
                print('ERRO: Opção inválida.')
    except (EOFError, KeyboardInterrupt):
        pass
    print('Programa encerrado.')

if __name__ == '__main__':
    main()
