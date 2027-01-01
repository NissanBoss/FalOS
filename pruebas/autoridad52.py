import base64, contextlib, datetime, hashlib, ipaddress, os, subprocess

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

RAICES = os.path.join("comun", "raices.txt")
AHORA = datetime.datetime.now(datetime.timezone.utc)
DER = serialization.Encoding.DER
PEM = serialization.Encoding.PEM


def llama(nombre):
    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, nombre)])


class Autoridad:
    def __init__(self, nombre, llave=None, encima=None):
        self.nombre = nombre
        self.llave = llave or ec.generate_private_key(ec.SECP256R1())
        self.encima = encima
        if encima:
            self.papel = encima.firma(nombre, self.llave, autoridad=True)

    def firma(self, nombre, llave, autoridad=False, para="10.0.2.2", desde=-2, hasta=30):
        obra = (x509.CertificateBuilder().subject_name(llama(nombre)).issuer_name(llama(self.nombre))
                .public_key(llave.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(AHORA + datetime.timedelta(desde)).not_valid_after(AHORA + datetime.timedelta(hasta))
                .add_extension(x509.BasicConstraints(autoridad, None), True))
        if not autoridad:
            suyo = x509.IPAddress(ipaddress.ip_address(para)) if para[0].isdigit() else x509.DNSName(para)
            obra = obra.add_extension(x509.SubjectAlternativeName([suyo]), False)
        return obra.sign(self.llave, hashes.SHA256())

    def para_la_lista(self):
        numeros = self.llave.public_key().public_numbers()
        letras = numeros.x.to_bytes(32, "big") + numeros.y.to_bytes(32, "big")
        ficha = hashlib.sha256(llama(self.nombre).public_bytes()).digest()[:4] + bytes([2, 0, 0, 0, 255, 255, 0, 64])
        return "%s|%s\n" % (self.nombre, base64.b64encode(ficha + letras).decode())

    def da(self, archivo, llave=None, **como):
        llave = llave or ec.generate_private_key(ec.SECP256R1())
        with open(archivo, "wb") as f:
            f.write(llave.private_bytes(PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            f.write(self.firma("web de prueba", llave, **como).public_bytes(PEM))
            if self.encima:
                f.write(self.papel.public_bytes(PEM))


@contextlib.contextmanager
def disco_que_se_fia_de(autoridad):
    with open(RAICES, "rb") as f:
        de_verdad = f.read()
    try:
        with open(RAICES, "ab") as f:
            f.write(autoridad.para_la_lista().encode())
        subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["fal", "--nucleo", "sistema.fal"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        yield
    finally:
        with open(RAICES, "wb") as f:
            f.write(de_verdad)
