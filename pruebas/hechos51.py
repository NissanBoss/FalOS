import os, re, subprocess, sys, time

DOBLE = """MESA es 807395328
MAGIA es 20071938299543878
hoja es region con MESA y 4096
palabras es region con MESA y 4 y 8

funcion nombra con sitio
    i es 1
    para cada letra en "foto"
        elemento sitio mas i de hoja es letra
        i es i mas 1
    fin
fin

nombra con 0
mide es 74
si (llama_al_sistema con 24 y 0 y 4) es mayor o igual que 0
    mide es 900
fin
para cada i desde 1 hasta 4096
    elemento i de hoja es 0
fin
elemento 1 de palabras es MAGIA
elemento 2 de palabras es 805306368 mas 32
elemento 3 de palabras es mide
elemento 4 de palabras es 4096
llama_al_sistema con 21 y 0 y mide
nombra con 3000
llama_al_sistema con 22 y 3000 y 4
mientras verdadero
    llama_al_sistema con 4 y 100
fin
"""

GRITON = """hoja es region con 807395328 y 4096
mientras verdadero
    i es 1
    para cada letra en "otra"
        elemento i de hoja es letra
        i es i mas 1
    fin
    llama_al_sistema con 24 y 0 y 4
fin
"""

for nombre, codigo in (("doble", DOBLE), ("griton", GRITON)):
    with open("programas/%s.fal" % nombre, "w", encoding="utf-8", newline="\n") as fuente:
        fuente.write(codigo)
try:
    subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
    os.replace("disco.img", "hechos51.img")
finally:
    for nombre in ("doble", "griton"):
        os.remove("programas/%s.fal" % nombre)
    subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)


class Ordenador:
    def __init__(self, nombre):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        if os.path.exists(self.serie):
            os.remove(self.serie)
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "256", "-cpu", "max", "-kernel", "sistema.bin",
             "-drive", "file=hechos51.img,format=raw,if=ide", "-nic", "none", "-display", "none",
             "-serial", "file:" + self.serie, "-monitor", "stdio", "-no-reboot"],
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

    def espera(self, frase, veces=1, segundos=60):
        hasta = time.time() + segundos
        while time.time() < hasta:
            if self.dicho().count(frase) >= veces:
                return
            time.sleep(0.3)
        self.falla("no dice " + frase)

    def en_pantalla(self, *frases):
        time.sleep(1.5)
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 3)
        memoria = open(self.nombre + ".mem", "rb").read()
        for frase in frases:
            patron = b"".join(re.escape(bytes([letra])) + b"." for letra in frase.encode("cp437"))
            if not re.search(patron, memoria, re.S):
                self.falla("no está en la pantalla: " + frase)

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


o = Ordenador("hechos51")
o.teclea("lanza doble")
o.espera("estreno: foto 74")
o.espera("doble pide permiso para guardar foto")
o.teclea("lanza doble")
o.espera("estreno: foto 900")
o.teclea("niega 2")
o.teclea("deja 1")
o.espera("doble: lo que iba a guardar ha cambiado")
o.espera("doble pide permiso para guardar foto", 3)
o.exige("guardado en el disco" not in o.dicho(), "ha guardado una cosa distinta de la que preguntó")
o.en_pantalla("doble quiere guardar foto en el disco, cifrado: 900 bytes y su código.")
print("si lo que iba a guardar cambia, vuelve a preguntar y dice el tamaño nuevo")
o.teclea("deja 1")
o.espera("foto guardado en el disco: 964")
o.teclea("para 1")
o.teclea("para 2")

o.teclea("lanza griton")
o.teclea("olvida foto", 4)
o.espera("olvidado con su codigo: 900")
o.exige("foto olvidado con su codigo: 900" in o.dicho(), "dice que ha borrado otra cosa")
o.en_pantalla("He borrado foto y su código: 900 bytes.")
o.exige(not re.search(r"otra apunte", o.dicho()), "el registro apunta otro nombre")
print("al borrar dice y apunta el nombre de verdad, aunque un programa pregunte por otro sin parar")
o.fuera()
print("todo bien")
