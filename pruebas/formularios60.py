import http.server, sys, threading, time

from enlaces59 import DeEnlaces, exige

NAVEGADOR = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:153.0) Gecko/20100101 Firefox/153.0"
LARGA = "".join("<p>Renglón %d" % i for i in range(30))


def paginas(otra):
    return {
        "/": """<h1>Busca</h1><form action="/busca?se=pierde#nada"><label>Palabra <input name=q size=12 value="caf&eacute;"></label>
<input type=hidden name=oculto value="a&amp;b c"><input type=submit value=Busca name=boton></form>
<form method=POST action=/apunta><input name=nombre maxlength=6><input type=password name=clave>
<input type=checkbox name=uno checked>una <input type=checkbox name=dos value=segunda>otra
<input type=radio name=color value=rojo checked>rojo <input type=radio name=color value=azul>azul
<select name=talla><option value=p>Pequeña<option value=m selected>Mediana<option>Grande</select>
<textarea name=nota>
hola</textarea><input name=fijo value=quieto readonly><input name=muerto value=no disabled>
<button name=orden value=ya><b>Mandar</b></button><button type=button>De JavaScript</button></form>
<p>Fin de los formularios""",
        "/fuera": """<form method=post action="http://%s/recoge"><input name=dato><input type=submit value=Fuera></form>
<form><input type=password name=clave><button>Entrar</button></form>
<form action="javascript:alert(1)"><input type=submit value=Rara></form>
<input name=suelta><button>Adorno</button><input type=checkbox><p>Aquí la suelta""" % otra,
        "/repite": "<form method=post action=/siete><input type=submit value=Siete></form>",
        "/hecho": "<h1>Apuntado</h1><p><a href=/fuera>Otra</a>",
    }


def abre_sitios(puerto):
    pedidas = []
    mias = paginas("10.0.2.2:%d" % (puerto + 1))

    class Sitio(http.server.BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            mide = int(self.headers.get("Content-Length", 0))
            mandado = self.rfile.read(mide).decode()
            pedidas.append((self.server.server_port - puerto, self.command, self.path, mandado))
            cabeceras = ["Host", "User-Agent"] + ["Content-Type", "Content-Length"] * (self.command == "POST")
            if self.headers.keys() != cabeceras or self.headers["User-Agent"] != NAVEGADOR:
                pedidas.append(("cuenta de más", self.headers.items()))
            if self.command == "POST" and self.headers["Content-Type"] != "application/x-www-form-urlencoded":
                pedidas.append("mal dicho lo que es")
            a_donde = {"/apunta": (303, "/hecho"), "/siete": (307, "/otra-vez")}.get(self.path)
            codigo, cuerpo = 200, mias.get(self.path, "<h1>Ha llegado</h1><p>Por %s.%s" % (self.command, LARGA))
            cuerpo = cuerpo.encode()
            self.send_response(a_donde[0] if a_donde else codigo)
            if a_donde:
                self.send_header("Location", a_donde[1])
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)

        do_POST = do_GET

    for cual in puerto, puerto + 1:
        threading.Thread(target=http.server.ThreadingHTTPServer(("127.0.0.1", cual), Sitio).serve_forever, daemon=True).start()
    return pedidas


def escribe(o, texto, pausa=.5):
    for letra in texto:
        o.pide("sendkey " + {" ": "spc", ".": "dot", "ñ": "semicolon", "&": "shift-6"}.get(letra, letra), .08)
    time.sleep(pausa)


def con_get():
    pedidas = abre_sitios(8101)
    o = DeEnlaces("busca60", "disco.img")
    try:
        o.abre_web("10.0.2.2:8101")
        o.dice("Palabra [café________] [Busca]", "[x] una [ ]", "[x] rojo [ ] azul", "[Mediana", "[hola", "[quieto", "[Mandar] De", no=["Grande", "a&b"])
        exige(o, pedidas, (0, "GET", "/", ""))
        o.tecla("tab")
        o.dice("Escribe. Intro lo manda SIN CIFRAR a 10.0.2.2:8101")
        escribe(o, " con ñ")
        o.dice("[café con ñ__]")
        escribe(o, " &mas")
        o.dice("[ con ñ &mas_]")
        o.pulsa(*o.donde("10.0.2.2:8101_"))
        o.pide("mouse_move 300 300", .3)
        escribe(o, "hola")
        o.dice("Buscar: hola_", "[ con ñ &mas_]", no=["Escribe. Intro"])
        o.tecla("tab")
        o.dice("Escribe. Intro lo manda SIN CIFRAR a 10.0.2.2:8101")
        exige(o, pedidas)
        print("se escribe dentro, no se pide nada hasta mandarlo, y dice a dónde va y si va sin cifrar")

        o.tecla("ret")
        o.llega()
        o.dice("Ha llegado", "Por GET.")
        exige(o, pedidas, (0, "GET", "/busca?q=caf%C3%A9+con+%C3%B1+%26mas&oculto=a%26b+c&boton=Busca", ""))
        o.tecla("left")
        o.llega()
        o.dice("Palabra [café________]")
        exige(o, pedidas, (0, "GET", "/", ""))
        print("con GET va en la dirección, igual que la mandaría cualquier navegador")
        o.fuera()
    finally:
        o.qemu.kill()


def con_post():
    pedidas = abre_sitios(8103)
    o = DeEnlaces("manda60", "disco.img")
    try:
        o.abre_web("10.0.2.2:8103")
        o.tecla("tab", 3)
        escribe(o, "abcdefgh")
        o.dice("[abcdef______________]", "Ahí no cabe más.")
        o.tecla("tab")
        escribe(o, "secreta")
        o.dice("[*******_____________]", no=["secreta"])
        o.tecla("tab")
        o.tecla("spc")
        o.tecla("tab")
        o.tecla("ret")
        o.dice("[ ] una [x]")
        y, x = o.donde("[ ] azul")
        o.pulsa(y, x + 1)
        o.pide("mouse_move 300 300", .3)
        o.dice("[ ] rojo [x] azul")
        o.tecla("tab")
        o.tecla("right")
        o.dice("[Grande")
        o.tecla("right")
        o.dice("[Pequeña")
        o.tecla("left")
        o.dice("[Grande")
        escribe(o, "m")
        o.dice("[Mediana")
        o.tecla("tab")
        o.tecla("ret")
        escribe(o, "y")
        o.dice("[hola y")
        o.tecla("tab")
        escribe(o, "z")
        o.dice("Esa casilla no se deja cambiar.", "[quieto")
        o.tecla("tab")
        o.dice("Intro lo manda SIN CIFRAR a 10.0.2.2:8103", no=["Escribe."])
        o.tecla("ret", 4)
        o.dice("Tu contraseña iría sin cifrar. Intro otra vez, y la mando.")
        exige(o, pedidas, (0, "GET", "/", ""))
        print("casillas, listas y texto se cambian, y con una contraseña sin cifrar pregunta antes")

        o.tecla("ret")
        o.llega(2)
        o.dice("Apuntado", "10.0.2.2:8103/hecho_")
        exige(o, pedidas, (0, "POST", "/apunta", "nombre=abcdef&clave=secreta&dos=segunda&color=azul&talla=m&nota=hola%0D%0Ay&fijo=quieto&orden=ya"), (0, "GET", "/hecho", ""))
        print("con POST va dentro, y si lo mudan sigue sin volver a mandarlo")

        o.tecla("tab")
        o.tecla("ret")
        o.llega()
        o.tecla("tab")
        o.dice("Intro lo manda SIN CIFRAR a 10.0.2.2:8104", "[____________________] Adorno", no=["[Adorno]", "[ ]"])
        o.tecla("tab", 2)
        escribe(o, "abc")
        o.tecla("ret")
        o.dice("Eso dejaría tu contraseña escrita en la dirección. No va.")
        o.tecla("tab", 2)
        o.dice("Eso se manda a algo que no es una web.")
        o.tecla("ret")
        o.tecla("tab")
        o.dice("Eso no va en ningún formulario: no hay a dónde mandarlo.")
        o.tecla("ret")
        exige(o, pedidas, (0, "GET", "/fuera", ""))
        o.tecla("home")
        o.tecla("shift-tab", 5)
        escribe(o, "hola")
        o.tecla("ret")
        o.espera("web pide permiso para conectarse", 2)
        o.ordena("deja 1", .3)
        o.llega()
        o.ordena("teclado 1", .4)
        o.dice("Por POST.", "10.0.2.2:8104/recoge_")
        exige(o, pedidas, (1, "POST", "/recoge", "dato=hola"))
        print("a otra web, FalOS pide permiso; la contraseña no se deja escrita en una dirección, y lo que no es una web no se manda")

        o.tecla("left")
        o.espera("web pide permiso para conectarse", 3)
        o.ordena("deja 1", .3)
        o.llega()
        exige(o, pedidas, (0, "GET", "/fuera", ""))
        print("volver atrás no manda nada")
        o.fuera()
    finally:
        o.qemu.kill()


def repetir():
    pedidas = abre_sitios(8105)
    o = DeEnlaces("repite60", "disco.img")
    try:
        o.abre_web("10.0.2.2:8105/repite")
        o.tecla("tab")
        o.tecla("ret")
        o.llega()
        o.dice("Quiere que se lo mande también a otro sitio. No lo hago.")
        exige(o, pedidas, (0, "GET", "/repite", ""), (0, "POST", "/siete", ""))
        o.ordena("teclado 1", .4)
        o.teclea("10.0.2.2:8105/hecho", .3)
        o.llega()
        o.dice("Apuntado", "10.0.2.2:8105/hecho_")
        o.tecla("left")
        o.llega(2)
        o.dice("Ahí llegaste mandando algo, y no lo mando dos veces.")
        exige(o, pedidas, (0, "GET", "/hecho", ""), (0, "GET", "/siete", ""), (0, "GET", "/otra-vez", ""))
        print("si le piden mandarlo otra vez a otro sitio, no lo hace; y al volver a lo mandado, tampoco lo repite")

        o.teclea("hola mundo", 0)
        o.espera("web pide permiso para conectarse", 2)
        o.ordena("niega 1", 1)
        o.dice("No me dejas conectarme.", "lite.duckduckgo.com/lite/?q=hola+mundo_")
        exige(o, pedidas)
        print("si escribes palabras las busca, y antes pide permiso")
        o.fuera()
    finally:
        o.qemu.kill()


if __name__ == "__main__":
    partes = {"get": con_get, "post": con_post, "repite": repetir}
    for cual in sys.argv[1:] or partes:
        partes[cual]()
    print("todo bien")
