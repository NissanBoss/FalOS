import os, re, subprocess, sys, time

BLOQUEA = """    si %s
        desactiva_interrupciones
        bloquea_ya con POR_QUIETO
        activa_interrupciones
    fin
"""
SITIOS = {
    "ahora50": ("    buena es comprueba_la_clave\n", "hay_cerrojo"),
    "cambia50": ("    huella_de con (region con clave_en mas 260 y 16) y (region con clave_en mas 276 y 64) y (elemento 4 de fichero)\n", "cambio"),
}

with open("sistema.fal", encoding="utf-8") as fuente:
    nucleo = fuente.read()
for nombre, (sitio, cuando) in SITIOS.items():
    assert nucleo.count(sitio) == 1, "ha cambiado el sitio donde bloqueo: " + sitio
    with open(nombre + ".fal", "w", encoding="utf-8", newline="\n") as fuente:
        fuente.write(nucleo.replace(sitio, sitio + BLOQUEA % cuando))
compilan = [subprocess.Popen(["fal", "--nucleo", nombre + ".fal"], stdout=subprocess.DEVNULL) for nombre in SITIOS]
assert not any(uno.wait() for uno in compilan), "no compila"


class Ordenador:
    def __init__(self, nombre):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", nombre + ".bin",
             "-initrd", "disco.img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot"],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=2):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc", ".": "dot"}.get(letra, letra))
        self.pide("sendkey ret", pausa)

    def dicho(self):
        if not os.path.exists(self.serie):
            return ""
        with open(self.serie, encoding="utf-8", errors="replace") as serie:
            return serie.read()

    def espera(self, frase, veces=1, segundos=40):
        hasta = time.time() + segundos
        while time.time() < hasta:
            if self.dicho().count(frase) >= veces:
                return
            time.sleep(0.3)
        self.falla("no dice " + frase)

    def exige(self, cumple, por_que):
        if not cumple:
            self.falla(por_que)

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit(por_que)

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        print(self.dicho())
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("ha tumbado a FalOS")


def con_contrasena(nombre):
    o = Ordenador(nombre)
    o.teclea("cerrojo")
    o.teclea("de prueba")
    o.teclea("de prueba")
    o.espera("cerrojo.sis guardado: ")
    return o


def abre_con_la_de_siempre(o):
    o.teclea("de prueba")
    o.espera("cerrojo: huellas ")
    o.exige("cerrojo: mala" not in o.dicho(), "la contraseña de siempre ya no abre")
    time.sleep(2)
    o.teclea("lanza primos")
    o.teclea("para 1")
    o.espera("primos cerrado con ")
    o.exige(o.dicho().count("cerrojo.sis guardado: ") == 1, "ha cambiado la contraseña")
    o.fuera()


o = con_contrasena("ahora50")
o.teclea("cerrojo")
o.teclea("de prueba", 4)
abre_con_la_de_siempre(o)
print("bloqueado mientras comprueba la de ahora, pide la contraseña y abre")

o = con_contrasena("cambia50")
o.teclea("cerrojo")
o.teclea("de prueba")
o.espera("cerrojo: la de ahora")
o.teclea("otra distinta")
o.teclea("otra distinta", 4)
abre_con_la_de_siempre(o)
print("bloqueado mientras calcula la nueva, se queda la de siempre")
print("todo bien")
