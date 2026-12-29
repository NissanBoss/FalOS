import base64, hashlib, os, random, subprocess, sys, time

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from servicio58 import BASE, P, Servicio, aes, buzones, cierra, direccion, periodo, presenta, suma

CABEZA = """usa "comun/cifrado.fal"
usa "comun/sha256.fal"
usa "comun/curva.fal"
usa "comun/poly1305.fal"
usa "comun/tls.fal"
usa "comun/sha512.fal"
usa "comun/grandes.fal"
usa "comun/firmas.fal"
usa "comun/dias.fal"
usa "comun/papeles.fal"
usa "comun/ed25519.fal"
usa "comun/enlace.fal"
usa "comun/sha1.fal"
usa "comun/aes.fal"
usa "comun/ntor.fal"
usa "comun/mapa.fal"
usa "comun/tabla.fal"
usa "comun/camino.fal"
usa "comun/sha3.fal"
usa "comun/onion.fal"

base es final_del_nucleo mas 4096
base es base menos base resto 4096
taller es base mas 49152
zona es base mas 65536
anillo es region con base mas 81920 y 400 y 8
bytes es region con base mas 98304 y 60000
celda es region con base mas 163840 y 519
claves es region con base mas 164864 y 128
casos es incluye_archivo de "%s.dat"
suma es region con base mas 165888 y 20

funcion ensucia
    para cada i desde 1 hasta 16384
        elemento i de (region con zona y 16384) es 170
        elemento i de (region con taller y 16384) es 170
    fin
fin

funcion ensena con cuales
    n es 0
    para cada i desde 1 hasta 7
        n es n por 256 mas elemento i de cuales
    fin
    escribe n
fin

funcion resume con cuales y desde y cuantos
    sha1 con base mas 40960 y cuales y desde y cuantos y suma
    ensena con suma
fin

funcion prueba_sumas con desde y mide y trozo
    larga es region con base mas 98304 y 300
    empieza_sha3 con zona
    empieza_sha3 con zona mas 512
    mientras mide es mayor que 0
        n es trozo
        si n es mayor que mide
            n es mide
        fin
        mete_sha3 con zona y casos y desde y n
        mete_sha3 con zona mas 512 y casos y desde y n
        desde es desde mas n
        mide es mide menos n
        sha3_hasta_aqui con zona y zona mas 1024 y (region con zona mas 2048 y 32)
    fin
    acaba_sha3 con zona y (region con zona mas 1536 y 32)
    ensena con (region con zona mas 1536 y 32)
    ensena con (region con zona mas 2048 y 32)
    acaba_shake con zona mas 512 y larga
    resume con larga y 1 y 300
fin

funcion prueba_aes con desde y mide y trozo
    prepara_aes con zona
    clave_aes_larga con zona y zona mas 8192 y casos y desde
    empieza_aes_en con zona mas 8192 y casos y desde mas 32
    mide es mide menos 48
    copia_region con bytes y 1 y casos y desde mas 48 y mide
    va es 1
    mientras va es menor o igual que mide
        n es trozo
        si va mas n es mayor que mide mas 1
            n es mide mas 1 menos va
        fin
        cifra_aes con zona y zona mas 8192 y bytes y va y n
        va es va mas n
    fin
    resume con bytes y 1 y mide
fin

funcion prueba_direccion con desde y mide
    copia_region con bytes y 1 y casos y desde y mide
    si abre_direccion_onion con zona y taller y bytes y mide
        ensena con (direccion_onion con zona)
    si no
        escribe "no vale"
    fin
fin

funcion prueba_periodo con desde y mide
    mapa es base
    del_mapa es cuentas_mapa con mapa
    elemento 26 de del_mapa es numero_en_bytes con casos y desde y 6
    elemento 27 de del_mapa es numero_en_bytes con casos y desde mas 6 y 6
    elemento 29 de del_mapa es elemento desde mas 12 de casos
    elemento 30 de del_mapa es elemento desde mas 13 de casos
    copia_region con (sorteos_mapa con mapa) y 1 y casos y desde mas 14 y 64
    copia_region con (direccion_onion con zona) y 1 y casos y desde mas 78 y 32
    si no (pon_el_periodo con zona y mapa)
        escribe "no hay periodo"
        devuelve nada
    fin
    escribe elemento 1 de (cuentas_onion con zona)
    escribe elemento 2 de (cuentas_onion con zona)
    si ciega_onion con zona y taller
        ensena con (cegada_onion con zona)
        ensena con (subcredencial_onion con zona)
    fin
    cuantos es cociente con mide menos 110 y 32
    k es 0
    repite cuantos veces
        k es k mas 1
        copia_region con (region con zona mas 7424 y 32) y 1 y casos y desde mas 78 mas k por 32 y 32
        todos es 0
        para cada i desde 1 hasta 32
            todos es todos mas elemento i de (region con zona mas 7424 y 32)
        fin
        elemento k de anillo es 0
        si todos es mayor que 0
            elemento k de anillo es sitio_del_buzon con zona y (region con zona mas 7424 y 32)
        fin
    fin
    si cuantos es 0
        elemento 1 de anillo es 0
        cuantos es 1
    fin
    escribe busca_buzones con zona y anillo y cuantos
    para cada i desde 1 hasta 6
        escribe elemento i de (buzones_onion con zona)
    fin
fin

funcion prueba_descriptor con desde y mide y otra
    copia_region con (direccion_onion con zona) y 1 y casos y desde y 32
    elemento 1 de (cuentas_onion con zona) es numero_en_bytes con casos y desde mas 32 y 4
    elemento 2 de (cuentas_onion con zona) es numero_en_bytes con casos y desde mas 36 y 4
    hoy es numero_en_bytes con casos y desde mas 40 y 4
    k es elemento desde mas 44 de casos
    ciega_onion con zona y taller
    prepara_aes con zona mas 3072
    copia_region con bytes y 100 y casos y desde mas 45 y mide menos 45
    hecho es abre_descriptor con zona y taller y bytes y mide menos 45 y hoy
    escribe hecho
    si hecho no es igual a 1
        devuelve nada
    fin
    escribe elemento 7 de (cuentas_onion con zona)
    para cada i desde 1 hasta elemento 7 de (cuentas_onion con zona)
        punto es punto_onion con zona y i
        resume con punto y 1 y elemento 129 de punto
        resume con punto y 130 y 32
        resume con punto y 194 y 52
    fin
    si no (usa_punto con zona y taller y bytes y k y hoy)
        escribe "no firma ese"
        devuelve nada
    fin
    desde es desde mas mide
    para cada i desde 1 hasta 519
        elemento i de celda es 0
    fin
    copia_region con (secreta_onion con zona) y 1 y casos y desde y 32
    copia_region con (galleta_onion con zona) y 1 y casos y desde mas 32 y 20
    ip es numero_en_bytes con casos y desde mas 52 y 6
    copia_region con (region con base mas 172032 y 84) y 1 y casos y desde mas 58 y 84
    cuantos es escribe_presentacion con zona y taller y celda y k y ip y (region con base mas 172032 y 20) y (region con base mas 172052 y 32) y (region con base mas 172084 y 32)
    escribe cuantos
    resume con celda y 22 y cuantos
    si acaba_encuentro con zona y taller y casos y desde mas 142 y k y claves
        resume con claves y 1 y 128
    si no
        escribe "no es él"
    fin
fin

funcion prueba_torcido con desde y mide
    copia_region con (direccion_onion con zona) y 1 y casos y desde y 32
    elemento 1 de (cuentas_onion con zona) es numero_en_bytes con casos y desde mas 32 y 4
    elemento 2 de (cuentas_onion con zona) es numero_en_bytes con casos y desde mas 36 y 4
    hoy es numero_en_bytes con casos y desde mas 40 y 4
    ciega_onion con zona y taller
    prepara_aes con zona mas 3072
    copia_region con bytes y 100 y casos y desde mas 44 y mide menos 44
    si (abre_descriptor con zona y taller y bytes y mide menos 44 y hoy) es 1
        k es 0
        repite elemento 7 de (cuentas_onion con zona) veces
            k es k mas 1
            usa_punto con zona y taller y bytes y k y hoy
        fin
    fin
    escribe "sigue vivo"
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
        prueba_sumas con i y mide y trozo
    si no si clase es 2
        prueba_aes con i y mide y trozo
    si no si clase es 3
        prueba_direccion con i y mide
    si no si clase es 4
        prueba_periodo con i y mide
    si no si clase es 6
        prueba_torcido con i y mide
    si no
        prueba_descriptor con i y mide y otra
    fin
    i es i mas mide mas otra
fin
escribe "acabado"
"""
A_LA_VEZ = min(4, os.cpu_count() or 1)
semilla = int(sys.argv[1]) if len(sys.argv) > 1 else 58
TORCIDOS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
azar = random.Random(semilla)
tandas = [[] for _ in range(A_LA_VEZ)]
AHORA = 1798556400


def primeros(bytes_):
    return str(int.from_bytes(bytes_[:7], "big"))


def resumen(letras):
    return primeros(hashlib.sha1(letras).digest())


def mete(tanda, clase, letras, sale, otra=b""):
    trozo = azar.choice([1, 7, 63, 136, 498, 3000])
    tanda.append((bytes([clase]) + trozo.to_bytes(2, "big") + len(letras).to_bytes(4, "big") + len(otra).to_bytes(4, "big") + letras + otra, sale))


def unas_sumas(tanda, mide):
    letras = azar.randbytes(mide)
    bien = primeros(hashlib.sha3_256(letras).digest())
    mete(tanda, 1, letras, [bien, bien, resumen(hashlib.shake_256(letras).digest(300))])


def un_cifrado(tanda, mide):
    clave, iv, letras = azar.randbytes(32), azar.choice([bytes(16), azar.randbytes(16), b"\xff" * 16, azar.randbytes(12) + b"\xff" * 4]), azar.randbytes(mide)
    mete(tanda, 2, clave + iv + letras, [resumen(aes(clave, letras, iv))])


def unas_direcciones(tanda):
    uno = Servicio(azar, 1)
    bien = uno.direccion.encode()
    publica = uno.eterna.publica
    con_vuelta = suma(BASE, (0, P - 1))
    for letras, vale in [(bien, True), (b"www." + bien, True), (b"a.b." + bien, True), (b"x" + bien, False), (bien[1:], False), (bien[:-1], False),
                         (bien.upper(), False), (b"a" + bien[1:] if bien[:1] != b"a" else b"b" + bien[1:], False), (bien[:30] + b"1" + bien[31:], False),
                         (direccion(publica, 2).encode(), False), (direccion(cierra(con_vuelta)).encode(), False), (direccion(cierra((0, 1))).encode(), False),
                         (direccion((2).to_bytes(32, "little")).encode(), False), (b"onion", False), (b".onion", False), (bien + b".com", False)]:
        mete(tanda, 3, letras, [primeros(publica) if vale else "no vale"])


def un_periodo(tanda):
    uno, cada = Servicio(azar, 0), azar.choice([3600, 3600, 1800, 300, 20, 10])
    ahora = AHORA + azar.randrange(10 ** 6) * (cada if cada > 60 else 60)
    hay = [azar.random() < .8, azar.random() < .8]
    sorteos = {"previous": azar.randbytes(32), "current": azar.randbytes(32)}
    eternas = [azar.randbytes(32) if azar.random() < .9 else None for _ in range(azar.choice([0, 3, 5, 40, 90]))]
    tp, largo, cual = periodo(ahora, cada)
    uno.ciega(tp, largo)
    sorteo = sorteos[cual]
    if not hay[cual == "current"]:
        sorteo = hashlib.sha3_256(b"shared-random-disaster" + largo.to_bytes(8, "big") + tp.to_bytes(8, "big")).digest()
    van = buzones(uno.cegada.publica, eternas, sorteo, tp, largo)
    mete(tanda, 4, ahora.to_bytes(6, "big") + (ahora + cada).to_bytes(6, "big") + bytes(hay) + sorteos["previous"] + sorteos["current"] + uno.eterna.publica + b"".join(e or bytes(32) for e in eternas),
         [str(tp), str(largo), primeros(uno.cegada.publica), primeros(uno.subcredencial), str(len(van))] + [str(k) for k in van + [0] * (6 - len(van))])


def un_descriptor(tanda, estropea):
    uno = Servicio(azar, azar.choice([1, 3, 10, 24]) if estropea is None else 3)
    tp, largo, _ = periodo(AHORA, 3600)
    uno.ciega(tp, largo)
    hoy, k = AHORA // 86400, azar.randrange(min(len(uno.puntos), 20))
    vuelta = azar.choice([0, 1, 4000000000, azar.randrange(10 ** 15)])
    letras = uno.descriptor(hoy * 24 + (-1 if estropea == "caducado" else 30), vuelta, estropea == "con llave", k if estropea == "punto" else None,
                            9 if estropea == "clase" else 8, "pow-params v1 abc 12 2026-12-30T00:00:00\nflow-control 1-2 31\n" if azar.random() < .5 else "")
    if estropea == "letra":
        donde = azar.randrange(len(letras) - 40)
        letras = letras[:donde] + bytes([letras[donde] ^ 1]) + letras[donde + 1:]
    elif estropea == "corto":
        letras = letras[:azar.randrange(len(letras) - 40)]
    elif estropea == "otra direccion":
        otro = Servicio(azar, 1)
        uno.eterna, uno.direccion = otro.eterna, otro.direccion
    elif estropea == "sin puntos":
        uno.puntos = []
        letras = uno.descriptor(hoy * 24 + 30, vuelta)
    caso = uno.eterna.publica + tp.to_bytes(4, "big") + largo.to_bytes(4, "big") + hoy.to_bytes(4, "big") + bytes([k + 1]) + letras
    if estropea in ("caducado", "clase", "letra", "corto", "otra direccion", "sin puntos"):
        return mete(tanda, 5, caso, ["0"])
    if estropea == "con llave":
        return mete(tanda, 5, caso, ["2"])
    sale = ["1", str(min(len(uno.puntos), 20))]
    for punto in uno.puntos[:20]:
        sale += [resumen(punto.enlaces), resumen(punto.de_cebolla.public_key().public_bytes_raw()), resumen(punto.del_trato.public_key().public_bytes_raw() + punto.huella)]
    if estropea == "punto":
        return mete(tanda, 5, caso, sale + ["no firma ese"])
    punto, galleta, ip, huella, eterna, llave = uno.puntos[k], azar.randbytes(20), azar.randbytes(6), azar.randbytes(20), azar.randbytes(32), azar.randbytes(32)
    secreta = X25519PrivateKey.from_private_bytes(azar.randbytes(32))
    dentro = galleta + b"\0\1\0\x20" + llave + b"\3\0\6" + ip + b"\2\x14" + huella + b"\3\x20" + eterna
    celda = presenta(uno, punto, secreta, dentro + bytes(246 - len(dentro)))
    abierta, suya, junto = uno.se_presenta(celda, punto)
    assert abierta == dentro + bytes(246 - len(dentro))
    vuelta_, claves = uno.contesta(suya, junto, punto)
    if estropea == "encuentro":
        roto = azar.randrange(64)
        vuelta_ = vuelta_[:roto] + bytes([vuelta_[roto] ^ 1]) + vuelta_[roto + 1:]
    sale += [str(len(celda)), resumen(celda), "no es él" if estropea == "encuentro" else resumen(claves)]
    mete(tanda, 5, caso, sale, secreta.private_bytes_raw() + galleta + ip + huella + eterna + llave + vuelta_)


def tuerce(letras):
    letras = bytearray(letras)
    for _ in range(azar.choice([1, 2, 5])):
        lineas = bytes(letras).split(b"\n")
        n, aqui = azar.randrange(len(lineas)), azar.randrange(len(letras))
        como = azar.randrange(7)
        if como == 0:
            letras[aqui] = azar.choice(b"\0\n -=A\xff")
        elif como == 1:
            del letras[aqui:]
        elif como == 2:
            letras = bytearray(b"\n".join(lineas[:n] + lineas[n + 1:]))
        elif como == 3:
            letras = bytearray(b"\n".join(lineas[:n] + [lineas[n]] * azar.choice([2, 30]) + lineas[n:]))
        elif como == 4:
            letras = bytearray(b"\n".join(lineas[:n] + [lineas[n] + b"A" * azar.choice([1, 4, 300, 3000])] + lineas[n + 1:]))
        elif como == 5:
            enlaces = azar.choice([b"\xff", b"\1\2\x14", b"\2\2\x14" + bytes(20) + b"\2\x14" + bytes(20), b"\5\0\xff" + bytes(255), bytes(128), b"\x40" + b"\7\0" * 63])
            letras = bytearray(b"\n".join(lineas[:n] + [b"introduction-point " + base64.b64encode(enlaces)] + lineas[n + 1:]))
        else:
            letras += b"\nintroduction-point AAAA\nonion-key ntor " + b"A" * 43 + b"\nauth-key\nenc-key ntor " + b"A" * 43
        letras = letras or bytearray(b"\n")
    return bytes(letras)


def un_torcido(tanda):
    uno, cual = Servicio(azar, 3), azar.choice(["dentro", "dentro", "fuera"])
    tp, largo, _ = periodo(AHORA, 3600)
    uno.ciega(tp, largo)
    hoy = AHORA // 86400
    letras = uno.descriptor(hoy * 24 + 30, 7, tuerce=lambda capa, letras: tuerce(letras) if capa == cual else letras)[:59000]
    mete(tanda, 6, uno.eterna.publica + tp.to_bytes(4, "big") + largo.to_bytes(4, "big") + hoy.to_bytes(4, "big") + letras, ["sigue vivo"])


for tanda in tandas:
    for mide in [1, 7, 135, 136, 137, 272, azar.randrange(5000)]:
        unas_sumas(tanda, mide)
    for mide in [1, 16, 17, 509, azar.randrange(5000)]:
        un_cifrado(tanda, mide)
    unas_direcciones(tanda)
    for _ in range(6):
        un_periodo(tanda)
    for estropea in [None, None, None, "letra", "letra", "letra", "corto", "otra direccion", "con llave", "caducado", "clase", "sin puntos", "punto", "encuentro"]:
        un_descriptor(tanda, estropea)
    for _ in range(TORCIDOS):
        un_torcido(tanda)


def lanza(cual):
    nombre = "piezas58_%d" % cual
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
    if not os.path.exists("piezas58_%d.txt" % cual):
        return ""
    with open("piezas58_%d.txt" % cual, encoding="utf-8", errors="replace") as serie:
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
            sys.exit("caso %d de la %d, de la clase %d: sale %r y tenía que salir %r" % (n, cual, caso[0], visto[van:van + len(sale) + 1][:12], sale[:12]))
        van += len(sale)
    if visto[van:] != ["acabado"]:
        sys.exit("sobra o falta algo: %r" % visto[van:][:5])
print("%d casos de sumas, cifrados, direcciones, buzones y descriptores, muchos estropeados, como los da Python, en %.0f s" % (sum(map(len, tandas)), time.time() - empieza))
print("todo bien")
