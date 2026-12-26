import base64, os, shutil, subprocess, sys, time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from circuito54 import Autoridad, en_der, lista_de, sha1
from repetidor53 import Ordenador, disco_con, lista_de_verdad, renglon

CARPETA = os.path.abspath("red54_datos")
EN_PEM = serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()
TRES = "Tu circuito de Tor, con tres repetidores"
Ordenador.BIEN = TRES, "Elegidos de 3."


def guarda(donde, contenido):
    with open(donde, "wb") as f:
        f.write(contenido)


class Tor:
    """Un Tor de verdad que hace de autoridad y de repetidor en una red de tres, sin salir de este ordenador.

    Cada uno en su propia 127.x: FalOS no pone en el mismo circuito a dos de la misma red.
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

    def arranca(self, todas):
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
ExitPolicy accept *:443
ContactInfo nadie
AuthoritativeDirectory 1
V3AuthoritativeDirectory 1
V3AuthVotingInterval 20
V3AuthVoteDelay 4
V3AuthDistDelay 4
TestingV3AuthInitialVotingInterval 20
TestingV3AuthInitialVoteDelay 4
TestingV3AuthInitialDistDelay 4
TestingDirAuthVoteGuard *
TestingDirAuthVoteExit *
Log notice file %s
%s""" % (self.carpeta.replace("\\", "/"), self.i, self.i, self.i, self.puerto, self.puerto, self.i, self.directorio, self.carpeta.replace("\\", "/") + "/dice.txt", todas))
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


shutil.rmtree(CARPETA, ignore_errors=True)
red = [Tor(i) for i in range(1, 4)]
extranas = [Autoridad("extrana%d" % i) for i in range(4)]
todas = "".join(tor.renglon() for tor in red)
try:
    for tor in red:
        tor.arranca(todas)
    hasta = time.time() + 100
    while not all(tor.mapa().count("\nr ") == 3 and tor.mapa().count("directory-signature ") == 3 for tor in red):
        if time.time() > hasta or any(tor.proceso.poll() is not None for tor in red):
            for tor in red:
                with open(os.path.join(tor.carpeta, "dice.txt"), encoding="utf-8", errors="replace") as f:
                    print(f.read()[-1500:])
            sys.exit("la red de Tor no se pone de acuerdo")
        time.sleep(1)
    print("tres Tor de verdad han votado su mapa")
    suyas = [tor.autoridad for tor in red]
    with lista_de_verdad():
        disco_con(red[0].en_mi_lista(), "red54_a.img", lista_de(suyas))
        disco_con(red[1].en_mi_lista(), "red54_b.img", lista_de(suyas + extranas))
    buena, desconfiada = Ordenador("red54_a"), Ordenador("red54_b")
    for ordenador in (buena, desconfiada):
        ordenador.arranca()
    buena.llama(1, TRES)
    desconfiada.llama(1, "a ese mapa le faltan firmas.")
    buena.llama(2, "Elegidos de 3. El mapa lo firman 3 de 3 autoridades.")
    for ordenador in (buena, desconfiada):
        ordenador.fuera()
finally:
    for tor in red:
        if hasattr(tor, "proceso"):
            tor.proceso.kill()
print("todo bien")
