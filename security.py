# security.py

import os
import base64
from cryptography.fernet import Fernet
from config import FICHERO_CLAVE_SECRETA

"""Cifrar, descifrar clave"""
class SecurityManager:
    def __init__(self):
        self.clave = self._cargar_o_generar_clave()
        self.fernet = Fernet(self.clave)

    def _cargar_o_generar_clave(self):
        if not os.path.exists(FICHERO_CLAVE_SECRETA):
            clave = Fernet.generate_key()
            with open(FICHERO_CLAVE_SECRETA, "wb") as f:
                f.write(clave)
            return clave
        with open(FICHERO_CLAVE_SECRETA, "rb") as f:
            return f.read()

    def cifrar_datos(self, datos: str) -> str:
        #Cifra una cadena de texto
        return base64.urlsafe_b64encode(self.fernet.encrypt(datos.encode('utf-8'))).decode('utf-8')

    def descifrar_datos(self, datos_cifrados: str) -> str:
        #Descifra una cadena de texto
        try:
            return self.fernet.decrypt(base64.urlsafe_b64decode(datos_cifrados)).decode('utf-8')
        except Exception:
            return ""