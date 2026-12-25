import base64, datetime, hashlib, re, sys, time, urllib.request

from cryptography.hazmat.primitives import serialization

VERSION = "4c76f9089ab5809f941bb2fb7e8412a12124b6d9"
CARPETA = "https://raw.githubusercontent.com/torproject/tor/%s/src/app/config/" % VERSION
LISTA, FIRMANTES = CARPETA + "fallback_dirs.inc", CARPETA + "auth_dirs.inc"
AUTORIDADES = ("128.31.0.39:9131", "131.188.40.189:80", "199.58.81.140:80", "204.13.164.118:80")
ARCHIVO = "comun/repetidores.txt"


def baja(donde):
    return urllib.request.urlopen(donde, timeout=60).read().decode("ascii", "replace")


def de_github(donde):
    for espera in (5, 20, 0):
        try:
            return baja(donde)
        except OSError as fallo:
            if not espera:
                raise
            print("reintento: %s" % fallo)
            time.sleep(espera)


def los_de_tor():
    vistos = re.findall(r'"([\d.]+) orport=(\d+) id=([0-9A-F]{40})"\n(?:" ipv6=.*\n)?/\* nickname=(\w+)', de_github(LISTA))
    return {huella: (nombre, ip, puerto) for ip, puerto, huella, nombre in vistos}


def fichas(huellas):
    for i in range(0, len(huellas), 90):
        for autoridad in AUTORIDADES:
            try:
                todas = baja("http://%s/tor/server/fp/%s" % (autoridad, "+".join(huellas[i:i + 90])))
                break
            except OSError:
                continue
        else:
            sys.exit("ninguna autoridad de Tor contesta")
        yield from re.findall(r"^router .*?\nrouter-signature\n-----BEGIN SIGNATURE-----\n.*?-----END SIGNATURE-----", todas, re.S | re.M)


def firmada_por(ficha):
    pem = re.search(r"^signing-key\n(-----BEGIN.*?-----END RSA PUBLIC KEY-----)", ficha, re.S | re.M)[1]
    llave = serialization.load_pem_public_key(pem.encode())
    cuenta = llave.public_numbers()
    cuerpo, _, firma = ficha.partition("-----BEGIN SIGNATURE-----")
    firma = int.from_bytes(base64.b64decode(firma.partition("-----END")[0]), "big")
    abierta = pow(firma, cuenta.e, cuenta.n).to_bytes(llave.key_size // 8, "big")
    huella = hashlib.sha1(cuerpo.encode()).digest()
    if abierta != b"\0\1" + b"\xff" * (len(abierta) - 23) + b"\0" + huella:
        return None
    der = llave.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.PKCS1)
    return hashlib.sha1(der).hexdigest().upper()


def anota(de_tor):
    renglones = []
    for ficha in fichas(list(de_tor)):
        huella = firmada_por(ficha)
        nombre, ip, puerto = ficha.split()[1:4]
        if de_tor.get(huella) != (nombre, ip, puerto) or not re.search(r"^platform Tor 0\.4\.9", ficha, re.M):
            continue
        eterna = re.search(r"^master-key-ed25519 (\S{43})$", ficha, re.M)[1]
        renglones.append(" ".join((nombre, ip, puerto, eterna, base64.b64encode(bytes.fromhex(huella)).decode()[:27])))
    return sorted(set(renglones), key=str.lower)


if __name__ == "__main__":
    de_tor = los_de_tor()
    if sys.argv[1:] == ["escribe"]:
        with open(ARCHIVO, "w", encoding="ascii", newline="\n") as archivo:
            hoy = (datetime.date.today() - datetime.date(1970, 1, 1)).days
            archivo.write("\n".join([str(hoy)] + anota(de_tor)) + "\n")
    with open(ARCHIVO, encoding="ascii") as archivo:
        apuntados = [renglon.split(" ") for renglon in archivo.read().splitlines()[1:]]
    for nombre, ip, puerto, eterna, huella in apuntados:
        if de_tor.get(base64.b64decode(huella + "=").hex().upper()) != (nombre, ip, puerto):
            sys.exit("%s no está en la lista de Tor" % nombre)
        if len(base64.b64decode(eterna + "=")) != 32:
            sys.exit("la llave de %s no mide 32 bytes" % nombre)
    print("%d repetidores, todos de los %d que trae Tor de fábrica" % (len(apuntados), len(de_tor)))
    with open("comun/autoridades.txt", encoding="ascii") as archivo:
        apuntadas = archivo.read()
    de_fabrica = sorted(re.findall(r'"(\w+) orport=\d+[^"]*"\s+"v3ident=([0-9A-F]{40}) ', de_github(FIRMANTES)))
    if apuntadas != "".join("%s %s\n" % una for una in de_fabrica):
        sys.exit("las autoridades no son las de Tor: %r" % de_fabrica)
    print("y las %d autoridades que firman el mapa" % len(de_fabrica))
