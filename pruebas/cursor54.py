import os, re, shutil, subprocess, sys, time

SUBE = "    si fila es mayor que ABAJO\n        sube_todo\n"
ESPERA = "        repite 3000000 veces\n            columna es 1\n        fin\n"

with open("sistema.fal", encoding="utf-8") as archivo:
    fuente = archivo.read()
if fuente.count(SUBE) != 1:
    sys.exit("baja ya no sube la pantalla como esperaba esta prueba")
os.makedirs("cursor54", exist_ok=True)
for cosa in ("comun", "controladores", "programas"):
    shutil.copytree(cosa, "cursor54/" + cosa, dirs_exist_ok=True)
shutil.copy("consola.fal", "cursor54")
with open("cursor54/sistema.fal", "w", encoding="utf-8", newline="\n") as archivo:
    archivo.write(fuente.replace(SUBE, SUBE.replace("        sube_todo\n", ESPERA + "        sube_todo\n")))
subprocess.run(["fal", "--nucleo", "sistema.fal"], cwd="cursor54", check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

if os.path.exists("cursor54.txt"):
    os.remove("cursor54.txt")
qemu = subprocess.Popen(
    ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", "cursor54/sistema.bin", "-initrd", "disco.img",
     "-display", "none", "-serial", "file:cursor54.txt", "-monitor", "stdio", "-no-reboot"],
    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)


def dicho():
    if not os.path.exists("cursor54.txt"):
        return ""
    with open("cursor54.txt", encoding="utf-8", errors="replace") as serie:
        return serie.read()


def pide(orden, pausa=0.12):
    qemu.stdin.write((orden + "\n").encode())
    qemu.stdin.flush()
    time.sleep(pausa)


def falla(por_que):
    print(dicho())
    qemu.kill()
    sys.exit(por_que)


def espera(frase, veces=1, mientras=None):
    hasta = time.time() + 60
    while dicho().count(frase) < veces:
        if re.search(r"X  [A-Z]", dicho()):
            falla("teclear mientras escribe el núcleo ha tumbado a FalOS")
        if time.time() > hasta:
            falla("no dice " + frase)
        if mientras:
            pide("sendkey " + mientras, 0.03)
        else:
            time.sleep(0.3)


def teclea(texto):
    for letra in texto:
        pide("sendkey " + {" ": "spc"}.get(letra, letra))
    pide("sendkey ret", 1)


espera("pantalla lista")
time.sleep(2)
teclea("ayuda")
time.sleep(5)
for vez in range(1, 4):
    teclea("lanza tumba")
    espera("tumba recibió", vez, "a")
    for _ in range(80):
        pide("sendkey backspace", 0.03)
    time.sleep(2)
espera("tumba recibió", 3)
pide("quit")
qemu.wait(20)
print("se teclea mientras el núcleo sube la pantalla, y nadie escribe en la fila 26")
print("todo bien")
