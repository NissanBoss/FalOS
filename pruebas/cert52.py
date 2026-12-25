import http.server, os, re, socket, ssl, subprocess, sys, threading, time

from autoridad52 import Autoridad, disco_que_se_fia_de
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, hmac
from cryptography.hazmat.primitives.asymmetric import ec, rsa
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

BUENO, DE_RSA, DE_384, DE_OTRA, CADUCADO, PRONTO, SIN_RAIZ, SIN_FIRMA = range(8071, 8079)
LLAVES = "cert52.llaves"
CORTADA = "No he pedido nada."

for sobra in os.listdir():
    if sobra.startswith("cert52") and sobra.endswith((".llaves", ".pem", ".txt")):
        os.remove(sobra)


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "sistema.bin",
             "-initrd", "disco.img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1", *opciones],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)

    def arranca(self):
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)
        self.teclea("lanza web", 3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=2):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot", "/": "shift-7", ":": "shift-dot", "-": "slash"}.get(letra, letra))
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
            time.sleep(0.3)
        self.falla("no dice " + frase)

    def visita(self, direccion, *frases):
        self.pide("sendkey esc", 0.5)
        self.teclea("teclado 1", 1)
        antes = self.dicho().count("web cerró la conexión: ")
        for _ in range(40):
            self.pide("sendkey backspace", 0.03)
        self.teclea("https://" + direccion)
        self.espera("web pide permiso para conectarse", antes + 1)
        self.teclea("deja 1")
        self.espera("web cerró la conexión: ", antes + 1, 60)
        time.sleep(1.5)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 3)
        memoria = open(self.nombre + ".mem", "rb").read()
        for frase in frases:
            patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
            if not re.search(patron, memoria, re.S):
                self.falla("no está en la pantalla: " + frase)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("web ha tumbado a FalOS:\n" + self.dicho())


pedidas = []


class Sitio(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        pedidas.append(self.server.server_port)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"<h1>La web de verdad</h1>")


class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass

    def shutdown_request(self, conexion):
        try:
            conexion.unwrap().close()
        except OSError:
            conexion.close()


def sirve(puerto, autoridad, llave=None, **como):
    archivo = "cert52_%d.pem" % puerto
    autoridad.da(archivo, llave, **como)
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.load_cert_chain(archivo)
    contexto.keylog_filename = LLAVES
    servidor = Servidor(("127.0.0.1", puerto), Sitio)
    servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True, do_handshake_on_connect=False)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()


def lee(conexion, cuantos):
    leido = b""
    while len(leido) < cuantos:
        trozo = conexion.recv(cuantos - len(leido))
        if not trozo:
            raise EOFError
        leido += trozo
    return leido


def etiqueta(secreto, nombre, cuantos):
    cuenta = hmac.HMAC(secreto, hashes.SHA256())
    cuenta.update(cuantos.to_bytes(2, "big") + bytes([6 + len(nombre)]) + b"tls13 " + nombre + b"\0\1")
    return cuenta.finalize()[:cuantos]


def la_suya(cabecera, cuerpo):
    with open(LLAVES) as llaves:
        secretos = [bytes.fromhex(r.split()[2]) for r in llaves if r.startswith("SERVER_HANDSHAKE_TRAFFIC_SECRET")]
    for secreto in reversed(secretos):
        caja, iv = ChaCha20Poly1305(etiqueta(secreto, b"key", 32)), etiqueta(secreto, b"iv", 12)
        try:
            caja.decrypt(iv, cuerpo, cabecera)
            return caja, int.from_bytes(iv, "big")
        except InvalidTag:
            pass
    raise EOFError


tocadas = []


def cambia_la_firma():
    def atiende(cliente):
        with cliente, socket.create_connection(("127.0.0.1", BUENO)) as servidor:
            def ida():
                try:
                    while trozo := cliente.recv(4096):
                        servidor.sendall(trozo)
                except OSError:
                    pass
            threading.Thread(target=ida, daemon=True).start()
            caja, vez = None, 0
            try:
                while True:
                    cabecera = lee(servidor, 5)
                    cuerpo = lee(servidor, int.from_bytes(cabecera[3:], "big"))
                    if cabecera[0] == 23:
                        if caja is None:
                            caja, iv = la_suya(cabecera, cuerpo)
                        try:
                            nonce = (iv ^ vez).to_bytes(12, "big")
                            claro = bytearray(caja.decrypt(nonce, cuerpo, cabecera))
                            vez += 1
                            if claro[0] == 15:
                                claro[-2] ^= 1
                                tocadas.append(vez)
                            cuerpo = caja.encrypt(nonce, bytes(claro), cabecera)
                        except InvalidTag:
                            pass
                    cliente.sendall(cabecera + cuerpo)
            except (EOFError, OSError):
                pass

    escucha = socket.create_server(("127.0.0.1", SIN_FIRMA))

    def acepta():
        while True:
            threading.Thread(target=atiende, args=(escucha.accept()[0],), daemon=True).start()

    threading.Thread(target=acepta, daemon=True).start()


raiz = Autoridad("Raiz de prueba")
medio = Autoridad("Medio de prueba", encima=raiz)
sirve(BUENO, medio)
sirve(DE_RSA, medio, rsa.generate_private_key(65537, 3072))
sirve(DE_384, raiz, ec.generate_private_key(ec.SECP384R1()))
sirve(DE_OTRA, medio, para="10.0.2.3")
sirve(CADUCADO, medio, desde=-20, hasta=-2)
sirve(PRONTO, medio, desde=3)
sirve(SIN_RAIZ, Autoridad("Raiz de prueba"))
cambia_la_firma()

with disco_que_se_fia_de(raiz):
    pass
uno, dos, viejo, futuro = (Ordenador("cert52_a"), Ordenador("cert52_b"), Ordenador("cert52_c", "-rtc", "base=2020-02-29T12:00:00"),
                           Ordenador("cert52_d", "-rtc", "base=2099-12-31T12:00:00"))
fallos = []


def a_la_vez(*tareas):
    hilos = [threading.Thread(target=tarea) for tarea in tareas]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()


def prueba(o, *visitas):
    def tarea():
        try:
            o.arranca()
            for puerto, frase, renglon in visitas:
                o.visita("10.0.2.2:%d" % puerto, frase, renglon)
                print("%s, puerto %d: %s" % (o.nombre, puerto, frase))
            o.fuera()
        except (SystemExit, Exception) as fallo:
            o.qemu.kill()
            fallos.append(fallo)
    return tarea


BIEN = "Es quien dice ser. Lo firma Raiz de prueba"
a_la_vez(prueba(uno, (BUENO, BIEN, "La web de verdad"), (DE_RSA, BIEN, "La web de verdad"), (DE_384, BIEN, "La web de verdad"),
                (SIN_FIRMA, "No me fío: enseña un certificado que no es suyo.", CORTADA)),
         prueba(dos, (DE_OTRA, "No me fío: su certificado es de otra web.", CORTADA),
                (CADUCADO, "No me fío: su certificado ha caducado, o caduca hoy.", CORTADA),
                (PRONTO, "No me fío: su certificado aún no vale.", CORTADA),
                (SIN_RAIZ, "No me fío: nadie que conozca responde por ella.", CORTADA)),
         prueba(viejo, (BUENO, "El reloj de este ordenador va atrasado", CORTADA)),
         prueba(futuro, (BUENO, "No me fío: nadie que conozca responde por ella.", CORTADA)))
if fallos:
    sys.exit(fallos[0])
if sorted(pedidas) != [BUENO, DE_RSA, DE_384]:
    sys.exit("ha pedido páginas a quien no debía: %r" % pedidas)
if not tocadas:
    sys.exit("no se llegó a tocar la firma")
print("solo ha pedido la página a los tres buenos")
print("todo bien")
