from scripts import privacy_check as pc

# Los ejemplos se arman por partes para que este archivo no dispare el propio control.
RUTA_WIN = "C:" + "\\" + "Users" + "\\" + "alguien" + "\\Documents"
CORREO = "alguien" + "@" + "correo.com"
TOKEN = "gh" + "p_" + "A" * 30


def etiquetas(texto, personales=()):
    return pc.revisar_texto("f.txt", texto, list(personales))


def test_detecta_ruta_personal():
    assert etiquetas(f"modelo = '{RUTA_WIN}'")


def test_detecta_correo_y_permite_noreply():
    assert etiquetas(f"autor: {CORREO}")
    assert not etiquetas("autor: bot" + "@" + "users.noreply.github.com")


def test_detecta_token():
    assert etiquetas(f"TOKEN={TOKEN}")


def test_detecta_dato_personal_del_equipo():
    assert etiquetas("hecho por Fulano", ["Fulano"])
    assert not etiquetas("Fulanito no coincide", ["Fulano"])


def test_texto_normal_pasa():
    assert not etiquetas("Traduce del español al francés en /home/pi/traductor")
