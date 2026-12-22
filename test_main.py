import subprocess
import sys
import unittest
from decimal import Decimal
from dataclasses import replace

class GastosTest(unittest.TestCase):
    def test_import_sem_interacao(self):
        p = subprocess.run([sys.executable, '-c', 'import main'], input='', text=True, capture_output=True, timeout=5)
        self.assertEqual((p.returncode,p.stdout), (0,''))

    def test_parser_pt_br(self):
        from main import ler_dinheiro
        for raw, expected in [('R$ 1.234,56','1234.56'),('1.234','1234.00'),('12,5','12.50'),('12.50','12.50'),('0','0.00')]:
            with self.subTest(raw=raw):
                self.assertEqual(ler_dinheiro(raw), Decimal(expected))

    def test_rejeita_valores_invalidos(self):
        from main import ler_dinheiro
        for raw in ['NaN','Infinity','inf','-1','1e6','1,234','1.23,45','1,000.00','1.234.56','', '1234567890123456']:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    ler_dinheiro(raw)

    def test_salario_zero(self):
        from main import analisar
        with self.assertRaises(ValueError):
            analisar('0', {})

    def test_centavos_exatos(self):
        from main import analisar
        r=analisar('1000', {'Aluguel':'0,10','Água':'0,20'})
        self.assertEqual(r.total, Decimal('0.30'))
        self.assertEqual(r.saldo, Decimal('999.70'))

    def test_sem_gastos(self):
        from main import analisar
        r=analisar('1000', {})
        self.assertEqual(r.maiores, ())
        self.assertEqual(r.total, Decimal('0'))
        self.assertEqual(r.percentual, Decimal('0'))

    def test_empate(self):
        from main import analisar
        self.assertEqual(analisar('1000', {'Aluguel':'50','Água':'50'}).maiores, ('Aluguel','Água'))

    def test_deficit_e_percentual_real(self):
        from main import analisar
        r=analisar('1000', {'Aluguel':'1200'})
        self.assertEqual(r.saldo, Decimal('-200'))
        self.assertEqual(r.percentual, Decimal('120'))
        self.assertEqual(r.indicador, 'Déficit')

    def test_categoria_desconhecida(self):
        from main import analisar
        with self.assertRaises(ValueError):
            analisar('1000', {'Outro':'2'})

    def test_revisor_detecta_total_alterado(self):
        from main import analisar, revisar
        r=analisar('1000', {'Aluguel':'25'})
        self.assertFalse(revisar(replace(r,total=Decimal('1'))))
        self.assertTrue(revisar(r))

    def test_cli_com_recuperacao(self):
        p=subprocess.run([sys.executable,'main.py'], input='1\nNaN\n1000\n1200\n0\n0\n0\n0\n0\n0\n2\n', text=True, capture_output=True, timeout=5)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn('ERRO:',p.stdout)
        self.assertIn('Déficit',p.stdout)
        self.assertIn('R$ -200,00',p.stdout)
        self.assertIn('Revisão: OK',p.stdout)

    def test_cli_eof(self):
        p=subprocess.run([sys.executable,'main.py'], input='', text=True, capture_output=True, timeout=5)
        self.assertEqual(p.returncode,0,p.stderr)

if __name__=='__main__':
    unittest.main()
