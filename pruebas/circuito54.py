import base64, datetime, hashlib, os

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from repetidor53 import HOY, celda

DATOS, FIN, CONECTADO, SIGUE, CORTADO, DIRECTORIO, ALARGA, ALARGADO = 2, 3, 4, 5, 9, 13, 14, 15
DE_RELE, CERRADO, PIDE, ABIERTO, PRONTO = 3, 4, 5, 6, 9


def sha1(*trozos):
    return hashlib.sha1(b"".join(trozos)).digest()


class Salto:
    def __init__(self, para_mi, para_el, clave_mia, clave_suya):
        self.claves = clave_mia, clave_suya
        self.va, self.vuelve = hashlib.sha1(para_el), hashlib.sha1(para_mi)
        self.cifra, self.abre = (Cipher(algorithms.AES(clave), modes.CTR(bytes(16))).encryptor() for clave in (clave_suya, clave_mia))


class Circuito:
    """El lado de los repetidores: lo que Tor hace con un CREATE_FAST y con lo que viaja dentro."""

    def __init__(self, conexion, manera, guardado=b""):
        self.conexion, self.manera, self.guardado = conexion, manera, guardado
        self.cual, orden, cuerpo = self.lee()
        if orden != PIDE or not self.cual >> 31:
            raise AssertionError("no me pide un circuito: %d" % orden)
        suya, mia = cuerpo[:20], os.urandom(20)
        k = b"".join(sha1(suya, mia, bytes([i])) for i in range(5))
        self.saltos = [Salto(k[20:40], k[40:60], k[60:76], k[76:92])]
        self.claves = list(self.saltos[0].claves)
        self.manda(ABIERTO, mia + (k[:20] if manera.get("huella", True) else bytes(20)))
        self.ultimos, self.enviadas, self.acuses = [], 0, 0

    def lee(self):
        while len(self.guardado) < 514:
            trozo = self.conexion.recv(4096)
            if not trozo:
                raise OSError("cuelga")
            self.guardado += trozo
        una, self.guardado = self.guardado[:514], self.guardado[514:]
        return int.from_bytes(una[:4], "big"), una[4], una[5:]

    def manda(self, orden, cuerpo, cual=None):
        self.conexion.sendall((self.cual if cual is None else cual).to_bytes(4, "big") + celda(orden, cuerpo)[4:])

    def manda_dentro(self, mando, corriente, datos=b"", mide=None, sello=None, cual=None, quien=1, orden=DE_RELE):
        salto = self.saltos[quien - 1]
        cuerpo = bytes([mando, 0, 0]) + corriente.to_bytes(2, "big") + bytes(4) + (len(datos) if mide is None else mide).to_bytes(2, "big") + datos
        cuerpo = cuerpo.ljust(509, b"\0")
        salto.va.update(cuerpo)
        huella = salto.va.digest()
        if mando == DATOS:
            self.enviadas += 1
            if self.enviadas % 100 == 0:
                self.ultimos.append(huella)
        cuerpo = cuerpo[:5] + (sello or huella[:4]) + cuerpo[9:]
        for salto in self.saltos[quien - 1::-1]:
            cuerpo = salto.cifra.update(cuerpo)
        self.manda(orden, cuerpo, cual)

    def recibe_dentro(self):
        cual, orden, cuerpo = self.lee()
        if cual != self.cual or orden not in (DE_RELE, PRONTO):
            raise AssertionError("esto no va por el circuito: %d" % orden)
        for self.para, salto in enumerate(self.saltos, 1):
            cuerpo = salto.abre.update(cuerpo)
            if cuerpo[1:3] == b"\0\0":
                probada = salto.vuelve.copy()
                probada.update(cuerpo[:5] + bytes(4) + cuerpo[9:])
                if probada.digest()[:4] == cuerpo[5:9]:
                    salto.vuelve = probada
                    break
        else:
            raise AssertionError("la celda no cuadra")
        mide = int.from_bytes(cuerpo[9:11], "big")
        if mide > 498 or (orden == PRONTO) != (cuerpo[0] == ALARGA):
            raise AssertionError("la celda no va como debe")
        return cuerpo[0], int.from_bytes(cuerpo[3:5], "big"), cuerpo[11:11 + mide]

    def acuse(self):
        mando, corriente, datos = self.recibe_dentro()
        if mando == SIGUE and corriente:
            self.acuses += 1
        elif mando == SIGUE and datos != b"\1\0\x14" + self.ultimos.pop(0):
            raise AssertionError("el acuse no lleva la huella de la celda")
        return mando, corriente, datos

    def espera_mando(self, cual):
        mando = SIGUE
        while mando == SIGUE:
            mando, corriente, datos = self.acuse()
        if mando != cual:
            raise AssertionError("esperaba un %d y llega un %d" % (cual, mando))
        return corriente, datos

    def atiende(self, paginas):
        for _ in paginas:
            corriente, _ = self.espera_mando(DIRECTORIO)
            self.manda_dentro(CONECTADO, corriente)
            datos = b""
            while not datos.endswith(b"\r\n\r\n"):
                otra, trozo = self.espera_mando(DATOS)
                datos += trozo
            pagina = datos.decode()
            if otra != corriente or not pagina.startswith("GET ") or not pagina.endswith(" HTTP/1.0\r\n\r\n"):
                raise AssertionError("no entiendo lo que pide: %r" % datos)
            pagina = pagina.split()[1]
            if pagina in paginas:
                self.contesta(corriente, paginas[pagina])
            else:
                self.contesta(corriente, paginas["/tor/micro/d/"](pagina))

    def contesta(self, corriente, respuesta):
        if isinstance(respuesta, bytes):
            respuesta = b"HTTP/1.0 200 OK\r\nDate: Fri, 25 Dec 2026 09:41:09 GMT\r\nContent-Type: text/plain\r\n\r\n" + respuesta
        else:
            respuesta = respuesta[0]
        cada = self.manera.get("cada", 498)
        self.acuses = 0
        for i, desde in enumerate(range(0, len(respuesta), cada), 1):
            self.manda_dentro(DATOS, corriente, respuesta[desde:desde + cada], **self.manera.get("celdas", {}).get(i, {}))
            if i == self.manera.get("cierra"):
                self.manda(CERRADO, b"\x0b")
                return
            if self.manera.get("relleno") and i % 7 == 0:
                self.conexion.sendall(celda(0, os.urandom(509)))
            while i - self.acuses * 50 >= 500:
                self.acuse()
        self.manda_dentro(FIN, corriente, bytes([self.manera.get("motivo", 6)]))


def en_pem(clase, datos):
    letras = base64.b64encode(datos).decode()
    return "-----BEGIN %s-----\n%s\n-----END %s-----\n" % (clase, "\n".join(letras[i:i + 64] for i in range(0, len(letras), 64)), clase)


def firma(llave, huella):
    cuenta = llave.private_numbers()
    n, mide = cuenta.public_numbers.n, llave.key_size // 8
    return pow(int.from_bytes(b"\0\1" + b"\xff" * (mide - len(huella) - 3) + b"\0" + huella, "big"), cuenta.d, n).to_bytes(mide, "big")


def en_der(llave):
    return llave.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.PKCS1)


def fecha(dia, hora="12:00:00"):
    return "%s %s" % (datetime.date(1970, 1, 1) + datetime.timedelta(dia), hora)


class Autoridad:
    def __init__(self, nombre):
        self.nombre = nombre
        self.eterna, self.de_firmar = rsa.generate_private_key(65537, 3072), rsa.generate_private_key(65537, 2048)
        self.huella = sha1(en_der(self.eterna)).hex().upper()

    def certificado(self, caduca=HOY + 90, quien=None, firmante=None, llave=None):
        llave = llave or self.de_firmar
        cuerpo = "dir-key-certificate-version 3\nfingerprint %s\ndir-key-published %s\ndir-key-expires %s\ndir-identity-key\n%s" % (
            quien or self.huella, fecha(HOY - 30), fecha(caduca), en_pem("RSA PUBLIC KEY", en_der(self.eterna)))
        cuerpo += "dir-signing-key\n%sdir-key-crosscert\n%sdir-key-certification\n" % (
            en_pem("RSA PUBLIC KEY", en_der(llave)), en_pem("ID SIGNATURE", firma(llave, sha1(en_der(self.eterna)))))
        return cuerpo + en_pem("SIGNATURE", firma(firmante or self.eterna, sha1(cuerpo.encode())))

    def firma_mapa(self, mapa, quien=None, llave=None):
        llave = llave or self.de_firmar
        huella = hashlib.sha256((mapa + "directory-signature ").encode()).digest()
        return "directory-signature sha256 %s %s\n%s" % (quien or self.huella, sha1(en_der(llave)).hex().upper(), en_pem("SIGNATURE", firma(llave, huella)))


def mapa(repetidores=40, desde=HOY, hasta=HOY, clase="consensus", cabeza="network-status-version 3 microdesc", vecinos=(), pesos="Wbd=0 Wbe=0"):
    lineas = [cabeza, "vote-status " + clase, "consensus-method 38", "valid-after " + fecha(desde, "09:00:00"), "fresh-until " + fecha(desde, "10:00:00"),
              "valid-until " + fecha(hasta, "12:00:00"), "voting-delay 300 300", "params " + " ".join("Param%d=%d" % (i, i) for i in range(150))]
    for i in range(repetidores):
        marcas = ["BadExit Exit Fast Running Valid", "Exit Fast Guard Running Valid", "Fast Guard Running Valid", "Running Valid"][i % 4]
        lineas += ["r repetidor%d %s 2038-01-01 00:00:00 10.0.%d.%d 9001 0" % (i, base64.b64encode(os.urandom(20)).decode()[:27], i // 250, i % 250),
                   "m " + base64.b64encode(os.urandom(32)).decode()[:43], "s " + marcas, "v Tor 0.4.9.18", "pr Cons=1-2 Desc=1-4", "w Bandwidth=%d" % (i * 37)]
    lineas += [vecino.en_el_mapa() for vecino in vecinos]
    return "\n".join(lineas + ["directory-footer", "bandwidth-weights " + pesos]) + "\n"


def lista_de(autoridades):
    return "".join("%s %s\n" % (una.nombre, una.huella) for una in autoridades)
