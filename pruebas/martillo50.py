import os, re, subprocess, sys, time

MARCA = "            elemento p de estados es PRESTADA\n"
SUELTA = "    suelta_hojas con hechos_fuente_hojas y (h menos 1) por HOJAS_FUENTE y HOJAS_FUENTE\n    para cada p desde 1 hasta HOJAS_HECHO\n"

with open("sistema.fal", encoding="utf-8") as fuente:
    nucleo = fuente.read()
for sitio in (MARCA, SUELTA):
    assert nucleo.count(sitio) == 1, "ha cambiado el sitio donde me paro: " + sitio
nucleo = nucleo.replace(MARCA, """            para cada demora desde 1 hasta 40000
                parado es demora
            fin
            si (elemento p de estados) es PRESTADA
                escribe "la misma pagina para dos"
            fin
""" + MARCA)
suelta, sigue = SUELTA.splitlines(True)
nucleo = nucleo.replace(SUELTA, suelta + """    para cada demora desde 1 hasta 3000000
        parado es demora
    fin
""" + sigue)
with open("martillo.fal", "w", encoding="utf-8", newline="\n") as fuente:
    fuente.write(nucleo)
subprocess.run(["fal", "--nucleo", "martillo.fal"], check=True, stdout=subprocess.DEVNULL)


class Ordenador:
    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "martillo.bin",
             "-initrd", "disco.img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", *opciones],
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
            sys.exit("martillo ha tumbado a FalOS")


o = Ordenador("martillo50")
o.teclea("lanza martillo")
o.espera("estreno: golpe")
print("todas las llamadas con números imposibles, y FalOS sigue")

o.teclea("lanza martillo")
for vez in range(4):
    o.teclea("memoria", 1)
    o.teclea("lanza primos")
    o.teclea("para 3")
    o.espera("primos cerrado con ", vez + 1)
    o.teclea("limpia", 0.5)
van = o.dicho().count("estreno: golpe")
o.espera("estreno: golpe", van + 100)
o.exige("la misma pagina para dos" not in o.dicho(), "he dado la misma página dos veces")
o.pide("pmemsave 0 134217728 martillo50.mem", 3)
memoria = open("martillo50.mem", "rb").read()
o.exige(not re.search(b"".join(re.escape(bytes([letra])) + b"." for letra in b"bytes de otro: "), memoria, re.S),
        "un programa ha leído memoria que no era suya")
o.fuera()
print("dos a la vez cambiando y leyendo el mismo programa, y nadie ve lo ajeno")
print("todo bien")
