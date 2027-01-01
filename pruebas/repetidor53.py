import base64, contextlib, datetime, hashlib, os, re, shutil, socket, ssl, subprocess, sys, threading, time

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.x509.oid import NameOID

LISTA, AUTORIDADES = os.path.join("comun", "repetidores.txt"), os.path.join("comun", "autoridades.txt")
SALUDO, PRESENTACION, RELLENO, PAPELES, RETO = 7, 8, 128, 129, 130
HOY = int(time.time()) // 86400


def publica(llave):
    return llave.public_key().public_bytes_raw()


def papel(tipo, clase, llave, firmante, horas=None, con_firmante=False, extras=b"", cuantos_extras=0):
    cuerpo = bytes([1, tipo]) + (HOY * 24 + 240 if horas is None else horas).to_bytes(4, "big") + bytes([clase]) + llave
    if con_firmante:
        extras, cuantos_extras = b"\0\x20\4\0" + publica(firmante) + extras, cuantos_extras + 1
    cuerpo += bytes([cuantos_extras]) + extras
    return cuerpo + firmante.sign(cuerpo)


def junta(papeles):
    return bytes([len(papeles)]) + b"".join(bytes([clase]) + len(p).to_bytes(2, "big") + p for clase, p in papeles)


def celda(orden, cuerpo, ancho=4):
    cabeza = bytes(ancho) + bytes([orden])
    if orden == SALUDO or orden >= 128:
        return cabeza + len(cuerpo).to_bytes(2, "big") + cuerpo
    return cabeza + cuerpo.ljust(509, b"\0")


class Certificado:
    def __init__(self, archivo, tope=None):
        llave = rsa.generate_private_key(65537, 2048)
        ahora = datetime.datetime.now(datetime.timezone.utc)
        nombre = lambda cual: x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cual)])
        hecho = (x509.CertificateBuilder().subject_name(nombre("www.unnombre.net")).issuer_name(nombre("www.otronombre.com"))
                 .public_key(llave.public_key()).serial_number(x509.random_serial_number())
                 .not_valid_before(ahora - datetime.timedelta(9)).not_valid_after(ahora + datetime.timedelta(90))
                 .sign(rsa.generate_private_key(65537, 2048), hashes.SHA256()))
        self.huella = hashlib.sha256(hecho.public_bytes(serialization.Encoding.DER)).digest()
        with open(archivo, "wb") as f:
            f.write(llave.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
            f.write(hecho.public_bytes(serialization.Encoding.PEM))
        self.contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.contexto.load_cert_chain(archivo)
        if tope:
            self.contexto.maximum_version = tope


def renglon(nombre, puerto, eterna, huella=bytes(20)):
    sin_igual = lambda letras: base64.b64encode(letras).decode().rstrip("=")
    return "%s 10.0.2.2 %d %s %s\n" % (nombre, puerto, sin_igual(eterna), sin_igual(huella))


@contextlib.contextmanager
def lista_de_verdad():
    de_verdad = {}
    for lista in (LISTA, AUTORIDADES):
        with open(lista, "rb") as f:
            de_verdad[lista] = f.read()
    try:
        yield
    finally:
        for lista, contenido in de_verdad.items():
            with open(lista, "wb") as f:
                f.write(contenido)


def disco_con(renglones, disco, autoridades=None):
    with open(LISTA, "w", newline="\n") as f:
        f.write("%d\n%s" % (HOY, renglones))
    if autoridades:
        with open(AUTORIDADES, "w", newline="\n") as f:
            f.write(autoridades)
    subprocess.run(["fal", "haz_disco.fal"], check=True, stdout=subprocess.DEVNULL)
    os.replace("disco.img", disco)
    nucleo = disco.replace(".img", ".fal")
    shutil.copy("sistema.fal", nucleo)
    subprocess.run(["fal", "--nucleo", nucleo], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(nucleo)


class Ordenador:
    BIEN = ("Nos hemos presentado",)

    def __init__(self, nombre, *opciones):
        self.nombre = nombre
        self.serie = nombre + ".txt"
        nucleo = nombre + ".bin" if os.path.exists(nombre + ".bin") else "sistema.bin"
        self.qemu = subprocess.Popen(
            ["qemu-system-x86_64", "-m", "512", "-cpu", "max", "-kernel", nucleo,
             "-initrd", nombre + ".img", "-display", "none", "-serial", "file:" + self.serie,
             "-monitor", "stdio", "-no-reboot", "-netdev", "user,id=n1", "-device", "ne2k_pci,netdev=n1", *opciones],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)

    def arranca(self):
        self.espera("pantalla lista", 1, 60)
        time.sleep(3)
        self.teclea("lanza tor", 3)

    def pide(self, orden, pausa=0.12):
        self.qemu.stdin.write((orden + "\n").encode())
        self.qemu.stdin.flush()
        time.sleep(pausa)

    def teclea(self, texto, pausa=1):
        for letra in texto:
            self.pide("sendkey " + {" ": "spc"}.get(letra, letra))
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
            time.sleep(0.2)
        self.falla("no dice " + frase)

    def cuenta(self, *frases):
        return sum(self.dicho().count(una) for una in frases)

    def lleva_la_red(self):
        return self.cuenta("tor: lleva la red") > self.cuenta("tor: ya no lleva la red")

    def llama(self, vez, frase, segundos=60):
        finales = "tor cerró la conexión: ", "tor: lleva la red"
        hasta = self.cuenta(*finales) + self.lleva_la_red() + 1
        if vez == 1:
            self.teclea("teclado 1", 0.5)
        self.pide("sendkey ret")
        if vez == 1:
            self.espera("tor pide permiso para conectarse")
            self.teclea("deja 1", 0.5)
            self.teclea("teclado 1", 0)
        limite = time.time() + segundos
        while self.cuenta(*finales) < hasta:
            if time.time() > limite:
                self.falla("no acaba")
            time.sleep(0.2)
        time.sleep(0.7)
        memoria = self.memoria()
        se_ve = lambda esto: re.search(b"".join(re.escape(bytes([letra])) + b"." for letra in esto.encode("cp437")), memoria, re.S)
        if not se_ve(frase):
            self.falla("no está en la pantalla: " + frase)
        if not any(una in frase for una in self.BIEN) and any(se_ve(una) for una in self.BIEN):
            self.falla("se ha fiado de quien no debía, y dice: " + frase)
        return memoria

    def memoria(self):
        self.pide("pmemsave 0 134217728 %s.mem" % self.nombre, 2)
        with open(self.nombre + ".mem", "rb") as f:
            return f.read()

    def falla(self, por_que):
        print(self.dicho())
        self.qemu.kill()
        sys.exit("%s: %s" % (self.nombre, por_que))

    def fuera(self):
        self.pide("quit")
        self.qemu.wait(20)
        os.remove(self.nombre + ".mem")
        if re.search(r"X  [A-Z]", self.dicho()):
            sys.exit("tor ha tumbado a FalOS:\n" + self.dicho())


def pasa(origen, destino):
    try:
        while trozo := origen.recv(4096):
            destino.sendall(trozo)
    except OSError:
        pass
    for lado in (origen, destino):
        try:
            lado.close()
        except OSError:
            pass


def escucha(puerto, *maneras):
    puerta = socket.create_server(("127.0.0.1", puerto))

    def atiende():
        for manera in maneras:
            cliente = puerta.accept()[0]
            cliente.settimeout(300)
            threading.Thread(target=con_cuidado, args=(manera, cliente), daemon=True).start()

    threading.Thread(target=atiende, daemon=True).start()


def con_cuidado(manera, cliente):
    try:
        manera(cliente)
    except OSError:
        pass
