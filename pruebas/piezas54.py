import hashlib, os, random, subprocess, sys, time, zlib

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from circuito54 import Autoridad, lista_de, mapa
from repetidor53 import HOY

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/sha512.fal"
usa "comun/curva.fal"
usa "comun/poly1305.fal"
usa "comun/tls.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"
usa "comun/dias.fal"
usa "comun/papeles.fal"
usa "comun/ed25519.fal"
usa "comun/enlace.fal"
usa "comun/sha1.fal"
usa "comun/aes.fal"
usa "comun/infla.fal"
usa "comun/mapa.fal"
usa "comun/tabla.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
inflado es base mas 65536
casos es incluye_archivo de "%s.dat"
autoridades es incluye_archivo de "piezas54_autoridades.txt"
sitio es region con base mas 196608 y 1048576
suma es region con base mas 1310720 y 20

funcion ensucia
    para cada i desde 1 hasta 24576
        elemento i de (region con base y 24576 y 8) es 9223372036854775807
    fin
fin

funcion ensena_suma
    n es 0
    para cada i desde 1 hasta 7
        n es n por 256 mas elemento i de suma
    fin
    escribe n
fin

funcion prueba_sha1 con desde y mide y trozo
    empieza_sha1 con base
    mientras mide es mayor que 0
        n es trozo
        si n es mayor que mide
            n es mide
        fin
        mete_sha1 con base y casos y desde y n
        desde es desde mas n
        mide es mide menos n
        si trozo es menor que 8
            sha1_hasta_aqui con base y base mas 2048 y suma
        fin
    fin
    acaba_sha1 con base y suma
    ensena_suma
fin

funcion prueba_aes con desde y mide y trozo
    prepara_aes con base mas 4096
    clave_aes con base mas 4096 y base mas 2048 y casos y desde
    copia_region con sitio y 1 y casos y desde mas 16 y mide menos 16
    van es 0
    mientras van es menor que mide menos 16
        n es trozo
        si n es mayor que mide menos 16 menos van
            n es mide menos 16 menos van
        fin
        cifra_aes con base mas 4096 y base mas 2048 y sitio y van mas 1 y n
        van es van mas n
    fin
    sha1 con base y sitio y 1 y mide menos 16 y suma
    ensena_suma
fin

funcion prueba_infla con desde y mide y trozo
    empieza_infla con inflado
    empieza_sha1 con base
    total es 0
    mientras no (acabo_de_inflar con inflado)
        n es trozo
        si n es mayor que mide
            n es mide
        fin
        si n es mayor que 0
            si mete_en_infla con inflado y casos y desde y n
                desde es desde mas n
                mide es mide menos n
            fin
        fin
        se_acabo es mide es 0
        n es infla_trozo con inflado y se_acabo
        si n es menor que 0 o (n es 0 y se_acabo y no (acabo_de_inflar con inflado))
            escribe "roto"
            devuelve nada
        fin
        mete_sha1 con base y (salida_infla con inflado) y 32769 y n
        total es total mas n
    fin
    acaba_sha1 con base y suma
    escribe total
    ensena_suma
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
            hecho es lee_llaves con base y casos y desde y desde mas n menos 1 y %d
        fin
        desde es desde mas n
        mide es mide menos n
    fin
    devuelve hecho
fin

funcion juzga con desde y mide y llaves y trozo
    empieza_mapa con base y base mas 2097152
    hecho es a_trozos con 1 y desde y mide y trozo
    si hecho es mayor o igual que 0 y no (mapa_entero con base)
        hecho es 0 menos 102
    fin
    si hecho es mayor o igual que 0
        empieza_respuesta con base
        hecho es a_trozos con 2 y desde mas mide y llaves y trozo
    fin
    si hecho es menor que 0
        escribe hecho
        devuelve nada
    fin
    cuentas es cuentas_mapa con base
    escribe ((elemento 6 de cuentas) por 1000 mas elemento 7 de cuentas) por 1000 mas elemento 8 de cuentas
    escribe elemento 23 de cuentas
fin

i es 1
mientras i es menor que largo de casos
    clase es elemento i de casos
    trozo es numero_en_bytes con casos y i mas 1 y 2
    mide es numero_en_bytes con casos y i mas 3 y 4
    otra es numero_en_bytes con casos y i mas 7 y 4
    i es i mas 11
    ensucia
    si clase es 1
        prueba_sha1 con i y mide y trozo
    si no si clase es 2
        prueba_aes con i y mide y trozo
    si no si clase es 3
        prueba_infla con i y mide y trozo
    si no
        juzga con i y mide y otra y trozo
    fin
    i es i mas mide mas otra
fin
escribe "acabado"
"""
A_LA_VEZ = min(4, os.cpu_count() or 1)
azar = random.Random(54)
casos = []


def resumen(letras):
    return str(int.from_bytes(hashlib.sha1(letras).digest()[:7], "big"))


def mete(clase, letras, sale, otra=b"", trozo=None):
    trozo = trozo or azar.choice([1, 5, 63, 64, 65, 498, 3000])
    casos.append((bytes([clase]) + trozo.to_bytes(2, "big") + len(letras).to_bytes(4, "big") + len(otra).to_bytes(4, "big") + letras + otra, sale))


for mide in [*range(130), 1000, 5000]:
    letras = azar.randbytes(mide)
    mete(1, letras, [resumen(letras)])
for mide in [1, 15, 16, 17, 31, 32, 33, 509, 1018, 5000, 70000]:
    clave, letras = azar.randbytes(16), azar.randbytes(mide)
    mete(2, clave + letras, [resumen(Cipher(algorithms.AES(clave), modes.CTR(bytes(16))).encryptor().update(letras))])


def comprime(letras, nivel, manera):
    pieza = zlib.compressobj(nivel, zlib.DEFLATED, -15, 9, manera)
    return pieza.compress(letras) + pieza.flush()


def inflado(letras):
    pieza = zlib.decompressobj(-15)
    try:
        todo = pieza.decompress(letras)
    except zlib.error:
        return ["roto"]
    return [str(len(todo)), resumen(todo)] if pieza.eof else ["roto"]


texto = mapa(60).encode()
MUESTRAS = [b"", b"a", b"a" * 70000, texto, azar.randbytes(300), azar.randbytes(70000), bytes(azar.choice(b"abc") for _ in range(9000)), texto * 9]
for letras in MUESTRAS:
    for nivel, manera in ((0, zlib.Z_DEFAULT_STRATEGY), (1, zlib.Z_FIXED), (6, zlib.Z_DEFAULT_STRATEGY), (9, zlib.Z_HUFFMAN_ONLY), (9, zlib.Z_RLE)):
        comprimido = comprime(letras, nivel, manera)
        mete(3, comprimido, inflado(comprimido), trozo=azar.choice([61, 498, 3000]))
for _ in range(700):
    comprimido = bytearray(comprime(azar.choice([texto[:azar.randrange(1, 4000)], azar.randbytes(200), MUESTRAS[6][:900]]), azar.choice([0, 1, 6, 9]),
                                    azar.choice([zlib.Z_DEFAULT_STRATEGY, zlib.Z_FIXED])))
    for _ in range(azar.randrange(1, 3)):
        comprimido[azar.randrange(min(len(comprimido), azar.choice([3, 80, 5000])))] = azar.randrange(256)
    comprimido = bytes(comprimido[:azar.choice([len(comprimido), len(comprimido), azar.randrange(1, len(comprimido) + 1)])])
    mete(3, comprimido, inflado(comprimido))
for _ in range(300):
    basura = azar.randbytes(azar.randrange(1, 400))
    mete(3, basura, inflado(basura))

suyas = [Autoridad("una"), Autoridad("otra")]
corto = mapa(12)
CUENTA = str((12 * 1000 + 6) * 1000 + 3)
firmado = (corto + "".join(una.firma_mapa(corto) for una in suyas)).encode()
llaves = "".join(una.certificado() for una in suyas).encode()
FIRMADAS = len(corto) + len("directory-signature ")
mete(4, firmado, [CUENTA, "2"], llaves, 498)
mete(4, firmado, [CUENTA, "2"], llaves, 1)


def rompe(letras, hasta=None):
    rotas, sitio = bytearray(letras), azar.randrange(hasta or len(letras))
    que = azar.randrange(4)
    if que == 0:
        rotas[sitio] = azar.randrange(256)
    elif que == 1:
        del rotas[sitio:sitio + azar.choice([1, 1, 40, 4000])]
    elif que == 2:
        rotas[sitio:sitio] = azar.choice([b"\n", b" ", b"=", b"\0", b"s \n", b"r \n", b"-----END SIGNATURE-----\n", b"A" * 5000, letras[sitio:sitio + 300]])
    else:
        del rotas[sitio:]
    return bytes(rotas)


for vez in range(260):
    if vez % 3 == 0:
        mete(4, rompe(firmado, FIRMADAS), None, llaves, 498)
    elif vez % 3 == 1:
        mete(4, firmado[:FIRMADAS] + rompe(firmado[FIRMADAS:]), None, llaves, 498)
    else:
        mete(4, firmado, None, rompe(llaves), 498)
azar.shuffle(casos)
with open("piezas54_autoridades.txt", "w", newline="\n") as archivo:
    archivo.write(lista_de(suyas))


def lanza(cual):
    nombre = "piezas54_%d" % cual
    with open(nombre + ".dat", "wb") as archivo:
        archivo.write(b"".join(caso for caso, _ in casos[cual::A_LA_VEZ]))
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as archivo:
        archivo.write(CABEZA % (nombre, HOY))
    subprocess.run(["fal", "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    if os.path.exists(nombre + ".txt"):
        os.remove(nombre + ".txt")
    return subprocess.Popen(["qemu-system-x86_64", "-m", "128", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none",
                             "-serial", "file:%s.txt" % nombre, "-no-reboot"])


def dicho(cual):
    if not os.path.exists("piezas54_%d.txt" % cual):
        return ""
    with open("piezas54_%d.txt" % cual, encoding="utf-8", errors="replace") as serie:
        return serie.read()


empieza = time.time()
maquinas = [lanza(cual) for cual in range(A_LA_VEZ)]
while time.time() < empieza + 600 and not all("acabado" in dicho(cual) or "X  " in dicho(cual) for cual in range(A_LA_VEZ)):
    time.sleep(0.5)
for maquina in maquinas:
    maquina.kill()
rotos, mapas = 0, [0, 0, 0, 0]
for cual in range(A_LA_VEZ):
    visto = [linea for linea in dicho(cual).splitlines() if linea.strip()]
    van = 0
    for n, (caso, sale) in enumerate(casos[cual::A_LA_VEZ]):
        if sale is None:
            if van + 1 < len(visto) and visto[van] == "-102":
                van, mapas[3] = van + 1, mapas[3] + 1
                continue
            quedan = caso[11:11 + int.from_bytes(caso[3:7], "big")]
            if van + 1 >= len(visto) or visto[van + 1] not in "012" or (quedan[:FIRMADAS] != firmado[:FIRMADAS] and visto[van + 1] != "0"):
                sys.exit("se fía de un mapa roto, o se cae con él: caso %d de la %d, %r" % (n, cual, visto[van:van + 3]))
            mapas[int(visto[van + 1])] += 1
            van += 2
            continue
        if visto[van:van + len(sale)] != sale:
            with open("piezas54_mal.dat", "wb") as archivo:
                archivo.write(caso)
            sys.exit("caso %d de la %d, de la clase %d: sale %r y tenía que salir %r" % (n, cual, caso[0], visto[van:van + len(sale) + 1], sale))
        van += len(sale)
        rotos += sale == ["roto"]
    if visto[van:] != ["acabado"]:
        sys.exit("sobra o falta algo: %r" % visto[van:][:5])
print("%d casos de SHA-1, AES y descompresión (%d rotos) como los da Python, en %.0f s" % (len(casos) - sum(mapas), rotos, time.time() - empieza))
print("%d mapas y certificados estropeados: %d no se entienden, y con los demás cuadran 0, 1 o 2 firmas en %d, %d y %d" % (sum(mapas), mapas[3], *mapas[:3]))
print("todo bien")
