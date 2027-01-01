import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

SECTOR = 512


def indice_de(disco):
    renglones = disco[:2 * SECTOR].decode().split("\n")
    assert renglones[0] == "FALDISC2"
    return [renglon.split(" ") for renglon in renglones[1:] if renglon.strip()]


def con_indice(disco, indice):
    texto = "FALDISC2\n" + "".join(" ".join(renglon) + "\n" for renglon in indice) + "\n"
    return bytearray(texto.encode().ljust(2 * SECTOR)) + disco[2 * SECTOR:]


with open("disco.img", "rb") as archivo:
    bueno = bytearray(archivo.read())
indice = indice_de(bueno)
donde = {nombre: (int(sector) * SECTOR, int(medida)) for nombre, sector, medida in indice}

apuntado = con_indice(bueno, [
    [nombre, *next(otro[1:] for otro in indice if otro[0] == "chivato.prg")] if nombre == "tor.prg" else [nombre, *sitio]
    for nombre, *sitio in indice])

mordido = bytearray(bueno)
empieza, mide = donde["web.prg"]
mordido[empieza + mide - 1] ^= 1
empieza, mide = donde["cuenta.prg"]
mordido[empieza + 24] ^= 8
empieza, mide = donde["veces.prg"]
mordido[empieza + mide // 2] ^= 128

ajeno = con_indice(bueno, [["ajeno.prg" if nombre == "curioso.prg" else nombre, *sitio] for nombre, *sitio in indice])


class Ordenador:
    def __init__(self, nombre, disco):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        with open(nombre + ".img", "wb") as archivo:
            archivo.write(disco)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "sistema.bin",
             "-initrd", nombre + ".img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", "-nic", "none"],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 60)
        time.sleep(3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto):
        for letra in texto:
            self.pide("sendkey " + ("shift-" + letra.lower() if letra.isupper() else {" ": "spc"}.get(letra, letra)))
        self.pide("sendkey ret", 0.5)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, segundos=30):
        hasta = time.time() + segundos
        while frase not in self.dicho():
            if time.time() > hasta:
                self.qemu.kill()
                sys.exit("%s no dice: %s\n%s" % (self.nombre, frase, self.dicho()[-1500:]))
            time.sleep(0.2)

    def no_ha_dicho(self, *frases):
        for frase in frases:
            if frase in self.dicho():
                self.qemu.kill()
                sys.exit("%s no tenia que decir: %s\n%s" % (self.nombre, frase, self.dicho()[-1500:]))

    def fuera(self, foto=False):
        if foto:
            self.pide("screendump %s.ppm" % self.nombre, 2)
        self.pide("quit", 0)
        self.qemu.wait(20)
        if "X  " in self.dicho():
            sys.exit("%s se ha caído:\n%s" % (self.nombre, self.dicho()[-1500:]))


def los_de_fabrica():
    o = Ordenador("bueno61", bueno)
    for nombre in ("tor", "web"):
        o.teclea("lanza " + nombre)
        o.espera("es el de fabrica: " + nombre)
    o.no_ha_dicho("cambiado en el disco", "no es de fabrica")
    o.fuera(True)
    return "los de fábrica arrancan"


def otro_con_su_nombre():
    o = Ordenador("apuntado61", apuntado)
    o.teclea("lanza tor")
    o.espera("cambiado en el disco: tor")
    o.teclea("lanza TOR")
    time.sleep(4)
    o.no_ha_dicho("fabrica")
    o.fuera(True)
    return "si el índice manda a otro programa, tor no arranca"


def un_bit():
    o = Ordenador("mordido61", mordido)
    for nombre in ("web", "cuenta", "veces"):
        o.teclea("lanza " + nombre)
        o.espera("cambiado en el disco: " + nombre)
    o.teclea("lanza curioso")
    o.espera("es el de fabrica: curioso")
    o.teclea("registro")
    o.espera("web apunte 58")
    o.fuera(True)
    return "un bit cambiado al principio, en medio o al final se nota, y queda apuntado"


def uno_de_fuera():
    o = Ordenador("ajeno61", ajeno)
    o.teclea("lanza ajeno")
    o.espera("no es de fabrica: ajeno")
    o.no_ha_dicho("cambiado en el disco")
    time.sleep(3)
    o.fuera(True)
    return "uno de fuera arranca en su caja y FalOS avisa de que no lo conoce"


with ThreadPoolExecutor(2) as a_la_vez:
    for dicho in a_la_vez.map(lambda prueba: prueba(), (los_de_fabrica, otro_con_su_nombre, un_bit, uno_de_fuera)):
        print(dicho)
