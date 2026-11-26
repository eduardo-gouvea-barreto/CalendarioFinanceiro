"""
Regra de feriados do calendário offshore (Nova York), sem dependências externas.

A regra foi calibrada para reproduzir EXATAMENTE a lista da Bloomberg
(Calendar - New York) de 2001 a 2026 que está em
calendariofinanceiro/feriados_off.py. O teste tests/test_feriados_off_regra.py
garante essa equivalência.

Uso (a partir da raiz do projeto):
    python scripts/gerar_feriados_off.py 2027 2100

Imprime as datas no formato usado em feriados_off.py. Não grava nada.
"""

import sys
from datetime import date, timedelta
from typing import Set


def _pascoa(ano: int) -> date:
    """Domingo de Páscoa (algoritmo gregoriano anônimo / Meeus-Jones-Butcher)."""
    a = ano % 19
    b, c = divmod(ano, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes, dia = divmod(h + l - 7 * m + 114, 31)
    return date(ano, mes, dia + 1)


def _enesima_semana(ano: int, mes: int, dia_semana: int, n: int) -> date:
    """n-ésima ocorrência (1..) do dia da semana (0=seg) no mês."""
    primeiro = date(ano, mes, 1)
    deslocamento = (dia_semana - primeiro.weekday()) % 7
    return primeiro + timedelta(days=deslocamento + 7 * (n - 1))


def _ultima_semana(ano: int, mes: int, dia_semana: int) -> date:
    """Última ocorrência do dia da semana (0=seg) no mês."""
    if mes == 12:
        ultimo = date(ano, 12, 31)
    else:
        ultimo = date(ano, mes + 1, 1) - timedelta(days=1)
    return ultimo - timedelta(days=(ultimo.weekday() - dia_semana) % 7)


def _observado(dia: date, sabado_vai_para_sexta: bool) -> date:
    """Domingo -> segunda. Sábado -> sexta apenas se permitido para o feriado."""
    if dia.weekday() == 6:
        return dia + timedelta(days=1)
    if dia.weekday() == 5 and sabado_vai_para_sexta:
        return dia - timedelta(days=1)
    return dia


def feriados_offshore_ano(ano: int) -> Set[date]:
    """Feriados do calendário offshore (Nova York) de um ano."""
    feriados = {
        # Datas móveis (n-ésima segunda/quinta)
        _enesima_semana(ano, 1, 0, 3),  # Martin Luther King Jr.
        _enesima_semana(ano, 2, 0, 3),  # Presidents' Day
        _ultima_semana(ano, 5, 0),  # Memorial Day
        _enesima_semana(ano, 9, 0, 1),  # Labor Day
        _enesima_semana(ano, 10, 0, 2),  # Columbus Day
        _enesima_semana(ano, 11, 3, 4),  # Thanksgiving
        # Sexta-feira Santa
        _pascoa(ano) - timedelta(days=2),
        # Datas fixas. Sábado -> sexta só para 4 de julho e Natal;
        # Ano Novo e Veterans Day em sábado NÃO migram para a sexta.
        _observado(date(ano, 1, 1), sabado_vai_para_sexta=False),
        _observado(date(ano, 7, 4), sabado_vai_para_sexta=True),
        _observado(date(ano, 11, 11), sabado_vai_para_sexta=False),
        _observado(date(ano, 12, 25), sabado_vai_para_sexta=True),
    }
    # Juneteenth: feriado de mercado somente a partir de 2022.
    if ano >= 2022:
        feriados.add(_observado(date(ano, 6, 19), sabado_vai_para_sexta=True))
    # Ano Novo e Veterans Day em sábado não migram: simplesmente não geram
    # dia sem pregão (só dias de semana são feriados).
    return {d for d in feriados if d.weekday() < 5}


def feriados_offshore(ano_inicial: int, ano_final: int) -> Set[date]:
    """Feriados do calendário offshore entre dois anos (inclusive)."""
    resultado: Set[date] = set()
    for ano in range(ano_inicial, ano_final + 1):
        resultado |= feriados_offshore_ano(ano)
    return resultado


if __name__ == "__main__":
    ini, fim = int(sys.argv[1]), int(sys.argv[2])
    for d in sorted(feriados_offshore(ini, fim)):
        print(f'    "{d.isoformat()}",')
