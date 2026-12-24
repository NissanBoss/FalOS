import base64, contextlib, datetime, hashlib, os, ssl, subprocess, time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.x509.oid import NameOID

LISTA = os.path.join("comun", "repetidores.txt")
SALUDO, PRESENTACION, RELLENO, PAPELES, RETO = 7, 8, 128, 129, 130
HOY = int(time.time()) // 86400


def publica(llave):
    return llave.public_key().public_bytes_raw()


def papel(tipo, clase, llave, firmante, horas=None, con_firmante=False, extras=b"", cuantos_extras=0):
    cuerpo = bytes([1, tipo]) + (HOY * 24 + 240 if horas is None else horas).to_bytes(4, "big") + bytes([clase]) + llave
    if con_firmante:
        extras, cuantos_extras = b"\0\x20\4\0" + publica(firmante) + extras, cuantos_extras + 1
    cuerpo += bytes([cuantos_extras]) + extras
    return cuerpo + firmante.sign(cuerpo)


def junta(papeles):
    return bytes([len(papeles)]) + b"".join(bytes([clase]) + len(p).to_bytes(2, "big") + p for clase, p in papeles)


def celda(orden, cuerpo, ancho=4):
    cabeza = bytes(ancho) + bytes([orden])
    if orden == SALUDO or orden >= 128:
        return cabeza + len(cuerpo).to_bytes(2, "big") + cuerpo
    return cabeza + cuerpo.ljust(509, b"\0")


class Certificado:
    def __init__(self, archivo, tope=None):
        llave = rsa.generate_private_key(65537, 2048)
        ahora = datetime.datetime.now(datetime.timezone.utc)
        nombre = lambda cual: x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cual)])
        hecho = (x509.CertificateBuilder().subject_name(nombre("www.unnombre.net")).issuer_name(nombre("www.otronombre.com"))
                 .public_key(llave.public_key()).serial_number(x509.random_serial_number())
                 .not_valid_before(ahora - datetime.timedelta(9)).not_valid_after(ahora + datetime.timedelta(90))
                 .sign(rsa.generate_private_key(65537, 2048), hashes.SHA256()))
        self.huella = hashlib.sha256(hecho.public_bytes(serialization.Encoding.DER)).digest()
        with open(archivo, "wb") as f:
            f.write(llave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            f.write(hecho.public_bytes(serialization.Encoding.PEM))
        self.contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.contexto.load_cert_chain(archivo)
        if tope:
            self.contexto.maximum_version = tope


def renglon(nombre, puerto, eterna, huella=bytes(20)):
    sin_igual = lambda letras: base64.b64encode(letras).decode().rstrip("=")
    return "%s 10.0.2.2 %d %s %s\n" % (nombre, puerto, sin_igual(eterna), sin_igual(huella))


@contextlib.contextmanager
def lista_de_verdad():
    with open(LISTA, "rb") as f:
        de_verdad = f.read()
    try:
        yield
    finally:
        with open(LISTA, "wb") as f:
            f.write(de_verdad)


def disco_con(renglones, disco):
    with open(LISTA, "w", newline="\n") as f:
        f.write("%d\n%s" % (HOY, renglones))
    subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
    os.replace("disco.img", disco)
