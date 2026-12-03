# 100 canales de animación observados y 20 nombres para tu canal

Datos de la **YouTube Data API v3**, recogidos el 3 de diciembre de 2026 con `canales_animacion.py`.
Los datos en bruto están en `datos/canales.json` (453 canales) y `datos/top100.json`.

## Cómo se eligieron los 100

1. **Búsqueda.** 16 búsquedas de videos animados publicados en los últimos 9 meses, ordenados por vistas.
   - 12 búsquedas en español, por ejemplo: psicología animada, cortos animados de superación, cuerpo humano animado, «qué pasaría si», leyendas, estoicismo animado.
   - 4 búsquedas en inglés.
   - Resultado: **453 canales**.
2. **Filtros.** Pasan **177 canales**:
   - **Tendencia:** subió un video en los últimos 60 días.
   - **Visualizaciones:** la mediana de sus últimos 10 videos es de 5.000 vistas o más.
   - **Suscriptores:** entre 1.000 y 5 millones. Así se quitan los canales minúsculos y las marcas gigantes, que no sirven de modelo.
3. **Puntuación (0–100).** Media de tres percentiles, y me quedo con los 100 mejores:
   - **Tendencia:** vistas por día de sus videos recientes.
   - **Visualizaciones:** mediana de vistas de los últimos 10 videos.
   - **Suscriptores:** cuánto rinde el canal para su tamaño, es decir, la mediana de vistas dividida entre los suscriptores. Si es mayor que 1, los videos llegan más allá de sus suscriptores: el algoritmo lo está empujando.

> **Limitaciones.**
> - La búsqueda de YouTube mezcla algo de ruido: un par de canales de tutoriales de IA y de humor con actores. Los dejé porque la lista es «lo que YouTube devuelve hoy para esos temas».
> - El país solo aparece si el canal lo declara.

## Los 100 canales

Columnas:
- **Subs:** suscriptores.
- **Mediana:** mediana de vistas de los últimos 10 videos.
- **Vistas/día:** media de vistas diarias de esos videos.
- **Ratio:** mediana dividida entre suscriptores.

| # | Canal | Handle | País | Subs | Mediana | Vistas/día | Ratio | Puntos |
|---|---|---|---|---|---|---|---|---|
| 1 | Mass Influence | @massinfluence | — | 302 k | 2.3 M | 165 k | 7.49 | 95 |
| 2 | Red Band Films | @itsredbandfilms | US | 40 k | 466 k | 199 k | 11.71 | 94 |
| 3 | Brainosophy | @brainosophic | ES | 57 k | 5.0 M | 32 k | 87.23 | 93 |
| 4 | Hidden Ops India | @hiddenopsindia1 | — | 127 k | 1.8 M | 43 k | 14.31 | 93 |
| 5 | MindFrame Animation  | @mindframeanim | US | 100 k | 583 k | 224 k | 5.83 | 92 |
| 6 | Born in Lore | @borninlore | US | 65 k | 600 k | 80 k | 9.23 | 91 |
| 7 | More Good Stories | @moregoodstories | MX | 294 k | 831 k | 367 k | 2.83 | 89 |
| 8 | Stack Bhakti | @stackbhakti | IN | 71 k | 361 k | 134 k | 5.07 | 89 |
| 9 | Simply Animated | @simplyanimatedvisuals | — | 401 k | 680 k | 693 k | 1.7 | 88 |
| 10 | Motive Relay | @motiverelay | — | 13 k | 118 k | 44 k | 9.28 | 86 |
| 11 | Un कही_Truth | @unkahitruth | — | 39 k | 163 k | 60 k | 4.14 | 85 |
| 12 | Posit Pixel | @positpixel | US | 376 k | 1.6 M | 25 k | 4.22 | 84 |
| 13 | Custerk Blox | @custerkbloxy | MX | 2.4 M | 1.7 M | 2.1 M | 0.7 | 84 |
| 14 | Millonario Imparable | @millonarioimparable | BO | 28 k | 323 k | 13 k | 11.54 | 82 |
| 15 | Lil Resumen | @lilresumen | SG | 3.7 M | 2.1 M | 1.2 M | 0.56 | 82 |
| 16 | Unstoppable What If | @unstoppablewhatif | — | 2 k | 50 k | 30 k | 24.93 | 81 |
| 17 | PomerShorts | @pomershorts | ES | 3 k | 32 k | 271 k | 9.8 | 80 |
| 18 | Duck Meme | @duck_mememe | US | 777 k | 950 k | 34 k | 1.22 | 80 |
| 19 | Cosmo Teorías | @cosmoteorias | — | 1.0 M | 647 k | 320 k | 0.63 | 80 |
| 20 | ObsessFrame | @obsessframe | — | 3 k | 38 k | 41 k | 13.3 | 79 |
| 21 | Luz Arvelo Ruiz | @luzarveloruiz | — | 20 k | 77 k | 37 k | 3.86 | 79 |
| 22 | DarwinAMC | @darwinamc | PE | 129 k | 173 k | 54 k | 1.34 | 78 |
| 23 | Comedia n2d  | @comedian2drd | — | 67 k | 90 k | 60 k | 1.35 | 77 |
| 24 | Beth Cast | @bethcast1 | MX | 4.3 M | 1.3 M | 390 k | 0.3 | 77 |
| 25 | Alondra Tejeda | @aloondra_tejedaa | MX | 1.2 M | 414 k | 536 k | 0.33 | 77 |
| 26 | ImaginaX | @imaginaxpov | US | 8 k | 53 k | 21 k | 6.43 | 76 |
| 27 | 𝗠𝗶𝗿𝗮𝗰𝘂𝗹𝗼𝘂𝘀 𝗩𝗼𝗶𝗱 | @miraculousvoid | — | 2 k | 107 k | 6 k | 47.76 | 76 |
| 28 | ThoughtShine Daily Motivation | @thoughtshine | US | 56 k | 66 k | 91 k | 1.18 | 75 |
| 29 | IMPOSIVERSO | @imposiversoo | ES | 50 k | 73 k | 47 k | 1.46 | 75 |
| 30 | Quiet Wolf | @quietwolfz | — | 260 k | 242 k | 30 k | 0.93 | 75 |
| 31 | Shadow Animated | @shadowanimated_z | US | 6 k | 42 k | 22 k | 6.66 | 74 |
| 32 | SoulArc Studios | @soularcstudios | IN | 71 k | 508 k | 5 k | 7.12 | 74 |
| 33 | Mr Nani PML | @mrnanipml | — | 6 k | 30 k | 58 k | 4.7 | 74 |
| 34 | Econtrify | @econtrify | US | 3 k | 19 k | 98 k | 7.08 | 73 |
| 35 | Giro Imposible | @giro-imposible | CO | 17 k | 79 k | 9 k | 4.69 | 73 |
| 36 | WhatIfVerse | @vgrostory | ID | 8 k | 39 k | 23 k | 5.23 | 73 |
| 37 | Por Dentro De Todo | @pordentrodetodo | ES | 141 k | 90 k | 57 k | 0.64 | 72 |
| 38 | RACK Animations | @rackanimationsofficial | ZA | 12 k | 31 k | 58 k | 2.62 | 71 |
| 39 | El Ultimo Plano | @elultimoplano | MX | 53 k | 81 k | 19 k | 1.53 | 71 |
| 40 | ¿Y Si? en Español | @ysienespanolocifial | BR | 5 k | 48 k | 7 k | 10.12 | 71 |
| 41 | Fruti Novelas | @fruti.novelas_ok | AR | 60 k | 142 k | 7 k | 2.38 | 69 |
| 42 | Nil.wv5 | @nil.wv5 | AR | 87 k | 105 k | 14 k | 1.21 | 69 |
| 43 | Kitabel Film | @justsatisfied794 | VN | 4 k | 19 k | 81 k | 4.34 | 69 |
| 44 | Animation Explainer | @animation_explainerr | — | 281 k | 151 k | 25 k | 0.54 | 69 |
| 45 | Slow Mind  | @slowmindfilms | US | 3 k | 20 k | 29 k | 6.59 | 68 |
| 46 | 𝐔𝐧𝐐𝐮𝐢𝐭 | @unquit-official | — | 1 k | 17 k | 29 k | 16.04 | 68 |
| 47 | Pequeñas Verdades | @pequenasverdades-b8b | ES | 120 k | 50 k | 256 k | 0.41 | 68 |
| 48 | Arandano 13 (Animado) | @arandanito13 | MX | 154 k | 105 k | 19 k | 0.68 | 68 |
| 49 | WhoLasts Animation | @wholastsanimation | US | 5 k | 25 k | 17 k | 5.57 | 67 |
| 50 | Antidote | @antidote_thechannel | FR | 344 k | 546 k | 5 k | 1.59 | 67 |
| 51 | Cartoon Tales | @cartoontalesyt | US | 474 k | 107 k | 96 k | 0.22 | 67 |
| 52 | Pelis Rotas - Que pasaria si...? | @pelisrotas | — | 44 k | 44 k | 26 k | 1.02 | 66 |
| 53 | La Historia De Ella | @lahistoriadeella | — | 1.7 M | 114 k | 396 k | 0.07 | 65 |
| 54 | Zetta Data | @zettadata16 | CO | 6 k | 24 k | 16 k | 3.91 | 64 |
| 55 | sus.lessons | @sus.lessons | IN | 164 k | 54 k | 38 k | 0.33 | 64 |
| 56 | Nambikkai Neram | @needhikadhaigal | — | 18 k | 47 k | 8 k | 2.62 | 64 |
| 57 | Ssoftoons Comedy Bangla | @ssoftoonscomedybangla | IN | 1.5 M | 239 k | 36 k | 0.16 | 64 |
| 58 | Historias que Inspiran y Reflexionan | @historiasqueinspiranyreflexion | US | 104 k | 313 k | 2 k | 3.01 | 63 |
| 59 | Zona Dimbo | @zonadimbo | MX | 4.1 M | 174 k | 135 k | 0.04 | 63 |
| 60 | Pelivideos Oficial | @pelivideosoficial | PE | 509 k | 123 k | 27 k | 0.24 | 63 |
| 61 | Helado Ozcuro | @heladoozcuro | MX | 14 k | 53 k | 4 k | 3.9 | 62 |
| 62 | Desde la Noche 🌘 | @desdelanoche | — | 86 k | 63 k | 9 k | 0.72 | 62 |
| 63 | MainFrameMotivation | @mainframemotivation | — | 6 k | 22 k | 13 k | 3.41 | 61 |
| 64 | Abraham Jrz | @abrahamjrz | MX | 1.1 M | 82 k | 73 k | 0.07 | 61 |
| 65 | Don Zombi | @donzombi0 | ES | 15 k | 47 k | 4 k | 3.2 | 59 |
| 66 | Insomniac Explains | @insomniacexplains | US | 6 k | 29 k | 5 k | 4.58 | 59 |
| 67 | What Happens If? | @whathappensif-h4u | IN | 175 k | 61 k | 15 k | 0.35 | 59 |
| 68 | Day One Films | @dayonefilmsofficial | SE | 117 k | 58 k | 8 k | 0.5 | 58 |
| 69 | Las Leyendas OFFICIAL | @lasleyendasofficial | MX | 48 k | 57 k | 4 k | 1.19 | 57 |
| 70 | Miko | @mikoif | PL | 21 k | 29 k | 9 k | 1.34 | 57 |
| 71 | SoloRicardo | @solo_ricardo | PE | 2 k | 33 k | 2 k | 13.17 | 56 |
| 72 | Thought Xchange | @thoughtxchange | US | 21 k | 15 k | 46 k | 0.73 | 55 |
| 73 | Mario Kapchuk Dupeyrón | @mariokapchukdupeyron6090 | MX | 26 k | 76 k | 1 k | 2.96 | 54 |
| 74 | Efecto Infinito | @efectoinfinito-e5x | HN | 5 k | 14 k | 16 k | 2.76 | 54 |
| 75 | Jehvius | @jehvius | US | 5 k | 36 k | 2 k | 6.84 | 53 |
| 76 | Estoicismo Cotidiano | @estoicismocotidiano-x2w | CO | 2 k | 23 k | 2 k | 11.14 | 52 |
| 77 | Gogoi's Cartoon | @gogoiscartoon | — | 2 k | 35 k | 341 | 14.59 | 52 |
| 78 | Te lo Pinto | @telopintofacil | ES | 618 k | 62 k | 13 k | 0.1 | 51 |
| 79 | Profesor Hubert Farnsworth | @profesorfarnsworthesp | PE | 84 k | 48 k | 4 k | 0.58 | 51 |
| 80 | Mohan Yagami | @mohanyagami | IN | 7 k | 18 k | 6 k | 2.68 | 51 |
| 81 | Jack Vs. AI | @jackvsai | — | 96 k | 42 k | 6 k | 0.44 | 51 |
| 82 | Youri van Hofwegen | @yourivanhofwegen | GB | 346 k | 51 k | 10 k | 0.15 | 51 |
| 83 | PurpleHat | @purplehatroblox | TR | 830 k | 47 k | 27 k | 0.06 | 50 |
| 84 | Kings and Generals | @kingsandgenerals | CA | 4.2 M | 73 k | 20 k | 0.02 | 49 |
| 85 | EgoToon | @egotoon1 | US | 8 k | 22 k | 4 k | 2.58 | 49 |
| 86 | Salud E2D | @salude2d | ES | 321 k | 35 k | 18 k | 0.11 | 48 |
| 87 | Simply Disciplined | @simplydisciplinedvisuals | JP | 9 k | 17 k | 4 k | 1.87 | 47 |
| 88 | Ghostly Porter Gaming | @ghostlyporter_bd1 | — | 110 k | 42 k | 4 k | 0.39 | 47 |
| 89 | Sunlike study | @sunlikestudy | IN | 2.3 M | 131 k | 6 k | 0.06 | 47 |
| 90 | Cine Thriller y Horror | @cinethrilleryhorror | MX | 71 k | 19 k | 17 k | 0.27 | 46 |
| 91 | Misterios Corporales | @misterioscorporales110 | — | 551 k | 38 k | 17 k | 0.07 | 46 |
| 92 | Inspire your soul | @theinspireyoursoul | IN | 18 k | 32 k | 1 k | 1.84 | 45 |
| 93 | Mr. Yan — Psychology Explained | @theyanexplainer | PH | 32 k | 20 k | 6 k | 0.63 | 45 |
| 94 | PsychologyXplained | @psychology_xplained | — | 26 k | 12 k | 20 k | 0.48 | 45 |
| 95 | @NithuNarratzz | @nithunarratzz | — | 4 k | 19 k | 2 k | 4.29 | 45 |
| 96 | RAYMIN ANIMACIONES | @rayminanimaciones | — | 588 k | 22 k | 32 k | 0.04 | 44 |
| 97 | Nefelibata | @nefelibataft | MX | 368 k | 33 k | 10 k | 0.09 | 44 |
| 98 | Primer Nivel | @primernivelpov | CL | 10 k | 16 k | 4 k | 1.61 | 44 |
| 99 | Mente misteriosa | @mentemisteriosa-c1m | — | 99 k | 25 k | 7 k | 0.25 | 44 |
| 100 | MARIEPARDO by psicoeducarte | @mariepardoby_psicoeducarte | AR | 43 k | 9 k | 145 k | 0.2 | 43 |

## Lo que enseñan los nombres de los canales que mejor funcionan

1. **Son cortos:** 1 o 2 palabras, casi siempre de menos de 15 letras.
   - Ejemplos: *MindFrame Animation*, *Brainosophy*, *Quiet Wolf*, *Pequeñas Verdades*, *IMPOSIVERSO*.
2. **Palabra inventada = marca propia y @ libre.**
   - *Brainosophy* tiene 57 k suscriptores y una mediana de 5 M de vistas.
   - Otros: *IMPOSIVERSO*, *ImaginaX*, *WhatIfVerse*, *Econtrify*.
   - Uniendo dos palabras se consigue un nombre que se recuerda y que nadie más tiene.
3. **En español gana el nombre que promete una emoción o un lugar, no un género.**
   - *Pequeñas Verdades* (España): 120 k suscriptores y 256 k vistas al día.
   - *Por Dentro De Todo*: cuerpo humano, 141 k suscriptores.
   - También: *Desde la Noche*, *Nefelibata*.
   - Ninguno dice «animación» ni «motivación».
4. **La firma visual del canal también funciona como nombre.**
   - Ejemplos: *MindFrame*, *ObsessFrame*, *Posit Pixel*, *Shadow Animated*, *SoulArc Studios*.
   - El nombre anticipa el estilo.
5. **El formato que más crece es la superación animada en Shorts.**
   - Canales con pocos suscriptores y vistas por encima de su tamaño:
     - *PomerShorts* (España): 3 k suscriptores y 271 k vistas al día.
     - *ObsessFrame*: ratio 13.
     - *UnQuit*: ratio 16.
     - *Econtrify*: 98 k vistas al día con 2,7 k suscriptores.
     - *Red Band Films*: ratio 12.
   - Es exactamente tu nicho, y en español hay muy pocos.
6. **Evitar nombres genéricos** como «Daily Motivation», «Historias que Inspiran» o «Motivación».
   - Funcionan peor y casi siempre están ocupados.
   - Ejemplos de @ ocupados: `@sinexcusas`, `@vozinterior`, `@unpasomas`.

## 20 nombres propuestos (todos con el @ libre en YouTube hoy)

Comprobado con la API, 1 por 1, el 3 de diciembre de 2026. «Libre» significa que ningún canal usa ese @ ahora mismo. YouTube aún puede rechazarlo al reservarlo, así que **resérvalo cuanto antes**.

### A. Palabra inventada (como *Brainosophy* o *IMPOSIVERSO*)
| # | Nombre | @ | Por qué |
|---|---|---|---|
| 1 | **Animente** | `@animente` | Anima + mente: animación y psicología en una palabra |
| 2 | **Animalma** | `@animalma` | Ánima + alma: más emocional |
| 3 | **Psicorto** | `@psicorto` | Psicología + corto: dice exactamente lo que haces |
| 4 | **Mentalia** | `@mentalia` | Suena a lugar, como *Nefelibata* |

### B. Promesa emocional (como *Pequeñas Verdades* o *Por Dentro De Todo*)
| # | Nombre | @ | Por qué |
|---|---|---|---|
| 5 | **Pequeñas Batallas** | `@pequenasbatallas` | Lo que la gente vive y no cuenta: tu línea editorial |
| 6 | **Peso Invisible** | `@pesoinvisible` | La mochila de «ESTOY BIEN.» |
| 7 | **Lo Que Te Callas** | `@lotecallas` | «Cosas que la gente siente, pero no dice» |
| 8 | **Nadie Miraba** | `@nadiemiraba` | Los logros sin aplauso (idea «LO HICE.») |
| 9 | **Mente Quieta** | `@mentequieta` | Calma, para un público de psicología |
| 10 | **Luz Dentro** | `@luzdentro` | El brillo del acento como metáfora |

### C. Firma visual (como *MindFrame* o *Posit Pixel*)
| # | Nombre | @ | Por qué |
|---|---|---|---|
| 11 | **Punto Final** | `@puntofinal` | Todos tus títulos acaban en punto: la marca ya está en cada video |
| 12 | **Trazo Ámbar** | `@trazoambar` | Línea a mano más tu color de acento |
| 13 | **Una Luz Sola** | `@unaluzsola` | Fondo negro y un solo color que brilla |
| 14 | **Luz Pendiente** | `@luzpendiente` | La puerta de «CANCELADO.»: lo que aún puedes encender |
| 15 | **Trazo y Alma** | `@trazoyalma` | Dibujo hecho a mano con contenido emocional |
| 16 | **Mente de Trazo** | `@mentedetrazo` | Psicología dibujada |

### D. Progreso y contador (como *PomerShorts* o *Day One Films*)
| # | Nombre | @ | Por qué |
|---|---|---|---|
| 17 | **Otro Día** | `@otrodia` | La frase de «CANCELADO.» y de tu miniatura |
| 18 | **Ya Empecé** | `@yaempece` | El contrario de «mañana empiezo» |
| 19 | **Casi Empiezo** | `@casiempiezo` | Ironía: el que siempre está a punto |
| 20 | **Paso Pequeño** | `@pasopequeno` | El contador de días: progreso de a poco |

Otros libres de reserva: `@ahorasi`, `@pequenoshoy`, `@puntofinalanimado`.

### Mi top 3
1. **Punto Final** (`@puntofinal`).
   - Corto, en español y fácil de recordar.
   - Encaja con tu firma: todos los títulos ya acaban en punto, por ejemplo «CANCELADO.», «HOY NO.».
   - Sirve para cualquier tema que añadas, como psicología o cuerpo humano.
2. **Animente** (`@animente`): palabra inventada que nadie tiene y que dice «animación + mente».
3. **Pequeñas Batallas** (`@pequenasbatallas`): la promesa emocional, en la línea de *Pequeñas Verdades*, que funciona en España.

Antes de decidir, busca el nombre en YouTube, Instagram y TikTok. Tener el mismo @ en las tres plataformas vale mucho.
