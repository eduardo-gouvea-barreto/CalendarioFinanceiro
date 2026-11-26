import importlib.util
import unittest
from datetime import date
from pathlib import Path

from calendariofinanceiro.feriados_off import feriados_off

_RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "gerar_feriados_off", _RAIZ / "scripts" / "gerar_feriados_off.py"
)
_gerador = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_gerador)

ULTIMO_ANO_BLOOMBERG = 2026
ULTIMO_ANO_LISTA = 2100


class TestFeriadosOffRegra(unittest.TestCase):
    def test_regra_reproduz_exatamente_a_lista_da_bloomberg_2001_2026(self):
        bloomberg = {d for d in feriados_off if d.year <= ULTIMO_ANO_BLOOMBERG}
        regra = _gerador.feriados_offshore(2001, ULTIMO_ANO_BLOOMBERG)
        self.assertEqual(len(bloomberg), 285)
        self.assertEqual(sorted(bloomberg - regra), [])
        self.assertEqual(sorted(regra - bloomberg), [])

    def test_lista_de_2027_a_2100_e_igual_a_regra(self):
        gravada = {d for d in feriados_off if d.year > ULTIMO_ANO_BLOOMBERG}
        regra = _gerador.feriados_offshore(ULTIMO_ANO_BLOOMBERG + 1, ULTIMO_ANO_LISTA)
        self.assertEqual(sorted(gravada - regra), [])
        self.assertEqual(sorted(regra - gravada), [])

    def test_nenhum_feriado_em_fim_de_semana(self):
        for d in feriados_off:
            with self.subTest(data=d):
                self.assertLess(d.weekday(), 5)

    def test_casos_conferidos_manualmente(self):
        feriados = set(feriados_off)
        # 1º/jan/2028 é sábado: NÃO migra para 31/dez/2027.
        self.assertNotIn(date(2027, 12, 31), feriados)
        # Natal de 2027 cai no sábado: observado na sexta 24/12/2027.
        self.assertIn(date(2027, 12, 24), feriados)
        # Sexta-feira Santa 2027: Páscoa 28/03/2027 -> 26/03/2027.
        self.assertIn(date(2027, 3, 26), feriados)
        # Thanksgiving 2027: 4ª quinta de novembro = 25/11/2027.
        self.assertIn(date(2027, 11, 25), feriados)


if __name__ == "__main__":
    unittest.main()
