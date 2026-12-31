import base64, http.server, os, subprocess, sys, threading, time

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from circuito54 import lista_de
from repetidor53 import disco_con, lista_de_verdad
from servicio58 import LlaveEd, direccion
from torres56 import CARPETA, DeTor, nombres, sale_a_otro_sitio, tres_que_votan

PUERTO, DNS = 8061, 8354
SECRETO = "lo que solo se cuenta dentro de Tor"
LARGA = 400000
for sobra in "onion58.txt", "onion58.pcap":
    if os.path.exists(sobra):
        os.remove(sobra)

preguntados, visitas = [], []


class Sitio(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        visitas.append((self.path, self.headers["Host"]))
        cuerpo = ("<h1>Hola desde dentro</h1><p>" + SECRETO).encode()
        if self.path == "/larga":
            cuerpo += b"<p>" + b"palabra " * (LARGA // 8) + b"<p>fin"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)


class Escondido:
    """Un Tor de verdad con dos .onion dentro: uno abierto y otro que pide llave."""

    def __init__(self, red):
        self.carpeta = os.path.join(CARPETA, "escondido")
        cerrado = os.path.join(self.carpeta, "cerrado", "authorized_clients")
        os.makedirs(cerrado)
        with open(os.path.join(cerrado, "alguien.auth"), "w") as f:
            f.write("descriptor:x25519:" + base64.b32encode(X25519PrivateKey.generate().public_key().public_bytes_raw()).decode().rstrip("="))
        ajustes, donde = os.path.join(self.carpeta, "torrc"), self.carpeta.replace("\\", "/")
        with open(ajustes, "w") as f:
            f.write("DataDirectory %s/datos\nTestingTorNetwork 1\nSocksPort 0\nLog notice file %s/dice.txt\n" % (donde, donde))
            for cual in "abierto", "cerrado":
                f.write("HiddenServiceDir %s/%s\nHiddenServicePort 80 127.0.0.1:%d\n" % (donde, cual, PUERTO))
            f.write("".join(tor.renglon() for tor in red[:3]))
        self.proceso = subprocess.Popen([os.environ.get("TOR", "tor"), "-f", ajustes, "--defaults-torrc", os.devnull], stdout=subprocess.DEVNULL)

    def nombre(self, cual):
        with open(os.path.join(self.carpeta, cual, "hostname")) as f:
            return f.read().strip()

    def arrancado(self):
        dice = os.path.join(self.carpeta, "dice.txt")
        if not os.path.exists(dice):
            return False
        with open(dice, encoding="utf-8", errors="replace") as f:
            return "Bootstrapped 100%" in f.read()


threading.Thread(target=nombres, args=(DNS, preguntados), daemon=True).start()
servidor = http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), Sitio)
threading.Thread(target=servidor.serve_forever, daemon=True).start()
with open("onion58_dns.txt", "w") as f:
    f.write("nameserver 127.0.0.1:%d\n" % DNS)
DE_LA_RED = """
ExitPolicyRejectPrivate 0
TestingDirAuthVoteHSDir *
ServerDNSResolvConfFile %s
ServerDNSDetectHijacking 0
ServerDNSSearchDomains 0
ServerDNSAllowBrokenConfig 1
""" % os.path.abspath("onion58_dns.txt").replace("\\", "/")

with tres_que_votan(DE_LA_RED, sin_voto=3) as red:
    with lista_de_verdad():
        disco_con(red[0].en_mi_lista(), "onion58.img", lista_de([tor.autoridad for tor in red[:3]]))
    escondido = Escondido(red)
    o = DeTor("onion58", "-object", "filter-dump,id=f1,netdev=n1,file=onion58.pcap")
    try:
        hasta = time.time() + 90
        while not escondido.arrancado():
            if time.time() > hasta:
                sys.exit("el Tor de los .onion no arranca")
            time.sleep(1)
        o.arranca()
        time.sleep(25)
        o.llama(1, "Abre web: ya va por aquí.")
        o.ordena("lanza web", 2)
        abierto, cerrado = escondido.nombre("abierto"), escondido.nombre("cerrado")
        o.visita(abierto, "por Tor y cifrada hasta él.", "Es quien dice ser: su dirección es su llave.", "Hola desde dentro", segundos=200)
        o.visita(abierto + "/larga", "por Tor y cifrada hasta él.", permiso=None, segundos=120)
        o.visita(cerrado, "Ese .onion solo deja entrar con una llave.", segundos=120)
        o.visita(direccion(LlaveEd(os.urandom(32)).publica), "Ese .onion no está: nadie ha publicado cómo llegar.", segundos=120)
        o.visita(("b" if abierto[0] == "a" else "a") + abierto[1:], "Esa dirección .onion está mal escrita.")
        o.visita("nadie.onion", "Esa dirección .onion está mal escrita.")
        o.visita("pagina.prueba:%d/fuera" % PUERTO, "por Tor y sin cifrar.", "Hola desde dentro")
        o.visita("http://www." + abierto + "/otra", "por Tor y cifrada hasta él.", segundos=120)
        escondido.proceso.kill()
        acabadas = o.cuenta("web acabó por Tor: ")
        o.visita(abierto + "/no", "Está publicado, pero no ha venido. Intro, y otra vez.|Por ahí no se llega. Intro, y va por otro camino.", segundos=280)
        intentos = o.cuenta("web acabó por Tor: ") - acabadas
        if intentos not in (2, 3):
            o.falla("web se ha rendido a la %d" % intentos)
        print("lo ha intentado %d veces por su cuenta antes de decirlo" % intentos)
        fuera = sale_a_otro_sitio("onion58.pcap", red[0].puerto)
        if fuera:
            o.falla("ha salido algo que no iba al primer repetidor: %r" % fuera)
        o.ordena("para 1", 1)
        o.ordena("red directa", 1)
        o.espera("red: directa")
        o.no_pide(abierto)
        o.no_pide("https://otra.nadie.onion.:443/algo")
        o.ordena("para 2", 1.5)
        if SECRETO.encode() in o.memoria():
            o.falla("queda en la memoria lo que llegó por Tor")
        o.fuera()
    finally:
        o.qemu.kill()
        escondido.proceso.kill()

if visitas != [("/", abierto), ("/larga", abierto), ("/fuera", "pagina.prueba:%d" % PUERTO), ("/otra", "www." + abierto)]:
    sys.exit("al servidor le ha llegado otra cosa: %r" % visitas)
if any("onion" in nombre for nombre in preguntados):
    sys.exit("un .onion ha salido de Tor: %r" % preguntados)
print("todo bien")
