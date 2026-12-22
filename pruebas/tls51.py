import datetime, http.server, ipaddress, os, re, socket, ssl, subprocess, sys, threading, time

from cryptography import x509
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, hmac, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.ciphers.aead import ChaCha20Poly1305

BUENO, ROTO, VIEJO, CORTADO, CAMBIA = range(8061, 8066)
LARGA = ("<h1>Por aquí nadie mira</h1>" + "".join("<p>Renglón %d" % i for i in range(3000)) + "<p>Hasta aquí").encode()
LLAVES = "tls51.llaves"
DESPEDIDA = 24

for sobra in (LLAVES, "tls51.pem"):
    if os.path.exists(sobra):
        os.remove(sobra)


def certificado():
    llave = ec.generate_private_key(ec.SECP256R1())
    nombre = x509.Name([x509.NameAttribute(x509.NameOID.COMMON_NAME, "tls51")])
    hoy = datetime.datetime.now(datetime.timezone.utc)
    papel = (x509.CertificateBuilder().subject_name(nombre).issuer_name(nombre)
             .public_key(llave.public_key()).serial_number(51)
             .not_valid_before(hoy - datetime.timedelta(1)).not_valid_after(hoy + datetime.timedelta(1))
             .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address("10.0.2.2"))]), False)
             .sign(llave, hashes.SHA256()))
    with open("tls51.pem", "wb") as f:
        f.write(llave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                    serialization.NoEncryption()))
        f.write(papel.public_bytes(serialization.Encoding.PEM))


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "sistema.bin",
             "-initrd", "disco.img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", *opciones],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=2):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot", "/": "shift-7", ":": "shift-dot"}.get(letra, letra))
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

    def en_pantalla(self, *frases):
        time.sleep(1.5)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 3)
        memoria = open(self.nombre + ".mem", "rb").read()
        for frase in frases:
            patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
            if not re.search(patron, memoria, re.S):
                self.falla("no está en la pantalla: " + frase)

    def exige(self, cumple, por_que):
        if not cumple:
            self.falla(por_que)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        print(self.dicho())
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("web ha tumbado a FalOS")


pedidas = []


class Sitio(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        pedidas.append((self.server.server_port, self.connection.version(), self.connection.cipher()[0],
                        dict(self.headers)))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(LARGA)


class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass

    def shutdown_request(self, conexion):
        try:
            conexion.unwrap().close()
        except OSError:
            conexion.close()


def sirve(puerto, tope):
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.load_cert_chain("tls51.pem")
    contexto.maximum_version = tope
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


def pasa(origen, destino):
    try:
        while trozo := origen.recv(4096):
            destino.sendall(trozo)
    except OSError:
        pass


def en_medio(puerto, toca):
    def atiende(cliente):
        with cliente, socket.create_connection(("127.0.0.1", BUENO)) as servidor:
            threading.Thread(target=pasa, args=(cliente, servidor), daemon=True).start()
            try:
                while True:
                    cabecera = lee(servidor, 5)
                    cuerpo = lee(servidor, int.from_bytes(cabecera[3:], "big"))
                    registro = toca(cabecera + cuerpo)
                    if registro is None:
                        break
                    cliente.sendall(registro)
            except (EOFError, OSError):
                pass
            time.sleep(1)

    escucha = socket.create_server(("127.0.0.1", puerto))

    def acepta():
        while True:
            threading.Thread(target=atiende, args=(escucha.accept()[0],), daemon=True).start()

    threading.Thread(target=acepta, daemon=True).start()


def etiqueta(secreto, nombre, cuantos):
    cuenta = hmac.HMAC(secreto, hashes.SHA256())
    cuenta.update(cuantos.to_bytes(2, "big") + bytes([6 + len(nombre)]) + b"tls13 " + nombre + b"\0\1")
    return cuenta.finalize()[:cuantos]


class Llave:
    def __init__(self, secreto):
        self.secreto = secreto
        self.caja = ChaCha20Poly1305(etiqueta(secreto, b"key", 32))
        self.iv = int.from_bytes(etiqueta(secreto, b"iv", 12), "big")
        self.vez = 0

    def nonce(self):
        self.vez += 1
        return (self.iv ^ self.vez - 1).to_bytes(12, "big")

    def abre(self, registro):
        return self.caja.decrypt(self.nonce(), registro[5:], registro[:5])

    def cierra(self, contenido):
        cabecera = b"\x17\x03\x03" + (len(contenido) + 16).to_bytes(2, "big")
        return cabecera + self.caja.encrypt(self.nonce(), contenido, cabecera)

    def siguiente(self):
        return Llave(etiqueta(self.secreto, b"traffic upd", 32))


class CambiaDeLlave:
    lee = manda = None

    def __call__(self, registro):
        if registro[0] != 23:
            return registro
        if self.lee is None:
            secretos = [renglon.split()[2] for renglon in open(LLAVES) if renglon.startswith("SERVER_TRAFFIC_SECRET_0")]
            self.lee = Llave(bytes.fromhex(secretos[-1]))
            self.manda = Llave(bytes.fromhex(secretos[-1]))
        try:
            claro = self.lee.abre(registro)
        except InvalidTag:
            self.lee = None
            return registro
        if claro[-1] != 23:
            return self.manda.cierra(claro)
        cambio = self.manda.cierra(b"\x18\x00\x00\x01\x00\x16")
        self.manda = self.manda.siguiente()
        return cambio + self.manda.cierra(claro + bytes(100))


def rompe(registro):
    if len(registro) < 5000:
        return registro
    return registro[:3000] + bytes([registro[3000] ^ 1]) + registro[3001:]


def prueba(o, puerto, *frases):
    o.pide("sendkey esc", 0.5)
    o.teclea("teclado 1", 1)
    antes = o.dicho().count("web cerró la conexión: ")
    for _ in range(40):
        o.pide("sendkey backspace", 0.03)
    o.teclea("https://10.0.2.2:%d" % puerto)
    o.espera("web pide permiso para conectarse", antes + 1)
    o.teclea("deja 1")
    empieza = time.time()
    o.espera("web cerró la conexión: ", antes + 1, 60)
    o.en_pantalla(*frases)
    return time.time() - empieza


certificado()
sirve(BUENO, ssl.TLSVersion.TLSv1_3)
sirve(VIEJO, ssl.TLSVersion.TLSv1_2)
en_medio(ROTO, rompe)
en_medio(CORTADO, lambda registro: None if len(registro) == DESPEDIDA else registro)
en_medio(CAMBIA, CambiaDeLlave())

o = Ordenador("tls51", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1")
o.teclea("lanza web", 3)
tarda = prueba(o, BUENO, "bytes, cifrada.", "Aún no compruebo que sea quien dice ser.",
               "Por aquí nadie mira", "Renglón 0")
o.exige(pedidas and pedidas[0][1:3] == ("TLSv1.3", "TLS_CHACHA20_POLY1305_SHA256"), "no va por TLS 1.3: %r" % pedidas)
o.exige(set(pedidas[0][3]) == {"Host"}, "web cuenta de más: %r" % pedidas)
print("una página de %d bytes cifrada con TLS 1.3 y el OpenSSL de Python, en %.1f s" % (len(LARGA), tarda))

prueba(o, CAMBIA, "bytes, cifrada.", "Por aquí nadie mira")
print("si el servidor cambia de llave a mitad, la sigue")

prueba(o, CORTADO, "se quedó a medias.")
print("si cortan antes de la despedida cifrada, lo dice")

prueba(o, ROTO, "alguien lo ha tocado. Lo tiro.")
print("con un solo bit cambiado por el camino, tira lo que llega")

pedidas.clear()
prueba(o, VIEJO, "No se cifra de una forma que yo sepa. No he pedido nada.")
o.exige(not pedidas, "ha pedido la página sin TLS 1.3")
print("a uno que solo sabe TLS 1.2 no le pide nada")
o.fuera()
print("todo bien")
