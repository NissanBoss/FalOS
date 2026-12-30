import io, os, random, re, struct, subprocess, sys, time, zlib

import numpy
from PIL import Image

PROGRAMA = """usa "comun/infla.fal"
usa "comun/fotos.fal"
usa "comun/jpeg.fal"

%s
casos es incluye_archivo de "%s.dat"
base es final_del_nucleo mas 4096
base es base menos base resto 4096
archivo es region con base y 2097152
taller es base mas 2097152
lienzo es base mas 3145728
puntos es region con lienzo y 1820 por 288 y 4
prepara_jpeg con base mas 6291456 y 2621440

funcion suelta con byte
    pon_en_puerto con 233 y byte
fin

funcion suelta_cuatro con n
    repite 4 veces
        suelta con n resto 256
        n es cociente con n y 256
    fin
fin

i es 1
mientras i es menor que largo de casos
    mide es (elemento i de casos) mas (elemento i mas 1 de casos) por 256 mas (elemento i mas 2 de casos) por 65536
    sucio es elemento i mas 3 de casos
    i es i mas 4
    si sucio es 1
        para cada k desde 1 hasta 131072
            elemento k de (region con taller y 131072 y 8) es 0 menos 1
        fin
        para cada k desde 1 hasta 2621440
            elemento k de (region con base mas 6291456 y 2621440 y 2) es 65535
        fin
    fin
    copia_region con archivo y 1 y casos y i y mide
    prepara_fotos con base y mide y taller y lienzo y 3
    hecho es lee_foto con 58 y 13
    suelta_cuatro con hecho mas 1000
    si hecho es mayor o igual que 0
        suelta_cuatro con teselas_ancho
        suelta_cuatro con teselas_alto
        suelta_cuatro con sale_ancho
        suelta_cuatro con sale_alto
        para cada k desde 577 hasta 576 mas teselas_ancho por teselas_alto por 288
            suelta_cuatro con (elemento k de puntos)
        fin
    fin
    i es i mas mide
fin
escribe "acabado"
"""
with open("programas/web.fal", encoding="utf-8") as web:
    SUYAS = re.search(r"^FOTO_ROTA es .*?(?=\n\n)", web.read(), re.S | re.M).group()
FONDO = 0x0D1117
ROTA, WEBP, SVG, OTRA, GRANDE, RARA, AVIF, A_MEDIAS = -1, -2, -3, -4, -5, -6, -7, 1


def corre(nombre, archivos, fal="fal"):
    with open(nombre + ".dat", "wb") as f:
        for n, bytes_ in enumerate(archivos):
            f.write(len(bytes_).to_bytes(3, "little") + bytes([n % 7 == 0]) + bytes_)
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as f:
        f.write(PROGRAMA % (SUYAS, nombre))
    subprocess.run([fal, "--nucleo", nombre + ".fal"], check=True, stdout=subprocess.DEVNULL)
    return subprocess.Popen(["qemu-system-x86_64", "-m", "256", "-cpu", "max", "-kernel", nombre + ".bin", "-display", "none", "-no-reboot",
                             "-serial", "file:" + nombre + ".txt", "-debugcon", "file:" + nombre + ".sale"])


def recoge(nombre, qemu, cuantos, segundos):
    hasta = time.time() + segundos
    while time.time() < hasta and "acabado" not in dicho(nombre) and "X  " not in dicho(nombre):
        time.sleep(0.2)
    time.sleep(0.3)
    qemu.kill()
    qemu.wait()
    if "acabado" not in dicho(nombre):
        print(dicho(nombre))
    sale = open(nombre + ".sale", "rb").read()
    van, fotos = 0, []
    while van < len(sale) and len(fotos) < cuantos:
        codigo = struct.unpack_from("<I", sale, van)[0] - 1000
        van += 4
        if codigo < 0:
            fotos.append((codigo, None))
            continue
        ta, tl, ancho, alto = struct.unpack_from("<4I", sale, van)
        van += 16
        cuanto = ta * tl * 288 * 4
        teselas = numpy.frombuffer(sale, "<u4", ta * tl * 288, van).reshape(tl, ta, 24, 12)
        van += cuanto
        entera = teselas.transpose(0, 2, 1, 3).reshape(tl * 24, ta * 12)
        if (entera[alto:] != FONDO).any() or (entera[:, ancho:] != FONDO).any():
            sys.exit("se sale de su sitio la foto %d de %s" % (len(fotos), nombre))
        entera = entera[:alto, :ancho]
        fotos.append((codigo, numpy.stack([entera >> 16, entera >> 8 & 255, entera & 255], -1).astype(int)))
    return fotos


def dicho(nombre):
    try:
        return open(nombre + ".txt", encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


def encoge(puntos, ancho=696, alto=312):
    h, w = puntos.shape[:2]
    sw, sh = w, h
    if sw > ancho:
        sw, sh = ancho, h * ancho // w
    if sh > alto:
        sw, sh = w * alto // h, alto
    sw, sh = max(sw, 1), max(sh, 1)
    return junta(puntos, sw, sh)


def junta(puntos, sw, sh):
    h, w = puntos.shape[:2]
    fx, fy = numpy.arange(w) * sw // w, numpy.arange(h) * sh // h
    suma = numpy.zeros((sh, sw, 3), numpy.int64)
    numpy.add.at(suma, (fy[:, None].repeat(w, 1), fx[None].repeat(h, 0)), puntos.astype(numpy.int64))
    return suma // (numpy.bincount(fy, minlength=sh)[:, None] * numpy.bincount(fx, minlength=sw)[None])[..., None]


def trozo(clase, letras):
    return len(letras).to_bytes(4, "big") + clase + letras + zlib.crc32(clase + letras).to_bytes(4, "big")


def filtra(fila, arriba, salto, cual):
    sale = bytearray([cual])
    for i, b in enumerate(fila):
        a = fila[i - salto] if i >= salto else 0
        c = arriba[i - salto] if i >= salto else 0
        p = a + arriba[i] - c
        cerca = min((abs(p - a), 0, a), (abs(p - arriba[i]), 1, arriba[i]), (abs(p - c), 2, c))[2]
        sale.append((b - [0, a, arriba[i], (a + arriba[i]) // 2, cerca][cual]) % 256)
    return bytes(sale)


def un_png(azar, ancho, alto, clase, bits, cruzado, clara):
    canales = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[clase]
    dados = numpy.random.default_rng(azar.randrange(2 ** 32))
    colores = azar.randint(1, 2 ** bits) if clase == 3 else 0
    muestras = dados.integers(0, colores or 2 ** bits, (alto, ancho, canales))
    if azar.random() < .5:
        muestras = numpy.sort(muestras, axis=1)
    paleta = dados.integers(0, 256, (colores, 3))
    ve_paleta = numpy.full(colores, 255)
    extra = b""
    if clase == 3:
        extra = trozo(b"PLTE", paleta.astype("u1").tobytes())
        if clara:
            cuantas = azar.randint(1, colores)
            ve_paleta[:cuantas] = dados.integers(0, 256, cuantas)
            extra += trozo(b"tRNS", ve_paleta[:cuantas].astype("u1").tobytes())
    elif clara and clase in (0, 2):
        una = muestras[azar.randrange(alto), azar.randrange(ancho)]
        extra = trozo(b"tRNS", una.astype(">u2").tobytes())
    ocho = muestras >> 8 if bits == 16 else muestras * 255 // (2 ** bits - 1)
    ve = numpy.full((alto, ancho), 255)
    if clase == 3:
        color, ve = paleta[muestras[..., 0]], ve_paleta[muestras[..., 0]]
    else:
        color = ocho[..., :3] if clase in (2, 6) else ocho[..., :1].repeat(3, 2)
        if clase in (4, 6):
            ve = ocho[..., -1]
        elif clara:
            ve = numpy.where((muestras == una).all(-1), 0, 255)
    color = (color * ve[..., None] + 255 * (255 - ve[..., None])) // 255
    pasadas = zip((0, 4, 0, 2, 0, 1, 0), (0, 0, 4, 0, 2, 0, 1), (8, 8, 4, 4, 2, 2, 1), (8, 8, 8, 4, 4, 2, 2)) if cruzado else [(0, 0, 1, 1)]
    crudo, salto = b"", max(canales * bits // 8, 1)
    for x0, y0, dx, dy in pasadas:
        parte = muestras[y0::dy, x0::dx]
        if not parte.size:
            continue
        arriba = bytes((parte.shape[1] * canales * bits + 7) // 8)
        for fila in parte.reshape(parte.shape[0], -1):
            if bits == 16:
                fila = fila.astype(">u2").tobytes()
            else:
                fila = numpy.packbits((fila[:, None] >> numpy.arange(bits - 1, -1, -1) & 1).astype("u1").ravel()).tobytes()
            crudo += filtra(fila, arriba, salto, azar.randrange(5))
            arriba = fila
    prieto = zlib.compress(crudo, azar.choice([0, 1, 6, 9]))
    van, idat = 0, b""
    while van < len(prieto):
        n = azar.choice([1, 100, 8192, 70000])
        idat += trozo(b"IDAT", prieto[van:van + n])
        van += n
    cabeza = struct.pack(">IIBBBBB", ancho, alto, bits, clase, 0, 0, cruzado)
    return b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", cabeza) + trozo(b"tEXt", b"nada\0de nada") + extra + idat + trozo(b"IEND", b""), color


def guarda(imagen, formato, **como):
    letras = io.BytesIO()
    imagen.save(letras, formato, **como)
    return letras.getvalue()


def un_dibujo(azar, ancho, alto):
    y, x = numpy.mgrid[0:alto, 0:ancho]
    a, b, c = (azar.uniform(20, 160) for _ in range(3))
    capas = [128 + 120 * numpy.sin(x / a + y / b), 128 + 120 * numpy.cos(y / c - x / b), 255 * ((x // 40 + y // 40) % 2)]
    azar.shuffle(capas)
    return Image.fromarray(numpy.stack(capas, -1).astype("u1"))


def rompe(azar, letras):
    if azar.random() < .3:
        return letras[:azar.randrange(12, len(letras))]
    rota = bytearray(letras)
    for _ in range(azar.choice([1, 3, 30])):
        rota[azar.randrange(len(rota) if azar.random() < .5 else min(700, len(rota)))] = azar.randrange(256)
    return bytes(rota)


def fotos_de(azar, rotas):
    casos = []
    for clase, bits in [(0, 1), (0, 2), (0, 4), (0, 8), (0, 16), (2, 8), (2, 16), (3, 1), (3, 2), (3, 4), (3, 8), (4, 8), (4, 16), (6, 8), (6, 16)]:
        for cruzado in (0, 1):
            ancho, alto = azar.randint(1, 60), azar.randint(1, 60)
            letras, color = un_png(azar, ancho, alto, clase, bits, cruzado, azar.random() < .5)
            casos.append(("png de clase %d, %d bits, cruzado %d" % (clase, bits, cruzado), letras, 0, color, 0))
    letras, color = un_png(azar, 1500, 90, 2, 8, 0, False)
    casos.append(("png ancho", letras, 0, encoge(color), 0))
    letras, color = un_png(azar, 40, 900, 0, 8, 0, False)
    casos.append(("png alto", letras, 0, encoge(color), 0))
    for ancho, alto, como in [(130, 77, {}), (200, 120, {"interlace": 1}), (900, 300, {})]:
        dibujo = un_dibujo(azar, ancho, alto).quantize(azar.choice([2, 60, 256]))
        como.setdefault("interlace", 0)
        entera = numpy.asarray(dibujo.convert("RGB")).astype(int)
        casos.append(("gif", guarda(dibujo, "GIF", **como), 0, encoge(entera), 0))
    for ancho, alto, como, tope in [(130, 77, {"subsampling": 0, "quality": 95}, 3), (321, 203, {"subsampling": 0, "quality": 60, "progressive": True}, 3),
                                    (90, 200, {"subsampling": 0, "quality": 90, "restart_marker_blocks": 3}, 3), (17, 9, {"subsampling": 0, "quality": 100}, 3),
                                    (257, 131, {"subsampling": 2, "quality": 90}, None), (257, 131, {"subsampling": 1, "quality": 90, "progressive": True}, None),
                                    (1300, 500, {"subsampling": 2, "quality": 80}, None), (2600, 1900, {"subsampling": 2, "quality": 70, "progressive": True}, None)]:
        dibujo = un_dibujo(azar, ancho, alto)
        if azar.random() < .2:
            dibujo = dibujo.convert("L")
        letras = guarda(dibujo, "JPEG", **como)
        casos.append(("jpeg de %d por %d, %s" % (ancho, alto, como), letras, 0, numpy.asarray(Image.open(io.BytesIO(letras)).convert("RGB")).astype(int), tope or 60))
    de_cuatro = un_dibujo(azar, 60, 40).convert("CMYK")
    for que, letras, codigo in [("cmyk", guarda(de_cuatro, "JPEG"), RARA), ("webp", b"RIFF\x20\0\0\0WEBPVP8 " + bytes(20), WEBP), ("avif", b"\0\0\0\x20ftypavif" + bytes(20), AVIF),
                                ("svg", b"<?xml version='1.0'?>\n<!-- hola -->\n<svg width='3'></svg>", SVG), ("texto", b"no soy una imagen, soy un texto", OTRA), ("nada", b"", OTRA),
                                ("enorme", un_png(azar, 3, 3, 2, 8, 0, 0)[0].replace(struct.pack(">II", 3, 3), struct.pack(">II", 2 ** 31, 9)), GRANDE)]:
        casos.append((que, letras, codigo, None, 0))
    sanas = [letras for _, letras, codigo, _, _ in casos if codigo == 0 and len(letras) < 60000]
    casos += [("rota", rompe(azar, azar.choice(sanas)), None, None, 0) for _ in range(rotas)]
    azar.shuffle(casos)
    return casos


def compara(caso, foto):
    que, letras, codigo, entera, tope = caso
    sale, puntos = foto
    if codigo is None:
        return -7 <= sale <= 1
    if sale != codigo:
        return False
    if entera is None:
        return True
    if puntos.shape != entera.shape:
        if not tope:
            return False
        h, w = encoge(entera).shape[:2]
        if puntos.shape[0] < h * .75 or puntos.shape[1] < w * .75 and w > 330:
            return False
        entera = junta(entera, puntos.shape[1], puntos.shape[0])
        return abs((puntos - entera) @ [.299, .587, .114]).mean() < 9
    lejos = abs(puntos - entera)
    return lejos.max() <= tope if tope < 60 else lejos.mean() < 6


if __name__ == "__main__":
    semilla = int(sys.argv[1]) if len(sys.argv) > 1 else 59
    rotas = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    fal = os.environ.get("FAL", "fal")
    empieza = time.time()
    carriles = []
    for cual in range(2):
        casos = fotos_de(random.Random(semilla * 100 + cual), rotas)
        nombre = "fotos59_%d" % cual
        for resto in (nombre + ".txt", nombre + ".sale"):
            if os.path.exists(resto):
                os.remove(resto)
        carriles.append((nombre, casos, corre(nombre, [caso[1] for caso in casos], fal)))
    todas = [recoge(nombre, qemu, len(casos), 300) for nombre, casos, qemu in carriles]
    mal = 0
    for (nombre, casos, _), fotos in zip(carriles, todas):
        for n, (caso, foto) in enumerate(zip(casos, fotos)):
            if not compara(caso, foto):
                mal += 1
                print("mal la %d de %s: %s, contesta %d" % (n, nombre, caso[0], foto[0]))
        if len(fotos) != len(casos) or "acabado" not in dicho(nombre):
            open("rota59.bin", "wb").write(casos[min(len(fotos), len(casos) - 1)][1])
            sys.exit("se para en la %d de %d: %s" % (len(fotos), len(casos), casos[min(len(fotos), len(casos) - 1)][0]))
    if mal:
        sys.exit("%d mal" % mal)
    print("%d imágenes como las de Pillow, %d de ellas rotas a propósito, en %.0f s" % (sum(len(c) for _, c, _ in carriles), rotas * 2, time.time() - empieza))
    print("todo bien")
