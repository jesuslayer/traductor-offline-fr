from traductor.events import BusEventos, Evento
from traductor.hal import detect
from traductor.hal.pc import ConsolaPC


def test_enter_alterna_ptt():
    c = ConsolaPC()
    assert c.traducir_linea("") is Evento.PTT_DOWN
    assert c.traducir_linea("") is Evento.PTT_UP
    assert c.traducir_linea("M") is Evento.MENU
    assert c.traducir_linea("q") is Evento.SALIR
    assert c.traducir_linea("hola") is None


def test_menu_recibe_respuesta_y_no_evento():
    """Con el lector conectado, una pregunta del menú se lleva la línea (no genera evento)."""
    import queue
    import threading

    teclado: queue.Queue[str] = queue.Queue()
    c = ConsolaPC(entrada=lambda: teclado.get(timeout=5))
    bus = BusEventos()
    c.conectar(bus)

    teclado.put("m")
    assert bus.esperar(2) is Evento.MENU

    respuesta = []
    hilo = threading.Thread(target=lambda: respuesta.append(c.preguntar("¿modo?")))
    hilo.start()
    while not c._esperando_respuesta.is_set():  # el usuario escribe tras ver la pregunta
        threading.Event().wait(0.01)
    teclado.put("")  # Enter vacío: debe ser la respuesta, no un PTT
    hilo.join(2)
    assert respuesta == [""]
    assert bus.esperar(0.2) is None

    teclado.put("q")
    assert bus.esperar(2) is Evento.SALIR


def test_detecta_pi(tmp_path):
    modelo = tmp_path / "model"
    modelo.write_text("Raspberry Pi 5 Model B Rev 1.0\0")
    assert detect.es_raspberry_pi(modelo)
    assert not detect.es_raspberry_pi(tmp_path / "no_existe")


def test_plataforma_forzada():
    assert detect.plataforma({"plataforma": "pc"}) == "pc"
    assert detect.plataforma({"plataforma": "pi"}) == "pi"


def test_perfil_ejemplo_tiene_pines():
    perfil = detect.cargar_perfil(detect.RUTA_HARDWARE_EJEMPLO)
    assert perfil["gpio"]["ptt"] == 17
    assert perfil["audio"]["frecuencia"] == 16000
