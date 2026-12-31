import html, html.parser, os, random, re, struct, sys, time, urllib.parse

import html59
from html59 import CABEZA, con_simula, corre, dicho

COLA = html59.COLA[:html59.COLA.index("i es 1\n")] + """
funcion suelta_todo con letras y mide
    suelta_dos con mide
    j es 1
    mientras j es menor o igual que mide
        suelta con (elemento j de letras)
        j es j mas 1
    fin
fin

funcion manda_y_cuenta con k
    comparte mandado y hay_cuerpo y cuerpo_mide
    mandado es 0
    hay_cuerpo es falso
    manda_el_formulario con k
    si mandado es 0
        manda_el_formulario con k
    fin
    suelta con mandado
    si mandado no es igual a 0
        suelta_todo con direccion y largo_direccion
        si mandado es 1
            cuerpo_mide es 0
        fin
        suelta_todo con cuerpo y cuerpo_mide
    fin
fin

i es 1
mientras i es menor que largo de casos
    i es i mas 2
    toca es elemento i de casos
    mide es (elemento i mas 1 de casos) mas (elemento i mas 2 de casos) por 256
    copia_region con pagina y 1 y casos y i mas 3 y mide
    largo_pagina es mide
    i es i mas 3 mas mide
    mide es (elemento i de casos) mas (elemento i mas 1 de casos) por 256 mas (elemento i mas 2 de casos) por 65536
    copia_region con traido y 1 y casos y i mas 3 y mide
    i es i mas 3 mas mide
    compon con 1 y mide y verdadero
    pinta_la_pagina
    si toca es 2
        largo_direccion es copia_letras con direccion y traido y mide
        tecleada es verdadero
        pinta_la_direccion
        abre_o_busca
        suelta_todo con direccion y largo_direccion
    si no
        si toca es 1
            repite 14 veces
                mueve_el_elegido con 1
                atiende_en_el_campo con 97
                atiende_en_el_campo con 164
                atiende_en_el_campo con TECLA_DERECHA
                atiende_en_el_campo con TECLA_IZQUIERDA
                atiende_en_el_campo con 32
                atiende_en_el_campo con TECLA_BORRA
            fin
            recorre con 0 menos 100
            para cada fila desde 4 hasta 17
                para cada c desde 2 hasta 8
                    atiende_el_pulso con fila por 256 mas c por 7
                fin
            fin
        fin
        botones es 0
        k es 1
        mientras k es menor o igual que cuantos_enlaces
            si es_boton con k
                botones es botones mas 1
            fin
            k es k mas 1
        fin
        si toca es 1 y botones es mayor que 8
            botones es 8
        fin
        suelta con botones
        k es 1
        mientras k es menor o igual que cuantos_enlaces y botones es mayor que 0
            si es_boton con k
                manda_y_cuenta con k
                botones es botones menos 1
            fin
            k es k mas 1
        fin
        olvida_lo_escrito
    fin
fin
escribe "rechazos: " sin salto
escribe rechazos
escribe "acabado"
"""
ENSENA = """funcion abre_la_escrita
    comparte mandado y tecleada
    tecleada es falso
    mandado es 1
    si hay_cuerpo
        mandado es 2
    fin
fin
"""


def programa(nombre):
    with open("programas/web.fal", encoding="utf-8") as f:
        web = f.read()
    web = web[:web.index("llama_al_sistema con PIDE_VENTANA y COLUMNAS")]
    usa, web = web[:web.index("DUERME es 4")].replace("../comun", "comun"), web[web.index("DUERME es 4"):]
    web = web.replace("../comun", "comun").replace("MESA es 807395328", "MESA es base menos 4096")
    web = re.sub(r"funcion abre_la_escrita\n.*?\nfin\n", ENSENA, web, flags=re.S)
    web = re.sub(r"(funcion trae_la_foto con cual\n).*?\nfin\n", r"\1    devuelve nada\nfin\n", web, flags=re.S)
    return usa + (CABEZA % nombre).replace("    devuelve 0\nfin\n", "    si numero es 38\n        devuelve 1\n    fin\n    devuelve 0\nfin\nmandado es 0\n") + con_simula(web) + COLA


class Lector(html.parser.HTMLParser):
    """Los formularios como los entiende un navegador, y lo que mandaría cada botón."""

    def __init__(self):
        super().__init__()
        self.formularios, self.abierto, self.botones, self.lista, self.zona = [], None, [], None, None

    def campo(self, clase, atributos, valor):
        uno = {"clase": clase, "nombre": atributos.get("name") or "", "valor": valor, "marcado": "checked" in atributos, "atributos": atributos}
        if "disabled" not in atributos and self.abierto is not None:
            self.abierto["campos"].append(uno)
            if clase == "boton":
                self.botones.append((self.abierto, uno))
        return uno

    def handle_starttag(self, marca, pares):
        a = {}
        for nombre, valor in pares:
            a.setdefault(nombre, valor)
        if marca == "form" and self.abierto is None:
            self.abierto = {"a": a, "campos": []}
            self.formularios.append(self.abierto)
        elif marca == "input":
            clase = (a.get("type") or "text").lower()
            if clase in ("button", "reset", "file"):
                return
            clase = {"submit": "boton", "image": "boton", "checkbox": "casilla", "radio": "redondo"}.get(clase, "texto")
            valor = a.get("value")
            if clase in ("casilla", "redondo"):
                valor = "on" if valor is None else valor
            elif clase == "texto" and (a.get("type") or "").lower() != "hidden":
                valor = re.sub("[\r\n]", "", valor or "")
            self.campo(clase, a, valor or "")
        elif marca == "button" and (a.get("type") or "").lower() not in ("button", "reset"):
            self.campo("boton", a, a.get("value") or "")
        elif marca == "select":
            self.lista = self.campo("lista", a, None)
            self.lista["opciones"] = []
        elif marca == "option" and self.lista:
            self.lista["opciones"].append([a.get("value"), "", "selected" in a])
        elif marca == "textarea":
            self.zona = self.campo("texto", a, "")

    def handle_endtag(self, marca):
        if marca == "form":
            self.abierto = None
        elif marca == "select":
            self.lista = None
        elif marca == "textarea":
            self.zona["valor"] = re.sub("^\r?\n", "", self.zona["valor"])
            self.zona = None

    def handle_data(self, texto):
        if self.zona is not None:
            self.zona["valor"] += texto
        elif self.lista and self.lista["opciones"]:
            self.lista["opciones"][-1][1] += texto


def lo_que_manda(donde, formulario, boton):
    datos, redondos = [], {}
    for uno in formulario["campos"]:
        if uno["clase"] == "redondo" and uno["marcado"]:
            redondos[uno["nombre"]] = uno
    for uno in formulario["campos"]:
        clase, valor = uno["clase"], uno["valor"]
        if not uno["nombre"] or clase == "boton" and uno is not boton or clase == "casilla" and not uno["marcado"] or clase == "redondo" and redondos.get(uno["nombre"]) is not uno:
            continue
        if clase == "lista":
            if not uno["opciones"]:
                continue
            elegida = [o for o in uno["opciones"] if o[2]][-1:] or uno["opciones"][:1]
            valor = elegida[0][1].strip() if elegida[0][0] is None else elegida[0][0]
        datos.append((uno["nombre"], re.sub("\r\n|\r|\n", "\r\n", valor)))
    a, suyo = formulario["a"], boton["atributos"]
    mandado = urllib.parse.urlencode(datos, safe="*").replace("~", "%7E")
    accion = suyo.get("formaction") or a.get("action") or ""
    destino = html59.esperada(donde, accion) if accion else donde
    dentro = (suyo.get("formmethod") or a.get("method") or "").lower() == "post"
    if dentro:
        return 2, destino, mandado
    casa = destino.split("?")[0]
    if "/" not in casa.replace("https://", ""):
        casa += "/"
    return 1, casa + "?" + mandado, ""


VALORES = ["hola", "dos palabras", "a&b=c", "ñandú", "€ y ☃", "😀 riendo", "100%", "x+y", "*-._~", "\"comillas\"", "línea\nuna", "a\r\nb", "", "  huecos  ", "<b>"]


def un_formulario(azar):
    dicho = lambda texto: html.escape(texto) if azar.random() < .7 else "".join("&#%d;" % ord(c) for c in texto)
    nombre = lambda: azar.choice(["q", "uno", "dos", "año", "con espacio", "x[]", ""])
    campos = []
    for _ in range(azar.randint(0, 9)):
        valor = dicho(azar.choice(VALORES))
        muerto = azar.choice(["", "", "", " disabled"])
        campos.append(azar.choice([
            lambda: '<input name="%s" value="%s"%s>' % (nombre(), valor, muerto), lambda: "<INPUT TYPE=Hidden NAME='%s' VALUE=\"%s\"/>" % (nombre(), valor),
            lambda: '<input type=search size=%d name="%s" value="%s">' % (azar.randint(0, 90), nombre(), valor), lambda: '<input type=email name="%s">' % nombre(),
            lambda: '<input type="checkbox" name="%s" value="%s" %s>' % (nombre(), valor, azar.choice(["checked", "", "checked=checked"])), lambda: '<input type=checkbox name="%s" checked>' % nombre(),
            lambda: '<input type=radio name="%s" value="%s" %s>' % (nombre(), valor, azar.choice(["checked", ""])),
            lambda: '<textarea name="%s"%s>%s%s</textarea>' % (nombre(), muerto, azar.choice(["", "\n", "\n\n"]), valor),
            lambda: '<select name="%s">%s</select>' % (nombre(), "".join("<option%s%s>%s%s" % (azar.choice(["", ' value="%s"' % dicho(azar.choice(VALORES))]), azar.choice(["", "", " selected"]), dicho(azar.choice(["Uno", "Dos ñ", "Tres & más"])), azar.choice(["", "</option>\n"])) for _ in range(azar.randint(0, 5)))),
            lambda: '<input type=button name=b value=no><input type=reset name=r><input type=file name=f>', lambda: '<p>texto <a href=/otro>otro</a>',
        ])())
    for _ in range(azar.randint(1, 3)):
        campos.insert(azar.randint(0, len(campos)), azar.choice([
            '<input type=submit name="%s" value="%s">' % (nombre(), dicho(azar.choice(VALORES))), "<input type=submit>", "<button name=orden value=ya>Ir</button>", "<button><img src=/x.png></button>",
            '<button formaction="/otra?x=1" formmethod=post name=b>Otra</button>', '<input type=image name="" src=/lupa.png alt=Lupa>', "<button type=submit formmethod=get>G</button>"]))
    accion = azar.choice(["", ' action="%s"' % html.escape(azar.choice(["/busca", "busca?se=pierde", "https://sitio.web/x/../y", "//casa.web", "?z=1", "", "a b", "/r#ancla"]))])
    return "<form%s%s>%s</form>" % (accion, azar.choice(["", " method=get", " method=POST", " METHOD='post'"]), "".join(campos))


def lee(nombre, qemu, tipos, segundos):
    hasta = time.time() + segundos
    while time.time() < hasta and "acabado" not in dicho(nombre) and "X  " not in dicho(nombre):
        time.sleep(.2)
    time.sleep(.3)
    qemu.kill()
    qemu.wait()
    with open(nombre + ".sale", "rb") as f:
        sale = f.read()
    van, todos = 0, []

    def trozo():
        nonlocal van
        mide = struct.unpack_from("<H", sale, van)[0]
        van += 2 + mide
        return sale[van - mide:van].decode("latin-1")

    for tipo in tipos:
        if van >= len(sale):
            break
        if tipo == 2:
            todos.append(trozo())
            continue
        suyos, botones = [], sale[van]
        van += 1
        for _ in range(botones):
            if van >= len(sale):
                break
            como = sale[van]
            van += 1
            suyos.append((como, trozo(), trozo()) if como else (0, "", ""))
        todos.append(suyos)
    return todos


def busqueda(texto):
    if not re.match("https?://", texto):
        casa = texto.split("/")[0]
        if " " in texto or not casa.isascii() or not ("." in casa or ":" in casa):
            return "https://duckduckgogg42xjoc72x3sjasowoarfbgcmvfimaftt6twagswzczad.onion/lite/?q=" + urllib.parse.quote_plus(texto.rstrip(" "), safe="*").replace("~", "%7E")
    return texto if texto.isascii() else urllib.parse.quote(texto, safe="".join(map(chr, range(33, 127))))


if __name__ == "__main__":
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    cuantas = int(sys.argv[2]) if len(sys.argv) > 2 else 600
    azar = random.Random(semilla)
    html59.programa = programa
    buenos = [(azar.choice(["una.web/dir/pagina?v=1", "https://otra.web", "https://otra.web/"]), "".join(un_formulario(azar) for _ in range(azar.randint(1, 3)))) for _ in range(cuantas)]
    escritas = ["yellowstone", "dos palabras", "info.cern.ch", "www.gnu.org/philosophy/", "10.0.2.2:8080/x", "http://router", "https://x", "qué es una ñ", "España", "es.wikipedia.org/wiki/España", "a/b", "c++ & más", "hola ", "node.js qué", "localhost:80", "~*_-"]
    lotes = [[(0, donde.encode(), pagina.encode()) for donde, pagina in buenos] + [(2, b"una.web", t.encode("cp437")) for t in escritas],
             [(1, b"https://una.web/dir/pagina", html59.rompe(azar, "".join(un_formulario(azar) for _ in range(azar.randint(1, 5))).encode())) for _ in range(cuantas)]]
    nombres = "html60_a", "html60_b"
    qemus = []
    for nombre, lote in zip(nombres, lotes):
        for resto in ".txt", ".sale":
            if os.path.exists(nombre + resto):
                os.remove(nombre + resto)
        qemus.append(corre(nombre, [(bytes([toca]) + struct.pack("<H", len(donde)) + donde, pagina) for toca, donde, pagina in lote]))
    salen = [lee(nombre, qemu, [caso[0] for caso in lote], 700) for nombre, qemu, lote in zip(nombres, qemus, lotes)]
    for nombre, sale, lote in zip(nombres, salen, lotes):
        if len(sale) != len(lote) or "rechazos: 0" not in dicho(nombre):
            with open(nombre + "_rota.html", "wb") as f:
                f.write(lote[min(len(sale), len(lote) - 1)][2])
            sys.exit("%s se para en la %d: %s" % (nombre, len(sale), dicho(nombre)))
    mal = van = 0
    for (donde, pagina), suyos in zip(buenos, salen[0]):
        lector = Lector()
        lector.feed(pagina)
        lector.close()
        esperado = [lo_que_manda(donde, *boton) for boton in lector.botones]
        van += len(esperado)
        cortos = [uno if len(uno[1]) <= 500 and len(uno[2]) <= 2800 else (0, "", "") for uno in esperado]
        if suyos != cortos:
            mal += 1
            if mal < 5:
                print("%s\n  sale %r\n  y es %r" % (pagina, suyos, cortos))
    for texto, sale in zip(escritas, salen[0][cuantas:]):
        if sale != busqueda(texto):
            mal += 1
            print("%r sale %r y es %r" % (texto, sale, busqueda(texto)))
    if mal:
        sys.exit("%d mal" % mal)
    print("%d botones mandan lo mismo que un navegador, y %d páginas rotas a propósito no lo tumban" % (van, cuantas))
    print("todo bien")
