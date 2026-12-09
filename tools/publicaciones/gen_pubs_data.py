#!/usr/bin/env python3
"""Genera publicaciones/index.html para el sitio LICDIA UNLu."""

import html
import pathlib
import re

REPO = pathlib.Path("/home/dp-note/code/teacher/diplomatura/site/webLaboratorio")

# Líneas de I+D del laboratorio, en el orden de las tarjetas de la portada (index.html, #lineas).
# Cada publicación lleva en `lineas` una o más de estas claves (o ninguna). El filtro de la página
# y la cuenta de cada tarjeta de la portada salen de acá.
LINEAS = {
    "blockchain": "Blockchain y credenciales",
    "dialogo": "Diálogo y RAG",
    "gobernanza": "Gobernanza y transformación digital",
    "hpc": "HPC y seguridad para IA",
    "educacion": "IA en educación",
    "imagenes": "Imágenes y datos geoespaciales",
    "lenguaje": "Modelos de lenguaje abiertos",
}

# Cada publicación lleva en `proyectos` los slugs de los proyectos del laboratorio a los que pertenece (puede ser
# más de uno, o ninguno). Los slugs y las páginas de cada proyecto están en tools/proyectos/.

# Un registro por trabajo. Cada uno tiene su página en /publicaciones/<anio>-<slug>/ (la genera paginas.py) con las
# meta tags para Google Scholar. La plantilla comentada de un registro está en README.md.
#   slug       parte fija de la URL; NO cambiarla una vez publicada
#   tipo       congreso | revista | poster | libro
#   autores    lista ordenada de (apellido, nombre), con la grafía del trabajo (la del PDF, si se publica acá)
#   venue      la sede tal como se muestra y se cita en el sitio
#   evento / revista / libro, lugar, volumen, numero, paginas, isbn, issn, editorial, doi: datos para las meta tags
#   fecha_pub  "AAAA/MM/DD" si se conoce la fecha de publicación; si no se pone, va el año
#   pdf        nombre del archivo, guardado en publicaciones/<anio>-<slug>/
#   resumen    el resumen de los autores, copiado del trabajo o de su repositorio
#   scholar    False si no es un trabajo escrito (una charla, por ejemplo): la página sale sin meta tags citation_
#   pdf_rotulo texto del botón del PDF cuando no es el texto completo ni un póster (una presentación, por ejemplo)
PUBS = [
    dict(
        slug="peft-vs-galore",
        anio=2026,
        fecha="Diciembre 2026",
        fecha_pub="2026/12/02",
        tipo="congreso",
        titulo="Parameter Efficiency or Efficient Full Fine-Tuning? PEFT vs. GaLore",
        autores=[("Camilo", "Malek"), ("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],
        venue="Second South American NLP School. JAIIO, Jornadas Argentinas de Informática, vol. 12, núm. 5, pp. 1-16. ISSN 2451-7496",
        evento="Second South American NLP School",
        revista="JAIIO, Jornadas Argentinas de Informática",
        volumen="12",
        numero="5",
        paginas="1-16",
        issn="2451-7496",
        lineas=['lenguaje', 'hpc'],
        proyectos=['ipac-clementina'],
        resumen=(
            "Adapting large language models to specialized corpora requires balancing predictive quality, "
            "accelerator memory, and training time. We study this trade-off for LLaMA 3.1 8B Instruct on "
            "instruction-based generative classification of 19,974 records from the Computer Science domain "
            "of the imbalanced SEDICI institutional repository. Building on a preceding controlled PEFT "
            "ablation, we compare eight operating points: full fine-tuning (FFT), four fixed PEFT "
            "configurations, exact-SVD GaLore, and two randomized-SVD GaLore variants. All configurations "
            "share the same data partitions, prompt, five-epoch budget, and three independent seeds. PEFT "
            "methods achieve competitive predictive performance relative to FFT. LoRA with rank r = 128 "
            "reaches a Macro F1 of 0.6477 ± 0.0073 in 6.17 ± 0.07 hours. DoRA with rank r = 32 and the "
            "complete target-module scope obtains the highest Macro F1 (0.6570 ± 0.0053), exceeding FFT "
            "(0.6418 ± 0.0097) while training only 1.05% of the model parameters. QLoRA and QDoRA reduce peak "
            "memory to 14.14 GB. For exact-SVD GaLore, the lack of a native XPU implementation forces a "
            "transparent fallback to the node CPU, consuming 78.6% of total training time. The randomized "
            "variant executes the approximation through lower-complexity dense matrix multiplications and "
            "reduces cumulative decomposition time from 1220.4 to 4.7 minutes. These results distinguish "
            "parameter efficiency, memory efficiency, and wall-clock efficiency as separate operating "
            "objectives."
        ),
    ),
    dict(
        slug="contabilidad-digital-ciice",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="congreso",
        estado="Comunicación presentada, modalidad online",
        titulo="Contabilidad Digital: propuesta y validación de un modelo metodológico para integrar automatización, analítica de datos e inteligencia artificial en PyMEs",
        autores=[("Meretta", "Franco"), ("Fernández", "Juan Manuel")],
        venue="VI Congreso Internacional de Investigación en Contabilidad y Empresa (CIICE 2026), Barcelona, España, 2 al 4 de noviembre",
        evento="VI Congreso Internacional de Investigación en Contabilidad y Empresa (CIICE 2026)",
        lugar="Barcelona, España",
        pdf="contabilidad-digital-ciice2026.pdf",
        lineas=['gobernanza'],
        resumen=(
            "La transformación digital contable suele reducirse a incorporar tecnologías sin un marco metodológico que "
            "oriente su integración. Este trabajo propone y valida un modelo de Contabilidad Digital estructurado en cuatro "
            "etapas: priorización del proceso, diagnóstico del proceso actual (As-Is), rediseño del proceso mejorado "
            "(To-Be) y soporte tecnológico. Mediante un estudio de caso en catorce PyMEs de la provincia de Buenos Aires, "
            "Argentina, el modelo se valida en la conciliación de comprobantes de compras, integrando automatización, "
            "analítica de datos e inteligencia artificial. Los resultados evidencian que la tecnología genera valor cuando "
            "responde a procesos previamente analizados y rediseñados."
        ),
    ),
    dict(
        slug="peft-vs-fft-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="PEFT vs. FFT: ¿entrenar menos parámetros es entrenar más rápido?",
        autores=[("Camilo", "Malek"), ("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="peft-vs-fft.pdf",
        lineas=['lenguaje', 'hpc'],
        proyectos=['ipac-clementina'],
        resumen=(
            "El costo de adaptar Grandes Modelos de Lenguaje (LLM) a dominios específicos impulsó estrategias de ajuste "
            "fino eficiente en parámetros (PEFT) como alternativa al ajuste fino completo (FFT). Este trabajo, basado en un "
            "artículo enviado a JCS&T, evalúa LoRA, DoRA, QLoRA y QDoRA frente al FFT sobre 19.974 registros del dominio de "
            "Cs. de la Computación del repositorio institucional SEDICI, con LLaMA 3.1 8B Instruct como base. La tarea es "
            "la clasificación del tipo de recurso documental, formulada como generación condicional de texto, variando el "
            "rango de los adaptadores y las capas intervenidas. Los experimentos se ejecutaron en la supercomputadora "
            "Clementina XXI. Los resultados demuestran que DoRA con rango 32 alcanza el F1-Macro más alto (0,657), "
            "superando al FFT (0,642) con solo el 1,05 % de parámetros entrenables. Asimismo, la cuantización a 4 bits "
            "reduce la memoria máxima utilizada a 14,1 GB. No obstante, se observa una desconexión entre la fracción de "
            "parámetros entrenables y la velocidad: DoRA requiere 16,6 h, más del doble que el FFT. Para mitigarlo, se "
            "incorpora como novedad en este trabajo, el paralelismo de datos distribuido (DDP), que replica el modelo en "
            "varias GPU y promedia sus gradientes. Con 4 GPU en un nodo y 8 en dos nodos, el entrenamiento resulta hasta 7 "
            "veces más rápido; sin embargo, el incremento del lote global reduce el F1-Macro, lo que motiva la búsqueda de "
            "estrategias para preservarlo. En conjunto, se confirma que entrenar menos parámetros no garantiza entrenar más "
            "rápido."
        ),
    ),
    dict(
        slug="credenciales-soulbound-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Certificación de logros académicos con blockchain: diseño y evaluación de un prototipo basado en tokens soulbound",
        autores=[("Duville", "Leonardo"), ("Petrocelli", "David")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="credenciales-soulbound.pdf",
        lineas=['blockchain'],
        resumen=(
            "La certificación de logros académicos en Argentina se apoya en un circuito de firma digital (SIU-Guaraní, "
            "SICER) que depende de la continuidad institucional del emisor y no da al estudiante control portable sobre sus "
            "credenciales. Según el árbol de decisión de Wüst y Gervais, blockchain se justifica aquí solo por dos "
            "argumentos: verificabilidad independiente de la disponibilidad del emisor y supervivencia de la credencial "
            "ante el cierre institucional. Esta tesina de grado en curso diseña y evalúa un prototipo de credenciales no "
            "transferibles y revocables mediante tokens soulbound (ERC-5484), con aceptación explícita del estudiante, "
            "revocación institucional, registro on-chain de emisores autorizados y reemisión ante la pérdida de clave "
            "privada, desplegado sobre la testnet Sepolia, sin datos personales en la cadena; el marco legal (leyes 25.326 "
            "y 25.506) requiere además acoplarlo a firma digital certificada para acreditar autoría. La evaluación tiene "
            "dos niveles: esos dos argumentos se contrastan analíticamente con el modelo de amenazas del circuito PKI "
            "vigente. La viabilidad técnica se mide en una prueba piloto con estudiantes ingresantes y avanzados que "
            "recorren el flujo de emisión, aceptación y validación externa, registrando tiempo de emisión, tiempo de "
            "validación, costo de gas por credencial proyectado a Ethereum y redes L2, y porcentaje de adopción del flujo "
            "completo. El baseline sin blockchain surge de tiempos documentados y de entrevistas con personal de Secretaría "
            "Académica, y una encuesta post-piloto releva barreras de adopción. El resultado se considera válido aunque la "
            "mejora frente a PKI resulte acotada o nula."
        ),
    ),
    dict(
        slug="rag-sudocu-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Consulta conversacional de normativa universitaria sobre SUDOCU: un sistema RAG para las universidades nacionales",
        autores=[("Fernández", "Juan Manuel"), ("Tamasi", "Francisco"), ("Marchetti", "Sebastián"), ("Oloriz", "Mario"), ("Errecalde", "Marcelo")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="rag-sudocu.pdf",
        lineas=['dialogo', 'gobernanza'],
        proyectos=['llm-nube'],
        resumen=(
            "Los portales de normativa universitaria suelen ofrecer búsqueda por atributos del acto, como el tipo, número u "
            "órgano emisor, que resultan familiares para el personal administrativo pero no para quien, ajeno a la gestión "
            "universitaria, busca información sobre una situación concreta. El Sistema Único Documental (SUDOCU), creado "
            "por la UNGS, adoptado por el SIU y utilizado por 37 instituciones, ofrece una base común: un módulo de "
            "publicación con interfaz de acceso uniforme. En este trabajo, que revisa y actualiza un artículo presentado en "
            "CACIC 2026, se presenta un sistema de consulta conversacional de normativa desarrollado en el LICDIA, que "
            "emplea generación aumentada por recuperación (RAG), responde en lenguaje natural y respalda cada afirmación "
            "con el fragmento citado y el enlace al documento oficial. El sistema opera sobre todos los actos publicados "
            "por la UNLu (21.344 documentos), segmentados por unidad normativa; combina recuperación semántica y léxica "
            "para preservar los identificadores normativos y mantiene un estado de diálogo visible y editable que resuelve "
            "repreguntas elípticas. En la evaluación, las consultas por identificador se resuelven íntegramente, la "
            "cobertura en repreguntas elípticas asciende de 0,12 a 0,93 y el 97 % de los actos citados tiene "
            "correspondencia con lo recuperado. La validación humana complementa estas métricas: cinco evaluadores "
            "calificaron utilidad, fidelidad, completitud y claridad por encima de 4,5 sobre 5. Diseñado para ser portable, "
            "el sistema está implementado en la UNLu, se replicó en la UNSL solo mediante configuración, y puede "
            "desplegarse en cualquier institución con un portal SUDOCU."
        ),
    ),
    dict(
        slug="embeddings-turnos-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Embeddings dinámicos de turnos para memoria conversacional en diálogo orientado a tareas",
        autores=[("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo"), ("Burdisso", "Sergio")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="embeddings-turnos.pdf",
        lineas=['dialogo'],
        proyectos=['agentes-neurosimbolicos'],
        resumen=(
            "En el diálogo orientado a tareas, cada turno se representa predominantemente mediante un vector denso "
            "(embedding) que orienta las decisiones del agente. Su significado depende de la historia acumulada, pero el "
            "vector suele calcularse de forma aislada. Estas representaciones pueden servir también como consultas a una "
            "memoria de situaciones de otras conversaciones, cuya utilidad exige que situaciones funcionalmente análogas "
            "queden próximas. En este trabajo, que revisa y actualiza un artículo presentado en CACIC 2026, se estudia "
            "cuánta historia debe incorporar la representación de un turno. Se comparan embeddings estáticos, un estado "
            "acumulativo normalizado y una media móvil exponencial (EMA) calibrada, sobre dos codificadores de propósito "
            "general y uno específico de diálogo (Dialog2Flow), en una colección de un millón de turnos con búsqueda "
            "aproximada de vecinos. Un modelo de lenguaje juzga la utilidad de los vecinos recuperados, siempre de otras "
            "conversaciones (MSS@10, de 1 a 5). Sobre Dialog2Flow, el estado acumulativo eleva la puntuación de 3,29 a 3,66 "
            "y mejora entre el 65 y el 68 % de las consultas; la EMA (α = 0,6) agrega una mejora menor pero significativa, "
            "también en consultas no usadas para calibrarla. Sobre los codificadores generales, la acumulación no aporta "
            "mejoras. El valor de recordar depende así de la geometría del espacio de base y no de la acumulación en sí: "
            "codificar la historia en la representación del turno es una vía eficaz hacia la memoria conversacional cuando "
            "ese espacio ya organiza los turnos según su función comunicativa."
        ),
    ),
    dict(
        slug="lidia-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="LidIA: retroalimentación formativa asistida por inteligencia artificial con revisión docente",
        autores=[("Fernández", "J. M."), ("Petrocelli", "D."), ("Tamasi", "F."), ("Marchetti", "S."), ("Ormella", "D."), ("Dellepiane", "P."), ("Ficcardi", "M.")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="lidia.pdf",
        lineas=['educacion'],
        proyectos=['llm-nube'],
        resumen=(
            "La literatura sobre evaluación formativa sostiene que la retroalimentación favorece el aprendizaje cuando es "
            "oportuna, se apoya en criterios explícitos y habilita una nueva oportunidad de producción: una devolución "
            "posterior al cierre de la instancia informa sobre el resultado, pero no reduce la distancia entre el desempeño "
            "alcanzado y el esperado. El costo de sostener esas condiciones crece con la cantidad de estudiantes, con la "
            "apertura de la consigna, dado que un trabajo abierto exige argumentar criterio por criterio, y con el número "
            "de entregas que se devuelva a cada uno; lo primero que se resigna es la iteración, y la devolución se reduce a "
            "una calificación final. Se presenta LidIA, un sistema web desarrollado en el LICDIA con la participación del "
            "SIED de la UNLu, que redacta una propuesta de devolución para cada entrega. Admite trabajos abiertos con "
            "entregas sucesivas y repreguntas, exámenes escritos y cuestionarios de opción múltiple; los escritos pueden "
            "desarrollarse en la plataforma o rendirse en papel y subirse por fotografía. Se integra al campus virtual "
            "mediante LTI 1.3. El modelo no aporta criterios propios: evalúa según la rúbrica del equipo docente y el "
            "programa del curso, asignando a cada criterio uno de cuatro estados, de los que la calificación se deriva por "
            "código. En las instancias sujetas a calificación, ninguna devolución llega al estudiante sin revisión docente: "
            "el juicio evaluativo permanece en el equipo docente, que edita la propuesta antes de publicarla. El sistema "
            "registra cuánto la reescribe, magnitud prevista como medida de utilidad."
        ),
    ),
    dict(
        slug="restauracion-fachadas-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Restauración de fachadas patrimoniales mediante modelos generativos de difusión y transformers multimodales",
        autores=[("Marina", "Leandro"), ("Camilo", "Malek"), ("Fernández", "Juan Manuel")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="restauracion-fachadas.pdf",
        lineas=['imagenes', 'gobernanza'],
        resumen=(
            "Las fotografías escaneadas que integran el sistema de relevamiento del patrimonio edilicio desarrollado por el "
            "LICDIA para el Municipio de Luján presentan deterioros acumulados: baja resolución, pixelado, desbalance de "
            "brillo y contraste, manchas, sombras, rayones y artefactos de digitalización. Los modelos fundacionales de "
            "imágenes, entrenados sobre cientos de millones de escenas, aportan un conocimiento previo del mundo visual "
            "capaz de suplir la información perdida. Sin embargo, este mismo conocimiento representa un riesgo: un modelo "
            "que puede completar una cornisa también puede inventarla, y en un registro patrimonial un detalle plausible "
            "pero falso constituye un error documental. Este trabajo, en el marco de una tesis de Licenciatura en Sistemas "
            "de Información, diseña un pipeline reproducible de restauración y compara tres enfoques: Pix2Pix, red "
            "generativa adversaria condicional (generador U-Net y discriminador PatchGAN) entrenada desde cero como línea "
            "base; SDXL, modelo de difusión latente con backbone U-Net; y SD3, que reemplaza la U-Net por un Transformer "
            "multimodal (MMDiT) entrenado con flujo rectificado. Como las fotografías reales carecen de una versión limpia "
            "de referencia, el ajuste y la evaluación cuantitativa se apoyan en pares (degradada, original) obtenidos "
            "mediante degradaciones controladas sobre imágenes arquitectónicas y urbanas (Places365, CMP Facade, Urban100). "
            "Los modelos se comparan por fidelidad a la referencia (PSNR, SSIM), calidad perceptual (LPIPS, FID) y costo "
            "computacional, y luego se aplican a un caso de estudio con fotografías reales de ese sistema. Se presentan el "
            "diseño experimental y el estado de avance."
        ),
    ),
    dict(
        slug="contabilidad-pymes-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Contabilidad digital en PyMEs: un modelo metodológico para incorporar automatización e inteligencia artificial a los procesos contables",
        autores=[("Meretta", "Franco"), ("Fernández", "Juan Manuel")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="contabilidad-pymes.pdf",
        lineas=['gobernanza'],
        resumen=(
            "La digitalización contable en las PyMEs suele plantearse como un problema de adopción: qué herramienta "
            "implementar. Este trabajo invierte esa pregunta y sostiene que la tecnología debe incorporarse como "
            "consecuencia del análisis de los procesos, y no como punto de partida. A partir de encuestas y entrevistas en "
            "catorce PyMEs de San Andrés de Giles (Buenos Aires), se diagnosticó un escenario de procesos poco "
            "formalizados, información fragmentada y marcada dependencia del conocimiento tácito. Sobre esa base se diseñó "
            "un modelo de Contabilidad Digital organizado en cuatro etapas: priorización del proceso según su complejidad y "
            "beneficio, análisis de su estado actual (As-Is), diseño del proceso mejorado (To-Be) y soporte tecnológico "
            "mediante automatización, analítica de datos e inteligencia artificial. El modelo se validó sobre la "
            "conciliación de compras entre ARCA y el sistema contable, proceso priorizado por su recurrencia y carga "
            "manual, mediante un prototipo desarrollado en n8n (plataforma low-code), con una capa de IA generativa que "
            "interpreta los resultados. Su reimplementación en Python arrojó resultados idénticos, lo que indica que la "
            "lógica del modelo no depende de la herramienta. En la empresa analizada, el tiempo del proceso pasó de 3 a 4 "
            "horas a 1 a 2 minutos, con mayor trazabilidad y controles preventivos. Aunque la validación se limita a un "
            "único proceso, los resultados sugieren que la digitalización en PyMEs depende más de una intervención "
            "metodológica ordenada que de grandes inversiones, y redefinen el rol del contador hacia el diseño de procesos "
            "y reglas de control."
        ),
    ),
    dict(
        slug="reclamos-distribuidoras-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Impacto de los sistemas automáticos para la toma de reclamos en las distribuidoras eléctricas",
        autores=[("Perelló", "Mario"), ("Fernández", "Juan Manuel")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="reclamos-distribuidoras.pdf",
        lineas=['gobernanza'],
        resumen=(
            "Las distribuidoras eléctricas de la provincia de Buenos Aires, reguladas por el Organismo de Control de "
            "Energía Eléctrica (OCEBA), deben registrar los reclamos de los usuarios y garantizar su trazabilidad. Sin "
            "embargo, en picos de demanda, como tormentas, olas de calor o frío extremo, la atención telefónica se satura y "
            "parte de esos reclamos nunca llegan a registrarse. En el marco de un Trabajo Final Integrador de la "
            "Especialización en Gestión de la Tecnología y la Innovación, se analiza el impacto de un sistema automático de "
            "toma y gestión de reclamos sobre esa capacidad de registro en la Cooperativa Eléctrica de Luján (CESPLL), que "
            "puso en marcha el sistema GIC en agosto de 2012. Con un enfoque cuantitativo censal, se analizaron más de "
            "350.000 registros de reclamos del período 2010-2024, extraídos mediante consultas SQL y procesados con "
            "técnicas descriptivas y comparativas sobre su tipo, canal y tiempos de ingreso, despacho y resolución. Los "
            "resultados muestran que la apertura progresiva de canales automáticos (IVR, SMS, aplicación móvil y chatbot) "
            "desplazó el registro hacia los canales desatendidos: en 2024 el chatbot concentró el 67 % de los reclamos. "
            "Entre dos eventos climáticos extremos, la tormenta del 4 de abril de 2012, con call center, y la del 17 de "
            "diciembre de 2023, con el sistema automático, los contactos atendidos pasaron de 109 a 12.071. El análisis de "
            "trazabilidad verifica, además, que el despacho a la guardia se produce automáticamente en menos de un minuto "
            "desde el ingreso del reclamo."
        ),
    ),
    dict(
        slug="inferhive-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="InferHive: préstamo colaborativo de GPU de consumo para cargas de LLM con planificación por reservas y créditos de uso verificable",
        autores=[("Petrocelli", "D."), ("Hernando", "A."), ("Fernández", "J. M.")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="inferhive.pdf",
        lineas=['hpc', 'lenguaje'],
        proyectos=['infraestructura-reproducible'],
        resumen=(
            "Ejecutar y ajustar modelos de lenguaje de gran escala requiere GPU, cuya oferta se concentra en nubes y "
            "marketplaces, mientras en hogares y laboratorios hay GPU de consumo ociosas. InferHive las presta mediante un "
            "plano de control en la nube, sin abrir puertos en la red de sus dueños, y registra el uso como créditos sin "
            "valor monetario en un libro contable encadenado y firmado. Un planificador ofrece tres niveles de servicio: "
            "reserva exclusiva, inferencia compartida y carga interrumpible, con franjas reservadas para las clases. La "
            "plataforma opera con cinco GPU (RTX 3090, 4060, 5060, 3060 y GTX 1650 SUPER) en un clúster k3s híbrido, con "
            "interfaz compatible con OpenAI, aislamiento entre usuarios y cuotas, y se usa en Sistemas Distribuidos en "
            "grado y en las diplomaturas de IA generativa y Blockchain en posgrado. Las cuatro metas del planificador "
            "(utilización, reservas, equidad y trabajo perdido) quedan por validar con trazas reales, que se publicarán "
            "anonimizadas."
        ),
    ),
    dict(
        slug="suelos-geoespaciales-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="poster",
        titulo="Adaptación de modelos fundacionales geoespaciales para la estimación de propiedades de suelos agrícolas bonaerenses",
        autores=[("Vazquez", "Juan Manuel"), ("Fernández", "Juan Manuel")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026, Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="suelos-geoespaciales.pdf",
        lineas=['imagenes'],
        resumen=(
            "La cartografía digital de suelos vincula perfiles de campo y análisis de laboratorio, precisos pero costosos y "
            "dispersos, con covariables que cubren el territorio de forma continua (topografía, clima, sensores remotos). "
            "Los modelos fundacionales para observación de la Tierra, preentrenados sin etiquetas sobre grandes volúmenes "
            "de imágenes satelitales, ofrecen representaciones que podrían fortalecer ese vínculo o sostenerlo con menos "
            "muestras locales. En este trabajo, en el cual se realiza una revisión y actualización de una ponencia "
            "presentada en el I Congreso Internacional de Inteligencia Artificial Interdisciplinario (Universidad Autónoma "
            "Chapingo, 2026), se analizan dos modelos abiertos con estrategias contrastantes: Prithvi-EO-2.0, que incorpora "
            "la dimensión temporal mediante series HLS a 30 m, y TerraMind, que integra múltiples modalidades sobre una "
            "fecha única. Se examinan su preentrenamiento, sus requisitos de entrada y tres estrategias de adaptación de "
            "costo creciente: encoder congelado, ajuste parcial y ajuste eficiente de parámetros. El análisis delimita qué "
            "puede transferirse del preentrenamiento (patrones espectrales, temporales y de cobertura) y qué requiere "
            "evidencia local: la relación con el pH, el carbono orgánico y la textura, cuya señal en la imagen es "
            "indirecta. Sobre esa base se propone adaptar Prithvi-EO a suelos agrícolas de la provincia de Buenos Aires, "
            "integrando series HLS con perfiles georreferenciados de SisINTA, y evaluarlo frente a métodos convencionales "
            "mediante validación espacial por bloques, fracciones crecientes de muestras y registro de costos de "
            "adaptación. La hipótesis es que las representaciones preentrenadas reducen el error de estimación, o lo "
            "igualan con menos muestras locales."
        ),
    ),
    dict(
        slug="gobernanza-ia-jornadas",
        anio=2026,
        fecha="Noviembre 2026",
        tipo="congreso",
        titulo="Gobernanza de la inteligencia artificial en las instituciones de educación superior: componentes regulatorios, éticos y organizacionales",
        autores=[("Oloriz", "M. G."), ("Fernández", "J. M.")],
        venue="Jornadas de Ciencia, Tecnología y Extensión 2026 (exposición oral), Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        evento="Jornadas de Ciencia, Tecnología y Extensión 2026",
        lugar="Luján, Buenos Aires",
        editorial="Departamento de Ciencias Básicas, Universidad Nacional de Luján",
        pdf="gobernanza-ia.pdf",
        pdf_rotulo="Presentación (PDF)",
        lineas=['gobernanza'],
        resumen=(
            "La incorporación de la inteligencia artificial (IA) a la gestión de las instituciones de educación superior "
            "(IES) avanzó más rápido que los marcos destinados a encuadrarla. El trabajo aborda la gobernanza de la IA como "
            "un problema distinto de la adopción tecnológica y la entiende como el conjunto de reglas, estructuras y "
            "procesos mediante los cuales una institución autoriza, supervisa y evalúa su uso. Se inscribe en las líneas de "
            "trabajo del Laboratorio de Investigación en Ciencia de Datos e Inteligencia Artificial (LICDIA), referidas a "
            "la aplicación de la IA a la toma de decisiones institucionales. Se revisó la literatura de 2023 a 2026 sobre "
            "IA en la gestión universitaria, y se analizaron la Recomendación sobre la Ética de la IA de la UNESCO (2021), "
            "el Reglamento (UE) 2024/1689 con su modificación de 2026 y la norma ISO/IEC 42001:2023. Se identificaron tres "
            "componentes constitutivos de la gobernanza, regulatorio, ético y organizacional, que la literatura rara vez "
            "articula. Se constató una doble vacancia: empírica, ya que solo el 11 % de los estudios revisados por Crompton "
            "y Burke (2023) se orienta a los gestores universitarios, y normativa, dado que las políticas institucionales "
            "se concentran en la docencia y la integridad académica y desatienden los usos administrativos. En América "
            "Latina, apenas el 26 % de las IES dispone de una estrategia formal de IA (Valentini, 2026). Se propone una "
            "agenda de investigación empírica sobre cómo los órganos de gobierno de las universidades públicas adoptan las "
            "decisiones que esta gobernanza presupone."
        ),
    ),
    dict(
        slug="remembering-the-flow",
        anio=2026,
        fecha="Octubre 2026",
        tipo="congreso",
        estado="Trabajo distinguido — CACIC 2026",
        titulo="Remembering the Flow: Retrieval with Dynamic Turn Representations for Conversational Memory",
        autores=[("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo"), ("Burdisso", "Sergio")],
        venue="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026), Concepción del Uruguay, Entre Ríos, 5 al 9 de octubre. Libro de actas, edUTecNe. ISBN 978-987-8992-81-5",
        evento="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026)",
        lugar="Concepción del Uruguay, Entre Ríos",
        paginas="914-925",
        isbn="978-987-8992-81-5",
        editorial="edUTecNe",
        pdf="remembering-the-flow-cacic2026.pdf",
        lineas=['dialogo'],
        proyectos=['agentes-neurosimbolicos'],
        resumen=(
            "In task-oriented dialogue, conversational turns are represented as dense embedding vectors that "
            "drive the agent’s decisions. However, dialogues are sequential: the meaning of a turn depends on "
            "its accumulated history, while turns are typically encoded in isolation. We study how much of "
            "that history a turn representation should carry, comparing static embeddings, a normalized "
            "cumulative state, and a calibrated exponential moving average (EMA). Usefulness is measured by "
            "retrieving past situations and scoring them with an LLM judge (MSS@10) on held-out, "
            "cross-dialogue queries. Over a conversation-specific space (Dialog2Flow), even a simple average "
            "of past turns outperforms isolated turns, and EMA (α = 0.6) improves further and generalizes to "
            "unseen queries; over general-purpose encoders the same accumulation does not help. The value of "
            "remembering thus depends on the base geometry, not accumulation itself, and encoding history "
            "within the turn representation is an effective route to conversational memory when that space is "
            "conversation-aware."
        ),
    ),
    dict(
        slug="rag-sudocu",
        anio=2026,
        fecha="Octubre 2026",
        tipo="congreso",
        titulo="Un RAG portable sobre SUDOCU: consulta conversacional de normativa universitaria mediante estados de diálogo con procedencia",
        autores=[("Fernández", "Juan Manuel"), ("Tamasi", "Francisco"), ("Marchetti", "Sebastián"), ("Oloriz", "Mario"), ("Errecalde", "Marcelo")],
        venue="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026), Concepción del Uruguay, Entre Ríos, 5 al 9 de octubre. Libro de actas, edUTecNe. ISBN 978-987-8992-81-5",
        evento="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026)",
        lugar="Concepción del Uruguay, Entre Ríos",
        paginas="255-265",
        isbn="978-987-8992-81-5",
        editorial="edUTecNe",
        pdf="rag-sudocu-cacic2026.pdf",
        lineas=['dialogo', 'gobernanza'],
        proyectos=['llm-nube'],
        resumen=(
            "La normativa de las universidades nacionales argentinas es pública, pero los portales que la "
            "publican solo admiten búsqueda por atributos del acto: localizar qué norma regula una situación "
            "exige conocer de antemano el acto que la contiene. Se presenta un sistema de generación "
            "aumentada por recuperación (RAG) sobre el módulo de publicación documental de SUDOCU, desplegado "
            "sobre los 21.344 actos administrativos de la Universidad Nacional de Luján, segmentados por "
            "unidad normativa en 151.696 fragmentos. La recuperación combina embeddings multilingües con un "
            "índice léxico que preserva los identificadores normativos, fusionados por posición. Sobre esa "
            "base, el sistema mantiene un estado de diálogo con dos slots —la entidad en discusión y los "
            "actos mencionados— cuyo peso en la recuperación lo determina la procedencia de cada valor: lo "
            "que el sistema infiere pondera débilmente; lo que el usuario fija, visible y editable en la "
            "interfaz, prevalece y no se sobrescribe. En la evaluación, el anclaje resuelve por completo las "
            "consultas por identificador (R@5 de 1,00), el procesamiento conversacional lleva la repregunta "
            "elíptica de 0,12 a 0,93 y el 97,0% de los actos citados tiene correspondencia verificada con lo "
            "recuperado. La portabilidad se verificó construyendo una segunda instancia sobre el portal de la "
            "Universidad Nacional de San Luis, con el mismo código y solo configuración."
        ),
    ),
    dict(
        slug="rag-auditorias-gmp",
        anio=2026,
        fecha="Octubre 2026",
        tipo="congreso",
        titulo="Evidencia documental trazable con RAG: un asistente para auditorías GMP en la industria farmacéutica",
        autores=[("Pighin", "María Eliana"), ("Fernández", "Juan Manuel")],
        venue="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026), Concepción del Uruguay, Entre Ríos, 5 al 9 de octubre. Libro de actas, edUTecNe. ISBN 978-987-8992-81-5",
        evento="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026)",
        lugar="Concepción del Uruguay, Entre Ríos",
        paginas="1495-1500",
        isbn="978-987-8992-81-5",
        editorial="edUTecNe",
        pdf="rag-gmp-cacic2026.pdf",
        lineas=['dialogo', 'gobernanza'],
        proyectos=['llm-nube'],
        resumen=(
            "Las auditorías de Buenas Prácticas de Manufactura (GMP) exigen localizar evidencia documental "
            "precisa en tiempo real, en plantas farmacéuticas cuya documentación activa supera los cientos de "
            "procedimientos. Este trabajo presenta un asistente documental basado en Retrieval-Augmented "
            "Generation (RAG) que permite consultar en lenguaje natural procedimientos operativos estándar "
            "(SOP) y directivas de calidad (QMS) reales de una planta en operación, y devuelve respuestas "
            "fundamentadas en evidencia trazable. El prototipo incorpora metadata específica del dominio, un "
            "filtro de diversidad documental y una expansión bilingüe de consultas, y se evaluó sobre 12 "
            "documentos reales mediante 20 consultas representativas de escenarios de auditoría. Los "
            "resultados muestran la viabilidad de aplicar grandes modelos de lenguaje (LLM) sobre "
            "documentación GMP controlada —el sistema alcanza un MRR de 0.935 y un Recall@5 de 0.822— y "
            "permiten caracterizar el principal desafío del enfoque en este dominio: distinguir el documento "
            "correcto dentro de series documentales temáticamente homogéneas."
        ),
    ),
    dict(
        slug="dm-ai",
        anio=2026,
        fecha="Octubre 2026",
        tipo="congreso",
        titulo="DM-AI: un director de juego multiagente basado en modelos de lenguaje para juegos de rol narrativos",
        autores=[("Baez", "Salvador"), ("Fernández", "Juan Manuel")],
        venue="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026), Concepción del Uruguay, Entre Ríos, 5 al 9 de octubre. Libro de actas, edUTecNe. ISBN 978-987-8992-81-5",
        evento="XXXII Congreso Argentino de Ciencias de la Computación (CACIC 2026)",
        lugar="Concepción del Uruguay, Entre Ríos",
        paginas="1484-1489",
        isbn="978-987-8992-81-5",
        editorial="edUTecNe",
        pdf="dm-ai-cacic2026.pdf",
        lineas=['dialogo', 'lenguaje'],
        proyectos=['agentes-neurosimbolicos', 'llm-nube'],
        resumen=(
            "DM-AI es un director de juego automatizado para juegos de rol narrativos inspirados en Dungeons "
            "and Dragons. Los sistemas de narración interactiva basados en modelos de lenguaje ofrecen "
            "libertad de acción, pero no distinguen las acciones que requieren resolución por reglas ni "
            "preservan un estado consistente del mundo. DM-AI descompone la dirección de la partida en cinco "
            "agentes especializados —arbitraje de acciones, actualización de estado, diálogo de personajes, "
            "narración y verificación de finales— que se comunican mediante salidas estructuradas con "
            "esquemas de valores acotados, y resuelve las acciones con tiradas de d20 cuya dificultad propone "
            "el modelo dentro de un conjunto discreto y el sistema revalida. El prototipo se ejecuta sobre "
            "modelos de lenguaje locales de escala reducida. Su funcionamiento sobre una campaña de tres "
            "escenarios muestra que la arquitectura sostiene, en la mayoría de los casos, la coherencia del "
            "estado y la aplicación de las reglas, y expone una tensión de diseño: los mecanismos "
            "incorporados para contener las alucinaciones del modelo pueden reintroducir parte de la rigidez "
            "que su uso buscaba superar, al punto de rechazar acciones creativas pero válidas."
        ),
    ),
    dict(
        slug="llm-actuales-chapingo",
        anio=2026,
        fecha="Septiembre 2026",
        tipo="congreso",
        estado="Conferencia magistral",
        scholar=False,
        titulo="Large Language Models actuales: arquitectura, limitaciones y perspectivas de evolución",
        autores=[("Fernández", "Juan Manuel"), ("Oloriz", "Mario"), ("Petrocelli", "David")],
        venue="I Congreso Internacional de Inteligencia Artificial e Interdisciplina, Universidad Autónoma Chapingo, México, 24 y 25 de septiembre",
        evento="I Congreso Internacional de Inteligencia Artificial e Interdisciplina",
        lugar="Universidad Autónoma Chapingo, México",
        lineas=['lenguaje'],
        proyectos=['llm-nube'],
    ),
    dict(
        slug="fundacionales-geoespaciales-chapingo",
        anio=2026,
        fecha="Septiembre 2026",
        tipo="congreso",
        titulo="Modelos fundacionales geoespaciales: arquitectura y perspectivas de adaptación para el análisis de propiedades del suelo",
        autores=[("Vazquez", "Juan Manuel"), ("Fernández", "Juan Manuel")],
        venue="I Congreso Internacional de Inteligencia Artificial e Interdisciplina, Universidad Autónoma Chapingo, México, 24 y 25 de septiembre",
        evento="I Congreso Internacional de Inteligencia Artificial e Interdisciplina",
        lugar="Universidad Autónoma Chapingo, México",
        lineas=['imagenes'],
    ),
    dict(
        slug="peft-vs-galore-nlp-school",
        anio=2026,
        fecha="Agosto 2026",
        tipo="poster",
        estado="Segundo lugar — Poster Awards 2026",
        titulo="Parameter Efficiency or Efficient Full Fine-Tuning? PEFT vs. GaLore",
        autores=[("Camilo", "Malek"), ("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],
        venue="Second South American NLP School, Buenos Aires, 3 y 4 de agosto",
        evento="Second South American NLP School",
        lugar="Buenos Aires",
        pdf="poster-peft-vs-galore-nlp-school-2026.pdf",
        lineas=['lenguaje', 'hpc'],
        proyectos=['ipac-clementina'],
    ),
    dict(
        slug="fft-vs-lora-jcc",
        anio=2026,
        fecha="Junio 2026",
        tipo="congreso",
        titulo="Performance vs. Efficiency in Domain-Specific LLM Adaptation: A Comparative Study of Full Fine-Tuning and LoRA on Real-World Data",
        autores=[("Camilo", "Malek"), ("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],
        venue="XIV Jornadas de Cloud Computing, Big Data &amp; Emerging Topics (JCC-BD&amp;ET 2026), La Plata",
        evento="XIV Jornadas de Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2026)",
        lugar="La Plata, Buenos Aires",
        pdf="fft-vs-lora-jcc2026.pdf",
        lineas=['lenguaje', 'hpc'],
        proyectos=['ipac-clementina'],
        resumen=(
            "Large Language Models (LLMs) have demonstrated strong performance across a wide range of natural language "
            "processing tasks; however, their adaptation to domain-specific settings remains challenging, particularly "
            "under constrained computational resources. In this work, we analyze the trade-off between adaptation quality "
            "and computational cost by comparing three strategies: a base model without adaptation, Full Fine-Tuning (FFT), "
            "and Low-Rank Adaptation (LoRA), a parameter-efficient fine-tuning technique. The evaluation is conducted on a "
            "document classification task built from a subset of the SEDICI institutional repository, reflecting real-world "
            "characteristics such as class imbalance and heterogeneous document structures. The task is formulated as an "
            "instruction-based generative classification problem, allowing us to assess adaptation capabilities without "
            "introducing additional classification layers. To ensure comparability and avoid method-specific "
            "over-optimization, a controlled experimental setup is defined, maintaining consistent data splits, input "
            "format, and training conditions across configurations. Experiments are conducted on the Clementina XXI "
            "high-performance computing infrastructure under shared resource constraints. The results show that LoRA "
            "achieves competitive performance compared to full fine-tuning while updating only a small fraction of the "
            "model parameters. Although FFT attains the highest performance, it requires substantially higher computational "
            "resources. These findings highlight a clear trade-off between performance and efficiency, positioning LoRA as "
            "a practical and effective alternative for domain adaptation in resource-constrained environments."
        ),
    ),
    dict(
        slug="defense-in-depth-jcc",
        anio=2026,
        fecha="Junio 2026",
        tipo="congreso",
        titulo="A Defense-in-Depth Architecture for Protecting AI Agent Intellectual Property in Multi-Tenant Cloud Environments",
        autores=[("Petrocelli", "David"), ("Fernández", "Juan Manuel")],
        venue="XIV Jornadas de Cloud Computing, Big Data &amp; Emerging Topics (JCC-BD&amp;ET 2026), La Plata",
        evento="XIV Jornadas de Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2026)",
        lugar="La Plata, Buenos Aires",
        pdf="defense-in-depth-jcc2026.pdf",
        lineas=['hpc'],
        proyectos=['infraestructura-reproducible'],
        resumen=(
            "Large language models (LLMs) have shifted a substantial portion of system logic from executable "
            "code to natural-language specifications, particularly through the use of system prompts that "
            "encode behavior, domain expertise, and safety constraints. In multi-tenant cloud deployments, "
            "this paradigm introduces a fundamental tension: AI agents must often operate within "
            "customer-controlled environments due to data residency requirements, while the prompts that "
            "define their functionality must remain confidential as proprietary intellectual property. In "
            "this work, we address this problem from a cross-domain trust perspective and propose a "
            "defense-in-depth architecture for protecting prompt-based intellectual property in such "
            "settings. The approach composes four software-based layers—cryptographic prompt delivery, "
            "OWASP-aligned input validation, output filtering with steganographic watermarking, and "
            "cross-account monitoring—into a unified trust chain that achieves practical prompt "
            "confidentiality, output integrity, and forensic traceability without relying on Trusted "
            "Execution Environments or specialized hardware. We validate the proposed architecture through "
            "controlled penetration testing and a live two-account deployment. The results show that the "
            "system achieves 90.5% attack detection with no false positives on legitimate queries, while "
            "introducing a latency overhead of 68.3 ms at P99. The architecture incurs negligible "
            "infrastructure overhead, demonstrating that the approach is both effective and practically "
            "deployable. These findings suggest that composing multiple complementary defenses across trust "
            "boundaries provides a practical alternative to hardware-based isolation, enabling secure and "
            "scalable AI agent architectures in real-world multi-tenant environments."
        ),
    ),
    dict(
        slug="agente-cli-docker",
        anio=2025,
        fecha="Octubre 2025",
        tipo="congreso",
        titulo="Agente basado en LLM para la ejecución de comandos CLI a partir de lenguaje natural: caso de estudio con Docker",
        autores=[("Robles", "Renzo Martin"), ("Fernández", "Juan Manuel")],
        venue="XXXI Congreso Argentino de Ciencias de la Computación (CACIC 2025), Viedma, Río Negro, 6 al 10 de octubre",
        evento="XXXI Congreso Argentino de Ciencias de la Computación (CACIC 2025)",
        lugar="Viedma, Río Negro",
        paginas="1018-1023",
        isbn="978-987-8258-99-7",
        lineas=['lenguaje', 'dialogo'],
        proyectos=['llm-nube'],
        resumen=(
            "Las herramientas que utilizan interfaces de línea de comandos (CLI) presentan una barrera de "
            "entrada significativa para nuevos usuarios debido a su pronunciada curva de aprendizaje y la "
            "necesidad de memorizar sintaxis específicas. Esta dificultad impacta negativamente en la "
            "adopción de tecnologías ampliamente utilizadas en entornos técnicos y de desarrollo. En este "
            "contexto, el presente trabajo propone el diseño e implementación de un agente conversacional "
            "basado en modelos de lenguaje (LLMs), orientado a la ejecución de comandos de terminal mediante "
            "instrucciones en lenguaje natural. Como caso de estudio, se desarrolló un prototipo funcional "
            "para operar con la CLI de Docker. La arquitectura de la herramienta incluye una API REST que "
            "recibe las consultas en lenguaje natural y las procesa utilizando un modelo LLM desplegado "
            "localmente, el cual genera un plan de ejecución que traduce dichas consultas a comandos "
            "concretos de Docker, permitiendo realizar operaciones de lectura y escritura (por ejemplo, "
            "inspeccionar, crear, gestionar y eliminar contenedores). Este enfoque busca reducir la "
            "complejidad asociada al uso de interfaces de línea de comandos, facilitando el acceso a "
            "herramientas industriales mediante interfaces conversacionales accesibles. Además, el diseño "
            "modular del agente permite su extensión a otras herramientas basadas en CLI, sentando las bases "
            "para futuras funcionalidades, tales como la incorporación de un módulo de control de versiones "
            "que habilite la integración con un sistema de recuperación aumentada por generación (RAG), "
            "adaptando los comandos generados según la versión específica de la herramienta utilizada."
        ),
    ),
    dict(
        slug="rag-informacion-academica",
        anio=2025,
        fecha="Octubre 2025",
        tipo="congreso",
        titulo="Sistema de generación aumentada por recuperación (RAG) para el acceso a información académica",
        autores=[("Guerra", "Francisco"), ("Monti", "Kevin"), ("Fernández", "Juan Manuel")],
        venue="XXXI Congreso Argentino de Ciencias de la Computación (CACIC 2025), Viedma, Río Negro, 6 al 10 de octubre",
        evento="XXXI Congreso Argentino de Ciencias de la Computación (CACIC 2025)",
        lugar="Viedma, Río Negro",
        paginas="1165-1169",
        isbn="978-987-8258-99-7",
        lineas=['dialogo'],
        proyectos=['llm-nube'],
        resumen=(
            "El acceso a información en documentos académicos no estructurados, como programas de asignaturas "
            "en PDF, continúa siendo un obstáculo para la comunidad universitaria. Este trabajo propone una "
            "solución basada en Retrieval-Augmented Generation (RAG), que integra modelos de lenguaje de gran "
            "escala (LLMs) con recuperación semántica para habilitar consultas en lenguaje natural sobre "
            "programas de la Universidad Nacional de Luján. La metodología incluye crawling automatizado, "
            "extracción y segmentación de texto, vectorización y almacenamiento, complementados con un "
            "enrutador inteligente que dirige consultas al índice de cada carrera. Las pruebas preliminares "
            "evidencian la capacidad del sistema para recuperar información precisa sobre objetivos, "
            "contenidos y docentes, validando la aplicabilidad de RAG en el ámbito académico. Como líneas "
            "futuras se plantea optimizar el preprocesamiento OCR, ampliar el corpus y desarrollar una "
            "interfaz web accesible para la comunidad."
        ),
    ),
    dict(
        slug="fine-tuning-hpc-wicc",
        anio=2025,
        fecha="Abril 2025",
        tipo="congreso",
        titulo="Fine-tuning y adaptación de modelos de lenguaje abiertos en infraestructura HPC para aplicaciones de dominio específico",
        autores=[("Fernández", "Juan M."), ("Petrocelli", "David Marcelo"), ("Matuk", "Rosana"), ("Lanson", "Daniel"), ("Zamudio", "Eduardo"), ("Cagnina", "Leticia Cecilia"), ("Gil Costa", "Graciela Verónica"), ("Errecalde", "Marcelo Luis")],
        venue="XXVII Workshop de Investigadores en Ciencias de la Computación (WICC 2025), Mendoza, 10 y 11 de abril",
        evento="XXVII Workshop de Investigadores en Ciencias de la Computación (WICC 2025)",
        lugar="Mendoza",
        paginas="72-76",
        isbn="978-987-575-267-2",
        lineas=['lenguaje', 'hpc'],
        proyectos=['ipac-clementina', 'llm-nube'],
        resumen=(
            "El lenguaje es una característica distintiva de la humanidad, y la conversación es su ámbito "
            "fundamental. La interacción conversacional entre máquinas y humanos ha sido una meta en la "
            "informática desde hace más de 70 años. Estas capacidades se investigan en el marco de la "
            "Inteligencia Artificial Generativa (IAG), que permite a las máquinas generar contenido nuevo y "
            "coherente en función de datos de entrenamiento. Las redes neuronales generativas adversarias y "
            "la arquitectura de transformers, que revolucionaron el campo, se destacan en la creación de "
            "contenido coherente y relevante. Modelos como GPT-4, LLaMA y DeepSeek-V3 han establecido nuevos "
            "estándares, demostrando la capacidad de los modelos de lenguaje a gran escala (LLM) para "
            "adaptarse a diversas tareas. Los LLM, al ser pre-entrenados con grandes volúmenes de datos, "
            "adquieren habilidades generales que pueden ajustarse a nuevas tareas específicas mediante "
            "técnicas de fine-tuning. Entre las técnicas de fine-tuning más relevantes, el método clásico "
            "ajusta todos los parámetros del modelo, siendo efectivo pero computacionalmente costoso. Las "
            "estrategias basadas en adapter tuning, compacter, BitFit así como LoRA y sus variantes ofrecen "
            "alternativas eficientes y modulares. A su vez, enfoques recientes como Mixture of Experts (MoE) "
            "se constituyen como alternativas para mejorar la eficiencia, activando solo una parte del modelo "
            "en cada inferencia. En este trabajo se describen las acciones emprendidas relacionadas con el "
            "fine-tuning y adaptación de modelos de lenguaje abiertos en el marco de la presentación a la "
            "categoría “Proyectos de Cálculo Intensivo (PCI)” de la Iniciativa de Proyectos Acelerados de "
            "Cálculo (IPAC), por medio de la utilización de la supercomputadora Clementina XXI, a partir de "
            "la colaboración interinstitucional entre el LICDIA-UNLu, el LIDIC-UNSL y el IIDII-UNaM."
        ),
    ),
    dict(
        slug="informacion-ambiental-wicc",
        anio=2024,
        fecha="Abril 2024",
        tipo="congreso",
        titulo="Generación de herramientas de explotación de información ambiental desde bases de datos textuales a partir de técnicas de inteligencia artificial",
        autores=[("Fernández", "Juan Manuel"), ("Lanson", "Daniel"), ("Iglesias", "Alicia Noemí"), ("Cagnina", "Leticia Cecilia"), ("Errecalde", "Marcelo Luis")],
        venue="XXVI Workshop de Investigadores en Ciencias de la Computación (WICC 2024), Puerto Madryn, 18 y 19 de abril",
        evento="XXVI Workshop de Investigadores en Ciencias de la Computación (WICC 2024)",
        lugar="Puerto Madryn, Chubut",
        paginas="147-151",
        isbn="978-987-8352-57-2",
        lineas=['imagenes', 'lenguaje'],
        proyectos=['extraccion-informacion-ambiental'],
        resumen=(
            "El avance y desarrollo de la inteligencia artificial ha generado un creciente interés en su "
            "aplicación en diversas áreas. Esta tendencia ha impulsado la exploración de nuevas formas de "
            "utilizar la inteligencia artificial para producir conocimiento relevante y útil, también en el "
            "ámbito ambiental. En particular, se ha identificado un potencial significativo para aprovechar "
            "las capacidades de la inteligencia artificial en la generación de información que pueda "
            "respaldar la toma de decisiones informada en la gestión ambiental a nivel local. En esa línea, "
            "este proyecto se propone se, desde un enfoque enmarcado en el pensamiento complejo, una "
            "instancia exploratoria orientada a fortalecer la integración disciplinar de conceptos, para "
            "avanzar luego en un balance teórico y experimental donde se complemente el análisis crítico de "
            "fuentes (técnica de investigación documental) de información ambiental sobre el área de estudio "
            "y el modelado, con el desarrollo de pruebas empíricas de software, algoritmos y métodos, a fin "
            "construir una base de conocimiento que posibilite la implementación de los resultados en "
            "aplicaciones concretas como el Sistema de Información Ambiental Integrada de Luján (SIAI-Luján), "
            "desarrollado en el marco de dos Proyectos de Extensión de la Universidad Nacional de Luján. En "
            "este trabajo se describen las acciones emprendidas en el marco de uno de los proyectos de "
            "investigación aplicada abordados por el GICiDIA-UNLu, en colaboración con investigadores del "
            "LIDIC-UNSL y expertos del dominio, en este caso la información ambiental, así como las líneas de "
            "I+D comprendidas en el mismo."
        ),
    ),
    dict(
        slug="bimodalidad-discapacidad",
        anio=2024,
        fecha="2024",
        fecha_pub="2024/05/21",
        tipo="revista",
        titulo="Efectos de la incorporación de la bimodalidad en estudiantes que se declaran en situación de discapacidad en una universidad argentina",
        autores=[("Fernández", "Juan Manuel"), ("Oloriz", "Mario Guillermo")],
        venue="Razón Crítica, (17), 1-18",
        revista="Razón Crítica",
        numero="17",
        paginas="1-18",
        issn="2500-7807",
        editorial="Universidad de Bogotá Jorge Tadeo Lozano",
        doi="10.21789/25007807.2015",
        nota="Estudio de las cohortes 2018 a 2022",
        lineas=['educacion'],
        proyectos=['abandono-unlu'],
        resumen=(
            "En esta investigación se analiza el impacto que tuvo la inclusión de prácticas y metodologías de "
            "enseñanza mediadas por las Tecnologías de la Información y la Comunicación, así como el "
            "aprendizaje activo y el aula invertida en las personas que cursan estudios en la Universidad "
            "Nacional de Luján, República Argentina, y se declaran en situación de discapacidad. Partiendo de "
            "un estudio anterior, el cual abarcó las cohortes 2010 a 2015 de esta misma institución, se "
            "consideraron ahora las cohortes 2018 a 2022 para evaluar el abandono durante el primer año, el "
            "egreso y el rendimiento académico, identificando, en cada cohorte, a quienes se declararon en "
            "situación de discapacidad al momento de su matriculación. Los resultados obtenidos demuestran "
            "que el cambio en los aspectos metodológicos y la implementación de la educación bimodal no "
            "impactaron favorablemente en la mejora de la retención y rendimiento académico de estos "
            "estudiantes. Finalmente, se observa que la falta de un ámbito colegiado institucional que "
            "mantenga una vinculación estrecha y efectiva —lo cual fue señalado como una fortaleza en el "
            "estudio anterior— ha incidido, en parte, en los resultados desalentadores respecto al proceso de "
            "inclusión educativa de este grupo de estudiantes con demandas y necesidades especiales."
        ),
    ),
    dict(
        slug="computer-science-cacic-2023",
        anio=2024,
        fecha="2024",
        tipo="libro",
        titulo="Computer Science — CACIC 2023 (libro de actas del XXIX Congreso Argentino de Ciencias de la Computación)",
        autores=[("Pesado", "Patricia"), ("Panessi", "Walter"), ("Fernández", "Juan Manuel")],
        editores=True,
        scholar=False,
        venue="Cham: Springer, 2024. ISBN 978-3-031-62245-8",
        libro="Computer Science – CACIC 2023",
        lugar="Cham",
        isbn="978-3-031-62244-1",
        issn="1865-0929",
        editorial="Springer",
        doi="10.1007/978-3-031-62245-8",
        lineas=[],
    ),
    dict(
        slug="siai-anuario-geografia",
        anio=2024,
        fecha="2024",
        fecha_pub="2024/05/15",
        tipo="revista",
        titulo="Sistemas de Información Ambiental como herramientas para la gestión pública de escala local: el caso del Sistema de Información Ambiental Integral (SIAI) del Partido de Luján, Provincia de Buenos Aires",
        autores=[("Lanson", "Daniel Ernesto"), ("Iglesias", "Alicia Noemí"), ("Fernández", "Juan Manuel"), ("Rosenfeld", "Adriana")],
        venue="Anuario de la División Geografía, (18), 1-10",
        revista="Anuario de la División Geografía",
        numero="18",
        paginas="1-10",
        issn="2618-3110",
        editorial="Universidad Nacional de Luján",
        lineas=['imagenes'],
        proyectos=['sistema-informacion-ambiental'],
        resumen=(
            "El articulo presenta el desarrollo e implementación del Sistema de Información Ambiental "
            "Integrada de Luján (SIAI), Buenos Aires, Argentina; una herramienta para la gestión ambiental "
            "pública de escala local apta para facilitar la compilación, organización y publicación de datos "
            "ambientales para su uso en una toma de decisiones informada orientada al desarrollo sustentable. "
            "Para ello se describe la evolución del sistema desde su creación hasta su estado actual y "
            "proyección de crecimiento, partiendo de un marco conceptual para una producción reflexiva de "
            "información ambiental situada que reconoce sus limitaciones y subjetividades en aras de "
            "transparentar su calidad. Finalmente se presentan algunas reflexiones entre las que se destaca "
            "la relevancia de la dimensión humana en la aplicación de estas tecnologías."
        ),
    ),
    dict(
        slug="siai-cuadernos-extension",
        anio=2024,
        fecha="2024",
        fecha_pub="2024/10/25",
        tipo="revista",
        titulo="Productos y procesos de la extensión universitaria en el campo de la gestión ambiental. El Sistema de Información Ambiental Integrada (SIAI) del partido de Luján, Provincia de Buenos Aires",
        autores=[("Lanson", "Daniel"), ("Iglesias", "Alicia Noemí"), ("Fernández", "Juan Manuel")],
        venue="Cuadernos de Extensión Universitaria de la UNLPam, Vol. 8, N.º 2, julio-diciembre 2024, Dossier. ISSN 2451-5930, e-ISSN 2718-7500",
        revista="Cuadernos de Extensión Universitaria de la UNLPam",
        volumen="8",
        numero="2",
        paginas="8-23",
        issn="2451-5930",
        editorial="Universidad Nacional de La Pampa",
        doi="10.19137/cuadex-2024-08-0201",
        lineas=['imagenes'],
        proyectos=['sistema-informacion-ambiental'],
    ),
    dict(
        slug="instance-retrieval-cacic",
        anio=2023,
        fecha="2023",
        tipo="congreso",
        titulo="Instance retrieval from non-labeled data as a strategy for automatic classification of imbalanced e-mail datasets",
        autores=[("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo Luis")],
        venue="XXVIII Congreso Argentino de Ciencias de la Computación (CACIC 2022)",
        evento="XXVIII Congreso Argentino de Ciencias de la Computación (CACIC 2022)",
        lugar="La Rioja",
        paginas="415-425",
        isbn="978-987-1364-31-2",
        lineas=['lenguaje'],
        proyectos=['clasificacion-correos'],
        resumen=(
            "One of the main challenges in automatic email classification problems occurs when it is "
            "necessary to work with a relatively large number of classes and the classes are highly "
            "imbalanced. That happens even when non-labeled textual bases are available because manual "
            "labeling is costly. In this respect, all automatic text classification strategies –to a greater "
            "or lesser extent– are sensitive to the problems of imbalance between classes. The most widely "
            "used approaches for learning from unbalanced databases consists of resampling techniques, either "
            "by undersampling or oversampling the datasets. However, existing techniques have some problems "
            "to be solved. In this work we present a new proposal that consists of balancing the classes of "
            "the data set by retrieving unlabeled instances (e-mails) that are similar to those of the "
            "minority classes. It is shown that, for the data set used, it is a valid, viable and competitive "
            "strategy with respect to the resampling strategies currently used to learn from imbalanced email "
            "databases."
        ),
    ),
    dict(
        slug="abandono-unlu-wicc",
        anio=2023,
        fecha="Abril 2023",
        tipo="congreso",
        titulo="Descubrimiento de patrones de comportamiento vinculados al abandono en la Universidad Nacional de Luján mediante la aplicación de técnicas de aprendizaje automático",
        autores=[("Oloriz", "Mario G."), ("Fernández", "Juan M."), ("Jara", "Carlos"), ("Martínez", "Carla"), ("Baquel", "Ruben"), ("Bertoglio", "Sebastián"), ("Delfino", "Hugo")],
        venue="XXV Workshop de Investigadores en Ciencias de la Computación, Universidad Nacional del Noroeste, abril de 2023",
        evento="XXV Workshop de Investigadores en Ciencias de la Computación (WICC 2023)",
        pdf="abandono-unlu-wicc2023.pdf",
        lineas=['educacion'],
        proyectos=['abandono-unlu'],
        resumen=(
            "El objetivo principal de este proyecto consiste en identificar comportamientos vinculados al "
            "abandono en el ámbito de la Universidad Nacional de Luján, así como también a nivel nacional, a "
            "efectos de generar modelos y acciones que permitan disminuir este fenómeno negativo a partir de "
            "la aplicación de técnicas y estrategias propias de aprendizaje automático. El estudio del "
            "abandono en la educación superior resulta un tema de relevancia dado el continuo debate que se "
            "propicia respecto de los recursos públicos que las naciones afectan a su sostenimiento, "
            "principalmente en Argentina, donde el subsistema de gestión pública abarca más del 75 % de la "
            "matrícula total del sistema. Las altas tasas de abandono ponen en tensión la política de "
            "gratuidad e ingreso irrestricto que se aplica históricamente y que es reconocido como uno de los "
            "medios para la movilidad social. La multicausalidad del fenómeno requiere de su estudio y "
            "análisis desde diferentes perspectivas así como de la definición de políticas académicas para "
            "tratar de disminuir el fracaso educativo en el nivel superior. Por su parte, en la actualidad, "
            "existen numerosas técnicas de ciencia de datos mediante las cuales es posible extraer "
            "conocimiento a partir de bases de datos, las cuales están siendo aplicadas a áreas muy "
            "disímiles. Estas técnicas permiten encontrar patrones que no podrían ser descubiertos mediante "
            "las técnicas convencionales de análisis de datos multivariantes. En este trabajo se describen "
            "las principales acciones desarrolladas, así como las líneas de I+D comprendidas en el mismo."
        ),
    ),
    dict(
        slug="agrupamiento-universidades",
        anio=2023,
        fecha="2023",
        tipo="congreso",
        titulo="Agrupamiento de Universidades Nacionales en función de sus características",
        autores=[("Martínez", "C."), ("Delfino", "Hugo"), ("Bertoglio", "Sebastián"), ("Oloriz", "Mario"), ("Fernández", "Juan Manuel")],
        venue="L Coloquio Argentino de Estadística 2023, Argentina",
        evento="L Coloquio Argentino de Estadística",
        lineas=['educacion', 'gobernanza'],
        proyectos=['abandono-unlu'],
    ),
    dict(
        slug="siai-polish-colombian",
        anio=2023,
        fecha="2023",
        tipo="congreso",
        titulo="Herramientas de gestión ambiental sustentable y ordenamiento territorial del ámbito transicional ciudad-campo en gobiernos locales. El caso del Sistema de Información Ambiental Integrada del Municipio-Partido de Luján, Provincia de Buenos Aires, Argentina",
        autores=[("Iglesias", "Alicia Noemí"), ("Lanson", "Daniel"), ("Fernández", "Juan Manuel"), ("Martínez", "A.")],
        venue="4th Polish-Colombian International Symposium",
        evento="4th Polish-Colombian International Symposium",
        lineas=['imagenes'],
        proyectos=['sistema-informacion-ambiental'],
    ),
    dict(
        slug="certificacion-titulos-ran",
        anio=2022,
        fecha="2022",
        tipo="revista",
        titulo="La automatización de la certificación de títulos universitarios en Argentina como garantía del derecho al acceso a la información pública y la mejora en el uso de recursos",
        autores=[("Oloriz", "Mario"), ("Rissi", "Matilde"), ("Fernández", "Juan Manuel"), ("Masón", "María Rosana")],
        venue="RAN — Revista Academia &amp; Negocios, 8(2)",
        revista="RAN. Revista Academia & Negocios",
        volumen="8",
        numero="2",
        paginas="155-162",
        issn="0719-6245",
        editorial="Universidad de Concepción",
        doi="10.29393/ran8-12acmm40012",
        lineas=['blockchain', 'gobernanza'],
    ),
    dict(
        slug="multiclass-email-jcc",
        anio=2022,
        fecha="Junio 2022",
        tipo="congreso",
        titulo="Multi-class e-mail classification with a semi-supervised approach based on automatic feature selection and information retrieval",
        autores=[("Fernández", "Juan Manuel"), ("Errecalde", "Marcelo")],
        venue="Conference on Cloud Computing, Big Data &amp; Emerging Topics (pp. 75-90). Cham: Springer International Publishing",
        evento="X Conference on Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2022)",
        libro="Cloud Computing, Big Data & Emerging Topics",
        lugar="Cham",
        paginas="75-90",
        isbn="978-3-031-14598-8",
        issn="1865-0929",
        editorial="Springer",
        doi="10.1007/978-3-031-14599-5_6",
        lineas=['lenguaje'],
        proyectos=['clasificacion-correos'],
    ),
    dict(
        slug="clasificacion-correos-wicc",
        anio=2021,
        fecha="Abril 2021",
        tipo="congreso",
        titulo="Clasificación automática de correos electrónicos",
        autores=[("Fernández", "Juan Manuel"), ("Cavasín", "Nicolás"), ("Rodríguez", "Agustín"), ("Errecalde", "Marcelo")],
        venue="XXIII Workshop de Investigadores en Ciencias de la Computación, Universidad Nacional de Chilecito, abril de 2021. ISBN 978-987-24611-3-3",
        evento="XXIII Workshop de Investigadores en Ciencias de la Computación (WICC 2021)",
        lugar="Chilecito, La Rioja",
        isbn="978-987-24611-3-3",
        lineas=['lenguaje'],
        proyectos=['clasificacion-correos'],
    ),
    dict(
        slug="clasificacion-texto-jcc",
        anio=2021,
        fecha="2021",
        tipo="congreso",
        titulo="Classic and recent (neural) approaches to automatic text classification: a comparative study with e-mails in the Spanish language",
        autores=[("Fernández", "Juan Manuel"), ("Cavasín", "Nicolás"), ("Errecalde", "Marcelo")],
        venue="Short Papers of the 9th Conference on Cloud Computing, Big Data &amp; Emerging Topics (p. 20). Facultad de Informática (UNLP). ISBN 978-950-34-2016-4",
        evento="IX Jornadas de Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2021)",
        lugar="La Plata, Buenos Aires",
        paginas="20-24",
        isbn="978-950-34-2016-4",
        editorial="Facultad de Informática, Universidad Nacional de La Plata",
        lineas=['lenguaje'],
        proyectos=['clasificacion-correos'],
        resumen=(
            "Currently, millions of data are generated daily and its exploitation and interpretation has "
            "become essential at every scope. However, most of this information is in textual format, lacking "
            "the structure and organisation of traditional databases, which represents an enormous challenge "
            "to overcome. Over the course of time, different approaches have been proposed for text "
            "representation attempting to better capture the semantic of documents. They included classic "
            "information retrieval approaches (like Bag of Words) to new approaches based on neural networks "
            "such as basic word embeddings, deep learning architectures (LSTMs and CNNs), and contextualized "
            "embeddings based on attention mechanisms (Transformers). Unfortunately, most of the available "
            "resources supporting those technologies are English-centered. In this work, using an "
            "e-mail-based study case, we measure the performance of the three most important machine learning "
            "approaches applied to the text classification, in order to verify if new arrivals enhance the "
            "results from the Spanish language classification models."
        ),
    ),
    dict(
        slug="plataforma-colaborativa-europar",
        anio=2021,
        fecha="2021",
        fecha_pub="2022",
        tipo="congreso",
        titulo="Collaborative, distributed, scalable and low-cost platform based on microservices, containers, mobile devices and Cloud services to solve compute-intensive tasks",
        autores=[("Petrocelli", "David"), ("De Giusti", "Armando Eduardo"), ("Naiouf", "Marcelo")],
        venue="Euro-Par 2021 PhD Symposium (Parallel and Distributed Processing), Lisboa, Portugal",
        evento="Euro-Par 2021 PhD Symposium",
        libro="Euro-Par 2021: Parallel Processing Workshops",
        lugar="Cham",
        paginas="545-548",
        isbn="978-3-031-06155-4",
        issn="0302-9743",
        editorial="Springer",
        doi="10.1007/978-3-031-06156-1_47",
        lineas=['hpc'],
    ),
    dict(
        slug="plataforma-colaborativa-ciaca",
        anio=2020,
        fecha="2020",
        fecha_pub="2020/11/19",
        tipo="congreso",
        titulo="Plataforma colaborativa, elástica, de bajo costo y consumo basada en recursos de la Nube, contenedores y móviles para HPC",
        autores=[("Petrocelli", "David"), ("De Giusti", "Armando Eduardo"), ("Naiouf", "Marcelo")],
        venue="7.ª Conferencia Iberoamericana de Computação Aplicada, Lisboa, Portugal",
        evento="7.ª Conferencia Iberoamericana de Computação Aplicada (CIACA 2020)",
        editorial="IADIS Press",
        doi="10.33965/ciawi_ciaca2020_202015l006",
        lineas=['hpc'],
    ),
    dict(
        slug="plataforma-movil-jcc",
        anio=2020,
        fecha="2020",
        tipo="congreso",
        titulo="Collaborative, distributed and scalable platform based on mobile, cloud, micro services and containers for intensive computing tasks",
        autores=[("Petrocelli", "David"), ("De Giusti", "Armando Eduardo"), ("Naiouf", "Marcelo")],
        venue="Short Papers of the 8th Conference on Cloud Computing, Big Data &amp; Emerging Topics (JCC-BD&amp;ET 2020)",
        evento="VIII Conference on Cloud Computing, Big Data & Emerging Topics (JCC-BD&ET 2020)",
        lugar="La Plata, Buenos Aires",
        paginas="10-13",
        isbn="978-950-34-1927-4",
        editorial="Facultad de Informática, Universidad Nacional de La Plata",
        lineas=['hpc'],
        resumen=(
            "Compute-heavy workloads are traditionally run on x86-based HPC platforms and Intel, AMD or "
            "Nvidia GPUs; these require a high initial capital expense and ongoing maintenance costs. "
            "ARM-based mobile devicesoffer a rad-ically different paradigm with substantially lower capital "
            "and maintenance costs and higher gains in performance and efficiency in recent years. When "
            "compared to their x-86 brethren, they have become ubiquitous in consumer markets and are making "
            "steady gains in the server market. Given this shifting computer paradigm, it is conceivable that "
            "a cost- and power-efficient solution for our world’s data processing would include those very "
            "same ARM-based mobile devices while they are idling. Given that context, we developed and "
            "deployed an auto-scalable, distributed and redundant platform on the basis of a cloud-based "
            "service managed via container orchestration and microservices that are in charge of recycling "
            "and optimizing these idle resources. We tested the platform performing distributed video "
            "compression. We concluded the system allows for improvements in terms of scalability, "
            "flexibility, stability, efficiency, and cost for compute-heavy work-loads."
        ),
    ),
    dict(
        slug="rendimiento-discapacidad-retos",
        anio=2020,
        fecha="2020",
        fecha_pub="2020/07/07",
        tipo="revista",
        titulo="El rendimiento académico de los estudiantes en situación de discapacidad",
        autores=[("Oloriz", "Mario"), ("Fernández", "Juan Manuel")],
        venue="Revista RETOS XXI, 4(1)",
        revista="Revista RETOS XXI",
        volumen="4",
        numero="1",
        issn="2524-1125",
        editorial="Universidad de Granada",
        doi="10.33412/retosxxi.v4.1.2792",
        lineas=['educacion'],
        resumen=(
            "El rendimiento académico de los estudiantes, principalmente durante los primeros años de "
            "estudios universitarios, es uno de los factores con mayor incidencia respecto del abandono "
            "educativo. Se caracterizó el abandono en la Universidad Nacional de Luján (UNLu), analizando las "
            "posibles causas del fenómeno y estudiando el impacto de los Programas de Becas respecto de la "
            "mejora en la retención y el rendimiento académico de los estudiantes. La UNLu ha implementado "
            "desde el año 2008 una Comisión Permanente de Seguimiento de la Accesibilidad que tiene por "
            "finalidad contribuir a superar las barreras a la accesibilidad y la promoción de los estudiantes "
            "con discapacidad. Se abordó el estudio del rendimiento académico y abandono de aquellos "
            "ingresantes que declaran alguna situación de discapacidad al momento de su inscripción. Se "
            "trabajó con los ingresantes de las cohortes 2010 a 2015, encontrando un mejor desempeño de los "
            "estudiantes que se declararon en situación de discapacidad respecto de los demás integrantes de "
            "la misma corte, tanto en su desempeño académico como en la tasa de abandono y la tasa de "
            "graduación."
        ),
    ),
    dict(
        slug="manga-text-detection",
        anio=2020,
        fecha="2020",
        tipo="congreso",
        titulo="Unconstrained Text Detection in Manga: a New Dataset and Baseline",
        autores=[("Del Gobbo", "Julián"), ("Matuk Herrera", "Rosana")],
        venue="Advances in Image Manipulation (AIM) Workshop, ECCV 2020",
        evento="Advances in Image Manipulation (AIM) Workshop, ECCV 2020",
        libro="Computer Vision – ECCV 2020 Workshops",
        lugar="Cham",
        paginas="629-646",
        isbn="978-3-030-67069-6",
        issn="0302-9743",
        editorial="Springer",
        doi="10.1007/978-3-030-67070-2_38",
        lineas=['imagenes'],
    ),
    dict(
        slug="hybrid-elastic-hpc",
        anio=2019,
        fecha="2019",
        tipo="congreso",
        titulo="Hybrid Elastic ARM&amp;Cloud HPC Collaborative Platform for Generic Tasks",
        autores=[("Petrocelli", "David"), ("De Giusti", "Armando Eduardo"), ("Naiouf", "Marcelo")],
        venue="VII Conference Cloud Computing &amp; Big Data, La Plata. ISBN 978-3-030-27713-0, pp. 16-27",
        evento="VII Conference on Cloud Computing and Big Data (JCC&BD 2019)",
        libro="Cloud Computing and Big Data",
        lugar="Cham",
        paginas="16-27",
        isbn="978-3-030-27712-3",
        issn="1865-0929",
        editorial="Springer",
        doi="10.1007/978-3-030-27713-0_2",
        lineas=['hpc'],
    ),
    dict(
        slug="pylissom",
        anio=2018,
        fecha="2018",
        tipo="congreso",
        titulo="A tool for modeling computational maps of the visual cortex in PyTorch (PyLissom)",
        autores=[("Barijhoff", "H."), ("Matuk Herrera", "Rosana")],
        venue="Machine Learning Open Source Software Workshop, NIPS, Montreal, Canadá, 2018",
        evento="Machine Learning Open Source Software Workshop, NIPS 2018",
        lugar="Montreal, Canadá",
        lineas=['imagenes'],
    ),
    dict(
        slug="expression-recognition-wiml",
        anio=2017,
        fecha="2017",
        tipo="congreso",
        titulo="Bioinspired self organizing neural networks for expression recognition",
        autores=[("Barijhoff", "H."), ("Matuk Herrera", "Rosana")],
        venue="Women in Machine Learning Workshop, NIPS, Long Beach, EE. UU., 2017",
        evento="Women in Machine Learning Workshop, NIPS 2017",
        lugar="Long Beach, Estados Unidos",
        lineas=['imagenes'],
    ),
    dict(
        slug="procesamiento-cloud-movil-cacic",
        anio=2017,
        fecha="2017",
        tipo="congreso",
        titulo="Procesamiento distribuido y paralelo de bajo costo basado en Cloud &amp; móvil",
        autores=[("Petrocelli", "David"), ("De Giusti", "Armando Eduardo"), ("Naiouf", "Marcelo")],
        venue="CACIC 2017 — XXIII Congreso Argentino de Ciencias de la Computación, XVIII Workshop de Procesamiento Distribuido y Paralelo (WPDP), pp. 216-225",
        evento="XXIII Congreso Argentino de Ciencias de la Computación (CACIC 2017)",
        lugar="La Plata, Buenos Aires",
        paginas="216-225",
        lineas=['hpc'],
        resumen=(
            "Actualmente el procesamiento intensivo se realiza a través de estructuras HPC híbridas (Grid, "
            "Cluster, Cloud) utilizando procesadores de arquitectura x86 y GPUs Nvidia, AMD o Intel, "
            "incurriendo en altísimos costos económicos y energéticos. Sin embargo, gracias a la evolución "
            "constante del hardware y con el advenimiento de los dispositivos móviles/microcomputadores con "
            "CPUs/GPUs ARM acompañado de la masividad de los mismos es posible pensar en una solución de bajo "
            "costo y consumo energético para solventar este tipo de problemas. Estos dispositivos incrementan "
            "su capacidad, eficiencia, estabilidad y potencia a diario, mientras ganan mercado, conservando "
            "un bajo costo, tamaño y consumo energético. A su vez, presentan lapsos de ociosidad, lo que "
            "representa una gran capacidad de recursos desaprovechados. Por tal motivo, el objetivo de este "
            "trabajo es presentar un prototipo de arquitectura distribuida dinámica, escalable y redundante "
            "geográficamente para explotar esta disponibilidad y realizar procesamiento intensivo "
            "aprovechando recursos y reduciendo costos."
        ),
    ),
]

# Trabajos enviados / a presentar: sede y fecha todavia sin confirmar.
PROXIMAS = []


# Enlaces verificados uno por uno (repositorio institucional, DOI o sitio de la revista).
# Clave: fragmento del titulo, comparado sin acentos ni mayusculas.
LINKS = {
    # DOI de capitulo/articulo cuando existe; si no, deposito en repositorio institucional.
    # Todos verificados con HTTP 200 (el de IADIS responde 406 a curl pero resuelve en navegador).
    "Unconstrained Text Detection in Manga": ("https://doi.org/10.1007/978-3-030-67070-2_38", "DOI"),
    "Hybrid Elastic ARM": ("https://doi.org/10.1007/978-3-030-27713-0_2", "DOI"),
    "Instance retrieval from non-labeled data": ("https://sedici.unlp.edu.ar/handle/10915/149456", "SEDICI", "CACIC"),
    "Clasificacion automatica de correos": ("https://sedici.unlp.edu.ar/handle/10915/120066", "SEDICI"),
    "Fine-tuning y adaptacion de modelos": ("https://sedici.unlp.edu.ar/handle/10915/183892", "SEDICI"),
    "Agente basado en LLM para la ejecucion de comandos": ("https://sedici.unlp.edu.ar/handle/10915/191417", "SEDICI"),
    "Sistema de generacion aumentada por recuperacion (RAG) para el acceso": ("https://sedici.unlp.edu.ar/handle/10915/191535", "SEDICI"),
    "Generacion de herramientas de explotacion de informacion ambiental": ("https://sedici.unlp.edu.ar/handle/10915/176171", "SEDICI"),
    "Productos y procesos de la extension universitaria": ("https://doi.org/10.19137/cuadex-2024-08-0201", "DOI"),
    "Computer Science": ("https://link.springer.com/book/10.1007/978-3-031-62245-8", "Springer"),
    "Efectos de la incorporacion de la bimodalidad": ("https://doi.org/10.21789/25007807.2015", "DOI"),
    "La automatizacion de la certificacion": ("https://doi.org/10.29393/ran8-12acmm40012", "DOI"),
    "El rendimiento academico de los estudiantes": ("https://doi.org/10.33412/retosxxi.v4.1.2792", "DOI"),
    "Sistemas de Informacion Ambiental como herramientas": ("https://anuario-geografia.unlu.edu.ar/anugeografia/article/view/218", "Anuario"),
    "A tool for modeling computational maps": ("https://openreview.net/forum?id=rJex9Mc0Y7", "OpenReview"),
    "Collaborative, distributed, scalable and low-cost platform": ("https://doi.org/10.1007/978-3-031-06156-1_47", "DOI"),
    "Collaborative, distributed and scalable platform based on mobile": ("https://sedici.unlp.edu.ar/handle/10915/104766", "SEDICI"),
    "Plataforma colaborativa, elastica": ("https://doi.org/10.33965/ciawi_ciaca2020_202015l006", "DOI"),
    "Multi-class e-mail classification": ("https://doi.org/10.1007/978-3-031-14599-5_6", "DOI"),
    "Classic and recent (neural) approaches": ("https://sedici.unlp.edu.ar/handle/10915/125140", "SEDICI"),
    "Parameter Efficiency or Efficient Full Fine-Tuning": ("https://revistas.unlp.edu.ar/JAIIO/article/view/22845", "JAIIO", "JAIIO"),
    "Remembering the Flow": ("https://sedici.unlp.edu.ar/handle/10915/201973", "SEDICI"),
    # Sin registro propio en SEDICI todavía: enlace al libro de actas del CACIC 2026.
    "Un RAG portable sobre SUDOCU": ("https://sedici.unlp.edu.ar/handle/10915/201364", "Libro de actas"),
    "Evidencia documental trazable con RAG": ("https://sedici.unlp.edu.ar/handle/10915/201364", "Libro de actas"),
    "DM-AI: un director de juego": ("https://sedici.unlp.edu.ar/handle/10915/201364", "Libro de actas"),
}


# Citas recibidas segun OpenAlex / Crossref (se toma el mayor). Barrido del 13/09/2026.
CITAS = {
    "Unconstrained Text Detection in Manga": 10,
    "Multi-class e-mail classification": 2,
    "El rendimiento academico de los estudiantes": 2,
    "Collaborative, distributed, scalable and low-cost platform": 1,
    "Collaborative, distributed and scalable platform based on mobile": 1,
    "Hybrid Elastic ARM": 1,
}


def buscar_citas(titulo):
    import unicodedata

    def norm(x):
        return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()

    t = norm(titulo)
    for frag, n in CITAS.items():
        if norm(frag) in t:
            return n
    return 0


def buscar_link(titulo, venue=""):
    import unicodedata

    def norm(x):
        return unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()

    t = norm(titulo)
    v = norm(venue)
    for frag, dato in LINKS.items():
        if norm(frag) not in t:
            continue
        # algunas entradas comparten titulo entre sedes distintas: exigir la sede
        if len(dato) == 3 and norm(dato[2]) not in v:
            continue
        return dato[0], dato[1]
    return None


# ------------------------------------------------------------------ ayudas para los generadores
SITIO = "https://licdia.unlu.edu.ar"


def iniciales(nombre):
    """'Juan Manuel' -> 'J. M.'; 'Mario G.' -> 'M. G.'; 'J. M.' queda igual."""
    return " ".join(w if w.endswith(".") else w[0] + "." for w in nombre.replace(".", ". ").split())


def autores_cita(p):
    """Autores en el formato de las tarjetas y de la cita: 'Fernández, J. M.; Errecalde, M.'."""
    texto = "; ".join(f"{apellido}, {iniciales(nombre)}" for apellido, nombre in p["autores"])
    return texto + (" (eds.)" if p.get("editores") else "")


def ruta(p):
    """URL relativa de la página de la publicación (permanente)."""
    return f"/publicaciones/{p['anio']}-{p['slug']}/"


def ruta_pdf(p):
    return ruta(p) + p["pdf"] if p.get("pdf") else None


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]


def fecha_orden(p):
    """AAAA-MM-DD para ordenar dentro del año: fecha_pub si es de ese año; si no, el mes de `fecha` (00 si no hay)."""
    anio = str(p["anio"])
    if re.fullmatch(anio + r"/\d\d/\d\d", p.get("fecha_pub", "")):
        return p["fecha_pub"].replace("/", "-")
    palabra = p["fecha"].split()[0].lower() if " " in p["fecha"] else ""
    mes = MESES.index(palabra) + 1 if palabra in MESES else 0
    return f"{anio}-{mes:02d}-00"


def fecha_visible(p):
    """`fecha`, salvo que diga solo el año y fecha_pub dé el mes: entonces «Mes AAAA», coherente con el orden."""
    mes = int(fecha_orden(p)[5:7])
    if p["fecha"] == str(p["anio"]) and mes:
        return f"{MESES[mes - 1].capitalize()} {p['anio']}"
    return p["fecha"]
