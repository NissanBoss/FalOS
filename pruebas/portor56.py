import http.server, os, re, socket, ssl, struct, sys, threading, time

import autoridad52
from circuito54 import lista_de
from repetidor53 import Ordenador, disco_con, lista_de_verdad
from torres56 import tres_que_votan

A_LAS_CLARAS, CIFRADA, SIN_SALIDA, CALLADO, DNS = 8056, 8057, 8059, 8058, 8353
SECRETO = "lo que nadie de por medio debe leer"
LARGA = 700000
for sobra in "portor56.txt", "portor56.pcap":
    if os.path.exists(sobra):
        os.remove(sobra)

preguntados, visitas = [], []


class Sitio(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        visitas.append((self.server.server_port, self.path, self.headers["Host"]))
        cuerpo = ("<h1>Hola por Tor</h1><p>" + SECRETO).encode()
        if self.path == "/larga":
            cuerpo += b"<p>" + b"palabra " * (LARGA // 8) + b"<p>fin"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)


class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass


def sirve(puerto, contexto=None):
    servidor = Servidor(("127.0.0.1", puerto), Sitio)
    if contexto:
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True, do_handshake_on_connect=False)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()


def nombres():
    """El DNS de los tres Tor. Si FalOS preguntase por su cuenta, no sería aquí."""
    puerta = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    puerta.bind(("127.0.0.1", DNS))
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

    def visita(self, direccion, *frases, permiso="deja 2", segundos=60):
        self.ordena("teclado 2", 0.4)
        for _ in range(48):
            self.pide("sendkey backspace", 0.03)
        pedidos, acabados = self.cuenta("web pide permiso para ir por Tor"), self.cuenta("web acabó por Tor: ")
        self.teclea(direccion, 0)
        if permiso:
            self.espera("web pide permiso para ir por Tor", pedidos + 1)
            self.teclea(permiso, 0.3)
        if permiso != "niega 2":
            self.espera("web acabó por Tor: ", acabados + 1, segundos)
        self.en_pantalla(*frases)
        print("%s: %s" % (direccion, frases[0]))

    def no_pide(self, direccion):
        van = self.cuenta("web pide permiso ")
        self.ordena("teclado 2", 0.4)
        for _ in range(48):
            self.pide("sendkey backspace", 0.03)
        self.teclea(direccion)
        self.en_pantalla("Los .onion aún no sé abrirlos.")
        if self.cuenta("web pide permiso ") != van:
            self.falla("ha querido salir a buscar %s" % direccion)
        print("%s: ni lo intenta" % direccion)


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


threading.Thread(target=nombres, daemon=True).start()
raiz = autoridad52.Autoridad("Raiz de prueba")
raiz.da("portor56.pem", para="segura.prueba")
contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
contexto.load_cert_chain("portor56.pem")
sirve(A_LAS_CLARAS)
sirve(CIFRADA, contexto)
with open("portor56_dns.txt", "w") as f:
    f.write("nameserver 127.0.0.1:%d\n" % DNS)
DE_LA_RED = """
ExitPolicyRejectPrivate 0
ServerDNSResolvConfFile %s
ServerDNSDetectHijacking 0
ServerDNSSearchDomains 0
ServerDNSAllowBrokenConfig 1
""" % os.path.abspath("portor56_dns.txt").replace("\\", "/")

with tres_que_votan(DE_LA_RED) as red:
    puerta = red[0].puerto
    with lista_de_verdad(), autoridad52.disco_que_se_fia_de(raiz):
        disco_con(red[0].en_mi_lista(), "portor56.img", lista_de([tor.autoridad for tor in red]))
    o = DeTor("portor56", "-object", "filter-dump,id=f1,netdev=n1,file=portor56.pcap")
    try:
        o.arranca()
        o.llama(1, "Abre web: ya va por aquí.")
        o.ordena("lanza web", 2)
        o.en_pantalla("Vas por Tor.")
        o.visita("pagina.prueba:%d" % A_LAS_CLARAS, "por Tor y sin cifrar.", "Quien lleve el tercer repetidor ha podido leerla.", "Hola por Tor")
        o.visita("pagina.prueba:%d/otra" % A_LAS_CLARAS, "por Tor y sin cifrar.", permiso=None)
        o.visita("https://segura.prueba:%d" % CIFRADA, "cifrada y por Tor.", "Lo firma Raiz de prueba", "solo para segura.prueba")
        o.visita("https://segura.prueba:%d/larga" % CIFRADA, "cifrada y por Tor.", permiso=None)
        o.visita("pagina.prueba:%d" % SIN_SALIDA, "Ese repetidor no deja salir ahí.")
        o.visita("pagina.prueba:%d" % CALLADO, "Ahí no escucha nadie|Por ahí no se llega.")
        o.visita("nada.falso", "El tercer repetidor no encuentra esa web.")
        o.no_pide("nadie.onion")
        o.no_pide("https://otra.nadie.onion.:443/algo")
        van = len(visitas)
        o.visita("pagina.prueba:%d/no" % A_LAS_CLARAS, "No me dejas conectarme.", permiso="niega 2")
        if len(visitas) != van:
            o.falla("ha ido a donde no le dejé")

        o.ordena("cerrojo", 2)
        o.teclea("de prueba", 2)
        o.teclea("de prueba", 2)
        o.espera("cerrojo.sis guardado: ")
        o.ordena("bloquea", 1)
        o.espera("tor: ya no lleva la red")
        o.teclea("de prueba")
        o.espera("cerrojo: huellas ")
        time.sleep(2)
        o.ordena("teclado 2", 0.4)
        o.pide("sendkey ret", 1)
        o.en_pantalla("Tor no tiene circuito, y sin él no salgo.")
        print("bloquear corta el circuito")
        o.ordena("teclado 1", 0.4)
        o.pide("sendkey ret")
        o.espera("tor: lleva la red", 2, 90)

        o.ordena("lanza chivato", 9)
        o.ordena("para 3", 1)
        o.ordena("ping 10.0.2.2", 3)
        for tor in red:
            tor.proceso.kill()
        o.espera("tor: ya no lleva la red", 2, 60)
        van = len(visitas)
        o.ordena("teclado 2", 0.4)
        o.pide("sendkey ret", 1)
        o.en_pantalla("Tor no tiene circuito, y sin él no salgo.")
        o.ordena("red directa", 1)
        if o.cuenta("red: directa"):
            o.falla("sale directo con tor abierto")
        o.ordena("para 1", 1)
        o.ordena("teclado 2", 0.4)
        o.pide("sendkey ret", 1)
        o.en_pantalla("Tor no tiene circuito, y sin él no salgo.")
        fuera = sale_a_otro_sitio("portor56.pcap", puerta)
        if fuera or len(visitas) != van or o.cuenta("web pide permiso para conectarse", "chivato pide permiso para conectarse"):
            o.falla("ha salido algo sin pasar por Tor: %r" % fuera)
        print("nada sale si no es hacia el primer repetidor, ni con Tor caído")

        o.ordena("red directa", 1)
        o.espera("red: directa")
        o.no_pide("nadie.onion")
        o.ordena("para 2", 1.5)
        if SECRETO.encode() in o.memoria():
            o.falla("queda en la memoria lo que llegó por Tor")
        o.ordena("lanza chivato", 3)
        o.espera("chivato pide permiso para conectarse")
        o.fuera()
    finally:
        o.qemu.kill()

pedidas = [(puerto, ruta) for puerto, ruta, _ in visitas]
if pedidas != [(A_LAS_CLARAS, "/"), (A_LAS_CLARAS, "/otra"), (CIFRADA, "/"), (CIFRADA, "/larga")]:
    sys.exit("al servidor le ha llegado otra cosa: %r" % visitas)
if not {"pagina.prueba", "segura.prueba", "nada.falso"} <= set(preguntados):
    sys.exit("no ha preguntado el tercero dónde está la web: %r" % preguntados)
if any("onion" in nombre for nombre in preguntados):
    sys.exit("un .onion ha salido de FalOS: %r" % preguntados)
print("todo bien")
