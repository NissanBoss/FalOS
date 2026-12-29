import base64, hashlib, struct

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

P, L = 2 ** 255 - 19, 2 ** 252 + 27742317777372353535851937790883648493
D = -121665 * pow(121666, -1, P) % P
PROTO = b"tor-hs-ntor-curve25519-sha3-256-1"
EN_LETRA = b"(15112221349535400772501151409588531511454012693041857206046113283949847762202, 46316835694926478169428394003475163141307993866256225615783033603165251855960)"


def suma(p, q):
    (a, b), (c, d) = p, q
    por = D * a * b * c * d
    return (a * d + b * c) * pow(1 + por, -1, P) % P, (b * d + a * c) * pow(1 - por, -1, P) % P


def veces(n, p):
    va = (0, 1)
    while n:
        if n & 1:
            va = suma(va, p)
        p, n = suma(p, p), n >> 1
    return va


def abre(bytes_):
    n = int.from_bytes(bytes_, "little")
    y, signo = n % 2 ** 255, n >> 255
    dos = (y * y - 1) * pow(D * y * y + 1, -1, P) % P
    x = pow(dos, (P + 3) // 8, P)
    if (x * x - dos) % P:
        x = x * pow(2, (P - 1) // 4, P) % P
    if (x * x - dos) % P:
        return None
    return (P - x if x % 2 != signo else x), y


def cierra(p):
    return (p[1] | (p[0] % 2) << 255).to_bytes(32, "little")


BASE = abre(bytes([0x58]) + bytes([0x66]) * 31)


def sha3(*trozos):
    return hashlib.sha3_256(b"".join(trozos)).digest()


def ocho(n):
    return struct.pack(">Q", n)


def mac(clave, *trozos):
    return sha3(ocho(len(clave)), clave, *trozos)


def aes(clave, letras, iv=bytes(16)):
    return Cipher(algorithms.AES(clave), modes.CTR(iv)).encryptor().update(letras)


def sin_relleno(letras):
    return base64.b64encode(letras).decode().rstrip("=")


def partido(letras):
    todo = base64.b64encode(letras).decode()
    return "".join(todo[i:i + 64] + "\n" for i in range(0, len(todo), 64))


class LlaveEd:
    def __init__(self, semilla=None, numero=None, prefijo=None):
        if semilla is not None:
            picado = hashlib.sha512(semilla).digest()
            numero, prefijo = int.from_bytes(bytes([picado[0] & 248]) + picado[1:31] + bytes([picado[31] & 63 | 64]), "little"), picado[32:]
        self.numero, self.prefijo = numero, prefijo
        self.publica = cierra(veces(numero, BASE))

    def firma(self, letras):
        r = int.from_bytes(hashlib.sha512(self.prefijo + letras).digest(), "little") % L
        erre = cierra(veces(r, BASE))
        k = int.from_bytes(hashlib.sha512(erre + self.publica + letras).digest(), "little")
        return erre + ((r + k * self.numero) % L).to_bytes(32, "little")


def papel(clase, de_quien, quien_firma, horas, estropea=False):
    cuerpo = bytes([1, clase]) + struct.pack(">I", horas) + b"\1" + de_quien + b"\1" + struct.pack(">HBB", 32, 4, 0) + quien_firma.publica
    firma = bytearray(quien_firma.firma(cuerpo))
    if estropea:
        firma[3] ^= 1
    return cuerpo + bytes(firma)


def direccion(publica, version=3):
    suma_ = sha3(b".onion checksum", publica, bytes([version]))[:2]
    return base64.b32encode(publica + suma_ + bytes([version])).decode().lower() + ".onion"


def periodo(ahora, cada_cuanto):
    ronda = 24 * cada_cuanto
    return (ahora // 60 - ronda // 120) // (ronda // 60), ronda // 60, "previous" if (ahora % ronda) * 2 < ronda else "current"


def ceguera(publica, tp, largo):
    h = bytearray(sha3(b"Derive temporary signing key\0", publica, EN_LETRA, b"key-blind", ocho(tp), ocho(largo)))
    h[0] &= 248
    h[31] = h[31] & 63 | 64
    return int.from_bytes(h, "little")


def buzones(cegada, eternas, sorteo, tp, largo):
    anillo = sorted((sha3(b"node-idx", eterna, sorteo, ocho(tp), ocho(largo)), k) for k, eterna in enumerate(eternas, 1) if eterna)
    van = []
    for copia in (1, 2):
        aqui = sha3(b"store-at-idx", cegada, ocho(copia), ocho(largo), ocho(tp))
        orden = [k for sitio, k in anillo if sitio >= aqui] + [k for sitio, k in anillo if sitio < aqui]
        van += [k for k in orden if k not in van][:3]
    return van


class Punto:
    def __init__(self, azar, enlaces=None):
        self.huella = azar.randbytes(20)
        self.enlaces = enlaces or bytes([3, 0, 6]) + azar.randbytes(6) + bytes([2, 20]) + self.huella + bytes([3, 32]) + azar.randbytes(32)
        self.de_cebolla = X25519PrivateKey.from_private_bytes(azar.randbytes(32))
        self.pase = LlaveEd(azar.randbytes(32))
        self.del_trato = X25519PrivateKey.from_private_bytes(azar.randbytes(32))


class Servicio:
    def __init__(self, azar, puntos=3):
        self.azar = azar
        self.eterna = LlaveEd(azar.randbytes(32))
        self.direccion = direccion(self.eterna.publica)
        self.puntos = [Punto(azar) for _ in range(puntos)]
        self.de_firmar = LlaveEd(azar.randbytes(32))

    def ciega(self, tp, largo):
        self.cegada = LlaveEd(numero=ceguera(self.eterna.publica, tp, largo) * self.eterna.numero % L, prefijo=self.azar.randbytes(32))
        self.subcredencial = sha3(b"subcredential", sha3(b"credential", self.eterna.publica), self.cegada.publica)

    def capa(self, dentro, constante, vuelta, secreto=b""):
        sal = self.azar.randbytes(16)
        claves = hashlib.shake_256(self.cegada.publica + secreto + self.subcredencial + ocho(vuelta) + sal + constante).digest(80)
        cifrado = aes(claves[:32], dentro, claves[32:48])
        return sal + cifrado + mac(claves[48:], ocho(16), sal, cifrado)

    def descriptor(self, horas, vuelta, con_llave=False, papel_roto=None, clase=8, de_mas="", tuerce=lambda cual, letras: letras):
        dentro = "create2-formats 2\n" + de_mas
        for k, punto in enumerate(self.puntos):
            dentro += "introduction-point %s\nonion-key ntor %s\nauth-key\n-----BEGIN ED25519 CERT-----\n%s-----END ED25519 CERT-----\nenc-key ntor %s\nenc-key-cert\n-----BEGIN ED25519 CERT-----\n%s-----END ED25519 CERT-----\n" % (
                base64.b64encode(punto.enlaces).decode(), base64.b64encode(punto.de_cebolla.public_key().public_bytes_raw()).decode(),
                partido(papel(9, punto.pase.publica, self.de_firmar, horas, papel_roto == k)), base64.b64encode(punto.del_trato.public_key().public_bytes_raw()).decode(),
                partido(papel(11, punto.pase.publica, self.de_firmar, horas)))
        fuera = "desc-auth-type x25519\ndesc-auth-ephemeral-key %s\n" % base64.b64encode(self.azar.randbytes(32)).decode()
        for _ in range(16):
            fuera += "auth-client %s %s %s\n" % tuple(sin_relleno(self.azar.randbytes(n)) for n in (8, 16, 16))
        fuera += "encrypted\n-----BEGIN MESSAGE-----\n%s-----END MESSAGE-----" % partido(self.capa(tuerce("dentro", dentro.encode()), b"hsdir-encrypted-data", vuelta, b"x" * 32 if con_llave else b""))
        fuera = fuera.encode()
        fuera = tuerce("fuera", fuera + bytes(-len(fuera) % 10000))
        texto = "hs-descriptor 3\ndescriptor-lifetime 180\ndescriptor-signing-key-cert\n-----BEGIN ED25519 CERT-----\n%s-----END ED25519 CERT-----\nrevision-counter %d\nsuperencrypted\n-----BEGIN MESSAGE-----\n%s-----END MESSAGE-----\n" % (
            partido(papel(clase, self.de_firmar.publica, self.cegada, horas)), vuelta, partido(self.capa(fuera, b"hsdir-superencrypted-data", vuelta)))
        firma = self.de_firmar.firma(b"Tor onion service descriptor sig v3" + texto.encode())
        return (texto + "signature " + sin_relleno(firma) + "\n").encode()

    def se_presenta(self, celda, punto):
        assert celda[:20] == bytes(20) and celda[20:56] == b"\2\0\x20" + punto.pase.publica + b"\0"
        suya, cifrado, suma_ = celda[56:88], celda[88:-32], celda[-32:]
        mia = punto.del_trato.public_key().public_bytes_raw()
        junto = punto.del_trato.exchange(X25519PublicKey.from_public_bytes(suya))
        claves = hashlib.shake_256(junto + punto.pase.publica + suya + mia + PROTO + PROTO + b":hs_key_extract" + PROTO + b":hs_key_expand" + self.subcredencial).digest(64)
        assert mac(claves[32:], celda[:-32]) == suma_, "la suma de la presentación no cuadra"
        return aes(claves[:32], cifrado), suya, junto

    def contesta(self, suya, junto, punto):
        nueva = X25519PrivateKey.from_private_bytes(self.azar.randbytes(32))
        mia, fija = nueva.public_key().public_bytes_raw(), punto.del_trato.public_key().public_bytes_raw()
        secreto = nueva.exchange(X25519PublicKey.from_public_bytes(suya)) + junto + punto.pase.publica + fija + suya + mia + PROTO
        semilla, prueba = mac(secreto, PROTO + b":hs_key_extract"), mac(secreto, PROTO + b":hs_verify")
        cierre = mac(prueba + punto.pase.publica + fija + mia + suya + PROTO + b"Server", PROTO + b":hs_mac")
        return mia + cierre, hashlib.shake_256(semilla + PROTO + b":hs_key_expand").digest(128)


def presenta(servicio, punto, secreta, dentro):
    suya, mia = punto.del_trato.public_key(), secreta.public_key().public_bytes_raw()
    claves = hashlib.shake_256(secreta.exchange(suya) + punto.pase.publica + mia + suya.public_bytes_raw() + PROTO + PROTO + b":hs_key_extract" + PROTO + b":hs_key_expand" + servicio.subcredencial).digest(64)
    celda = bytes(20) + b"\2\0\x20" + punto.pase.publica + b"\0" + mia + aes(claves[:32], dentro)
    return celda + mac(claves[32:], celda)
