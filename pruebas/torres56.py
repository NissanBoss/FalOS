import base64, contextlib, os, re, shutil, socket, struct, subprocess, sys, time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from circuito54 import Autoridad, en_der, sha1
from repetidor53 import Ordenador, renglon

CARPETA = os.path.abspath("red54_datos")
EN_PEM = serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()
SALIDAS = "reject *:8059, accept *:*"


def guarda(donde, contenido):
    with open(donde, "wb") as f:
        f.write(contenido)


class Tor:
    """Un Tor de verdad que hace de autoridad y de repetidor en una red de tres, sin salir de este ordenador.

    Cada uno en su propia 127.x: FalOS no pone en el mismo circuito a dos de la misma red.
    """

    AJUSTES = """AuthoritativeDirectory 1
V3AuthoritativeDirectory 1
V3AuthVotingInterval 20
V3AuthVoteDelay 4
V3AuthDistDelay 4
TestingV3AuthInitialVotingInterval 20
TestingV3AuthInitialVoteDelay 4
TestingV3AuthInitialDistDelay 4
TestingDirAuthVoteGuard *
TestingDirAuthVoteExit *
"""

    def __init__(self, i):
        self.i, self.autoridad = i, Autoridad("aut%d" % i)
        self.carpeta = os.path.join(CARPETA, "aut%d" % i)
        self.puerto, self.directorio = 9070 + i, 9080 + i
        llaves = os.path.join(self.carpeta, "keys")
        os.makedirs(llaves)
        de_siempre = rsa.generate_private_key(65537, 1024)
        self.huella = sha1(en_der(de_siempre)).hex().upper()
        guarda(os.path.join(llaves, "secret_id_key"), de_siempre.private_bytes(*EN_PEM))
        guarda(os.path.join(llaves, "authority_signing_key"), self.autoridad.de_firmar.private_bytes(*EN_PEM))
        guarda(os.path.join(llaves, "authority_certificate"), self.autoridad.certificado().encode())

    def renglon(self):
        return "DirAuthority aut%d orport=%d no-v2 v3ident=%s 127.%d.0.1:%d %s\n" % (
            self.i, self.puerto, self.autoridad.huella, self.i, self.directorio, self.huella)

    def arranca(self, todas, mas=""):
        ajustes = os.path.join(self.carpeta, "torrc")
        with open(ajustes, "w") as f:
            f.write("""DataDirectory %s
TestingTorNetwork 1
Nickname aut%d
Address 127.%d.0.1
ORPort 127.%d.0.1:%d IPv4Only
ORPort 127.0.0.1:%d IPv4Only NoAdvertise
DirPort 127.%d.0.1:%d IPv4Only
SocksPort 0
AssumeReachable 1
ExitRelay 1
ExitPolicy %s
ContactInfo nadie
%sLog notice file %s
%s""" % (self.carpeta.replace("\\", "/"), self.i, self.i, self.i, self.puerto, self.puerto, self.i, self.directorio, SALIDAS, self.AJUSTES, self.carpeta.replace("\\", "/") + "/dice.txt", todas + mas.replace("{i}", str(self.i))))
        self.proceso = subprocess.Popen([os.environ.get("TOR", "tor"), "-f", ajustes, "--defaults-torrc", os.devnull], stdout=subprocess.DEVNULL)

    def eterna(self):
        with open(os.path.join(self.carpeta, "fingerprint-ed25519")) as f:
            return base64.b64decode(f.read().split()[1] + "=")

    def en_mi_lista(self):
        return renglon("aut%d" % self.i, self.puerto, self.eterna(), bytes.fromhex(self.huella))

    def mapa(self):
        donde = os.path.join(self.carpeta, "cached-microdesc-consensus")
        if not os.path.exists(donde):
            return ""
        with open(donde, encoding="ascii") as f:
            return f.read()


class SinVoto(Tor):
    AJUSTES = ""


@contextlib.contextmanager
def tres_que_votan(mas="", sin_voto=0):
    shutil.rmtree(CARPETA, ignore_errors=True)
    red = [Tor(i) for i in range(1, 4)] + [SinVoto(i) for i in range(4, 4 + sin_voto)]
    todas = "".join(tor.renglon() for tor in red[:3])
    try:
        for tor in red:
            tor.arranca(todas, mas)
        hasta = time.time() + 100
        while not all(tor.mapa().count("\nr ") == len(red) and tor.mapa().count("directory-signature ") == 3 for tor in red):
            if time.time() > hasta or any(tor.proceso.poll() is not None for tor in red):
                for tor in red:
                    with open(os.path.join(tor.carpeta, "dice.txt"), encoding="utf-8", errors="replace") as f:
                        print(f.read()[-1500:])
                sys.exit("la red de Tor no se pone de acuerdo")
            time.sleep(1)
        print("tres Tor de verdad han votado su mapa")
        yield red
    finally:
        for tor in red:
            if hasattr(tor, "proceso"):
                tor.proceso.kill()


def tramas(archivo):
    with open(archivo, "rb") as f:
        letras = f.read()
    i = 24
    while i + 16 <= len(letras):
        mide = struct.unpack("<I", letras[i + 8:i + 12])[0]
        yield letras[i + 16:i + 16 + mide]
        i += 16 + mide


def sale_a_otro_sitio(archivo, puerta):
    """Lo que FalOS ha mandado y no iba a su primer repetidor. El DHCP y el ARP no cuentan: no pasan del router."""
    fuera = []
    for trama in tramas(archivo):
        if trama[6:8] in (b"\x52\x55", b"\x52\x56") or trama[12:14] == b"\x08\x06":
            continue
        ip = trama[14:]
        puerto = struct.unpack(">H", ip[22:24])[0] if len(ip) > 24 else 0
        if ip[9] == 17 and puerto == 67 or ip[9] == 6 and ip[16:20] == b"\x0a\0\2\2" and puerto == puerta:
            continue
        fuera.append((ip[9], ".".join(map(str, ip[16:20])), puerto))
    return fuera


def nombres(puerto, preguntados):
    """El DNS de los Tor de prueba. Si FalOS preguntase por su cuenta, no sería aquí."""
    puerta = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    puerta.bind(("127.0.0.1", puerto))
    while True:
        try:
            pregunta, quien = puerta.recvfrom(4096)
        except OSError:
            continue
        i, partes = 12, []
        while pregunta[i]:
            partes.append(pregunta[i + 1:i + 1 + pregunta[i]].decode())
            i += pregunta[i] + 1
        nombre, clase = ".".join(partes).lower(), struct.unpack(">H", pregunta[i + 1:i + 3])[0]
        preguntados.append(nombre)
        esta = nombre.endswith(".prueba")
        una = esta and clase == 1
        puerta.sendto(pregunta[:2] + (b"\x81\x80" if esta else b"\x81\x83") + b"\0\1" + struct.pack(">H", una) + bytes(4) + pregunta[12:i + 5]
                      + (b"\xc0\x0c\0\1\0\1\0\0\0\x3c\0\4\x7f\0\0\1" if una else b""), quien)


def se_ve(frase, memoria):
    return any(re.search(b"".join(re.escape(bytes([letra])) + b"." for letra in una.encode("cp437")), memoria, re.S) for una in frase.split("|"))


class DeTor(Ordenador):
    def teclea(self, texto, pausa=1):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot", "/": "shift-7", ":": "shift-dot"}.get(letra, letra))
        self.pide("sendkey ret", pausa)

    def ordena(self, texto, pausa=1):
        self.pide("sendkey esc", 0.4)
        self.teclea(texto, pausa)

    def en_pantalla(self, *frases, segundos=20):
        hasta = time.time() + segundos
        while True:
            memoria = self.memoria()
            faltan = [frase for frase in frases if not se_ve(frase, memoria)]
            if not faltan:
                return memoria
            if time.time() > hasta:
                self.falla("no está en la pantalla: " + faltan[0])

    def borra_la_direccion(self):
        for _ in range(72):
            self.pide("sendkey backspace", 0.03)

    def visita(self, direccion, *frases, permiso="deja 2", segundos=60):
        self.ordena("teclado 2", 0.4)
        self.borra_la_direccion()
        pedidos, acabados = self.cuenta("web pide permiso para ir por Tor"), self.cuenta("web acabó por Tor: ")
        self.teclea(direccion, 0)
        if permiso:
            self.espera("web pide permiso para ir por Tor", pedidos + 1)
            self.teclea(permiso, 0.3)
        if permiso != "niega 2":
            self.espera("web acabó por Tor: ", acabados + 1, segundos)
        self.en_pantalla(*frases, segundos=segundos)
        print("%s: %s" % (direccion, frases[0]))

    def no_pide(self, direccion):
        van = self.cuenta("web pide permiso ")
        self.ordena("teclado 2", 0.4)
        self.borra_la_direccion()
        self.teclea(direccion)
        self.en_pantalla("Los .onion solo existen dentro de Tor.")
        if self.cuenta("web pide permiso ") != van:
            self.falla("ha querido salir a buscar %s" % direccion)
        print("%s: ni lo intenta" % direccion)
