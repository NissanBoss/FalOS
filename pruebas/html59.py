import html, os, random, re, struct, subprocess, sys, time, urllib.parse

CABEZA = """
casos es incluye_archivo de "%s.dat"
base es final_del_nucleo mas 2097152
base es base menos base resto 2097152
rechazos es 0

funcion simula con numero y a y b
    comparte rechazos
    si numero es 16
        devuelve base mas a por 2097152
    si no si numero es 13
        si (cociente con a y 256) es menor que 1 o (cociente con a y 256) es mayor que 18 o a resto 256 es menor que 1 o a resto 256 es mayor que 60 o b resto 256 es menor que 32 o (cociente con b y 256) resto 16 es 0 o b es mayor que 8191
            rechazos es rechazos mas 1
        fin
    fin
    devuelve 0
fin
"""
COLA = """
funcion suelta con byte
    pon_en_puerto con 233 y byte
fin

funcion suelta_dos con n
    suelta con n resto 256
    suelta con (cociente con n y 256) resto 256
fin

i es 1
mientras i es menor que largo de casos
    mide es (elemento i de casos) mas (elemento i mas 1 de casos) por 256
    copia_region con pagina y 1 y casos y i mas 2 y mide
    largo_pagina es mide
    i es i mas 2 mas mide
    mide es (elemento i de casos) mas (elemento i mas 1 de casos) por 256 mas (elemento i mas 2 de casos) por 65536
    copia_region con traido y 1 y casos y i mas 3 y mide
    i es i mas 3 mas mide
    largo_ancla es 3
    para cada k desde 1 hasta 3
        elemento k de ancla es 97
    fin
    compon con 1 y mide y verdadero
    va_al_ancla
    pinta_la_pagina
    repite 6 veces
        mueve_el_elegido con 1
    fin
    recorre con 30
    mueve_el_elegido con 0 menos 1
    para cada fila desde 4 hasta 17
        elegido es 0
        atiende_el_pulso con fila por 256 mas 12
    fin
    suelta_dos con lineas
    suelta_dos con cuantos_enlaces
    k es 1
    mientras k es menor o igual que cuantos_enlaces
        hecho es a_donde_va con k
        k es k mas 1
        largo_direccion es copia_letras con direccion y destino y largo_destino
        pinta_la_direccion
        suelta con 0 menos hecho
        suelta_dos con largo_destino
        j es 1
        mientras j es menor o igual que largo_destino
            suelta con (elemento j de destino)
            j es j mas 1
        fin
    fin
fin
escribe "rechazos: " sin salto
escribe rechazos
escribe "acabado"
"""


def con_simula(codigo):
    sale, donde = "", 0
    for llamada in re.finditer("llama_al_sistema con ", codigo):
        sale += codigo[donde:llamada.start()]
        i, hondo, sueltos = llamada.end(), 0, 1
        while codigo[i] != "\n" and not (hondo == 0 and codigo[i] == ")"):
            hondo += {"(": 1, ")": -1}.get(codigo[i], 0)
            if hondo == 0 and codigo.startswith(" y ", i):
                sueltos += 1
            if hondo == 0 and codigo.startswith(" es ", i) or codigo.startswith(" no es ", i) and hondo == 0:
                break
            i += 1
        sale += "simula con " + codigo[llamada.end():i] + " y 0" * (3 - sueltos)
        donde = i
    return sale + codigo[donde:]


def programa(nombre):
    with open("programas/web.fal", encoding="utf-8") as f:
        web = f.read()
    web = web[:web.index("llama_al_sistema con PIDE_VENTANA y COLUMNAS")]
    usa, web = web[:web.index("DUERME es 4")].replace("../comun", "comun"), web[web.index("DUERME es 4"):]
    web = web.replace("../comun", "comun").replace("MESA es 807395328", "MESA es base menos 4096")
    web = re.sub(r"(funcion abre_el_elegido\n).*?\nfin\n", r"\1    devuelve nada\nfin\n", web, flags=re.S)
    return usa + CABEZA % nombre + con_simula(web) + COLA


def corre(nombre, casos):
    with open(nombre + ".dat", "wb") as f:
        for donde, pagina in casos:
            f.write(struct.pack("<H", len(donde)) + donde + struct.pack("<I", len(pagina))[:3] + pagina)
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as f:
        f.write(programa(nombre))
    subprocess.run([os.environ.get("FAL", "fal"), "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    return subprocess.Popen(["qemu-system-x86_64", "-m", "256", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none", "-no-reboot",
                             "-serial", "file:" + nombre + ".txt", "-debugcon", "file:" + nombre + ".sale"])


def dicho(nombre):
    try:
        with open(nombre + ".txt", encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def recoge(nombre, qemu, cuantos, segundos):
    hasta = time.time() + segundos
    while time.time() < hasta and "acabado" not in dicho(nombre) and "X  " not in dicho(nombre):
        time.sleep(.2)
    time.sleep(.3)
    qemu.kill()
    qemu.wait()
    with open(nombre + ".sale", "rb") as f:
        sale = f.read()
    van, todos = 0, []
    while van + 4 <= len(sale) and len(todos) < cuantos:
        lineas, enlaces = struct.unpack_from("<2H", sale, van)
        van += 4
        suyos = []
        for _ in range(enlaces):
            if van + 3 > len(sale):
                break
            mide = struct.unpack_from("<H", sale, van + 1)[0]
            suyos.append((sale[van], sale[van + 3:van + 3 + mide].decode("latin-1")))
            van += 3 + mide
        todos.append((lineas, suyos))
    return todos


def esperada(donde, enlace):
    """Lo que diría un navegador, con las reglas de Python para juntar direcciones."""
    enlace = enlace.strip(" \n\t").replace("\\", "/")
    if enlace.split("#")[0] == "":
        return donde
    entera = donde if donde.startswith("https://") else "http://" + donde
    if "/" not in entera.split("://")[1].split("?")[0]:
        entera = entera.replace("?", "/?", 1) if "?" in entera else entera + "/"
    enlace = re.sub("^https?:", lambda e: e[0].lower(), enlace, flags=re.I)
    sale = urllib.parse.urldefrag(urllib.parse.urljoin(entera, enlace))[0]
    trozos = urllib.parse.urlsplit(sale)
    if trozos.path:
        sin_puntos = urllib.parse.urljoin("http://x/", re.sub("^/+(?=;)", "/./", trozos.path))
        sale = urllib.parse.urlunsplit(trozos._replace(path=sin_puntos[len("http://x"):]))
    esquema, resto = sale.split("://", 1)
    casa, _, ruta = resto.partition("/")
    if "?" in casa:
        casa, _, pregunta = casa.partition("?")
        ruta = "?" + pregunta
    sin_barra = "/" not in resto and "?" not in resto
    ruta = "" if sin_barra else "/" + urllib.parse.quote(ruta, safe="".join(map(chr, set(range(33, 127)) - set(b"\"<>^`{|}\\"))))
    return ("https://" if esquema == "https" else "") + casa + ruta


def una_direccion(azar):
    ruta = lambda n: "/".join(azar.choice(["a", "b.html", "..", ".", "carpeta", "x y", "ñu", "%20", "c+d", ";p"]) for _ in range(azar.randint(1, n)))
    limpia = lambda n: "/".join(azar.choice(["a", "b.html", "carpeta", "uno"]) for _ in range(azar.randint(1, n)))
    donde = azar.choice(["", "https://"]) + azar.choice(["una.web", "otra.web:8080", "a" * 56 + ".onion"]) + azar.choice(["", "/", "/" + limpia(4), "/" + limpia(3) + "/", "/" + limpia(2) + "?q=a/b/../c"])
    enlace = azar.choice([lambda: ruta(5), lambda: "/" + ruta(4), lambda: "//casa.web/" + ruta(3), lambda: "https://sitio.web", lambda: "http://sitio.web/" + ruta(3), lambda: "HTTPS://sitio.web/" + ruta(3),
                          lambda: "?b=" + ruta(2), lambda: "", lambda: "https://sitio.web?x=1", lambda: ruta(2) + "?r=/../x&s=&eacute;<"])()
    return donde, enlace + azar.choice(["", "", "", "#", "#sitio"])


def rompe(azar, pagina):
    pagina = bytearray(pagina)
    for _ in range(azar.choice([1, 5, 40])):
        a = azar.randrange(len(pagina))
        que = azar.random()
        if que < .3:
            pagina[a] = azar.randrange(256)
        elif que < .5:
            del pagina[a:a + azar.randrange(1, 30)]
        elif que < .8:
            pagina[a:a] = azar.choice([b"<", b">", b'"', b"'", b"&", b"&#", b"&#x110000;", b"<a href=", b"<img src='", b"<!--", b"</", b"<a ", b"=", b"/", b"<script", b"<svg", b"id=aaa", b"<base href=", b"&#99999999999999999999;", b"\xf0\x9f", b"\xe2"])
        else:
            pagina[a:a] = bytes([azar.randrange(256)]) * azar.choice([3, 70, 600, 9000])
        if len(pagina) < 2:
            pagina += b"<a"
    return bytes(pagina)


def una_pagina(azar):
    trozos = []
    for _ in range(azar.randint(1, 60)):
        texto = " ".join(azar.choice(["hola", "&eacute;so", "adiós", "&middot;", "…", "x" * azar.randint(1, 80), "&nada;", "€"]) for _ in range(azar.randint(0, 8)))
        trozos.append(azar.choice(["<p>%s", "<a href='%s'>%s</a>" % (una_direccion(azar)[1].replace("%", "%%"), "%s"), "<h2 id=aaa>%s</h2>", "<img src=/f.png alt='%s'>", "<li>%s", "<a href=x><img data-src=y alt=\"%s\"></a>", "<title>%s</title>", "<b title='>'>%s</b>", "<!-- %s -->", "%s\n"]) % texto.replace("'", ""))
    return "".join(trozos).encode(azar.choice(["utf-8", "utf-8", "latin-1"]), "replace")


if __name__ == "__main__":
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else 59
    cuantas = int(sys.argv[2]) if len(sys.argv) > 2 else 1500
    azar = random.Random(semilla)
    direcciones = [una_direccion(azar) for _ in range(cuantas)]
    nombres = "html59_a", "html59_b"
    lotes = [[(d.encode(), ('<a href="%s">x</a>' % html.escape(e)).encode()) for d, e in direcciones],
             [(b"una.web/dir/pagina", rompe(azar, una_pagina(azar))) for _ in range(cuantas)]]
    for nombre in nombres:
        for resto in ".txt", ".sale":
            if os.path.exists(nombre + resto):
                os.remove(nombre + resto)
    qemus = [corre(nombre, lote) for nombre, lote in zip(nombres, lotes)]
    juntas, rotas = [recoge(nombre, qemu, cuantas, 200) for nombre, qemu in zip(nombres, qemus)]
    mal = 0
    for (donde, enlace), (_, suyos) in zip(direcciones, juntas):
        sale = suyos[0][1] if suyos else "nada"
        if sale != esperada(donde, html.unescape(html.escape(enlace))):
            mal += 1
            if mal < 12:
                print("%r desde %r: sale %r y es %r" % (enlace, donde, sale, esperada(donde, enlace)))
    for nombre, todos in zip(nombres, (juntas, rotas)):
        if len(todos) != cuantas or "rechazos: 0" not in dicho(nombre):
            with open(nombre + "_rota.html", "wb") as f:
                f.write(lotes[nombres.index(nombre)][min(len(todos), cuantas - 1)][1])
            sys.exit("%s se para en la %d: %s" % (nombre, len(todos), dicho(nombre)))
    if mal:
        sys.exit("%d direcciones mal" % mal)
    print("%d direcciones juntadas como Python, y %d páginas rotas a propósito con %d enlaces: ninguna lo tumba" % (cuantas, cuantas, sum(len(s) for _, s in rotas)))
    print("todo bien")
