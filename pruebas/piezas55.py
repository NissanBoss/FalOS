import hashlib, os, random, re, struct, subprocess, sys, time

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from circuito54 import Autoridad, lista_de, mapa
from vecinos55 import PESOS, Vecino, en_64, ntor

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/curva.fal"
usa "comun/tls.fal"
usa "comun/firmas.fal"
usa "comun/dias.fal"
usa "comun/papeles.fal"
usa "comun/enlace.fal"
usa "comun/sha1.fal"
usa "comun/ntor.fal"
usa "comun/mapa.fal"
usa "comun/tabla.fal"
usa "comun/camino.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
tabla es base mas 65536
fichas es base mas 1572864
casos es incluye_archivo de "%s.dat"
autoridades es incluye_archivo de "piezas55_autoridades.txt"
suma es region con base mas 1638400 y 20
hechas es region con base mas 1638432 y 72
pedido es region con base mas 1642496 y 4096

funcion ensucia
    para cada i desde 1 hasta 40960
        elemento i de (region con fichas y 40960) es 170
    fin
    para cada i desde 1 hasta 8192
        elemento i de (region con base y 8192) es 170
    fin
fin

funcion ensena con bytes
    n es 0
    para cada i desde 1 hasta 7
        n es n por 256 mas elemento i de bytes
    fin
    escribe n
fin

funcion resume con bytes y desde y cuantos
    sha1 con base mas 32768 y bytes y desde y cuantos y suma
    ensena con suma
fin

funcion prueba_ntor con desde
    copia_region con (region con base mas 4096 y 32) y 1 y casos y desde y 32
    copia_region con hechas y 1 y casos y desde mas 32 y 52
    empieza_ntor con base y (region con base mas 1638432 y 20) y (region con base mas 1638452 y 32)
    ensena con (publica_ntor con base)
    si acaba_ntor con base y casos y desde mas 84 y hechas
        resume con hechas y 1 y 72
    si no
        escribe "no cuadra"
    fin
    quedan es 0
    para cada i desde 1 hasta 4896
        quedan es quedan mas elemento i de (region con base y 4896)
    fin
    si quedan es mayor que 0
        escribe "no se borra"
    fin
fin

funcion a_trozos con cual y desde y mide y trozo
    hecho es 0
    mientras mide es mayor que 0 y hecho es mayor o igual que 0
        n es trozo
        si n es mayor que mide
            n es mide
        fin
        si cual es 1
            hecho es lee_mapa con base y autoridades y casos y desde y desde mas n menos 1
        si no
            hecho es lee_fichas con base y tabla y fichas y casos y desde y desde mas n menos 1
        fin
        desde es desde mas n
        mide es mide menos n
    fin
    devuelve hecho
fin

funcion prueba_tabla con desde y mide y trozo
    empieza_mapa con base y tabla
    escribe a_trozos con 1 y desde y mide y trozo
    cuantos es elemento 6 de (cuentas_mapa con base)
    resume con (region con tabla y (cuantos mas 1) por 96) y 97 y cuantos por 96
fin

funcion prueba_suerte con desde y mide
    cuantos es elemento 6 de (cuentas_mapa con base)
    mientras mide es mayor que 0
        primero es numero_en_bytes con casos y desde y 2
        de_salida es (elemento desde mas 2 de casos) es 1
        a_ciegas es (elemento desde mas 3 de casos) es 1
        dado es numero_en_bytes con casos y desde mas 4 y 7
        todo es suma_de_pesos con tabla y cuantos y primero y de_salida y a_ciegas
        escribe todo
        si todo es mayor que 0
            escribe el_que_toca con tabla y primero y de_salida y a_ciegas y dado resto todo
        fin
        desde es desde mas 11
        mide es mide menos 11
    fin
fin

funcion prueba_fichas con desde y mide y otra y trozo
    primero es numero_en_bytes con casos y desde y 2
    empieza_fichas con fichas y primero
    para cada i desde 1 hasta 63
        cual es numero_en_bytes con casos y desde mas i por 2 y 2
        elemento i de (tiradas_de con fichas) es cual
        mete_candidata con fichas y cual
    fin
    cuantos es escribe_lo_que_pido con pedido y tabla y fichas
    resume con pedido y 1 y cuantos menos 1
    empieza_respuesta con base
    hecho es a_trozos con 2 y desde mas mide y otra y trozo
    si hecho es menor que 0
        escribe hecho
        devuelve nada
    fin
    acaba_una_ficha con base y tabla y fichas
    escribe elemento 3 de (candidata con fichas y 0)
    mientras elige_dos con tabla y fichas y primero
        elegido es elemento 4 de (candidata con fichas y 0)
        m es cociente con elegido y 256
        e es elegido resto 256
        escribe (elemento 1 de (candidata con fichas y m)) por 65536 mas elemento 1 de (candidata con fichas y e)
        ensena con (ntor_de con fichas y m)
        ensena con (eterna_de con fichas y e)
    fin
    escribe "no hay más"
fin

i es 1
mientras i es menor que largo de casos
    clase es elemento i de casos
    trozo es numero_en_bytes con casos y i mas 1 y 2
    mide es numero_en_bytes con casos y i mas 3 y 4
    otra es numero_en_bytes con casos y i mas 7 y 4
    i es i mas 11
    si clase no es igual a 3
        ensucia
    fin
    si clase es 1
        prueba_ntor con i
    si no si clase es 2
        prueba_tabla con i y mide y trozo
    si no si clase es 3
        prueba_suerte con i y mide
    si no
        prueba_fichas con i y mide y otra y trozo
    fin
    i es i mas mide mas otra
fin
escribe "acabado"
"""
A_LA_VEZ = min(4, os.cpu_count() or 1)
semilla = int(sys.argv[1]) if len(sys.argv) > 1 else 55
azar = random.Random(semilla)
tandas = [[] for _ in range(A_LA_VEZ)]


def primeros(bytes_):
    return str(int.from_bytes(bytes_[:7], "big"))


def resumen(letras):
    return primeros(hashlib.sha1(letras).digest())


def mete(tanda, clase, letras, sale, otra=b""):
    trozo = azar.choice([1, 5, 63, 498, 3000])
    tanda.append((bytes([clase]) + trozo.to_bytes(2, "big") + len(letras).to_bytes(4, "big") + len(otra).to_bytes(4, "big") + letras + otra, sale))


def un_ntor(tanda, estropea):
    mia, llave, huella = X25519PrivateKey.from_private_bytes(azar.randbytes(32)), X25519PrivateKey.from_private_bytes(azar.randbytes(32)), azar.randbytes(20)
    publica = mia.public_key().public_bytes_raw()
    contesta, claves = ntor(huella, llave, publica, X25519PrivateKey.from_private_bytes(azar.randbytes(32)))
    suya = llave.public_key().public_bytes_raw()
    if estropea == 1:
        rota = bytearray(contesta)
        rota[azar.randrange(64)] ^= 1 << azar.randrange(7)
        contesta = bytes(rota)
    elif estropea == 2:
        contesta = bytes(32) + contesta[32:]
    elif estropea == 3:
        suya = X25519PrivateKey.from_private_bytes(azar.randbytes(32)).public_key().public_bytes_raw()
    elif estropea == 4:
        huella = azar.randbytes(20)
    mete(tanda, 1, mia.private_bytes_raw() + huella + suya + contesta, [primeros(publica), "no cuadra" if estropea else resumen(claves)])


FAMILIAS = ["ed25519:" + en_64(azar.randbytes(32)) for _ in range(12)]


def vecino(i):
    marcas = [marca for marca, cada in (("BadExit", .05), ("Exit", .5), ("Fast", .9), ("Guard", .4), ("Running", .95), ("Valid", .95), ("V2Dir", .5)) if azar.random() < cada]
    familia = " ".join(azar.sample(FAMILIAS, azar.choice([1, 1, 1, 2, 6]))) if azar.random() < .7 else None
    uno = Vecino(i, "%d.%d.%d.%d" % (azar.choice([1, 9, 10, 255]), azar.choice([0, 3, 77, 255]), azar.randrange(256), azar.randrange(256)), " ".join(marcas),
                 azar.choice([0, 1, 37, 4000, 370000, 4294967295]), familia,
                 azar.choice([None, "accept 80,443", "accept 443", "accept 80", "accept 1-442,444-65535", "accept 20-23,79-81,443-444", "accept 1-65535",
                               "reject 25", "reject 80", "reject 400-500", "reject 70-90,400-500", "accept 4430,44", "accept 20-23,443-444"]),
                 azar.randbytes(20), azar.choice([1, 443, 9001, 65535]))
    uno.nombre = "".join(azar.choices("abcXYZ019", k=azar.randrange(1, 20)))
    uno.eterna = azar.randbytes(32)
    return uno


def conocido(a, b):
    return a is b or a.ip.split(".")[:2] == b.ip.split(".")[:2] or bool(set((a.familia or "").split()) & set((b.familia or "").split()))


def es_salida(uno):
    marcas = uno.marcas.split()
    return "Exit" in marcas and "BadExit" not in marcas


def deja_salir(uno):
    if not uno.salidas:
        return False
    clase, lista = uno.salidas.split()
    dentro = [any(int(trozo.split("-")[0]) <= puerto <= int(trozo.split("-")[-1]) for trozo in lista.split(",")) for puerto in (80, 443)]
    return all(dentro) if clase == "accept" else not any(dentro)


def en_la_tabla(uno):
    marcas = uno.marcas.split()
    cuales = es_salida(uno) + 2 * ("Guard" in marcas) + 4 * ({"Fast", "Running", "Valid"} <= set(marcas))
    ip = int.from_bytes(bytes(map(int, uno.ip.split("."))), "big")
    return struct.pack("<QQQ", cuales, uno.ancho, ip << 16 | uno.puerto) + uno.huella + uno.su_huella() + uno.nombre.encode().ljust(20, b"\0")


def pesos_de(vecinos, pesos, primero, de_salida, a_ciegas):
    dicen = dict(trozo.split("=") for trozo in pesos.split())
    todos = []
    for uno in vecinos:
        marcas = uno.marcas.split()
        vale = {"Fast", "Running", "Valid"} <= set(marcas) and uno is not primero and uno.ip.split(".")[:2] != primero.ip.split(".")[:2]
        if not vale or (de_salida and not es_salida(uno)):
            todos.append(0)
            continue
        cual = {(0, 0): "m", (1, 0): "e", (0, 1): "g", (1, 1): "d"}[es_salida(uno), "Guard" in marcas]
        todos.append(1 if a_ciegas else uno.ancho * int(dicen.get("W%s%s" % ("e" if de_salida else "m", cual), 10000)))
    return todos


def unas_fichas(tanda, vecinos):
    primero = azar.randrange(len(vecinos))
    tiradas = [azar.randrange(len(vecinos)) for _ in range(63)]
    pool = sorted({primero, *tiradas})
    pedido = "GET /tor/micro/d/" + "-".join(en_64(vecinos[i].su_huella()) for i in pool) + ".z"
    letras = [vecinos[i].ficha() for i in pool if i == primero or azar.random() > .1]
    azar.shuffle(letras)
    texto = bytearray("".join(letras).encode())
    for _ in range(azar.choice([0, 0, 1, 5, 30])):
        sitio = azar.randrange(len(texto))
        if azar.random() < .5:
            texto[sitio] = azar.randrange(256)
        elif azar.random() < .5:
            del texto[sitio:sitio + azar.choice([1, 40])]
        else:
            texto[sitio:sitio] = azar.choice([b"\n", b"onion-key\n", b"family-ids " + b"z" * 500 + b"\n", b"p \n", b" ", b"\0"])
    if azar.random() < .1:
        del texto[azar.randrange(len(texto)):]
    texto = bytes(texto)
    entero = texto[:texto.rfind(b"\n") + 1]
    llegan = {hashlib.sha256(trozo).digest() for trozo in re.split(rb"(?m)^(?=onion-key\n)", entero)}
    hay = {i for i in pool if vecinos[i].su_huella() in llegan}
    if primero not in hay:
        return unas_fichas(tanda, vecinos)
    sale = [resumen(pedido.encode()), str(len(hay))]
    gastadas, sigue = set(), True
    while sigue:
        sigue = False
        for e in tiradas[:48]:
            medios = [m for m in tiradas[48:] if m in hay - gastadas and not conocido(vecinos[m], vecinos[primero]) and not conocido(vecinos[m], vecinos[e])]
            if e in hay - gastadas and deja_salir(vecinos[e]) and not conocido(vecinos[e], vecinos[primero]) and medios:
                m, sigue = medios[0], True
                gastadas |= {m, e}
                sale += [str((m + 1) * 65536 + e + 1), primeros(vecinos[m].llave.public_key().public_bytes_raw()), primeros(vecinos[e].eterna)]
                break
    mete(tanda, 4, b"".join((i + 1).to_bytes(2, "big") for i in [primero] + tiradas), sale + ["no hay más"], texto)


for tanda in tandas:
    for estropea in [0, 0, 1, 1, 1, 2, 3, 4]:
        un_ntor(tanda, estropea)
    for vez in range(6):
        vecinos = [vecino(i) for i in range(azar.choice([3, 60, 150]))]
        pesos = azar.choice([PESOS, "Wmg=0 Wmm=1 Wed=10000 Wmd=77", "nada=1"])
        texto = mapa(0, vecinos=vecinos, pesos=pesos).encode()
        mete(tanda, 2, texto, ["0", resumen(b"".join(map(en_la_tabla, vecinos)))])
        suertes, sale = b"", []
        for _ in range(12):
            primero, de_salida, a_ciegas, dado = azar.randrange(len(vecinos)), azar.random() < .5, azar.random() < .3, azar.randrange(2 ** 56)
            suertes += (primero + 1).to_bytes(2, "big") + bytes([de_salida, a_ciegas]) + dado.to_bytes(7, "big")
            todos = pesos_de(vecinos, pesos, vecinos[primero], de_salida, a_ciegas)
            sale.append(str(sum(todos)))
            if sum(todos):
                queda = dado % sum(todos)
                for toca, peso in enumerate(todos, 1):
                    queda -= peso
                    if queda < 0:
                        break
                sale.append(str(toca))
        mete(tanda, 3, suertes, sale)
        for _ in range(8):
            unas_fichas(tanda, vecinos)
with open("piezas55_autoridades.txt", "w", newline="\n") as archivo:
    archivo.write(lista_de([Autoridad("una")]))


def lanza(cual):
    nombre = "piezas55_%d" % cual
    with open(nombre + ".dat", "wb") as archivo:
        archivo.write(b"".join(caso for caso, _ in tandas[cual]))
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(CABEZA % nombre)
    subprocess.run(["fal", "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    if os.path.exists(nombre + ".txt"):
        os.remove(nombre + ".txt")
    return subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none",
                             "-serial", "file:%s.txt" % nombre, "-no-reboot"])


def dicho(cual):
    if not os.path.exists("piezas55_%d.txt" % cual):
        return ""
    with open("piezas55_%d.txt" % cual, encoding="utf-8", errors="replace") as serie:
        return serie.read()


empieza = time.time()
maquinas = [lanza(cual) for cual in range(A_LA_VEZ)]
while time.time() < empieza + 600 and not all("acabado" in dicho(cual) or "X  " in dicho(cual) for cual in range(A_LA_VEZ)):
    time.sleep(0.5)
for maquina in maquinas:
    maquina.kill()
for cual, tanda in enumerate(tandas):
    visto = [linea for linea in dicho(cual).splitlines() if linea.strip()]
    van = 0
    for n, (caso, sale) in enumerate(tanda):
        if visto[van:van + len(sale)] != sale:
            sys.exit("caso %d de la %d, de la clase %d: sale %r y tenía que salir %r" % (n, cual, caso[0], visto[van:van + len(sale) + 1][:9], sale[:9]))
        van += len(sale)
    if visto[van:] != ["acabado"]:
        sys.exit("sobra o falta algo: %r" % visto[van:][:5])
caminos = sum(sale.index("no hay más") // 3 for tanda in tandas for caso, sale in tanda if caso[0] == 4)
print("%d casos de llaves, sorteos y fichas, muchas estropeadas, como los da Python, y %d caminos, en %.0f s" % (sum(map(len, tandas)), caminos, time.time() - empieza))
print("todo bien")
