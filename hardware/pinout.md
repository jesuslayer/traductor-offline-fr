# Cableado — Raspberry Pi 5

Los números de GPIO son BCM; se pueden cambiar en `config/hardware.yaml`.

| Componente | Conexión | Pin físico | Notas |
|---|---|---|---|
| Micrófono (USB / arreglo de mics USB) | Puerto USB | — | Se busca por parte de su nombre (`audio.mic`) |
| Pantalla táctil 5" DSI | Conector DSI | — | El táctil va por el mismo cable |
| Amplificador I2S MAX98357A — VIN | 5 V | 2 | |
| MAX98357A — GND | GND | 6 | |
| MAX98357A — BCLK | GPIO18 | 12 | |
| MAX98357A — LRC | GPIO19 | 35 | |
| MAX98357A — DIN | GPIO21 | 40 | |
| Parlante 3 W 4 Ω | Bornes + / − del MAX98357A | — | |
| Botón PTT (pulsar para hablar) | GPIO17 ↔ GND | 11 ↔ 9 | Pull-up interno |
| Botón Menú | GPIO27 ↔ GND | 13 ↔ 14 | Pull-up interno |
| Botón Vol + | GPIO22 ↔ GND | 15 ↔ 20 | Pull-up interno |
| Botón Vol − | GPIO23 ↔ GND | 16 ↔ 25 | Pull-up interno |
| LED de estado (opcional) | GPIO24 → 330 Ω → LED → GND | 18 ↔ 30 | Encendido mientras escucha |

## Activar el amplificador I2S

En `/boot/firmware/config.txt`:

```
dtparam=audio=off
dtoverlay=max98357a
```

Reinicia y comprueba con `aplay -l` que aparece la tarjeta; luego pon parte de su nombre
en `audio.parlante` de `config/hardware.yaml`.

## ¿Por qué mic USB y no I2S?

El amplificador ya usa el bus I2S. Un mic USB evita compartir el bus y se cambia sin
recablear.

## Comprobación

```bash
python scripts/check_hardware.py
```
