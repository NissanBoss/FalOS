import http.server, os, re, subprocess, sys, threading, time

PUERTO = 8051
AQUI = "10.0.2.2:%d" % PUERTO
LARGA = ("<title>no sale</title><script>tampoco()</script><h1>Página larga</h1>"
         + "".join("<p>Párrafo %d: el <a href=x>ñandú</a> &amp; &#233;l." % i for i in range(1500))
         + "<p>Aquí acaba").encode()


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
        pedidas.append((self.path, dict(self.headers)))
        if self.path == "/larga":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(LARGA)
        elif self.path == "/muda":
            self.send_response(302)
            self.send_header("Location", "http://%s/larga" % AQUI)
            self.end_headers()
        else:
            self.send_response(301)
            self.send_header("Location", "https://%s/" % AQUI)
            self.send_header("Content-Length", "9" * 60)
            self.end_headers()


servidor = http.server.ThreadingHTTPServer(("127.0.0.1", PUERTO), Sitio)
threading.Thread(target=servidor.serve_forever, daemon=True).start()


def en_la_ventana(o):
    o.pide("sendkey esc", 0.5)
    o.teclea("teclado 1", 1)


def llega_a(o, sitio, veces):
    en_la_ventana(o)
    o.teclea(sitio)
    if veces == 1:
        o.espera("web pide permiso para conectarse")
        o.en_pantalla("web quiere conectarse a 10.0.2.2 por TCP, puerto %d." % PUERTO)
        o.teclea("deja 1")
    o.espera("web cerró la conexión: ", veces)


o = Ordenador("web50", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1")
o.teclea("lanza web", 3)
llega_a(o, AQUI + "/muda", 1)
o.espera("web cerró la conexión: ", 2)
o.en_pantalla("Contesta 200, ", "Página larga", "Párrafo 0: el ñandú & él.")
en_la_ventana(o)
o.pide("sendkey end", 1)
o.en_pantalla("Párrafo 1499: el ñandú & él.", "Aquí acaba")
print("abre una página de %d bytes, sigue a donde se ha mudado y llega al final" % len(LARGA))

for _ in "larga":
    o.pide("sendkey backspace")
o.teclea("", 1)
o.espera("web cerró la conexión: ", 3)
o.en_pantalla("Se ha mudado ahí, y va cifrada. Pulsa intro para ir.", "https://%s/" % AQUI)
o.exige([p for p, _ in pedidas] == ["/muda", "/larga", "/"], "ha pedido otra cosa: %r" % [p for p, _ in pedidas])
o.exige(all(set(cabeceras) == {"Host", "User-Agent"} for _, cabeceras in pedidas), "web cuenta de más: %r" % pedidas)
o.exige(o.dicho().count("pide permiso para conectarse") == 1, "ha vuelto a pedir permiso para el mismo sitio")
o.fuera()
print("solo manda la dirección pedida y el navegador que dicen todos los de Tor: ni idioma, ni de dónde vienes")
print("todo bien")
