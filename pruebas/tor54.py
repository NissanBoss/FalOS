import os, sys, threading, zlib

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from circuito54 import Autoridad, Circuito, lista_de, mapa
from repetidor53 import (HOY, PAPELES, PRESENTACION, RETO, SALUDO, Certificado, Ordenador, celda, disco_con, escucha, junta,
                         lista_de_verdad, papel, publica, renglon)

PUERTOS = range(9058, 9061)
MAPA, LLAVES = "/tor/status-vote/current/consensus-microdesc.z", "/tor/keys/all"
Ordenador.BIEN = "Tengo el mapa", "Lo firman"
for sobra in os.listdir():
    if sobra.startswith("tor54_") and sobra.endswith((".txt", ".pem", ".img")):
        os.remove(sobra)

mio = Certificado("tor54_mio.pem")
eterna, de_ahora = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
PRINCIPIO = (celda(SALUDO, b"\0\3\0\4\0\5", 2)
             + celda(PAPELES, junta([(4, papel(4, 1, publica(de_ahora), eterna, con_firmante=True)), (5, papel(5, 3, mio.huella, de_ahora))]))
             + celda(RETO, bytes(38)) + celda(PRESENTACION, bytes(4) + b"\4\4\x7f\0\0\1\1\4\4\x7f\0\0\1"))
suyas = [Autoridad("autoridad%d" % i) for i in range(5)]
extranas = [Autoridad("extrana%d" % i) for i in range(5)]
CERTIFICADOS = "".join(una.certificado() for una in suyas)
claves, descuidos = [], []


def sirve(paginas, **manera):
    def atiende(cliente):
        with mio.contexto.wrap_socket(cliente, server_side=True) as conexion:
            conexion.recv(4096)
            conexion.sendall(PRINCIPIO)
            presentado = b""
            while len(presentado) < 514:
                trozo = conexion.recv(4096)
                if not trozo:
                    return
                presentado += trozo
            try:
                circuito = Circuito(conexion, manera)
                claves.extend(circuito.claves)
                circuito.atiende(paginas)
            except AssertionError as descuido:
                descuidos.append(descuido)
            while conexion.recv(4096):
                pass
    return atiende


def con(texto, *firmas, llaves=CERTIFICADOS, **manera):
    entero = texto + "".join(firmas)
    return sirve({MAPA: zlib.compress(entero.encode()), LLAVES: llaves.encode()}, **manera)


def firmado(texto, quienes=suyas, **manera):
    return con(texto, *[una.firma_mapa(texto) for una in quienes], **manera)


bueno = mapa(40)
FIRMAS = [una.firma_mapa(bueno) for una in suyas]
CON_40, TOCADO, NO_SE_ENTIENDE = "Tengo el mapa: 40 repetidores, 10 con salida", "Alguien ha tocado lo que llega.", "Lo que llega no se entiende. Cuelgo."
FALTAN, VIEJO, ATRASADO = "a ese mapa le faltan firmas.", "me da un mapa viejo.", "El reloj de este ordenador va atrasado."
CUELGA, NO_LO_DA = "Cuelga sin decir por qué", "No me da el mapa. Prueba con otro."
TANDAS = [[
    ("lo firman las cinco", firmado(bueno), CON_40),
    ("lo firman tres", firmado(bueno, suyas[1:4]), "Lo firman 3 de las 5 autoridades"),
    ("a trocitos y con relleno", firmado(bueno, cada=61, relleno=True), CON_40),
    ("lo firman dos", firmado(bueno, suyas[:2]), FALTAN),
    ("un repetidor cambiado después de firmarlo", con(bueno.replace("r repetidor7 ", "r repetidor8 "), *FIRMAS), FALTAN),
    ("cinco firmas buenas de desconocidos", firmado(bueno, extranas, llaves="".join(una.certificado() for una in extranas)), FALTAN),
    ("dos autoridades y tres desconocidos", con(bueno, *[una.firma_mapa(bueno) for una in suyas[:2] + extranas[:3]],
                                                llaves="".join(una.certificado() for una in suyas[:2] + extranas[:3])), FALTAN),
    ("la misma autoridad tres veces", con(bueno, *FIRMAS[:1] * 3), NO_SE_ENTIENDE),
    ("no enseña los certificados", firmado(bueno, llaves=""), FALTAN),
], [
    ("los certificados caducan hoy", firmado(bueno, llaves="".join(una.certificado(HOY) for una in suyas)), FALTAN),
    ("la llave la firma otro", con(bueno, *[una.firma_mapa(bueno, llave=otra.de_firmar) for una, otra in zip(suyas, extranas)],
                                  llaves="".join(una.certificado(llave=otra.de_firmar, firmante=otra.eterna) for una, otra in zip(suyas, extranas))), FALTAN),
    ("otra llave que dice ser la autoridad", con(bueno, *[otra.firma_mapa(bueno, quien=una.huella) for una, otra in zip(suyas, extranas)],
                                                 llaves="".join(otra.certificado(quien=una.huella) for una, otra in zip(suyas, extranas))), FALTAN),
    ("un voto en vez del mapa", firmado(mapa(8, clase="vote")), NO_SE_ENTIENDE),
    ("el mapa de anteayer", firmado(mapa(8, HOY - 2, HOY - 2)), VIEJO),
    ("el de ayer, que Tor también da por bueno", firmado(mapa(8, HOY - 1, HOY - 1)), "Tengo el mapa: 8 repetidores"),
    ("un mapa de dentro de dos días", firmado(mapa(8, HOY + 2, HOY + 2)), ATRASADO),
    ("sin fecha", firmado(bueno.replace("valid-until", "valid-hasta")), NO_SE_ENTIENDE),
    ("no lo tiene", sirve({MAPA: (b"HTTP/1.0 404 Not found\r\n\r\n",)}), NO_LO_DA),
], [
    ("no sabe la clave del circuito", firmado(bueno, huella=False), TOCADO),
    ("una celda cambiada por el camino", firmado(bueno, celdas={2: {"sello": b"nada"}}), TOCADO),
    ("una celda que dice medir de más", firmado(bueno, celdas={2: {"mide": 499}}), NO_SE_ENTIENDE),
    ("una celda de otro circuito", firmado(bueno, celdas={2: {"cual": 2147483648}}), NO_SE_ENTIENDE),
    ("cierra el circuito a medias", firmado(bueno, cierra=3), CUELGA),
    ("corta sin acabar", firmado(bueno, motivo=1), CUELGA),
    ("manda la mitad", sirve({MAPA: zlib.compress((bueno + FIRMAS[0]).encode())[:900]}), NO_SE_ENTIENDE),
    ("algo que no está comprimido", sirve({MAPA: bueno.encode()}), NO_SE_ENTIENDE),
    ("treinta megas de nada en una línea", sirve({MAPA: zlib.compress(bytes(30000000), 9)}), NO_SE_ENTIENDE),
]]
fallos = []


def prueba(o, visitas):
    try:
        o.arranca()
        for vez, (que, _, frase) in enumerate(visitas, 1):
            memoria = o.llama(vez, frase)
            print("%s, %s: %s" % (o.nombre, que, frase))
            for clave in claves:
                palabras = b"".join(clave[i:i + 4][::-1] for i in range(0, 16, 4))
                if clave in memoria or palabras in memoria:
                    o.falla("una clave del circuito sigue en la memoria")
        o.fuera()
    except (SystemExit, Exception) as fallo:
        o.qemu.kill()
        fallos.append(fallo)


with lista_de_verdad():
    for letra, puerto in zip("abc", PUERTOS):
        disco_con(renglon("falso", puerto, publica(eterna)), "tor54_%s.img" % letra, lista_de(suyas))
hilos = []
for letra, puerto, tanda in zip("abc", PUERTOS, TANDAS):
    escucha(puerto, *[manera for _, manera, _ in tanda])
    hilos.append(threading.Thread(target=prueba, args=(Ordenador("tor54_" + letra), tanda)))
    hilos[-1].start()
for hilo in hilos:
    hilo.join()
if fallos or descuidos:
    sys.exit(str((fallos + descuidos)[0]))
print("todo bien")
