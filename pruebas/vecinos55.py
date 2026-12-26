import base64, hashlib, hmac, os

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey

from circuito54 import (ABIERTO, ALARGA, ALARGADO, CERRADO, CONECTADO, CORTADO, DATOS, DE_RELE, DIRECTORIO, FIN, PRONTO,
                        Circuito, Salto)

PESOS = "Wbd=209 Wbe=0 Wbg=3874 Wbm=10000 Wed=9582 Wee=10000 Weg=9582 Wem=10000 Wgg=6126 Wgm=6126 Wmd=209 Wme=0 Wmg=3874 Wmm=10000"
MARCA = b"ntor-curve25519-sha256-1"


def en_64(letras):
    return base64.b64encode(letras).decode().rstrip("=")


def cifra(clave, letras):
    return hmac.new(clave, letras, hashlib.sha256).digest()


def ntor(huella, llave, suya, y=None, mal=False):
    """Lo que contesta un repetidor y las claves que salen, según la especificación de Tor."""
    y = y or X25519PrivateKey.generate()
    b, mia = llave.public_key().public_bytes_raw(), y.public_key().public_bytes_raw()
    cliente = X25519PublicKey.from_public_bytes(suya)
    entrada = y.exchange(cliente) + llave.exchange(cliente) + huella + b + suya + mia + MARCA
    prueba = cifra(MARCA + b":verify", entrada)
    firma = cifra(MARCA + b":mac", prueba + huella + b + mia + suya + MARCA + b"Server")
    semilla, claves, trozo = cifra(MARCA + b":key_extract", entrada), b"", b""
    for i in (1, 2, 3):
        trozo = cifra(semilla, trozo + MARCA + b":key_expand" + bytes([i]))
        claves += trozo
    return mia + (bytes(32) if mal else firma), claves[:72]


class Vecino:
    def __init__(self, i, ip, marcas="Fast Running Valid", ancho=1000, familia=None, salidas="accept 80,443", huella=None, puerto=9001):
        self.nombre, self.ip, self.marcas, self.ancho, self.puerto = "vecino%d" % i, ip, marcas, ancho, puerto
        self.familia, self.salidas = familia, salidas
        self.huella, self.eterna = huella or os.urandom(20), os.urandom(32)
        self.llave = X25519PrivateKey.generate()

    def ficha(self):
        lineas = ["onion-key", "ntor-onion-key " + en_64(self.llave.public_key().public_bytes_raw())]
        if self.familia:
            lineas.append("family-ids " + self.familia)
        if self.salidas:
            lineas.append("p " + self.salidas)
        return "\n".join(lineas + ["id ed25519 " + en_64(self.eterna)]) + "\n"

    def su_huella(self):
        return hashlib.sha256(self.ficha().encode()).digest()

    def en_el_mapa(self):
        return "\n".join(["r %s %s 2038-01-01 00:00:00 %s %d 0" % (self.nombre, en_64(self.huella), self.ip, self.puerto),
                          "m " + en_64(self.su_huella()), "s " + self.marcas, "v Tor 0.4.9.18", "w Bandwidth=%d" % self.ancho])


class Camino(Circuito):
    """Un solo ordenador que hace de los tres repetidores, y comprueba lo que FalOS le pide a cada uno."""

    def __init__(self, conexion, manera, vecinos, guardado=b""):
        super().__init__(conexion, manera, guardado)
        self.vecinos = {vecino.huella: vecino for vecino in vecinos}
        self.pasos = []

    def exige(self, bien, que):
        if not bien:
            raise AssertionError(que)

    def alarga(self, datos):
        manera = self.manera
        self.exige(self.para == len(self.saltos), "no se lo pide al último")
        self.exige(datos[:3] == b"\3\0\6" and datos[9:11] == b"\2\x14" and datos[31:33] == b"\3\x20", "no dice bien a quién alargar")
        self.exige(datos[65:69] == b"\0\2\0\x54" and len(datos) == 153, "no pide ntor")
        vecino = self.vecinos[datos[11:31]]
        self.exige(datos[69:89] == vecino.huella and datos[33:65] == vecino.eterna, "mezcla dos repetidores")
        self.exige(".".join(map(str, datos[3:7])) == vecino.ip and int.from_bytes(datos[7:9], "big") == vecino.puerto, "la dirección es otra")
        self.exige(datos[89:121] == vecino.llave.public_key().public_bytes_raw(), "la llave es otra")
        self.pasos.append(vecino)
        contesta, claves = ntor(vecino.huella, vecino.llave, datos[121:], mal=manera.get("mal_en") == len(self.saltos) + 1)
        quien = len(self.saltos)
        if manera.get("habla_el_primero") and quien == 2:
            quien = 1
        self.manda_dentro(ALARGADO, 0, b"\0\x40" + contesta, quien=quien, orden=PRONTO if manera.get("pronto") else DE_RELE)
        self.saltos.append(Salto(claves[:20], claves[20:40], claves[40:56], claves[56:]))
        self.claves += self.saltos[-1].claves

    def hasta_tres(self):
        while len(self.saltos) < 3:
            mando, _, datos = self.acuse()
            if mando == ALARGA:
                self.alarga(datos)
            elif mando != FIN:
                raise AssertionError("esperaba que alargara y llega un %d" % mando)

    def el_tercero(self, dice):
        corriente, _ = self.espera_mando(DIRECTORIO)
        self.exige(self.para == 3, "no le habla al tercero")
        if dice is None:
            self.manda_dentro(FIN, corriente, b"\x0e", quien=3)
            return
        self.manda_dentro(CONECTADO, corriente, quien=3)
        self.espera_mando(DATOS)
        self.exige(self.para == 3, "la pregunta la lee otro")
        self.manda_dentro(DATOS, corriente, b"HTTP/1.0 200 OK\r\nX-Your-Address-Is: %s\r\n\r\nrouter\n" % dice.encode(), quien=self.manera.get("contesta", 3))
        self.manda_dentro(FIN, corriente, b"\6", quien=3)
