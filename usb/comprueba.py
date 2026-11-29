import hashlib, os, struct, sys

SECTOR = 512
MIDE_GUARDADO = 987136
TROZO = 1 << 20


class Pendrive:
    def __init__(self, ruta):
        self.archivo = open(ruta, "rb", buffering=0)
        try:
            self.sectores = os.fstat(self.archivo.fileno()).st_size // SECTOR or None
        except OSError:
            self.sectores = None
        if self.sectores is None:
            try:
                self.sectores = self.archivo.seek(0, 2) // SECTOR or None
            except OSError:
                pass

    def lee(self, sector, cuantos):
        self.archivo.seek(sector * SECTOR)
        leido = b""
        while len(leido) < cuantos * SECTOR:
            pedazo = self.archivo.read(cuantos * SECTOR - len(leido))
            if not pedazo:
                sys.exit("No he podido leer entero el pendrive: se acaba en el sector %d." % (sector + len(leido) // SECTOR))
            leido += pedazo
        return leido


def le32(b, i):
    return struct.unpack_from("<I", b, i)[0]


def busca(pen, extension, mide, nombre):
    for t in range(min((mide + 2047) // 2048, 16)):
        bloque = pen.lee((extension + t) * 4, 4)
        i = 0
        while i < 2014:
            largo = bloque[i]
            if largo < 34 or i + largo > 2048 or bloque[i + 32] > largo - 33:
                break
            suyo = bloque[i + 33:i + 33 + bloque[i + 32]]
            if suyo.split(b";")[0] == nombre:
                return le32(bloque, i + 2), le32(bloque, i + 10)
            i += largo
    sys.exit("Esto no es un pendrive de FalOS: no encuentro %s." % nombre.decode())


def huella(ruta):
    pen = Pendrive(ruta)
    mbr = pen.lee(0, 1)
    ultimo = 0
    for p in range(4):
        base = 446 + p * 16
        if mbr[base + 4] not in (0, 0xEE):
            ultimo = max(ultimo, le32(mbr, base + 8) + le32(mbr, base + 12))
    pvd = pen.lee(64, 4)
    if pvd[:6] != b"\1CD001":
        sys.exit("Esto no es un pendrive de FalOS: no tiene sistema de archivos ISO 9660.")
    ultimo = max(ultimo, le32(pvd, 80) * 4)
    if pen.sectores:
        ultimo = min(ultimo, pen.sectores)
    carpeta = busca(pen, le32(pvd, 158), le32(pvd, 166), b"BOOT")
    donde = busca(pen, *carpeta, b"GUARDADO.IMG")[0] * 4
    salta = MIDE_GUARDADO // SECTOR
    if donde == 0 or donde + salta > ultimo:
        salta = 0
    h = hashlib.blake2b(digest_size=32)
    for sector, acaba in [(0, donde), (donde + salta, ultimo)] if salta else [(0, ultimo)]:
        while sector < acaba:
            cuantos = min(TROZO // SECTOR, acaba - sector)
            h.update(pen.lee(sector, cuantos))
            sector += cuantos
    return h.hexdigest()


if len(sys.argv) not in (2, 3):
    sys.exit("""Uso: python comprueba.py PENDRIVE [HUELLA]

Calcula la huella del FalOS que hay en un pendrive, la misma que FalOS
apunta y comprueba cada vez que lo abres con tu contraseña. PENDRIVE es el
aparato (/dev/sdb, /dev/disk4, \\\\.\\PhysicalDrive1) o una imagen. HUELLA
es la que quieres que tenga: los 64 caracteres, o el huella.txt de la
publicación del día en GitHub.""")

vista = huella(sys.argv[1])
print(vista)
if len(sys.argv) == 3:
    esperada = sys.argv[2]
    if os.path.exists(esperada):
        esperada = open(esperada, encoding="ascii").read().split()[0]
    if esperada.lower() == vista:
        print("Es el mismo FalOS.")
    else:
        sys.exit("NO es el mismo FalOS: alguien lo ha cambiado, o es de otro día.")
