import unittest
from datetime import datetime, timedelta
from detector import detectar, ler


def evento(segundo, conta="a", servico="FTP", origem="local", resultado="falha"):
    return datetime(2026, 1, 1) + timedelta(seconds=segundo), servico, origem, conta, resultado


class Testes(unittest.TestCase):
    def test_amostra(self):
        self.assertEqual([a[1] for a in detectar(ler())], ["FTP", "DVWA", "SMB"])

    def test_limite_inclusivo_e_ordem(self):
        dados = [evento(s) for s in (300, 1, 3, 0, 2, 301)]
        self.assertEqual(next(detectar(dados))[0], evento(300)[0])

    def test_expiracao(self):
        self.assertFalse(list(detectar([evento(s) for s in (0, 1, 2, 3, 301)])))

    def test_separacao(self):
        dados = [evento(i) for i in range(4)]
        dados += [evento(4, origem="outra"), evento(5, servico="SMB"), evento(6, resultado="sucesso")]
        self.assertFalse(list(detectar(dados)))

    def test_contas_distintas(self):
        dados = [evento(i, nome) for i, nome in enumerate("aabcde")]
        self.assertEqual([a[0] for a in detectar(dados)], [evento(5)[0]])

    def test_sem_repeticao_continua(self):
        self.assertEqual(len(list(detectar(evento(i) for i in range(9)))), 1)
