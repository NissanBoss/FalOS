import contextlib, http.server, os, re, threading

from circuito54 import lista_de
from repetidor53 import disco_con, lista_de_verdad
from torres56 import DeTor, nombres, se_ve, tres_que_votan

UNA, OTRA, DNS = 8061, 8062, 8360
ANCHO, COLUMNAS, PANEL = 80, 60, 5
PROGRAMA = os.path.join("programas", "tapon.fal")
TAPON = """
DUERME es 4
LEE_TECLA es 11
PIDE_VENTANA es 12
PON_CASILLA es 13
CIERRA_TCP es 30
ABRE_POR_TOR es 33
DA_RECADO es 36
ENSENA_CAMINO es 39
MESA es 807395328
caja es region con MESA y 4096

llama_al_sistema con ENSENA_CAMINO y 1
llama_al_sistema con PIDE_VENTANA y 60 y 18
llama_al_sistema con ENSENA_CAMINO y 0
llama_al_sistema con ENSENA_CAMINO y 7
llama_al_sistema con ENSENA_CAMINO y 18
llama_al_sistema con ENSENA_CAMINO y 100000
llama_al_sistema con ENSENA_CAMINO y 0 menos 1
llama_al_sistema con ENSENA_CAMINO y 0 menos 4000000000
llama_al_sistema con ENSENA_CAMINO y 6
llama_al_sistema con ENSENA_CAMINO y %d
para cada renglon desde 1 hasta 18
    para cada c desde 1 hasta 60
        llama_al_sistema con PON_CASILLA y renglon por 256 mas c y 15 por 256 mas 88
    fin
fin
para cada i desde 0 hasta 2
    elemento i por 36 mas 1 de caja es 97
    elemento i por 36 mas 21 de caja es 49
fin
llama_al_sistema con DA_RECADO y 0 y 4 por 65536 mas 108
llama_al_sistema con DA_RECADO y 0 y 4 por 65536
mientras (llama_al_sistema con LEE_TECLA) es 0
    llama_al_sistema con DUERME y 5
fin
elemento 1 de caja es 31
elemento 2 de caja es 125
elemento 3 de caja es 10
i es 4
para cada letra en "una.pruebaX"
    elemento i de caja es letra
    i es i mas 1
fin
llama_al_sistema con ABRE_POR_TOR y 0 y 14
llama_al_sistema con CIERRA_TCP
llama_al_sistema con PIDE_VENTANA y 10 y 3
mientras verdadero
    llama_al_sistema con DUERME y 100
fin
""" % PANEL

preguntan = {1: [], 2: [], 3: []}


class Sitio(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write("<h1>Hola por Tor</h1>".encode())


@contextlib.contextmanager
def con_el_tapon():
    try:
        with open(PROGRAMA, "w", encoding="utf-8", newline="\n") as f:
            f.write(TAPON)
        yield
    finally:
        os.remove(PROGRAMA)


class DePortada(DeTor):
    def delante(self, cual):
        self.ordena("teclado %d" % cual, 0.4)

    def panel(self, titulo):
        """Los renglones que pinta el núcleo, tal como salen en la pantalla."""
        memoria = self.en_pantalla(titulo)
        clave = b"".join(re.escape(bytes([letra])) + b"." for letra in titulo.encode("cp437"))
        vistos = set()
        for donde in re.finditer(clave, memoria, re.S):
            renglones = []
            for abajo in range(13):
                desde = donde.start() + 2 * (ANCHO * abajo - 1)
                renglones.append(memoria[desde:desde + 2 * COLUMNAS:2].decode("cp437"))
            vistos.add(tuple(renglones))
        return vistos

    def pie(self):
        memoria = self.en_pantalla(" por Tor: aut1 > ")
        frase = b"".join(re.escape(bytes([letra])) + b"." for letra in b" por Tor: ")
        return re.search(frase + rb"((?:[aut\d >].){18,20})", memoria, re.S)[1][::2].decode().strip().split(" > ")

    def no_esta(self, frase):
        if se_ve(frase, self.memoria()):
            self.falla("sigue en la pantalla: " + frase)

    def vacia_la_direccion(self):
        self.ordena("teclado 2", 0.4)
        for _ in range(30):
            self.pide("sendkey backspace", 0.03)

    def camino(self, titulo):
        """Los tres repetidores del panel, con su dirección."""
        for renglones in self.panel(titulo):
            saltos = [re.match(r" (\d) (\w+) +([\d.]+) +(\D+?) *$", renglon) for renglon in renglones[4:9:2]]
            if all(saltos) and [salto[1] for salto in saltos] == ["1", "2", "3"]:
                if [salto[4] for salto in saltos] != ["sabe quién eres", "no sabe nada", "sabe adónde vas"]:
                    self.falla("no dice qué sabe cada uno: %r" % (renglones,))
                return [(salto[2], salto[3]) for salto in saltos]
        self.falla("no está el camino en el panel: %r" % self.panel(titulo))


def comprueba(o, camino, red):
    if sorted(camino) != [("aut%d" % tor.i, "127.%d.0.1" % tor.i) for tor in red] or camino[0][0] != "aut1":
        o.falla("esos no son los tres: %r" % camino)


for puerto in UNA, OTRA:
    threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", puerto), Sitio).serve_forever, daemon=True).start()

DE_LA_RED = """
ExitPolicyRejectPrivate 0
ServerDNSResolvConfFile %s
ServerDNSDetectHijacking 0
ServerDNSSearchDomains 0
ServerDNSAllowBrokenConfig 1
""" % os.path.abspath("portada57_dns{i}.txt").replace("\\", "/")
for i, nombres_de in preguntan.items():
    with open("portada57_dns%d.txt" % i, "w") as f:
        f.write("nameserver 127.0.0.1:%d\n" % (DNS + i))
    threading.Thread(target=nombres, args=(DNS + i, nombres_de), daemon=True).start()

with tres_que_votan(DE_LA_RED) as red:
    with lista_de_verdad(), con_el_tapon():
        disco_con(red[0].en_mi_lista(), "portada57.img", lista_de([tor.autoridad for tor in red]))
    o = DePortada("portada57")
    try:
        o.arranca()
        o.ordena("lanza web", 2)
        o.en_pantalla("No vas por Tor: sales directo a la web.", "te ve llegar desde tu dirección")
        print("sin Tor, la portada dice que sales directo")
        o.pide("sendkey esc", 0.4)
        o.llama(1, "Abre web: ya va por aquí.")
        o.delante(2)
        primero = o.camino("Vas por Tor. Por aquí irá tu próxima página:")
        comprueba(o, primero, red)
        print("con Tor, enseña los tres sin tocar web: " + " > ".join(nombre for nombre, _ in primero))

        o.ordena("lanza tapon", 2)
        o.delante(3)
        if o.camino("Vas por Tor. Por aquí irá tu próxima página:") != primero:
            o.falla("han falseado el camino")
        lo_suyo = [r for r in o.panel("Vas por Tor. Por aquí irá tu próxima página:") if any("X" in renglon for renglon in r)]
        if lo_suyo:
            o.falla("ha escrito encima del camino: %r" % lo_suyo)
        o.delante(3)
        o.pide("sendkey a", 0.5)
        o.espera("tapon pide permiso para ir por Tor")
        o.teclea("deja 3")
        o.espera("tapon acabó por Tor: ")
        o.no_esta(" por Tor: aut1 > ")
        o.ordena("para 3", 1)
        o.espera("tapon cerrado con 0 preguntas y 9 rechazadas")
        print("otro programa no lo tapa, ni lo falsea, ni lo saca de su ventana")

        for web in "una.prueba:%d" % UNA, "otra.prueba:%d" % OTRA:
            o.visita(web, "Hola por Tor")
            por_donde = o.pie()
            salio = ["aut%d" % i for i, de_este in preguntan.items() if web.split(":")[0] in de_este]
            if salio != por_donde[2:]:
                o.falla("ha salido por %r, y el borde dice %r" % (salio, por_donde))
            print("%s: el borde dice %s, y es verdad" % (web, " > ".join(por_donde)))
        o.vacia_la_direccion()
        o.pide("sendkey ret", 1)
        ultimo = o.camino("Vas por Tor. Por aquí ha ido la última página:")
        if [nombre for nombre, _ in ultimo] != por_donde:
            o.falla("la portada dice %r y el borde %r" % (ultimo, por_donde))
        o.no_esta(" por Tor: aut1 > ")
        print("intro sin dirección vuelve a la portada")

        for tor in red:
            tor.proceso.kill()
        o.espera("tor: ya no lleva la red", 1, 60)
        o.delante(2)
        o.en_pantalla("No hay circuito de Tor, y sin él no sale nada.", "Pulsa intro en la ventana de tor.")
        o.ordena("para 1", 1)
        o.en_pantalla("Para volver a tenerlo: lanza tor")
        o.ordena("red directa", 1)
        o.en_pantalla("No vas por Tor: sales directo a la web.")
        print("si se cae el circuito, lo dice")
        o.fuera()
    finally:
        o.qemu.kill()
print("todo bien")
