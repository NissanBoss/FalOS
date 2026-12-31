import http.server, os, ssl, sys, threading, time

import autoridad52
from circuito54 import lista_de
from repetidor53 import disco_con, lista_de_verdad
from torres56 import DeTor, nombres, sale_a_otro_sitio, tres_que_votan

A_LAS_CLARAS, CIFRADA, SIN_SALIDA, CALLADO, DNS = 8056, 8057, 8059, 8058, 8353
SECRETO = "lo que nadie de por medio debe leer"
LARGA = 700000
MUCHO = "x" * 2700
mandado = []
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
        if self.command == "POST":
            mandado.append(self.rfile.read(int(self.headers["Content-Length"])).decode())
        elif self.path == "/formulario":
            cuerpo = ('<form method=post action=/toma><input type=password name=a><input type=hidden name=b value="%s"></form>' % MUCHO).encode()
        if self.path == "/larga":
            cuerpo += b"<p>" + b"palabra " * (LARGA // 8) + b"<p>fin"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    do_POST = do_GET


class Servidor(http.server.ThreadingHTTPServer):
    def handle_error(self, *_):
        pass


def sirve(puerto, contexto=None):
    servidor = Servidor(("127.0.0.1", puerto), Sitio)
    if contexto:
        servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True, do_handshake_on_connect=False)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()


threading.Thread(target=nombres, args=(DNS, preguntados), daemon=True).start()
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
        for sitio, permiso in ("https://segura.prueba:%d" % CIFRADA, None), ("pagina.prueba:%d" % A_LAS_CLARAS, "deja 2"):
            o.visita(sitio + "/formulario", "por Tor", permiso=permiso)
            acabadas = o.cuenta("web acabó por Tor: ")
            o.ordena("teclado 2", .4)
            o.pide("sendkey tab", .4)
            for letra in "clave":
                o.pide("sendkey " + letra)
            o.pide("sendkey ret", 1)
            if permiso:
                o.en_pantalla("Tu contraseña iría sin cifrar. Intro otra vez, y la mando.")
                o.pide("sendkey ret", 1)
            o.espera("web acabó por Tor: ", acabadas + 1)
            o.en_pantalla("Hola por Tor")
        if mandado != ["a=clave&b=" + MUCHO] * 2:
            o.falla("no ha llegado lo que mandaba: %r" % mandado)
        print("lo escrito en un formulario llega entero, cifrado o no")
        o.visita("pagina.prueba:%d" % SIN_SALIDA, "Ese repetidor no deja salir ahí.")
        o.visita("pagina.prueba:%d" % CALLADO, "Ahí no escucha nadie|Por ahí no se llega.")
        o.visita("nada.falso", "El tercer repetidor no encuentra esa web.")
        o.visita("nadie.onion", "Esa dirección .onion está mal escrita.")
        o.visita("https://otra.nadie.onion.:443/algo", "Esa dirección .onion está mal escrita.")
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
if pedidas != [(A_LAS_CLARAS, "/"), (A_LAS_CLARAS, "/otra"), (CIFRADA, "/"), (CIFRADA, "/larga"),
               (CIFRADA, "/formulario"), (CIFRADA, "/toma"), (A_LAS_CLARAS, "/formulario"), (A_LAS_CLARAS, "/toma")]:
    sys.exit("al servidor le ha llegado otra cosa: %r" % visitas)
if not {"pagina.prueba", "segura.prueba", "nada.falso"} <= set(preguntados):
    sys.exit("no ha preguntado el tercero dónde está la web: %r" % preguntados)
if any("onion" in nombre for nombre in preguntados):
    sys.exit("un .onion ha salido de FalOS: %r" % preguntados)
print("todo bien")
