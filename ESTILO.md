# Guía visual de Zarp Tecno

Cortos animados 2D de tecnología cotidiana: escenarios a color dibujados a mano, un personaje simple y un objeto de acento que brilla.
Esta guía se aplica a **todos** los videos del canal. Si algo no está aquí, se resuelve con la opción más simple.

---

## 1. Paleta

| Uso | Nombre | Hex |
|---|---|---|
| Fondo | Escenario a color (ver «Escenarios») | — |
| Personaje y textos | Blanco hueso | `#EDE6D6` |
| Sombras | Gris cálido | `#7A756B` |
| Acento | *(uno solo por video, ver abajo)* | — |

- Las sombras del personaje van en gris, en bloques planos y sin degradado.

### Escenarios
- El fondo es un escenario completo a **colores normales**, con relleno plano y contorno marrón oscuro (`#2B1D14`) a mano, de unos 3 px a 1080p.
- Escenario base: el **taller** (`animacion/fondo_taller.py`): pared crema, tablero perforado, mesa de madera y herramientas de electrónica (cautín, estaño, alicate, multímetro, destornillador, placa).
- Se permiten degradados suaves solo para luz y sombra (lámpara, sombra bajo los objetos).
- El centro del cuadro queda libre para el personaje y el objeto de acento.
- El color de acento no se usa en nada del escenario: así el objeto de acento sigue destacando.

### Color de acento: 3 opciones

Cada video usa **un solo** acento de principio a fin. Elígelo según la emoción central del corto.

| Opción | Hex | Cuándo usarlo | Ejemplos |
|---|---|---|---|
| **Ámbar** | `#FFB13B` | Calidez, esperanza, conexión con otros, volver a casa. Es el acento por defecto. | CANCELADO. (la puerta), SIN PELEAR. (la cometa), AÚN AQUÍ. (la bufanda) |
| **Rojo coral** | `#FF4F3F` | Peso, dolor, urgencia, algo que se acumula o quema por dentro. | ESTOY BIEN. (las piedras), PERDÓN. (el globo), MADRUGADA. (la pantalla) |
| **Turquesa** | `#2EE6C5` | Calma, crecimiento, claridad, cuidarse a uno mismo. | DESCANSA. (la batería), NO SÉ. (la brújula), FELICIDADES. (la semilla) |

Regla: el acento se usa **solo** en el objeto que lleva el significado del corto. Nunca va en textos, contadores ni fondos. Única excepción: la palabra «FIN.» de un cierre, si el guion lo pide.

---

## 2. Líneas

**Personaje**
- Contorno negro (`#0B0B0B`), grueso y parejo: unos **8 px a 1080p**, sin variar el grosor.
- El relleno blanco hueso es lo que recorta la silueta contra el fondo, así que la silueta tiene que leerse sola: forma simple, sin detalles pequeños.
- Rasgos de la cara mínimos: ojos y, si hace falta, cejas y boca en línea negra del mismo grosor.

**Objetos y escenario**
- Contorno marrón oscuro (`#2B1D14`) fino: unos **3 px a 1080p**, con relleno plano de su color real.
- Ligeramente irregular, como hecho a mano: pequeñas variaciones de grosor, extremos que no siempre cierran del todo y algún trazo que se pasa un poco.

**Objeto de acento**
- Relleno o línea en el color de acento, con el mismo trazo irregular a mano que el resto de los objetos.

---

## 3. Brillo

- **Solo brilla el color de acento.** Nada más tiene resplandor: ni textos, ni personaje, ni otros objetos.
- Resplandor suave alrededor del objeto: desenfoque de **30–50 px a 1080p**, **40–60 %** de opacidad, en modo *Add* o *Screen*.
- **Luz sobre el personaje:** el lado del personaje que mira al objeto recibe un borde de luz del color de acento al **15–25 %** de opacidad (modo *Overlay* o *Soft Light*). Si el objeto está cerca, el borde es más ancho; si está lejos, casi desaparece.
- El brillo puede «respirar» (subir y bajar un 10 % muy despacio) para que el objeto se sienta vivo, nunca parpadear.
- Cuando el objeto cambia de estado (crece, encoge, se apaga), el brillo cambia con él.

---

## 4. Letra

- Tipografía: **[Gochi Hand](https://fonts.google.com/specimen/Gochi+Hand)** (Google Fonts, licencia SIL Open Font License: libre para uso comercial).
- Siempre en **MAYÚSCULAS**.
- Color: blanco hueso `#EDE6D6`. Nunca en el color de acento.
- Tamaños de referencia a 1080p:
  - Contador de días (`DÍA 47`): **64 px**.
  - Frases en pantalla: **80–110 px**.
  - Título final (`CANCELADO.`): **160–200 px**, centrado.
- Aparición: la frase se escribe trazo a trazo o letra a letra (unos 0,4–0,8 s) para que parezca escrita a mano en el momento. Desaparece con un corte o un fundido corto (0,2 s).
- Los títulos llevan punto final: `EMPIEZA.`, `CANCELADO.`

---

## 5. Animación

- **12 dibujos por segundo** («animación en 2s» sobre un proyecto a 24 fps). Los brillos y los movimientos de cámara pueden ir a 24 fps para que se vean suaves.
- **Líneas de velocidad** en los movimientos rápidos (giros, caídas, carreras, un brazo que se lanza): 3 a 6 líneas blanco hueso finas, durante 2–4 dibujos.
- **Temblor de cámara de 0,2 s** en los golpes: un portazo, una caída, una frase que duele. Amplitud pequeña, de unos 6–10 px a 1080p. No más de un temblor cada 15–20 segundos para que no pierda fuerza.
- **Cortes al ritmo de la voz:** cada plano cambia al empezar una frase o en la pausa de un punto, nunca a mitad de palabra. Las frases cortas del guion son cortes de plano.
- **Pausas:** en los silencios marcados en el guion la imagen se queda quieta. Solo puede respirar el brillo del acento.
- Movimiento de cámara mínimo: zooms lentos (≤ 5 %) o planos fijos. Nada de movimientos de cámara decorativos.

---

## 6. Reglas de composición

1. **Nada tapa la cara del personaje:** ni textos, ni objetos, ni líneas de velocidad. Si una frase choca con la cara, se mueve la frase.
2. **Máximo 6 palabras en pantalla a la vez.** Si el texto es más largo, se reparte en varios planos o se deja solo en la voz.
3. **El contador de días va siempre en la esquina de arriba a la izquierda**, a unos 80 px de los bordes a 1080p. Formato: `DÍA 1`, `DÍA 47`, `DÍA 164`. Cambia con un pequeño golpe de sonido seco.
4. Un solo color de acento por video y en un solo objeto (ver Paleta).
5. El personaje es siempre el mismo: misma forma, mismo grosor de línea, mismo blanco hueso.

---

## 7. Formato de entrega

- 1920 × 1080, proyecto a 24 fps (dibujos a 12).
- Duración: 2 a 3 minutos.
- Cierre: el objeto de acento solo (puede ir sobre negro para destacar) y el título escrito a mano, mantenido al menos 3 segundos.

---

## Lista rápida antes de exportar

- [ ] Escenario a color con contorno a mano; el centro, libre para el personaje.
- [ ] Solo un color de acento, en un solo objeto, y es lo único que brilla.
- [ ] El acento deja luz en el lado del personaje que mira al objeto.
- [ ] Personaje con contorno grueso y parejo; objetos con línea fina e irregular.
- [ ] Todo el texto en Gochi Hand, en mayúsculas, blanco hueso y con 6 palabras como máximo.
- [ ] Contador arriba a la izquierda en todas sus apariciones.
- [ ] Ningún elemento tapa la cara.
- [ ] Animación a 12 dibujos por segundo; temblores de 0,2 s solo en los golpes.
- [ ] Cortes alineados con las frases de la voz.
