import base64, os, re, shutil, socket, ssl, subprocess, sys, threading, time

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from repetidor53 import (HOY, PAPELES, PRESENTACION, RELLENO, RETO, SALUDO, Certificado, celda, disco_con, junta,
                         lista_de_verdad, papel, publica, renglon)

TOR, PUERTA, FALSO_UNO, FALSO_DOS, EN_2020 = range(9053, 9058)
BIEN = "Nos hemos presentado"
for sobra in os.listdir():
    if sobra.startswith("tor53_") and sobra.endswith((".txt", ".pem", ".img")):
        os.remove(sobra)


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "sistema.bin",
             "-initrd", nombre + ".img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1", *opciones],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)

    def arranca(self):
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)
        self.teclea("lanza tor", 3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=1):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc"}.get(letra, letra))
        self.pide("sendkey ret", pausa)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, veces=1, segundos=40):
        hasta = time.time() + segundos
        while time.time() < hasta:
            if self.dicho().count(frase) >= veces:
                return
            time.sleep(0.2)
        self.falla("no dice " + frase)

    def llama(self, vez, frase):
        if vez == 1:
            self.teclea("teclado 1", 0.5)
        self.pide("sendkey ret")
        if vez == 1:
            self.espera("tor pide permiso para conectarse")
            self.teclea("deja 1", 0.5)
            self.teclea("teclado 1", 0)
        self.espera("tor cerró la conexión: ", vez, 60)
        time.sleep(0.7)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 2)
        with open(self.nombre + ".mem", "rb") as f:
            memoria = f.read()
        se_ve = lambda esto: re.search(b"".join(re.escape(bytes([letra])) + b"." for letra in esto.encode("cp437")), memoria, re.S)
        if not se_ve(frase):
            self.falla("no está en la pantalla: " + frase)
        if frase != BIEN and se_ve(BIEN):
            self.falla("se ha presentado a quien no debía, y dice: " + frase)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit("%s: %s" % (self.nombre, por_que))

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        os.remove(self.nombre + ".mem")
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("tor ha tumbado a FalOS:\n" + self.dicho())


def pasa(origen, destino):
    try:
        while trozo := origen.recv(4096):
            destino.sendall(trozo)
    except OSError:
        pass
    for lado in (origen, destino):
        try:
            lado.close()
        except OSError:
            pass


def escucha(puerto, *maneras):
    puerta = socket.create_server(("127.0.0.1", puerto))

    def atiende():
        for manera in maneras:
            cliente = puerta.accept()[0]
            cliente.settimeout(30)
            threading.Thread(target=con_cuidado, args=(manera, cliente), daemon=True).start()

    threading.Thread(target=atiende, daemon=True).start()


def con_cuidado(manera, cliente):
    try:
        manera(cliente)
    except OSError:
        pass


def tal_cual(cliente):
    servidor = socket.create_connection(("127.0.0.1", TOR))
    threading.Thread(target=pasa, args=(servidor, cliente), daemon=True).start()
    pasa(cliente, servidor)


def en_medio(cliente):
    por_mi = DE_OTRO.contexto.wrap_socket(cliente, server_side=True)
    confiado = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    confiado.check_hostname, confiado.verify_mode = False, ssl.CERT_NONE
    servidor = confiado.wrap_socket(socket.create_connection(("127.0.0.1", TOR)))
    espiado = por_mi.recv(4096)
    servidor.sendall(espiado)
    while trozo := servidor.recv(4096):
        por_mi.sendall(trozo)


def repite(cliente, celdas, cada=16000, certificado=None):
    with (certificado or MIO).contexto.wrap_socket(cliente, server_side=True) as conexion:
        conexion.recv(4096)
        for i in range(0, len(celdas), cada):
            conexion.sendall(celdas[i:i + cada])
        if PRESENTACION in celdas[-509 - 1:-509]:
            ultima = b""
            while len(ultima) < 514:
                trozo = conexion.recv(4096)
                if not trozo:
                    return
                ultima += trozo
            presentaciones.append(ultima)
        try:
            conexion.unwrap()
        except OSError:
            pass


presentaciones = []
MIO, DE_OTRO, VIEJO = (Certificado("tor53_%s.pem" % cual, tope) for cual, tope in
                       (("mio", None), ("otro", None), ("viejo", ssl.TLSVersion.TLSv1_2)))
eterna, de_ahora, otra = (Ed25519PrivateKey.generate() for _ in range(3))
SUYO = papel(4, 1, publica(de_ahora), eterna, con_firmante=True)
ENLACE = papel(5, 3, MIO.huella, de_ahora)
PRINCIPIO = celda(SALUDO, b"\0\3\0\4\0\5", 2)
FINAL = celda(RETO, bytes(38)) + celda(PRESENTACION, bytes(4) + b"\4\4\x7f\0\0\1\1\4\4\x7f\0\0\1")


def con(*papeles, final=FINAL, cada=16000):
    return lambda cliente: repite(cliente, PRINCIPIO + celda(PAPELES, junta(papeles)) + final, cada)


def crudo(celdas, certificado=None):
    return lambda cliente: repite(cliente, celdas, certificado=certificado)


OTRO, EN_MEDIO, CADUCADO = "No me fío: no es el repetidor de la lista.", "No me fío: hay alguien en medio.", "su certificado ha caducado."
SIN_PAPELES, NO_SE_ENTIENDE, NO_CONOZCO = "No me fío: no enseña su llave.", "Lo que llega no se entiende. Cuelgo.", "habla un Tor que no conozco."
falsa_firma = SUYO[:-64] + otra.sign(SUYO[:-64])
UNO = [
    ("bueno", con((1, b"x" * 500), (2, b"y" * 400), (4, SUYO), (5, ENLACE), (7, b"z" * 160)), BIEN),
    ("bueno, a trocitos y con relleno", lambda cliente: repite(cliente, PRINCIPIO + celda(RELLENO, bytes(300)) + celda(PAPELES, junta([(4, SUYO), (5, ENLACE)]))
                                                              + celda(RELLENO, b"") + FINAL, 97), BIEN),
    ("con otra llave", con((4, papel(4, 1, publica(de_ahora), otra, con_firmante=True)), (5, ENLACE)), OTRO),
    ("dice ser él y no lo ha firmado", con((4, falsa_firma), (5, ENLACE)), OTRO),
    ("los papeles buenos en otro cifrado", con((4, SUYO), (5, papel(5, 3, DE_OTRO.huella, de_ahora))), EN_MEDIO),
    ("este cifrado, firmado por otro", con((4, SUYO), (5, papel(5, 3, MIO.huella, otra))), EN_MEDIO),
    ("caducó ayer", con((4, SUYO), (5, papel(5, 3, MIO.huella, de_ahora, horas=HOY * 24 - 1))), CADUCADO),
    ("caducó su llave", con((4, papel(4, 1, publica(de_ahora), eterna, horas=1000, con_firmante=True)), (5, ENLACE)), CADUCADO),
    ("se presenta sin papeles", crudo(PRINCIPIO + FINAL), SIN_PAPELES),
]
DOS = [
    ("falta el del cifrado", con((4, SUYO)), SIN_PAPELES),
    ("dos veces el mismo", con((4, SUYO), (4, SUYO), (5, ENLACE)), NO_SE_ENTIENDE),
    ("los papeles dos veces", crudo(PRINCIPIO + celda(PAPELES, junta([(4, SUYO), (5, ENLACE)])) * 2 + FINAL), NO_SE_ENTIENDE),
    ("algo obligatorio que no conozco", con((4, papel(4, 1, publica(de_ahora), eterna, con_firmante=True, extras=b"\0\1\x63\1x", cuantos_extras=1)),
                                            (5, ENLACE)), NO_SE_ENTIENDE),
    ("solo sabe la versión 3", crudo(celda(SALUDO, b"\0\1\0\3", 2) + FINAL), NO_CONOZCO),
    ("un papel más largo que la celda", crudo(PRINCIPIO + celda(PAPELES, b"\1\4\xff\xff" + SUYO) + FINAL), NO_SE_ENTIENDE),
    ("una celda enorme", crudo(PRINCIPIO + celda(RELLENO, bytes(60000)) + FINAL), NO_SE_ENTIENDE),
    ("cuelga al saludar", crudo(b""), NO_CONOZCO),
    ("TLS 1.2", crudo(b"", VIEJO), NO_CONOZCO),
]


def tor_de_verdad():
    carpeta = os.path.abspath("tor53_datos")
    shutil.rmtree(carpeta, ignore_errors=True)
    with open("tor53_rc.txt", "w") as f:
        f.write("""DataDirectory %s
TestingTorNetwork 1
Nickname decasa
Address 127.0.0.1
ORPort 127.0.0.1:%d IPv4Only
SocksPort 0
PublishServerDescriptor 0
AssumeReachable 1
ExitRelay 0
DirAuthority nadie orport=9 no-v2 127.0.0.1:9 ffffffffffffffffffffffffffffffffffffffff
Log info file %s
""" % (carpeta.replace("\\", "/"), TOR, os.path.abspath("tor53_tor.txt").replace("\\", "/")))
    proceso = subprocess.Popen([os.environ.get("TOR", "tor"), "-f", "tor53_rc.txt", "--defaults-torrc", os.devnull], stdout=subprocess.DEVNULL)
    huellas = os.path.join(carpeta, "fingerprint-ed25519")
    for _ in range(100):
        if os.path.exists(huellas) and open(huellas).read().endswith("\n"):
            return proceso, base64.b64decode(open(huellas).read().split()[1] + "=")
        time.sleep(0.2)
    proceso.kill()
    sys.exit("tor no arranca")


fallos = []


def prueba(o, visitas):
    def tarea():
        try:
            o.arranca()
            for vez, (que, _, frase) in enumerate(visitas, 1):
                o.llama(vez, frase)
                print("%s, %s: %s" % (o.nombre, que, frase))
            o.fuera()
        except SystemExit as fallo:
            fallos.append(fallo)
    hilo = threading.Thread(target=tarea)
    hilo.start()
    return hilo


tor, llave_de_tor = tor_de_verdad()
DE_VERDAD = [("el Tor de verdad", tal_cual, BIEN), ("alguien en medio del de verdad", en_medio, EN_MEDIO), ("y otra vez el de verdad", tal_cual, BIEN)]
try:
    with lista_de_verdad():
        disco_con(renglon("decasa", PUERTA, llave_de_tor), "tor53_a.img")
        disco_con(renglon("decasa", EN_2020, llave_de_tor), "tor53_d.img")
        disco_con(renglon("falso", FALSO_UNO, publica(eterna)), "tor53_b.img")
        disco_con(renglon("falso", FALSO_DOS, publica(eterna)), "tor53_c.img")
    subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
    escucha(PUERTA, *[manera for _, manera, _ in DE_VERDAD])
    escucha(EN_2020, tal_cual)
    escucha(FALSO_UNO, *[manera for _, manera, _ in UNO])
    escucha(FALSO_DOS, *[manera for _, manera, _ in DOS])
    hilos = [prueba(Ordenador("tor53_a"), DE_VERDAD), prueba(Ordenador("tor53_b"), UNO), prueba(Ordenador("tor53_c"), DOS),
             prueba(Ordenador("tor53_d", "-rtc", "base=2020-02-29T12:00:00"), [("con el reloj en 2020", tal_cual, "El reloj de este ordenador va atrasado. Cuelgo.")])]
    for hilo in hilos:
        hilo.join()
finally:
    tor.kill()
if fallos:
    sys.exit(fallos[0])
with open("tor53_tor.txt", encoding="utf-8", errors="replace") as f:
    buenas = f.read().count("Got good NETINFO cell")
if buenas != 2:
    sys.exit("Tor ha dado por buena la presentación %d veces, y tenían que ser 2" % buenas)
esperada = celda(PRESENTACION, bytes(4) + b"\4\4\x0a\0\2\2")
if len(presentaciones) != 2 or any(p[-514:] != esperada for p in presentaciones):
    sys.exit("la presentación cuenta algo de más: %r" % [p[-514:][:30] for p in presentaciones])
print("Tor da por buenas las dos presentaciones, y en la mía no va ni la hora ni mi dirección")
print("todo bien")
