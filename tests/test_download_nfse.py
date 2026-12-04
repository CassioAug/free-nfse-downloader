import unittest
from datetime import date
import sys
import os

# Ensure src and root directories are in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(1, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from download_nfse import parse_date


class TestParseDate(unittest.TestCase):
    def test_valid_date(self):
        """Test valid standard date string."""
        self.assertEqual(parse_date("01/05/2026"), date(2026, 5, 1))

    def test_valid_date_numeric_only(self):
        """Test valid numeric-only date string without slashes."""
        self.assertEqual(parse_date("01052026"), date(2026, 5, 1))
        self.assertEqual(parse_date("  15102026  "), date(2026, 10, 15))

    def test_valid_date_with_spaces(self):
        """Test valid date string with leading and trailing spaces."""
        self.assertEqual(parse_date("  15/10/2026  "), date(2026, 10, 15))

    def test_invalid_date_format(self):
        """Test date string with invalid format."""
        self.assertIsNone(parse_date("2026-05-01"))
        self.assertIsNone(parse_date("01-05-2026"))

    def test_invalid_date_values(self):
        """Test date string with invalid day or month values."""
        self.assertIsNone(parse_date("32/01/2026"))  # Invalid day
        self.assertIsNone(parse_date("01/13/2026"))  # Invalid month
        self.assertIsNone(parse_date("29/02/2026"))  # Invalid leap year

    def test_empty_string(self):
        """Test empty string."""
        self.assertIsNone(parse_date(""))

    def test_none_input(self):
        """Test None input."""
        self.assertIsNone(parse_date(None))

    def test_non_string_input(self):
        """Test integer and other non-string inputs."""
        self.assertIsNone(parse_date(12345))
        self.assertIsNone(parse_date({"date": "01/01/2026"}))
        self.assertIsNone(parse_date(["01/01/2026"]))


class TestDownloadHelpers(unittest.TestCase):
    def test_meses_pt_mapping(self):
        from download_nfse import MESES_PT
        self.assertEqual(MESES_PT[1], "01-Janeiro")
        self.assertEqual(MESES_PT[7], "07-Julho")
        self.assertEqual(MESES_PT[12], "12-Dezembro")

    def test_get_access_key_from_xml(self):
        from download_nfse import get_access_key
        xml = '<NFSe><infNFSe Id="NFS31062002222692924000139000000000006326047074951490"><nNFSe>63</nNFSe></infNFSe></NFSe>'
        self.assertEqual(get_access_key(xml), "31062002222692924000139000000000006326047074951490")

    def test_com_cnpj_consulta(self):
        from download_nfse import _com_cnpj_consulta

        # Sem CNPJ fornecido ou vazio -> URL inalterada
        self.assertEqual(_com_cnpj_consulta("https://adn.nfse.gov.br/contribuintes/DFe/1", ""), "https://adn.nfse.gov.br/contribuintes/DFe/1")
        self.assertEqual(_com_cnpj_consulta("https://adn.nfse.gov.br/contribuintes/DFe/1", None), "https://adn.nfse.gov.br/contribuintes/DFe/1")

        # URL sem query string -> adiciona com '?'
        self.assertEqual(
            _com_cnpj_consulta("https://adn.nfse.gov.br/contribuintes/DFe/1", "12345678000199"),
            "https://adn.nfse.gov.br/contribuintes/DFe/1?cnpjConsulta=12345678000199"
        )

        # URL já com query string -> adiciona com '&'
        self.assertEqual(
            _com_cnpj_consulta("https://adn.nfse.gov.br/contribuintes/DFe/1?foo=bar", "12345678000199"),
            "https://adn.nfse.gov.br/contribuintes/DFe/1?foo=bar&cnpjConsulta=12345678000199"
        )

        # URL que já tem cnpjConsulta= -> não duplica
        self.assertEqual(
            _com_cnpj_consulta("https://adn.nfse.gov.br/contribuintes/DFe/1?cnpjConsulta=12345678000199", "12345678000199"),
            "https://adn.nfse.gov.br/contribuintes/DFe/1?cnpjConsulta=12345678000199"
        )



class TestListarPems(unittest.TestCase):
    def test_ordem_alfabetica_e_filtra_extensao(self):
        """Lista apenas .pem, em ordem estável (case-insensitive)."""
        import tempfile
        from download_nfse import listar_pems

        with tempfile.TemporaryDirectory() as tmp:
            for nome in ["zeta.pem", "Alfa.PEM", "beta.pem", "leia-me.txt", "chave.pfx"]:
                open(os.path.join(tmp, nome), "w").close()
            self.assertEqual(listar_pems(tmp), ["Alfa.PEM", "beta.pem", "zeta.pem"])


if __name__ == "__main__":
    unittest.main()
