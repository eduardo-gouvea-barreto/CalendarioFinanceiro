import unittest
from datetime import date

from calendariofinanceiro import CalendarioFinanceiro


class TestDataNMesesAnterior(unittest.TestCase):
    """
    Testa data_3m_anterior, data_6m_anterior e data_36m_anterior.

    Os valores esperados foram conferidos manualmente (dia da semana e
    último dia útil de cada mês), não gerados pela própria implementação.
    """

    def setUp(self):
        self.calendarios = {
            "onshore": CalendarioFinanceiro("onshore"),
            "offshore": CalendarioFinanceiro("offshore"),
        }

    def _confere(self, entrada, esperado_3m, esperado_6m, esperado_36m):
        for nome, cal in self.calendarios.items():
            with self.subTest(calendario=nome, data=entrada):
                self.assertEqual(cal.data_3m_anterior(entrada), esperado_3m)
                self.assertEqual(cal.data_6m_anterior(entrada), esperado_6m)
                self.assertEqual(cal.data_36m_anterior(entrada), esperado_36m)

    def test_data_de_fechamento_retorna_fechamento_do_mes_alvo(self):
        # 29/05/2026 (sexta) é o último dia útil de maio.
        self._confere(
            date(2026, 5, 29),
            date(2026, 2, 27),  # fechamento de fev/2026 (sexta)
            date(2025, 11, 28),  # fechamento de nov/2025 (sexta)
            date(2023, 5, 31),  # fechamento de mai/2023 (quarta)
        )

    def test_fechamento_em_marco_atravessa_o_ano(self):
        self._confere(
            date(2026, 3, 31),
            date(2025, 12, 31),
            date(2025, 9, 30),
            date(2023, 3, 31),
        )

    def test_data_intermediaria_mantem_o_dia(self):
        # 15/04/2026 (quarta) não é fechamento.
        self._confere(
            date(2026, 4, 15),
            date(2026, 1, 15),
            date(2025, 10, 15),
            date(2023, 4, 14),  # 15/04/2023 é sábado -> sexta anterior
        )

    def test_dia_inexistente_no_mes_alvo_6m(self):
        # Regra confirmada em 26/11/2026: 30/08/2026 (domingo, não é
        # fechamento) - 6M -> 30/02 não existe -> 28/02/2026 (sábado)
        # -> dia útil anterior: 27/02/2026.
        for nome, cal in self.calendarios.items():
            with self.subTest(calendario=nome):
                self.assertEqual(
                    cal.data_6m_anterior(date(2026, 8, 30)), date(2026, 2, 27)
                )

    def test_dia_inexistente_no_mes_alvo_3m(self):
        # 30/05/2023 (terça, não é fechamento) - 3M -> 30/02/2023 não existe
        # -> 28/02/2023 (terça, dia útil).
        for nome, cal in self.calendarios.items():
            with self.subTest(calendario=nome):
                self.assertEqual(
                    cal.data_3m_anterior(date(2023, 5, 30)), date(2023, 2, 28)
                )

    def test_fechamento_de_agosto_6m_cai_no_fechamento_de_fevereiro(self):
        # 31/08/2026 (segunda) é fechamento de agosto.
        for nome, cal in self.calendarios.items():
            with self.subTest(calendario=nome):
                self.assertEqual(
                    cal.data_6m_anterior(date(2026, 8, 31)), date(2026, 2, 27)
                )

    def test_fim_de_semana_no_fim_do_mes_e_tratado_como_fechamento(self):
        # 31/05/2026 é domingo: o próximo dia útil já é junho, então a data
        # é tratada como fechamento (mesmo critério de data_12m_anterior).
        for nome, cal in self.calendarios.items():
            with self.subTest(calendario=nome):
                self.assertEqual(
                    cal.data_3m_anterior(date(2026, 5, 31)), date(2026, 2, 27)
                )

    def test_resultado_e_sempre_dia_util_e_anterior_a_entrada(self):
        for nome, cal in self.calendarios.items():
            for mes in range(1, 13):
                entrada = date(2026, mes, 15)
                for metodo in (
                    cal.data_3m_anterior,
                    cal.data_6m_anterior,
                    cal.data_36m_anterior,
                ):
                    with self.subTest(calendario=nome, data=entrada):
                        resultado = metodo(entrada)
                        self.assertLess(resultado, entrada)
                        self.assertEqual(
                            cal.arredonda_dia_util(resultado), resultado
                        )


if __name__ == "__main__":
    unittest.main()
