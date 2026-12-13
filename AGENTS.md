# ctrnf-skins-builder

Workspace para **reemplazar el modelo de la skin por defecto de un piloto** de CTR Nitro-Fueled
(port de PC "OCTR", carpeta portable del usuario) por un modelo 3D que trae el usuario
(FBX / glTF / DAE / OBJ / XPS / escaneos). Los formatos del juego ya están resueltos en `tools/`;
no hay que volver a estudiarlos. Python 3 sin dependencias (`python -I`) + Blender 5.2 en segundo plano.

Es un repositorio público: cualquiera lo clona, abre en él su agente de programación (Claude Code, Codex, OpenCode, Antigravity...) y pide
"toma este modelo y mételo al juego reemplazando a <piloto>". Responde en el idioma del usuario.

## Qué va en este archivo

`AGENTS.md` es el manual para atender esas peticiones: **cómo se procede para X** (un tipo de
modelo, un piloto, un problema gráfico y su solución, un paso del flujo). Modifícalo solo para
añadir o corregir instrucciones de ese tipo, escritas en general y válidas para cualquier usuario.
Nunca apuntes aquí historial ni estado de una instalación concreta: qué mods tiene alguien, fechas,
qué se probó con tal personaje, rutas personales, nombres elegidos por un usuario. Tampoco guardes
memorias del agente sobre este proyecto: lo que valga para todos va aquí; lo demás, a ningún sitio.

## Primer paso de cada conversación

1. Si no existe `config.json`, pide al usuario la **carpeta portable del juego** (la que contiene
   `Crash™ Team Racing Nitro-Fueled.exe`, `mods/`, `python/` y `scripts/`). La carpeta del juego
   (`CUSA13795` con la 1.21, con `eboot.bin` y `archives/`) es la de `game_dir` en
   `<portable>/launcher.ini`; puede estar fuera de la portable. Copia `config.example.json` a
   `config.json` y rellena `portable`, `archives` (= `<juego>/archives`), `mods`, `blender`.
2. Lee `config.json` y úsalo en todos los comandos.

## Estructura

| Ruta | Qué es |
|---|---|
| `tools/character_mod.py` | CLI: `export`, `info`, `build` (ver su docstring). Tabla `CHARACTERS`. |
| `tools/blender_fit.py` | Script de Blender: ajusta el modelo al esqueleto del piloto, atlas de texturas, LODs reducidos, renders. Docstring = referencia de `fit.json`. |
| `tools/model.py` `igz.py` `texture.py` `gltf.py` `importer.py` `pak.py` | Formatos del juego (IGZ v10 PS4, BC1/BC3/BC5 con tiling PS4, PAK IGA v13). |
| `tools/lib/` | Copia de scripts del launcher OCTR que usan las herramientas (lector PAK, validador `mod.json`). |
| `tools/hka.py` | Animaciones Havok de los pilotos (`anims/Drivers/<X>.hka`): esqueleto, animaciones, pose de un fotograma. |
| `tools/ui_mod.py` | `names` (mod "Nombres de pilotos"), `portrait` (se añade a un mod ya hecho), `merge`, `split`, `repack`. Tabla `UI`. |
| `tools/check_launcher.py` | Simula la preparación de mods del launcher (sin abrir el juego). |
| `tools/blender/` | Inspección/revisión en Blender: `inspect.py`, `mats.py`, `seated.py`, `closeup2.py`, `xps_import.py`, `overlay.py` (modelo sobre el piloto en rayos X), `posed.py` (en la animación real del piloto, sobre el kart); `curl.py` cierra los dedos del modelo en su pose de reposo; `portrait.py` prepara el retrato del selector a partir de una imagen del usuario. |
| `tools/unzip.py` | Extrae zips de forma segura (rechaza rutas `..`). |
| `examples/*.json` | `fit.json` de referencia por tipo de modelo. Su `"model"` apunta a rutas viejas: cámbialo (las rutas relativas se leen desde la carpeta del `fit.json`). |
| `work/` | Trabajo por modelo: `work/<nombre>/src`, `fit.json`, salidas `.glb`/`.png`, renders; fuentes de mods en `work/mods/`. |

Comandos: `B` = ruta de Blender de `config.json`, `A` = `archives`, `M` = `mods`.

## Pilotos soportados (`CHARACTERS` en `character_mod.py`)

| Clave | Piloto | Slot de material | LODs | Notas |
|---|---|---|---|---|
| `crash` | Crash | `Cloth` | 0-4 | update.pak pisa LOD 1/3/4 |
| `coco` | Coco | `Coco` | 0-4 | pequeña: un humano realista queda diminuto y cabezón |
| `hunter` | Hunter (`DriverHunter`) | `Body` | 0-4 | PAKs anidados en update2.pak; piernas digitígradas (`Calf`→`Foot` va hacia atrás dentro de la rodilla, `Foot`→`Toe0` es el metatarso): un pie humano queda deformado y no llega al pedal. No sirve para humanos; cuello largo |
| `tawna` | Tawna | `Clothes` | 0-3 | PAKs anidados en update.pak; alta |
| `geary` | Geary | `Rubber` | 0,1,3,4 | robot con pose T; tiene mapa de brillo (`--flat=emission`) |
| `cortex` | Neo Cortex | `CortexDriver_Body` | 0-4 | cabeza enorme, piernas cortas, brazos largos; update.pak pisa LOD 3/4 |
| `pura` | Pura | `PuraDriver_Body` | 0-3 | **cuadrúpedo** (ver abajo); LOD 3 sin Body → `lod_slot` `PuraDriver_Fur_Lod2`; relieve: `--flat=height` |
| `stew` | Stew (`DriverSTW`) | `Clothes` | 0-4 | PAKs anidados en update2.pak; alto, piernas cortas, barriga, **cuello de 40 cm** (cabeza rígida en `Bone_Neck`). No sirve para humanos |
| `ami` | Ami | `Outfit` | 0-4 | PAKs anidados en update.pak; humana alta (1,8 m), proporciones normales; LOD 0 pequeño (14 016) |
| `megumi` | Megumi | `Outfit` | 0-4 | PAKs anidados en update.pak; humana 1,66 m, piernas de adulto, pies de puntillas; LOD 0 16 768. **Mejor opción para humanos de tamaño normal** |
| `isabella` | Isabella | `Outfit` | 0-4 | PAKs anidados en update.pak; humana muy alta (cabeza a ~2,06 m, pelo hasta 2,37), proporciones normales; LOD 4 pequeño (3156): pide `"lods"` con el último nivel bajo (~2350) |
| `pasadena` | Pasadena O'Possum (`DriverPOM`) | `UpperBody` | 0-4 | PAKs anidados en update2.pak; esqueleto casi igual que Megumi (1,69 m), LOD 0 18 550 |
| `brio` | Dr. Nitrus Brio (`DriverNBO`, materiales `DriverNBrio`) | `NBrio` | 0-4 | PAKs anidados en update2.pak; 2 m, cabeza enorme, cuello largo, brazos largos; dos entradas de nombre, `availableDrivers_29` y `_43` (la que muestra la selección); `names` cambia las dos |
| `velo` | Real Velo (`DriverRealVelo`, modelos `RealVelo`) | `Body` | 0,1,3,4 | PAKs anidados en update.pak; 1,09 m con pelo, cabeza enorme, torso corto y ancho, piernas y brazos cortos (cadera a 0,35 m): para personajes rechonchos o cabezones (dibujos tipo huevo/bola). Al volante sus manos llegan delante, al aro |
| `komodojoe` | Komodo Joe (`DriverKomodoJoe`, modelos `KomodoJoeDriver`) | `Skin` | 0,1,3,4 | encorvado, cuello largo, hocico largo, túnica con muchos huesos de tela, cola corta (`Bone_Tail`); piernas abiertas al volante |
| `pinstripe` | Pinstripe (`DriverPinstripe`) | `PinstripeDriver` | 0-4 | erguido, cadera a 1,06 m, cabeza a 1,94 m, orejas (`Bone_[LR]_Ear`), brazos estirados al volante; bípedo de dibujo con proporciones normales (buena opción para antropomorfos). Su LOD 3/4 solo tiene `PinstripeDriver` (no uses `_Clothes`) |

**Añadir otro piloto:** busca su nombre interno en `looseData/systemData_en.lng` (dentro de
`update2.pak`; p. ej. "Hunter" → `DriverHunter`), sus archivos `Driver<X>_Outfit_Default_skins.pak`,
`..._Cutscene_skins.pak` (LOD 0) y `..._materials.pak` (en `archives/` o anidados como
`archives/<nombre>.pak` dentro de `update.pak`/`update2.pak`; `pak.open_archive` los encuentra
igual). Lista sus `actors_stripped/*.igz` para ver el patrón de nombres de LOD, y usa
`character_mod.material_images()` sobre el `materialinstances/...igz` para elegir el slot (el
material del cuerpo; evita los metálicos/pelo/fur; elige uno que esté en **todos** los LODs: cuenta
los vértices por material de cada LOD con `Model(...).draw_calls`). Añade la entrada con `character(...)`
y su entrada en `UI` de `ui_mod.py` (debe tener los mismos pilotos que `CHARACTERS`): `name` = los
objetos `SystemData_availableDrivers_<N>` y `Skin_<X>_Default` cuyo `_displayName` es el del piloto
(léelos con `ui_mod.localized()` sobre `systemData_en.lng`), `portrait` = el `<x>` de
`octane_ui_hud_racerportrait_<x>` de su `Driver<X>.pak`, `icon` = el número de
`octane_ui_custo_ico_char_racer_NN` del material `Racer_<X>` (`material_images()` sobre
`RacerPortraits_materials.igz` de `juicedomain_hub.pak`).

## Flujo para un modelo nuevo

1. **Extraer**: `python -I tools/unzip.py <zip> work/<nombre>/src` (repite con zips internos).
   `.rar`: `7z x -o<dir> <archivo>` (7-Zip en scoop).
2. **Inspeccionar** el modelo: `"$B" -b --factory-startup --python tools/blender/inspect.py -- <modelo>`
   (objetos, armatures, huesos con posición, mallas, materiales). `tools/blender/mats.py`: colores
   base, imágenes y rangos UV por material. Averigua hacia dónde mira (nariz/pies) → `rotate_z`
   (el juego mira a +X; un modelo que mira a −Y lleva `90`).
3. **Referencia del piloto**: `python -I tools/character_mod.py export <piloto> "$A" work/<piloto>.glb`
   y mira sus huesos con `inspect.py` (todos usan `Bone_Pelvis`, `Bone_Spine1-4`, `Bone_Neck`,
   `Bone_neckB`, `Bone_Head`, `Bone_[LR]_{Clavicle,UpperArm,Forearm,Hand,Middle,Thigh,Calf,Foot,Toe0}`).
4. **Límites de memoria**: `python -I tools/character_mod.py info <piloto> "$A"` → pega la lista en
   `"lods"` del `fit.json` (con un 5 % de margen si el modelo es grande). Solo si no cabe.
5. **`fit.json`**: parte del ejemplo más parecido:
   - esqueleto propio normal (FBX/Valve/BotW): `gordon_on_isabella.json`, `link_on_tawna.json`;
   - piezas rígidas tipo N64: `mario_on_crash.json`;
   - escaneo sin esqueleto: `vaultboy_on_coco.json` (+ `vaultboy_joints_reference.json`);
   - esqueleto estilo Mixamo (`Hips`, `LeftArm`...), párpados cerrados: `sonic_on_cortex.json`;
   - bípedo sobre cuadrúpedo (Pura): `rigby_on_pura.json`;
   - modelo subdividido muy denso (cientos de miles de vértices), ojos de lente + disco de iris,
     guantes de dibujo animado, cola: `ratchet_on_pinstripe.json` + `ratchet_prep.py` (des-subdivide,
     arregla los ojos, rellena huecos del torso y nombra los huesos de la mano derecha como los de
     la izquierda) y luego `curl.py` (dedos cerrados); su `"model"` es la salida de `curl.py`;
   - escultura sin esqueleto con los brazos en relieve pegados al cuerpo (no hay piel debajo):
     `jake_on_velo.json` + `jake_velo_prep.py` (quita la capa negra de contorno, reduce, aplasta el
     relieve sobre una elipse ajustada a la sección del cuerpo en cada altura, borra las caras que
     quedan dobladas hacia dentro, añade brazos de tubo con puños y pesos por zonas). Brazos de
     tubo sobre un cuerpo más ancho que el del piloto: con `"offset"` hacia dentro en el brazo
     (`upperarm`) el tramo hasta el codo queda dentro del cuerpo y el antebrazo sale limpio hacia
     el volante; las caderas del modelo, dentro del cuerpo, para que la pierna se doble oculta.
     Exporta con `export_animations=False` y borra la animación del FBX, o su transformación vuelve;
   - piezas sueltas sin pesos (FBX de SFM con huesos como empties, personaje sin extremidades tipo
     Rayman): `rayman_on_brio.json` + `rayman_rig_pieces.py` (un hueso por pieza según su centro;
     manos y pies rígidos con `"align"`, cabeza rígida en `Bone_Neck`);
   - XNALara/XPS (`.mesh` + `.pose`, huesos tipo `arm left elbow`), con capa: `ezio_on_pasadena.json`.
     Convierte antes a glb con
     `"$B" -b --factory-startup --python tools/blender/xps_import.py -- <x.mesh> <out.glb> '<regex de grupos>'`
     (p. ej. `'^24_(\+|Body|Head)'`). Opciones: `'--cut=<prefijo de hueso>:<altura>'` corta en
     recto, `'--unweight=<prefijo>:<hueso>,<hueso>'` quita pesos. En rips XPS de Fortnite el grupo 27 son
     duplicados de reflejo y `-` piezas ocultas; el alfa de `_D.tga` es máscara (el importador lo quita).
     Fortnite: `"weld": 0.00001`. Tamaño = altura del piloto / altura del modelo, con grosor y piezas
     rígidas a la misma escala (proporciones normales). `.xps` binario (rips de Smash Ultimate,
     carpetas `c00`… = trajes; `c00` el original) se convierte igual; las mallas `-` son expresiones
     y alternativas: `'^\d+_[^-]'`. Ejemplo: `kazuya_on_ami.json` (+ `kazuya_split_face.py`, que da
     material propio a las tarjetas de la cara cuando lo comparten con el pelo, para `"base_colors"`).
     Si el hueso de la pelvis del modelo está muy por encima de las caderas y el del piloto no,
     mapea el torso a `["Bone_Spine2", "Bone_Neck"]` (la articulación del piloto a esa altura) o el
     torso se estira de más y la cadera se hunde.
   - Cordones/tiras del cinturón que cuelgan por delante: acórtalos con `"drop_groups"` (los huesos
     del tramo colgante, p. ej. `S_Belt[LR]3-5`) y deja el nudo en la pelvis. Con `"drape"` se
     doblan hacia arriba, y pegados al muslo giran con él y quedan de punta como antenas.
6. **Ajustar**: `"$B" -b --factory-startup --python tools/blender_fit.py -- work/<piloto>.glb work/<n>/fit.json work/<n>/<n>.glb work/<n>/renders`
   Mira los renders (`front/side/quarter_model.png` vs `_game.png`) abriéndolos como imagen,
   sentado en el kart con `tools/blender/seated.py -- <out_lod0.glb> <atlas.png> <out.png> side|quarter|back`
   (sin caras traseras, como el juego)
   y primeros planos con `tools/blender/closeup2.py -- <glb> <atlas.png> <out.png> <ortho> "(x,y,z)" TEXTURE`.
   Itera escalas/anclajes hasta que se vea bien. Manda los renders al usuario antes de construir.
7. **Construir**: `python -I tools/character_mod.py build <piloto> "$A" work/<n>/<n>.glb work/mods/<Nombre del mod> --texture=<Slot>=work/<n>/<n>.png --flat=normal --flat=composite [--flat=emission]`
   (usa solo los `<n>_lod<k>.glb` que existan; imprime vértices/bytes por LOD frente a los del juego
   y **se niega a escribir** si alguno pasa del original: falta un `_lod<k>.glb` porque `blender_fit`
   falló, o los `"lods"` son altos).
8. **Retrato** (solo si el usuario da una imagen): `python -I tools/ui_mod.py portrait <piloto> "$A" work/portraits/<n>.png work/mods/<Nombre del mod>`
   (PNG RGBA cuadrado, fondo transparente, **boca abajo**: así guarda el juego los retratos).
   Con una imagen cualquiera del usuario (cuerpo entero, fondo transparente, PNG/WebP), prepárala con
   `"$B" -b --factory-startup --python tools/blender/portrait.py -- <crop.json> <dir de salida>`
   (rutas absolutas; ver su docstring). `crop.json` lleva por personaje `"src"`, `"center"` y
   `"size"` (cuadrado alrededor de la cara, en píxeles de la imagen) y lo recorta a la **ventana del
   selector** (el recuadro claro con borde azul, medido en los 56 iconos del juego y en una captura):
   lados y base cortados en recto por su borde, como el cuerpo de los originales; por arriba solo
   sobresale la cabeza (libre por encima de `"free_above"`, 40 por defecto). **Sin contorno**: los
   originales no lo llevan. Reglas del encuadre:
   - La cabeza llena la ventana, entera, con poco aire; el cuerpo queda cortado por el borde.
   - El cuadrado no debe cortar la cabeza por arriba: si la imagen tiene pelo/gorro más arriba,
     amplía `"size"` o sube `"center"` (mide la fila superior opaca de la imagen en esas columnas).
   - Si por arriba se cortaría otra cosa (espada, brazos, puños, o la imagen acaba ahí):
     `"cut_top": true` la corta por el borde superior del marco (y≈19,5 del icono) y baja el
     recorte para que la cabeza quede debajo de esa línea.
   - Para situar la cara, mide en la imagen (p. ej. el recuadro de los píxeles blancos de los ojos),
     no a ojo: la imagen que ve el agente puede venir escalada.
   Revisa `sheet.jpg` (4 por fila, luego con la ventana dibujada) junto a dos originales
   (`custo_ico_char_racer_NN`, decodificado con `texture.Texture(...).read()` y girado) y, después de
   meterlo, una captura del selector del usuario. La casilla seleccionada sale ampliada: es el juego.
   `character_mod build` rehace la carpeta del mod y borra el retrato: vuelve a pasar `portrait`.
   **Nunca un retrato renderizado del modelo**: sin imagen del usuario, se queda el original.
   La selección de personaje usa `custo_ico_char_racer_NN` (material `Racer_<X>` de
   `RacerPortraits_materials.igz`, copiado en cada `juicedomain_*.pak`), no `racerportrait` (HUD).
9. **Nombre**: `python -I tools/ui_mod.py names "$A" "work/mods/Nombres de pilotos" crash=Mario hunter="Gordon Freeman" ...`
   con los pilotos cambiados. Escribe operaciones `localized_strings` (solo esos textos de
   `systemData_<idioma>.lng`, capacidad `localized-strings`): mods que renombran pilotos distintos
   se combinan en el launcher sin conflicto. Saca los nombres actuales del mod existente antes de
   rehacerlo (lee `CRacerBaseData::_displayName` de su `.lng` o sus `strings` en `mod.json`).
10. **Unir en un solo pack**: todos los mods van juntos en un pack (por defecto "Crossover Skin Pack"):
    `python -I tools/ui_mod.py merge "$M/Crossover Skin Pack" work/mods/<cada mod> ... "work/mods/Nombres de pilotos"`.
    No dejes mods sueltos en `mods/`. Si `mods/` ya tiene mods sueltos de este repo, pregunta antes de
    moverlos a `<portable>/mod-state/removed/`. Si el usuario pide un mod por personaje, sepáralo:
    `python -I tools/ui_mod.py split "$A" "$M/<Pack>" crash=work/mods/split/Mario ...`
    (todos los pilotos del pack; cada mod lleva su nombre), mueve el pack a `mod-state/removed/` y
    copia las carpetas a `mods/`. Un pack viejo cuyos nombres reemplazan el `.lng` entero
    (`archive_asset` de `systemData_*.lng`) necesita `names=<carpeta>` en `split` y deja los nombres
    aparte: rehaz antes los nombres con `names` y únelos al pack sin esas operaciones. Para rehacer un personaje de un pack sin sus
    fuentes de mod, `build` y luego `merge` con sus operaciones `!ui!` (retratos) del mod separado.
11. **Comprobar**: `python -I tools/check_launcher.py "<portable>"` → debe listar los mods y decir
    `OK`. Si dice "A mod session is already running", el juego está abierto (normal).
12. El usuario prueba en el juego (activar en *Mods* del launcher, reiniciar el juego) y manda capturas.

## Reglas y soluciones conocidas

- **Memoria por piloto**: cada piloto tiene un pool fijo. Pasarse = crash al previsualizarlo
  (log `last_run_*.log` de la portable: `OOM ... HERO-0-HeroData-Driver<X>`, código 3). Usa `"lods"`;
  `Model.replace` ya compacta la geometría original sobrante.
- **No reduzcas si no hace falta**: si el modelo cabe, no pongas `"lods"`; la reducción estropea
  el modelo y el completo en todos los LODs se ve mejor.
- **Límite del launcher**: el parche de cada `.pak` (suma de payloads del pack sobre ese archivo)
  debe ser < 64 MB ("Mod archive overlay exceeds engine limits"). `pak.rebuild` conserva
  comprimidas las entradas no tocadas; mods viejos se arreglan con `ui_mod.py repack`. Con el juego
  abierto `check_launcher` no corre: suma los payloads por archivo del `mod.json` (< 64 MiB). El
  retrato de HUD/minimapa de un piloto de actualización reescribe su `Driver<X>.pak` anidado entero
  (8-10 MB en `update.pak`); si el pack no cabe, deja solo el icono de selección (quita la
  operación `archives/Driver<X>.pak`).
- **Proporciones**: el cuerpo sigue las articulaciones del piloto (las animaciones mandan); la
  cabeza/manos/pies son rígidos con escala propia. Nada de cabezas enormes ni personajes diminutos,
  ni agrandar solo grosor/cabeza/manos: elige un piloto de estatura parecida (Coco/Crash pequeños,
  Tawna/Isabella altas, Megumi/Pasadena humanos normales).
- **Escaneos** (UV en cientos de islas): `"rebake": 2048` (UV nuevo + horneado con Cycles) antes de
  reducir, o salen grietas/rayas. `"cut_below"` quita peanas. Mano fundida al cuerpo → quítale los
  segmentos y pon sus huesos en `"bones"` al torso (va fija).
- **Rips de Fortnite**: `"weld": 0.00001` (vértices sueltos), `"flip_winding": true` (triángulos al
  revés: el juego descarta por giro y se ve transparente), `"by_position": ["dfrm_", "def_"]`
  (huesos auxiliares colgados de la columna), `"attach": {"pack": "spine_05"}` (mochila), y quita la
  lámina de la cara (`drop_objects`), cara pintada con `"decals"`.
- **Texturas**: filas de arriba primero (ctrnf-modkit las invierte: está mal). Mapas normales BC5.
  El color del slot se reemplaza con el atlas; `--flat=*` evita que se vea el relieve/brillo del
  piloto original. `--flat=composite` usa la media del original: en Geary es metal (`0,131,112`,
  G brillo, B metal) y el modelo sale metálico; para piel/tela usa `--composite=0,60,0` (mate).
- **Material sin imagen enlazada** (rips con las texturas aparte): `"images": {"material": "png"}`.
- **Sin transparencias en el juego**: el material del piloto es opaco. Capas con alfa encima de
  otra malla (sombreado de ojos, pestañas, "shadding") salen como bandas oscuras que tapan los ojos:
  `drop_objects`. Cejas en tarjetas: `"base_colors"` con el color de la piel **de debajo** (muestrea
  la textura bajo la tarjeta: si ya trae cejas pintadas, es oscuro), y si la tarjeta es mucho más
  grande que la ceja, borra sus caras casi transparentes antes de ajustar (`kazuya_split_face.py`). Pelo en varias capas casi pegadas (casquete + puntas +
  mechones) hace z-fighting: deja las capas que cubren la cabeza sin solaparse (míralas una a una).
  Revisa siempre la cara con `closeup2.py` + atlas, que se ve como en el juego, también en los
  `_lod1.glb`: la selección de personaje usa LODs reducidos y ahí el pelo puede salir con otra
  textura o con huecos.
- **Cuello corto en el piloto** (Ami: `Neck`→`Head` 10 cm; Tekken: 16 cm): estirar el cuello lo
  comprime y la cabeza se hunde entre los hombros (se ve encorvado). Cuello y cabeza rígidos con el
  mismo anclaje: `"from": ["<cuello inferior>"], "to": ["Bone_Neck"]` en ambos segmentos.
- **Ojos de lente** (globo con material semitransparente, p. ej. alfa del material 0.4, y un disco
  de iris encima o dentro): en el juego todo es opaco y el ojo sale blanco. Ver `ratchet_prep.py`:
  material del ojo opaco con una sola imagen, todas sus caras mirando hacia fuera desde el centro
  de su globo (el juego no dibuja las caras giradas y en Blender no se nota), el disco un 3 % por
  fuera de la superficie del globo medida por rayos desde el centro (coincidentes = z-fighting y
  gana el blanco), el disco subdividido hasta superar 50 triángulos (los LODs reducidos solo toman
  el color de islas UV de 50 triángulos o más: un iris más pequeño coge el blanco del globo) y los
  ojos en un hueso propio protegido con `"lod_keep"`. Comprueba el color que cae en las caras más
  adelantadas del ojo en cada `_lod<k>.glb` muestreando el atlas, no a ojo.
- **Ojos cerrados** (párpados pesados a huesos `Eyelid*`): `"drop_groups": ["Eyelid"]` quita esas
  caras y deja ver el globo ocular. Pupila transparente (alfa) → el atlas la pinta sobre el color
  base del material: `"base_colors"` con negro. Los renders `*_model.png` usan los materiales
  originales; para ver el atlas usa `closeup2.py` (con rutas absolutas).
- **Capas** (también colas de fajín y tela que cuelga de la espalda): no se cortan; van como parte
  de la espalda, como la capa de plástico de un muñeco. `"drape": {"bones": ["cape", "belt"]}`
  (prefijos de sus huesos): arriba sigue la columna, bajo la cadera pasa suave al muslo de su lado
  (`"hip"`) y en la rodilla a la pantorrilla (`"knee"`), solo por altura, así que sentado queda bajo
  las piernas sin romperse ni arrugarse; los pesos que el rip pone al brazo en el borde se ignoran
  (`"seam"`: desde esa parte de peso a la capa, 0.05, el vértice es todo capa). Si atraviesa el
  respaldo al respirar (el piloto se echa atrás), `"inset": 0.05` la acerca a la espalda baja sin
  meterla en el cuerpo. La tela `"drape"` no se reduce en los LODs (el forro asomaría por fuera).
  Revisa con `seated.py` `side`/`back`. Cortar con `--cut` a la altura del cinturón solo si el
  usuario lo pide.
- **Capas de tela dobles** fuera de `"drape"` (exterior + forro de otro color): al reducir se
  cruzan y asoma el forro; pinta el forro del color de fuera en una copia de las fuentes.
- **Huesos de ropa sin asignar** (cuellos, solapas, piezas colgadas del pecho): heredan la
  asignación de `"bones"` de su antepasado más cercano (`weight_target` en `blender_fit`). Si algo
  se estira hasta el asiento al sentarse, busca vértices con peso a un hueso lejano.
- **Pies**: los pilotos que pisan de puntillas (Ami, Megumi) necesitan `"align"` del pie a
  `Foot→Toe0`; un pie plano no llega al pedal.
- **Huesos auxiliares de muñeca** (Smash: `H_Wrist[LR]`, hijo del antebrazo) que llevan los pesos
  de la mano: dales un segmento igual al de la mano (rígido, mismo anclaje y `"align"`), o la mano
  se estira con el antebrazo, no gira con la muñeca y los brazos forman una C. Busca qué huesos
  pesan la mano (cuenta vértices por hueso) antes de fiarte del nombre `Hand`. Alinea la mano con
  el dedo corazón, no con huesos de "agarre" (`Have`), que apuntan hacia abajo. Los dedos del
  modelo, a los dedos del piloto (`Bone_[LR]_{Index,Middle,Pinky,Thumb}{,B,C}`, anular → `Middle`)
  para que se cierren sobre el volante (rígidos con la mano quedan planos y se ve forzado): con un
  **segmento por falange** (`[x1,x2]`→`[Dedo,DedoB]`, `[x2,x3]`→`[DedoB,DedoC]`, punta rígida en
  `DedoC`), no solo en `"bones"`: con los nudillos en otro sitio, al cerrarse se estiran como garras.
  El anular (los pilotos no tienen) con los segmentos del corazón y `"offset"` de medio dedo hacia
  el meñique (`(Pinky − Middle) / 2` en el reposo del piloto). Mano mucho más larga que la del
  piloto (guantes de dibujo animado): ancla la palma rígida en los nudillos (`"from":
  ["<Mano>Middle1"]`, `"to": ["Bone_X_Middle"]`, con `"align"` y `"roll"`), no en la muñeca, o los
  dedos empiezan dentro de la palma (ver `sonic_on_cortex.json`). Sin esto las palmas quedan
  abiertas sobre el volante.
- **Pose al volante**: cada piloto tiene su animación y no se cambia. Ami/Megumi llevan los codos
  pegados al cuerpo (brazos en L); Isabella estira los brazos hacia el volante. Con modelos muy
  musculosos la L se nota más: avísalo al elegir piloto.
- **Manos al volante**: si la mano del modelo es más corta que la del piloto, estira el antebrazo
  hasta `Bone_[LR]_Middle` y ancla ahí la mano (`"to": ["Bone_L_Middle"]`), como en `jake_on_velo.json`.
- **LODs reducidos** (`blender_fit` `reduced`): cada cara toma de nuevo sus UV del original y
  `weld_uvs` une en cada vértice las que casi coinciden, así que lo exportado queda cerca del
  objetivo (~5-10 % por encima por las costuras): empieza con ~0.9 de las cifras de `info` y ajusta
  el nivel que pase. Mira la salida de `build`: **ninguno por encima del juego**. Si un LOD sale
  mucho más facetado de lo que permiten sus vértices, cuenta en el `.glb` posiciones distintas frente
  a vértices exportados: más de ~1,2 vértices por posición es desperdicio (UV partidas), no límite.
- **Modelo muy denso** (subdividido, >100 000 vértices): colapsarlo hasta el límite del piloto abre
  agujeros (brazos y hombros desaparecen). Antes de ajustar, des-subdivide en Blender (modificador
  Decimate `UNSUBDIV`, 2-3 iteraciones) y exporta a `.glb` con `export_animations=False`.
- **Entrada `.glb`** (o cualquier malla partida en las costuras UV): `"weld": 0.00001`. Sin él la
  reducción mueve por separado los dos lados de cada costura y se abren grietas por las que se ve
  el fondo (parecen caras invisibles). Para distinguirlo de caras giradas: cuenta bordes abiertos
  por hueso en el `_lod<k>.glb` frente al modelo completo, y caras cuyo giro contradice sus normales.
- **Guantes de dibujo animado** (dedos mucho más separados que los del piloto): un segmento por
  falange aprieta los dedos sobre los nudillos estrechos del piloto y quedan revueltos. Ciérralos
  antes con `curl.py` (30° por articulación, pulgar 40°, empezando en el nudillo, no en el
  metacarpiano) y ponlos rígidos con la palma (`"bones"` de cada falange a `Bone_X_Hand`).
  `curl.py` acepta `{S}` en cualquier parte del nombre (`MiddleFinger_{S}_2`); si los huesos de un
  lado tienen otros nombres (`Bone.047`), renómbralos antes (`ratchet_prep.py`).
- **Colas largas**: atraviesan el kart por detrás; quítalas con `"drop_groups"` (prefijo de sus
  huesos) salvo que el usuario la quiera.
- **Botas planas** sobre un pie inclinado del piloto: `"align"` de la bota (tobillo→punta del
  modelo) a `Bone_X_Foot`→`Bone_X_toe`; si la punta atraviesa el pedal, `"turn": [0, 1, 0, -8]`. Cara hecha de varias mallas (cara, boca, tarjetas de cejas): al
  reducir se separan y abren agujeros; `"lod_keep": ["Bone_Head", "Bone_Neck"]` la protege y la
  reducción se hace en el cuerpo.
- **Pura es cuadrúpeda**: patas delanteras `Bone_[LR]_Thigh/Calf/Foot` (→ brazos del modelo,
  mano en `Foot` alineada a `Toe0`), traseras `Bone_[LR]_Thigh2/Calf2/Foot2` (→ piernas), columna
  horizontal `Bone_Pelvis` (atrás) → `Bone_Neck` (delante) (→ torso). Los renders estándar la
  cortan: mírala con `closeup2.py` ortho 2.8 en `(-0.4,0,0.5)`. Patas gruesas: `"radial"` por segmento.
  En el kart se sienta con la columna **vertical** y la cabeza de reposo mira abajo: una pieza
  rígida con solo `rotate_z` sale mirando al cielo. Alinea cabeza y cola (`"align"`) con la
  columna/cola de Pura, ancla la cabeza en `Bone_Neck` y adelanta el torso con `"offset": [0,0,-0.12]`
  (abajo en reposo = delante en el kart). Para previsualizar sentado: gira el reposo −80° en Y.
  Manos al volante: mano anclada en `Foot` y grande (3.6) con `"align"` a `Foot→Toe0` y
  `"roll_from": [index_01, pinky_01]` → `"roll": [Bone_X_04_FrontToe, Bone_X_FrontToe]` (sin roll
  la palma queda de canto); dedos (`index/middle/pinky_0[123]`) en `"bones"` a `Bone_X_Toe0`. Pura
  no cierra los dedos (no tiene): ciérralos antes de ajustar con
  `"$B" -b --factory-startup --python tools/blender/curl.py -- <modelo> work/<n>/<n>_curled.glb 30 index_01_{s} middle_01_{s} pinky_01_{s} --thumb=thumb_01_{s}:40`
  (el pulgar rodea el aro por dentro) y usa ese glb como `"model"`. Adelanta la mano ~10 cm por la
  línea del antebrazo (`"offset"` `[0.032, ±0.078, -0.062]`, `+` izquierda).
  Brazos y piernas: Pura dobla la muñeca y deja las patas traseras en el borde del asiento, así
  que con segmentos normales el brazo hace zigzag y las piernas salen de fuera del cuerpo. Colócalos
  en la pose real del kart con `"pose": {"character": "pura"}` y segmentos `"posed": true` (ver
  docstring de `blender_fit`, y `rigby_on_pura.json`): brazo del hombro `(-0.029, ±0.165, 0.79)` a
  la mano (`"@hand_l"`, codo a 0.45 del camino) en `Bone_X_Thigh`/`Bone_X_Calf`; pierna de la
  cadera del modelo (`(-0.016, ±0.105, 0.363)`, bajo la barriga) a la rodilla `(0.09, ±0.18, 0.43)` y
  al talón `(0.188, ±0.24, 0.275)`, todo en `Bone_Pelvis` (`"bones"` de `thigh_X` a `Bone_Pelvis`),
  pie rígido 2.1 casi vertical (`(+0.0618, 0, +0.1)`; echado atrás se ve doblado). En la selección de
  personaje el pedal queda ~10,5 cm más cerca y 6 cm más alto del piloto que en `KartCrash_Lod1` exportado: con el
  talón en la base del pedal del glb, el pie atraviesa la placa en el juego. Con `"posed"` el grosor `"radial"`
  va ×0.7 (2.25): la raíz de la animación de Pura escala 0.7. Míralo siempre en el kart:
  `"$B" -b --factory-startup --python tools/blender/posed.py -- "$A" pura race_driver_idle 0 <out.png> quarter "<glb>=<atlas.png>" --kart=<kart.glb>`
  (kart: `actors/Karts/KartCrash/KartCrash_Lod1.igz` de `kartcrash.pak` exportado con `gltf.export(Model(blob))`).
  Grosor del torso: `"radial"` 2.4 con cabeza 2.2. Para comparar con Pura en pose de kart:
  `tools/blender/overlay.py -- work/pura.glb <out.glb> <out.png> side|front "1.6" "(-0.45,0,-0.05)" -80`
  (piloto en rojo, modelo en azul, en rayos X; ortho 0.45 en `(0.17,0.55,0.3)` y giro 0 para la mano).
- **Mods**: paquetes OCTR (`mod.json` con operaciones `archive_asset`). Nunca `update3.pak` sueltos
  (solo uno puede estar activo). Dos mods del mismo piloto chocan.
- **No borres** cosas del usuario sin pedírselo; mueve a `<portable>/mod-state/removed/`.
