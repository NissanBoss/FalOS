import base64, datetime, hashlib, re, sys, time, unicodedata, urllib.request
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ec, rsa

VERSION = "6fa1b15d2bfca8e1bef7516890dec7ae48f4c756"
DE_QUE_DIA = datetime.date(2026, 11, 16)
LISTA = "https://raw.githubusercontent.com/mozilla-firefox/firefox/%s/security/nss/lib/ckfw/builtins/certdata.txt" % VERSION
ARCHIVO = "comun/raices.txt"
SOLO_PARA_TURQUIA = "TUBITAK Kamu SM SSL Kok Sertifikasi"
CURVAS = {"secp256r1": 2, "secp384r1": 3}


def en_octal(trozo, campo):
    hay = re.search(r"%s MULTILINE_OCTAL\n(.*?)END" % campo, trozo, re.S)
    return hay and bytes(int(cifras, 8) for cifras in re.findall(r"\\(\d{3})", hay[1]))


def se_llama(papel):
    for campo in (x509.NameOID.COMMON_NAME, x509.NameOID.ORGANIZATIONAL_UNIT_NAME):
        for dato in papel.subject.get_attributes_for_oid(campo):
            nombre = dato.value
            if nombre == "GlobalSign":
                nombre = papel.subject.get_attributes_for_oid(x509.NameOID.ORGANIZATIONAL_UNIT_NAME)[0].value
            limpio = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
            return re.sub(r"[^ -{}~]", "", limpio)[:36].strip()


def anota(papel):
    llave = papel.public_key()
    cuenta = llave.public_numbers()
    if isinstance(llave, rsa.RSAPublicKey):
        clase, exponente, letras = 1, cuenta.e, cuenta.n.to_bytes(llave.key_size // 8, "big")
    elif isinstance(llave, ec.EllipticCurvePublicKey) and llave.curve.name in CURVAS:
        clase, exponente, mide = CURVAS[llave.curve.name], 0, llave.key_size // 8
        letras = cuenta.x.to_bytes(mide, "big") + cuenta.y.to_bytes(mide, "big")
    else:
        return None
    caduca = (papel.not_valid_after_utc.date() - datetime.date(1970, 1, 1)).days
    ficha = hashlib.sha256(papel.subject.public_bytes()).digest()[:4] + bytes([clase])
    ficha += exponente.to_bytes(3, "big") + caduca.to_bytes(2, "big") + len(letras).to_bytes(2, "big")
    return se_llama(papel) + "|" + base64.b64encode(ficha + letras).decode()


def baja(donde):
    for espera in (5, 20, 0):
        try:
            return urllib.request.urlopen(donde, timeout=60).read()
        except OSError as fallo:
            if not espera:
                raise
            print("reintento: %s" % fallo)
            time.sleep(espera)


def de_mozilla():
    texto = baja(LISTA).decode()
    papeles, fiables = {}, set()
    for trozo in re.split(r"\n(?=CKA_CLASS )", texto):
        quien = en_octal(trozo, "CKA_ISSUER"), en_octal(trozo, "CKA_SERIAL_NUMBER")
        if trozo.startswith("CKA_CLASS CK_OBJECT_CLASS CKO_CERTIFICATE"):
            papeles[quien] = en_octal(trozo, "CKA_VALUE"), en_octal(trozo, "CKA_NSS_SERVER_DISTRUST_AFTER")
        elif "CKA_TRUST_SERVER_AUTH CK_TRUST CKT_NSS_TRUSTED_DELEGATOR" in trozo:
            fiables.add(quien)
    renglones, fuera = [], []
    for quien, (letras, hasta) in papeles.items():
        if quien not in fiables:
            continue
        papel = x509.load_der_x509_certificate(letras)
        renglon = anota(papel)
        if hasta or not renglon or SOLO_PARA_TURQUIA in se_llama(papel):
            fuera.append(se_llama(papel))
        else:
            renglones.append(renglon)
    return sorted(renglones), fuera


if __name__ == "__main__":
    renglones, fuera = de_mozilla()
    hoja = "\n".join([str((DE_QUE_DIA - datetime.date(1970, 1, 1)).days)] + renglones) + "\n"
    if sys.argv[1:] == ["escribe"]:
        with open(ARCHIVO, "w", encoding="ascii", newline="\n") as archivo:
            archivo.write(hoja)
    elif open(ARCHIVO, encoding="ascii").read() != hoja:
        sys.exit("comun/raices.txt no es la lista de Mozilla")
    print("%d autoridades de la lista de Firefox; se quedan fuera: %s" % (len(renglones), ", ".join(fuera)))
