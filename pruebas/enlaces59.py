import collections, http.server, os, random, re, shutil, subprocess, sys, threading, time

import numpy
from PIL import Image

from fotos59 import encoge, guarda, un_dibujo
from repetidor53 import Ordenador

azar = random.Random(59)
CHICA, GRANDE = un_dibujo(azar, 120, 72), un_dibujo(azar, 900, 300)
COLADO = """
DUERME es 4
LEE_TECLA es 11
PIDE_VENTANA es 12
PIDE_MEMORIA es 16
PIDE_LIENZO es 40
PON_TESELA es 41
DONDE_PULSO es 42
ENSENA_CAMINO es 39

llama_al_sistema con PON_TESELA y 257 y 1
llama_al_sistema con PIDE_VENTANA y 60 y 18
llama_al_sistema con PON_TESELA y 257 y 1
primero es llama_al_sistema con PIDE_LIENZO
escribe "sin lienzo: " sin salto
escribe primero
escribe "pulso ajeno: " sin salto
escribe (llama_al_sistema con DONDE_PULSO)
mientras (llama_al_sistema con PIDE_LIENZO) es menor que 0
    llama_al_sistema con DUERME y 20
fin
lienzo es region con (llama_al_sistema con PIDE_LIENZO) y 524288 y 4
sucios es 0
i es 1
mientras i es menor o igual que 524288
    si (elemento i de lienzo) no es igual a 0
        sucios es sucios mas 1
    fin
    elemento i de lienzo es 16777215
    i es i mas 1
fin
escribe "restos de otro: " sin salto
escribe sucios
llama_al_sistema con PON_TESELA y 0 y 1
llama_al_sistema con PON_TESELA y 257 y 1821
llama_al_sistema con PON_TESELA y 257 y 65536
llama_al_sistema con PON_TESELA y 19 por 256 mas 1 y 1
llama_al_sistema con PON_TESELA y 256 mas 61 y 1
llama_al_sistema con PON_TESELA y 0 menos 1 y 1
llama_al_sistema con PON_TESELA y 6 por 256 mas 1 y 1820
llama_al_sistema con PON_TESELA y 6 por 256 mas 2 y 0
funcion espera_tecla
    mientras (llama_al_sistema con LEE_TECLA) es 0
        llama_al_sistema con DUERME y 5
    fin
fin

espera_tecla
llama_al_sistema con ENSENA_CAMINO y 5
para cada renglon desde 1 hasta 18
    para cada c desde 1 hasta 60
        llama_al_sistema con PON_TESELA y renglon por 256 mas c y 2
    fin
fin
espera_tecla
elemento 524288 de (region con (llama_al_sistema con PIDE_LIENZO) mas 2097152 y 524288 y 4) es 7
"""


def paginas(otra):
    larga = "".join("<p>Renglón %d" % i for i in range(60))
    return {
        "/": """<title>nada</title><h1>Portada &mdash; de prueba &middot; caf&eacute;</h1>
<p>Un <a href="carpeta/dos.html?a=1&amp;b=2#abajo">enlace relativo</a>, otro <a href='//%s/tres'>a otra casa</a>,
<a href=mailto:nadie@example.com>un correo</a> y <a href="#fin">al final</a>.
<p>Signos: &#8364;5 &hellip; &laquo;s&iacute;&raquo; &#x2192; &copy; Łódź “comillas” x&sup2; <b title="a > b">fuera</b> 3 < 4
<p><img src="/rastro.gif" width=1 height=1><img src="/chica.png" alt="Un dibujo&#x20;"><a href="/dos"><img src=/grande.jpg alt='Otro &amp; grande'></a>
<p><img src=/dibujo.svg alt=vector> <img src="data:image/gif;base64,AAAA" data-src="muda.png" alt=perezosa> <img src=/mal.png alt=mala>
%s<p id=fin>Aquí acaba, y <a href="..">sube</a>.""" % (otra, larga),
        "/carpeta/dos.html?a=1&b=2": "<h1>La segunda</h1><p><a href=../x/./../vieja>Sigue</a>" + larga + "<h2 id=abajo>Lo de abajo</h2><p>Llega aquí<p><img src=/z.png alt='" + "Una&#x20;foto&#x20;" * 11 + "'>" + larga,
        "/dos": "<base href=/hondo/muy/><h1>La de detrás de la foto</h1><p><a href='../ruta con ñ?q=\"1\"'>Rara</a> <a href=/fuera>Fuera</a> <a href='" + "x" * 600 + "'>Larga</a>"
                " <a href='http://banco.example.com." + "a" * 60 + ".malo.example/entrar'>Banco</a>",
        "/tres": "<h1>En otra casa</h1>",
    }


FOTOS = {"/chica.png": guarda(CHICA, "PNG"), "/grande.jpg": guarda(GRANDE, "JPEG", subsampling=0, quality=95), "/buena.png": guarda(CHICA, "PNG"),
         "/mal.png": b"\x89PNG\r\n\x1a\nesto no es nada de nada, de verdad que no"}


def abre_sitios(puerto):
    pedidas = []
    mias = paginas("10.0.2.2:%d" % (puerto + 1))

    class Sitio(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            pedidas.append((self.server.server_port - puerto, self.path))
            if self.headers.keys() != ["Host", "User-Agent"]:
                pedidas.append(("cuenta de más", self.headers.items()))
            codigo, clase, cuerpo = 404, "text/html", b"<p>No hay nada"
            if self.path in mias:
                codigo, cuerpo = 200, mias[self.path].encode()
            elif self.path in FOTOS:
                codigo, clase, cuerpo = 200, "image/lo-que-sea", FOTOS[self.path]
            a_donde = {"/muda.png": "/buena.png", "/vieja": "dos", "/fuera": "http://10.0.2.2:%d/tres" % (puerto + 1)}.get(self.path)
            self.send_response(302 if a_donde else codigo)
            if a_donde:
                self.send_header("Location", a_donde)
            self.send_header("Content-Type", clase + "; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

    for cual in puerto, puerto + 1:
        threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", cual), Sitio).serve_forever, daemon=True).start()
    return pedidas


def letras_del_nucleo():
    """Las letras ya al doble de grandes, con las diagonales limadas como las lima la pantalla."""
    with open("controladores/letra.txt", encoding="ascii") as f:
        trozos = f.read().split("\n\n")
    letras = {}
    for trozo in trozos:
        codigo, *filas = trozo.split()
        if not filas:
            continue
        chica = numpy.array([[p == "#" for p in fila] for fila in filas])
        borde = numpy.pad(chica, 1, "edge")
        arriba, abajo, izquierda, derecha = borde[:-2, 1:-1], borde[2:, 1:-1], borde[1:-1, :-2], borde[1:-1, 2:]
        esquina = (arriba != abajo) & (izquierda != derecha)
        grande = numpy.zeros((24, 12), bool)
        for y, x, uno, otro in (0, 0, izquierda, arriba), (0, 1, arriba, derecha), (1, 0, izquierda, abajo), (1, 1, abajo, derecha):
            grande[y::2, x::2] = numpy.where(esquina & (uno == otro), uno, chica)
        letras[grande.tobytes()] = bytes([int(codigo)]).decode("cp437")
    return letras


LETRAS = letras_del_nucleo()


def lee(puntos):
    juntos = (puntos[:600, :960, 0] << 16) + (puntos[:600, :960, 1] << 8) + puntos[:600, :960, 2]
    casillas = juntos.reshape(25, 24, 80, 12).transpose(0, 2, 1, 3)
    renglones = []
    for fila in casillas:
        renglon = ""
        for casilla in fila:
            fondo = collections.Counter(casilla.ravel().tolist()).most_common(1)[0][0]
            renglon += LETRAS.get((casilla != fondo).tobytes(), "~")
        renglones.append(renglon)
    return renglones


class DeEnlaces(Ordenador):
    def __init__(self, nombre, disco, *opciones):
        shutil.copy(disco, nombre + ".img")
        if os.path.exists(nombre + ".txt"):
            os.remove(nombre + ".txt")
        super().__init__(nombre, *opciones)
        self.van = 0

    def teclea(self, texto, pausa=1):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot", "/": "shift-7", ":": "shift-dot", "-": "slash"}.get(letra, letra), .08)
        self.pide("sendkey ret", pausa)

    def ordena(self, texto, pausa=.6):
        self.pide("sendkey esc", .4)
        self.teclea(texto, pausa)

    def tecla(self, cual, veces=1, pausa=.5):
        for _ in range(veces):
            self.pide("sendkey " + cual, .1)
        time.sleep(pausa)

    def llega(self, cuantas=1):
        self.van += cuantas
        self.espera("web cerró la conexión: ", self.van)
        time.sleep(.6)

    def abre_web(self, sitio):
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)
        self.teclea("lanza web", 1.5)
        self.ordena("teclado 1", .5)
        self.teclea(sitio, .5)
        self.espera("web pide permiso para conectarse")
        self.teclea("deja 1", .3)
        self.llega()
        self.ordena("teclado 1", .5)

    def pantalla(self):
        for _ in range(20):
            self.pide("screendump %s.ppm" % self.nombre, .4)
            try:
                with Image.open(self.nombre + ".ppm") as sale:
                    return numpy.asarray(sale.convert("RGB")).astype(int)
            except OSError:
                continue
        self.falla("no hay pantallazo")

    def dice(self, *frases, no=()):
        hasta = time.time() + 6
        while True:
            renglones = lee(self.pantalla())
            faltan = [f for f in frases if not any(f in r for r in renglones)] + ["(de más) " + f for f in no if any(f in r for r in renglones)]
            if not faltan:
                return renglones
            if time.time() > hasta:
                self.falla("no está en la pantalla: %r\n%s" % (faltan, "\n".join(renglones)))

    def donde(self, frase):
        for y, renglon in enumerate(self.dice(frase)):
            if frase in renglon:
                return y, renglon.index(frase)

    def pulsa(self, y, x):
        for _ in range(12):
            self.pide("mouse_move -100 -100", .03)
        x, y = x * 12 + 6, y * 24 + 12
        while x > 0 or y > 0:
            self.pide("mouse_move %d %d" % (min(x, 60), min(y, 60)), .04)
            x, y = max(x - 60, 0), max(y - 60, 0)
        self.pide("mouse_button 1", .2)
        self.pide("mouse_button 0", .5)

    def es(self, esperada, y, x, tope=0):
        lejos = 999
        hasta = time.time() + 6
        while time.time() < hasta:
            trozo = self.pantalla()[y * 24:y * 24 + esperada.shape[0], x * 12:x * 12 + esperada.shape[1]]
            if trozo.shape == esperada.shape:
                lejos = abs(trozo - esperada).max()
                if lejos <= tope:
                    return
        self.falla("la foto no es la que es: se aparta %d" % lejos)

    def filas_de(self, foto, x):
        ahora = self.pantalla()
        return [y for y in range(25) if ahora[y * 24:y * 24 + 24, x * 12:x * 12 + foto.shape[1]].shape == foto[:24].shape
                and (ahora[y * 24:y * 24 + 24, x * 12:x * 12 + foto.shape[1]] == foto[:24]).all()]

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("ha tumbado a FalOS:\n" + self.dicho())


def exige(o, pedidas, *esperadas):
    if pedidas != list(esperadas):
        o.falla("le han pedido otra cosa: %r" % pedidas)
    pedidas.clear()


def enlaces():
    pedidas = abre_sitios(8091)
    aqui, otra = "http://10.0.2.2:8091", "http://10.0.2.2:8092"
    segunda = "/carpeta/dos.html?a=1&b=2"
    o = DeEnlaces("enlaces59", "disco.img")
    try:
        o.abre_web("10.0.2.2:8091")
        o.dice("Portada - de prueba - café", 'Signos: EUR5 ... «sí» -> (c) Lódz "comillas" x2 fuera 3 <', "[Imagen: Un dibujo] [Imagen: Otro & grande]", "Tabulador: enlaces")
        o.tecla("tab")
        o.dice(aqui + segunda)
        o.tecla("tab")
        o.dice(otra + "/tres")
        o.tecla("tab")
        o.dice("No es una web: mailto:nadie@example.com")
        o.tecla("ret")
        o.tecla("shift-tab", 2)
        o.dice(aqui + segunda)
        exige(o, pedidas, (0, "/"))
        print("el tabulador va y vuelve por los enlaces, y dice a dónde lleva cada uno sin pedir nada")

        o.tecla("ret")
        o.llega()
        o.dice("Lo de abajo", "Llega aquí", "Una..]", no=["La segunda"])
        o.tecla("home")
        o.tecla("tab")
        o.dice("La segunda", aqui + "/vieja")
        o.tecla("ret")
        o.llega(2)
        o.dice("La de detrás de la foto", "10.0.2.2:8091/dos_")
        exige(o, pedidas, (0, segunda), (0, "/vieja"), (0, "/dos"))
        print("abre el enlace por el sitio que pide, y si se ha mudado dentro de la misma web lo sigue")

        o.tecla("tab")
        o.dice(aqui + "/hondo/ruta%20con%20%C3%B1?q=%221%22")
        o.tecla("tab", 2)
        o.dice("Esa dirección es tan larga que no me cabe.")
        o.tecla("ret")
        o.tecla("tab")
        renglon = o.donde(".malo.example")[0]
        if "banco" in o.dice(".malo.example")[renglon]:
            o.falla("enseña el principio de una dirección larga, que es lo que engaña")
        o.tecla("shift-tab", 2)
        o.tecla("ret")
        o.llega()
        o.dice("Se ha mudado ahí. Pulsa intro para ir.", "10.0.2.2:8092/tres_")
        exige(o, pedidas, (0, "/fuera"))
        print("si se muda a otra web, pregunta; y una dirección larga enseña de quién es, no cómo empieza")

        o.tecla("left")
        o.llega()
        o.dice("La de detrás de la foto")
        o.tecla("left")
        o.llega()
        o.dice("La segunda")
        o.tecla("left")
        o.llega()
        o.tecla("tab", 4)
        o.dice("Intro: a otro sitio de esta página")
        o.tecla("ret")
        o.dice("Aquí acaba, y sube.", no=["Portada"])
        o.tecla("left")
        o.dice("Portada - de prueba - café")
        exige(o, pedidas, (0, "/dos"), (0, segunda), (0, "/"))
        o.tecla("left")
        o.dice("No hay ninguna página antes de esta.")
        print("la flecha izquierda vuelve atrás, y dentro de la misma página no pide nada")

        y, x = o.donde("a otra casa")
        o.pulsa(y, x + 3)
        o.dice(otra + "/tres")
        exige(o, pedidas)
        o.pulsa(y, x + 5)
        o.espera("web pide permiso para conectarse", 2)
        o.ordena("deja 1", .3)
        o.llega()
        o.pide("mouse_move 300 200", .3)
        o.dice("En otra casa", "10.0.2.2:8092/tres_")
        exige(o, pedidas, (1, "/tres"))
        y, x = o.donde("En otra casa")
        o.pulsa(y, x + 20)
        o.tecla("tab")
        o.dice("En otra casa", "10.0.2.2:8092/tres_")
        exige(o, pedidas)
        print("con el ratón, un clic dice a dónde va y otro lo abre; a otra web, FalOS pide permiso, y si no hay enlaces no pasa nada")
        o.fuera()
    finally:
        o.qemu.kill()


def fotos():
    pedidas = abre_sitios(8094)
    chica, grande = numpy.asarray(CHICA).astype(int), encoge(numpy.asarray(GRANDE).astype(int))
    o = DeEnlaces("fotos59", "colado59.img")
    try:
        o.abre_web("10.0.2.2:8094")
        y, x = o.donde("[Imagen: Un dibujo]")
        exige(o, pedidas, (0, "/"))
        o.tecla("tab", 5)
        o.dice("Intro la trae de 10.0.2.2:8094")
        o.tecla("ret")
        o.llega()
        o.dice("Imagen de 120 por 72, %d bytes." % len(FOTOS["/chica.png"]), "[Imagen: Otro & grande]", "[Imagen: vector]")
        o.es(chica, y, x)
        exige(o, pedidas, (0, "/chica.png"))
        print("las imágenes no se piden hasta que las pulsas; el PNG sale punto por punto, y el rastreador de un punto ni se ve")

        o.tecla("tab", 2)
        o.tecla("ret")
        o.llega()
        o.dice("Imagen de 900 por 300, ", "http://10.0.2.2:8094/dos")
        o.es(chica, 6, x)
        o.es(grande, 9, x, 12)
        print("el JPEG también, encogido a lo que cabe")

        o.tecla("tab", 1)
        o.dice("Intro la trae de")
        o.tecla("ret")
        o.dice("Esa imagen es un dibujo SVG, y esos aún no los sé leer.")
        o.tecla("tab", 1)
        o.tecla("ret")
        o.llega(2)
        o.dice("Imagen de 120 por 72, ")
        o.tecla("tab", 1)
        o.tecla("ret")
        o.llega()
        o.dice("Esa imagen llega rota.")
        exige(o, pedidas, (0, "/grande.jpg"), (0, "/muda.png"), (0, "/buena.png"), (0, "/mal.png"))
        print("sigue a la que se ha mudado, no pide la que no sabría leer, y la rota lo dice")

        o.tecla("home")
        filas = o.filas_de(chica, x)
        if len(filas) != 1:
            o.falla("al volver arriba no está la foto en su sitio: %r" % filas)
        fila = filas[0]

        o.ordena("lanza colado", 1.5)
        o.dice("sin lienzo: -11", "pulso ajeno: 0")
        o.ordena("teclado 1")
        o.es(chica, fila, x)
        o.ordena("rompe pantalla", 1)
        o.espera("pantalla reiniciado")
        o.ordena("teclado 1")
        o.es(chica, fila, x)
        print("otro programa no puede coger el lienzo a la vez, y si la pantalla se rompe la foto vuelve")

        o.ordena("cerrojo", 1)
        for _ in range(2):
            o.teclea("de prueba", 1.5)
        o.ordena("bloquea", 1.5)
        if (o.pantalla() == chica[5, 5]).all(-1).any():
            o.falla("la foto se ve con la pantalla bloqueada")
        o.teclea("de prueba", 3)
        o.ordena("teclado 1")
        o.es(chica, fila, x)
        print("bloqueado no se ve, y al volver sí")

        o.ordena("para 1", 1.5)
        o.dice("restos de otro: 0")
        if o.filas_de(chica, x):
            o.falla("la foto sigue en la pantalla con web cerrado")
        if (o.pantalla() == 255).all(-1).sum() < 200:
            o.falla("colado no ha pintado su tesela")
        o.ordena("teclado 2")
        o.tecla("a", 1, 1)
        o.dice("No vas por Tor: sales directo a la web.")
        if (o.pantalla()[100:500, 230:900] == 255).all(-1).mean() < .2:
            o.falla("colado no ha llenado su ventana")
        o.tecla("a")
        o.espera("colado cerrado por la excepción 14")
        print("al cerrar web el lienzo se borra antes de dárselo a otro, no tapa el camino que pinta el núcleo, y fuera de él no se escribe")
        o.fuera()
    finally:
        o.qemu.kill()


def con_el_colado():
    programa = "programas/colado.fal"
    try:
        with open(programa, "w", encoding="utf-8", newline="\n") as f:
            f.write(COLADO)
        os.replace("disco.img", "disco_bueno59.img")
        subprocess.run([os.environ.get("FAL", "fal"), "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
        os.replace("disco.img", "colado59.img")
    finally:
        os.remove(programa)
        os.replace("disco_bueno59.img", "disco.img")


def sin_graficos():
    abre_sitios(8097)
    o = DeEnlaces("texto59", "disco.img", "-vga", "cirrus")
    try:
        o.abre_web("10.0.2.2:8097")
        o.tecla("tab", 5)
        o.tecla("ret", 1, 1.5)
        memoria = o.memoria()
        os.remove("texto59.mem")
        if not re.search(b"".join(re.escape(bytes([letra])) + b"." for letra in "Aquí no tengo dónde pintar imágenes.".encode("cp437")), memoria, re.S):
            o.falla("sin gráficos no dice que no puede pintarla")
        print("sin gráficos lo dice, y no la pide")
        o.fuera()
    finally:
        o.qemu.kill()


if __name__ == "__main__":
    partes = {"enlaces": enlaces, "fotos": fotos, "texto": sin_graficos}
    for cual in sys.argv[1:] or partes:
        if cual == "fotos":
            con_el_colado()
        partes[cual]()
    print("todo bien")
