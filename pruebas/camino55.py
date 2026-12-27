import base64, os, random, sys, threading, zlib

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from circuito54 import ALARGA, CERRADO, CORTADO, DE_RELE, Autoridad, lista_de, mapa
from repetidor53 import (PAPELES, PRESENTACION, RETO, SALUDO, Certificado, Ordenador, celda, disco_con, escucha, junta,
                         lista_de_verdad, papel, publica, renglon)
from vecinos55 import PESOS, Camino, Vecino, en_64

PUERTOS = range(9061, 9065)
MAPA, LLAVES, FICHAS = "/tor/status-vote/current/consensus-microdesc.z", "/tor/keys/all", "/tor/micro/d/"
TRES = "Tu circuito de Tor, con tres repetidores"
Ordenador.BIEN = TRES, "El tercero", "Te ve llegar"
for sobra in os.listdir():
    if sobra.startswith("camino55_") and sobra.endswith((".txt", ".pem", ".img")):
        os.remove(sobra)

azar = random.Random(55)
mio = Certificado("camino55_mio.pem")
eterna, de_ahora = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
PRINCIPIO = (celda(SALUDO, b"\0\3\0\4\0\5", 2)
             + celda(PAPELES, junta([(4, papel(4, 1, publica(de_ahora), eterna, con_firmante=True)), (5, papel(5, 3, mio.huella, de_ahora))]))
             + celda(RETO, bytes(38)) + celda(PRESENTACION, bytes(4) + b"\4\4\x7f\0\0\1\1\4\4\x7f\0\0\1"))
suyas = [Autoridad("autoridad%d" % i) for i in range(3)]
CERTIFICADOS = "".join(una.certificado() for una in suyas).encode()
PUERTA = os.urandom(20)
DE_LA_PUERTA = "ed25519:" + en_64(os.urandom(32))
ABREN = "accept 80,443", "reject 1-79,445-65535"
descuidos, vistos, claves = [], [], []


def barrio(cuantos=300, familia=None, red=None, salidas="accept 80,443", de_salida=0.4):
    """La puerta, que está en 10.0.0.0/16, y los demás repartidos en unas cuantas familias y redes."""
    vecinos = [Vecino(0, "10.0.7.7", "Exit Fast Guard Running Valid", familia="nada:a " + DE_LA_PUERTA, huella=PUERTA)]
    familias = ["ed25519:" + en_64(os.urandom(32)) for _ in range(25)] + [DE_LA_PUERTA, None, None]
    for i in range(1, cuantos):
        sale = azar.random() < de_salida
        marcas = ["Fast", "Running", "Valid"] + ["Exit"] * sale + ["Guard"] * (azar.random() < 0.4) + ["BadExit"] * (azar.random() < 0.05)
        if azar.random() < 0.1:
            marcas.remove(azar.choice(marcas[:3]))
        vecinos.append(Vecino(i, "10.%d.%d.%d" % (azar.randrange(12) if red is None else red, azar.randrange(256), azar.randrange(1, 255)), " ".join(sorted(marcas)),
                              azar.choice([1, 20, 900, 30000]), familia or azar.choice(familias), salidas if sale else None, puerto=azar.choice([443, 9001])))
    return vecinos


def comprueba_el_camino(camino):
    _, medio, salida = tres = [camino.vecinos[PUERTA]] + camino.pasos[-2:]
    familias = [set((vecino.familia or "").split()) for vecino in tres]
    if len({vecino.ip.rsplit(".", 2)[0] for vecino in tres}) != 3 or familias[0] & familias[1] or familias[1] & familias[2] or familias[0] & familias[2]:
        raise AssertionError("dos de los tres se conocen")
    marcas = salida.marcas.split()
    if "Exit" not in marcas or "BadExit" in marcas or salida.salidas not in ABREN or any({"Fast", "Running", "Valid"} - set(vecino.marcas.split()) for vecino in tres):
        raise AssertionError("ha elegido uno que no vale: " + salida.marcas)
    vistos.append((medio.nombre, salida.nombre))


def sirve(vecinos, dice="el medio", corta=(), calla=slice(0), estropea=None, tarda=False, **manera):
    texto = mapa(0, vecinos=vecinos, pesos=PESOS)
    comprimido = zlib.compress((texto + "".join(una.firma_mapa(texto) for una in suyas)).encode())

    def fichas(pagina):
        pedidas = pagina[len(FICHAS):-2].split("-")
        por_huella = {en_64(vecino.su_huella()): vecino for vecino in vecinos}
        nombradas = [por_huella[pedida] for pedida in pedidas]
        salidas = sum("Exit" in vecino.marcas for vecino in nombradas)
        if len(nombradas) > 30 and salidas < 15 or len(set(pedidas)) != len(pedidas) or sorted(map(vecinos.index, nombradas)) != list(map(vecinos.index, nombradas)):
            raise AssertionError("con lo que pide se sabe el camino")
        letras = [vecino.ficha() for vecino in nombradas]
        del letras[calla]
        if estropea:
            letras = [estropea(ficha) for ficha in letras]
        return zlib.compress("".join(letras).encode())

    def recorre(conexion, camino):
        camino.atiende({MAPA: comprimido, LLAVES: CERTIFICADOS, FICHAS: fichas})
        for como in corta:
            for _ in range(como[1]):
                _, datos = camino.espera_mando(ALARGA)
                camino.alarga(datos)
            camino.espera_mando(ALARGA)
            anterior = camino
            if como[0] == "avisa":
                camino.manda_dentro(CORTADO, 0, b"\6", quien=len(camino.saltos))
            else:
                camino.manda(CERRADO, b"\6")
            cual, orden, _ = camino.lee()
            if (cual, orden) != (camino.cual, CERRADO):
                raise AssertionError("no cierra el circuito que no le vale")
            camino.manda(DE_RELE, os.urandom(509))
            camino = Camino(conexion, manera, vecinos, camino.guardado)
            claves.append(camino.claves)
            if camino.cual == anterior.cual:
                raise AssertionError("repite el número de circuito")
        camino.hasta_tres()
        comprueba_el_camino(camino)
        camino.el_tercero(camino.pasos[-2].ip if dice == "el medio" else dice)

    def atiende(cliente):
        with mio.contexto.wrap_socket(cliente, server_side=True) as conexion:
            conexion.recv(4096)
            conexion.sendall(PRINCIPIO)
            presentado = b""
            while len(presentado) < 514:
                presentado += conexion.recv(4096)
            camino = Camino(conexion, manera, vecinos)
            claves.append(camino.claves)
            try:
                recorre(conexion, camino)
            except AssertionError as descuido:
                descuidos.append(descuido)
            while conexion.recv(4096):
                pass
    return atiende


bueno = barrio()
TOCADO, NO_SE_ENTIENDE = "Alguien ha tocado lo que llega.", "Lo que llega no se entiende. Cuelgo."
NO_HAY, NO_LLEGA, SE_CALLA = "No encuentro otros dos que valgan.", "No consigo llegar a tres.", "se calla datos que le pido."
LE_VE, NO_DICE = "El tercero te ve llegar desde 10.", "El tercero no dice desde dónde te ve llegar."
POR_IPV6 = "2a0a:4cc0:80:5d76:14f1:65ff:fe1e:2ec0"
TANDAS = [[
    ("los tres se portan bien", sirve(bueno), LE_VE),
    ("y otra vez, por otro camino", sirve(bueno, relleno=True), TRES),
    ("el segundo no es quien dice", sirve(bueno, mal_en=2), TOCADO),
    ("el tercero no es quien dice", sirve(bueno, mal_en=3), TOCADO),
    ("el primero contesta por el segundo", sirve(bueno, habla_el_primero=True), NO_SE_ENTIENDE),
], [
    ("no llega al segundo y prueba con otros", sirve(bueno, corta=[("cuelga", 0)]), LE_VE),
    ("no llega al tercero, dos veces", sirve(bueno, corta=[("avisa", 1), ("cuelga", 1)]), TRES),
    ("no llega nunca", sirve(bueno, corta=[("avisa", 0), ("avisa", 1), ("cuelga", 1)]), NO_LLEGA),
    ("contesta en una celda que solo puede ir hacia fuera", sirve(bueno, pronto=True), NO_SE_ENTIENDE),
    ("el primero contesta por el tercero", sirve(bueno, contesta=1), NO_DICE),
], [
    ("se calla veinte fichas", sirve(bueno, calla=slice(1, 21)), SE_CALLA),
    ("se calla la suya", sirve(bueno, calla=slice(1)), SE_CALLA),
    ("se calla una", sirve(bueno, calla=slice(5, 6)), TRES),
    ("cambia la llave en las fichas", sirve(bueno, estropea=lambda ficha: ficha.replace("ntor-onion-key ", "ntor-onion-key A", 1).replace("=", "")), SE_CALLA),
    ("todos en la red de la puerta", sirve(barrio(60, red=0)), NO_HAY),
    ("todos de la familia de la puerta", sirve(barrio(60, familia=DE_LA_PUERTA)), NO_HAY),
], [
    ("ninguno deja salir a la web", sirve(barrio(60, salidas="accept 25,6660-6667")), NO_HAY),
    ("solo dejan salir a las cifradas", sirve(barrio(60, salidas="accept 443")), NO_HAY),
    ("salen a todo menos a eso", sirve(barrio(60, salidas=ABREN[1])), TRES),
    ("ninguno es de salida", sirve(barrio(60, de_salida=0)), NO_HAY),
    ("el tercero nos ve por IPv6", sirve(bueno, dice=POR_IPV6), "Te ve llegar desde " + POR_IPV6),
    ("el tercero no es directorio", sirve(bueno, dice=None), NO_DICE),
    ("el tercero contesta algo raro", sirve(bueno, dice="aquí mismo\x1b[2J"), NO_DICE),
]]
fallos = []


def busca_claves(o, memoria, de_quien):
    for clave in [clave for suyas in de_quien for clave in suyas]:
        if clave in memoria or b"".join(clave[i:i + 4][::-1] for i in range(0, 16, 4)) in memoria:
            o.falla("una clave del circuito sigue en la memoria")


def prueba(o, visitas):
    try:
        o.arranca()
        for vez, (que, _, frase) in enumerate(visitas, 1):
            de_antes = list(claves)
            memoria = o.llama(vez, frase, 90)
            print("%s, %s: %s" % (o.nombre, que, frase))
            busca_claves(o, memoria, de_antes if o.lleva_la_red() else claves)
        o.pide("sendkey esc", 0.5)
        o.teclea("para 1", 2)
        busca_claves(o, o.memoria(), claves)
        o.fuera()
    except (SystemExit, Exception) as fallo:
        o.qemu.kill()
        fallos.append(fallo)


with lista_de_verdad():
    for letra, puerto in zip("abcd", PUERTOS):
        disco_con(renglon("puerta", puerto, publica(eterna), PUERTA), "camino55_%s.img" % letra, lista_de(suyas))
hilos = []
for letra, puerto, tanda in zip("abcd", PUERTOS, TANDAS):
    escucha(puerto, *[manera for _, manera, _ in tanda])
    hilos.append(threading.Thread(target=prueba, args=(Ordenador("camino55_" + letra), tanda)))
    hilos[-1].start()
for hilo in hilos:
    hilo.join()
if fallos or descuidos:
    sys.exit(str((fallos + descuidos)[0]))
if len(set(vistos)) < len(vistos) - 1:
    sys.exit("repite camino: %r" % vistos)
print("%d circuitos, y nunca dos de la misma red ni de la misma familia" % len(vistos))
print("todo bien")
