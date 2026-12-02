---
titulo: «Attention Is All You Need», sección por sección
fecha: 2026-12-02
autores: Juan Manuel Fernández
categoria: tecnicos
tema: ia
idioma: es
resumen: Lectura guiada en castellano del artículo que presentó el Transformer, con sus ecuaciones en la notación original, sus figuras y sus tablas.
matematica: si
imagen: /assets/img/noticias/attention-is-all-you-need/tarjeta.jpg
imagen_alt: Figuras 1 y 2 del artículo redibujadas en castellano: la arquitectura del Transformer, la atención por producto escalar escalado y la atención multicabeza
imagen_en_entrada: no
---

«Attention Is All You Need» (Vaswani et al., 2017) presentó el Transformer, la arquitectura sobre la que se construyeron después BERT, GPT y la mayor parte de los modelos de lenguaje actuales. El trabajo se publicó en la 31.ª conferencia NIPS (Long Beach, 2017) y la versión de arXiv ([1706.03762](https://arxiv.org/abs/1706.03762)) se actualizó varias veces desde entonces. Lo firman Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser e Illia Polosukhin, de Google Brain, Google Research y la Universidad de Toronto. Los ocho figuran con contribución equivalente y en orden aleatorio, y una nota del artículo detalla el aporte de cada uno. Por ejemplo, Uszkoreit propuso reemplazar las redes recurrentes por autoatención y Shazeer propuso la atención por producto escalar escalado, la atención multicabeza y la codificación posicional sin parámetros.

Esta entrada recorre el artículo en el orden de sus secciones y conserva la numeración, la notación de las ecuaciones y la numeración de las referencias del original, de modo que cada parte se pueda cotejar con el texto en inglés. Las figuras 1 y 2 se redibujaron con los rótulos en castellano y las cuatro tablas se reproducen completas. El texto, en cambio, no es una traducción. Se trata de una lectura comentada, con algunas notas que desarrollan pasos que el artículo da por sobreentendidos.

## Terminología

Los términos técnicos se traducen según la tabla siguiente, salvo *embedding*, *softmax* y *feed-forward*, que se dejan en inglés por ser los de uso corriente.

| Original | En esta entrada |
|---|---|
| attention, self-attention | atención, autoatención |
| scaled dot-product attention | atención por producto escalar escalado |
| multi-head attention, head | atención multicabeza, cabeza |
| query, key, value | consulta, clave, valor |
| encoder, decoder | codificador, decodificador |
| positional encoding | codificación posicional |
| residual connection, layer normalization | conexión residual, normalización de capa |
| position-wise feed-forward network | red feed-forward aplicada por posición |
| sequence transduction | transducción de secuencias |
| label smoothing, warmup | suavizado de etiquetas, calentamiento |
| beam search, checkpoint | búsqueda en haz, punto de control |
| perplexity | perplejidad |
| byte-pair encoding (BPE) | codificación por pares de bytes (BPE) |
| constituency parsing | análisis sintáctico de constituyentes |

## Resumen del artículo

Los modelos de transducción de secuencias de ese momento combinaban un codificador y un decodificador recurrentes o convolucionales, y los mejores los conectaban además con un mecanismo de atención. El artículo propone el Transformer, una red que prescinde de la recurrencia y de las convoluciones y se apoya solo en la atención. En la tarea de traducción inglés-alemán de WMT 2014 obtiene 28,4 de BLEU, más de 2 puntos por encima de los mejores resultados publicados, incluidos los ensambles. En inglés-francés obtiene 41,8, un nuevo récord para un modelo individual, después de 3,5 días de entrenamiento en ocho GPU, una fracción del costo de los modelos previos. El trabajo muestra también que la arquitectura se traslada con buenos resultados al análisis sintáctico de constituyentes en inglés, tanto con muchos como con pocos datos de entrenamiento.

## 1. Introducción

Hasta 2017, el modelado de lenguaje y la traducción automática se resolvían sobre todo con redes recurrentes, en particular LSTM [13] y GRU [7], organizadas como codificador y decodificador [35, 2, 5]. Una red recurrente recorre la secuencia posición por posición y calcula cada estado oculto a partir del anterior y de la entrada en esa posición,

$$h_t = f(h_{t-1}, x_t).$$

Esa dependencia impide paralelizar el cómputo dentro de un mismo ejemplo, y el problema crece con la longitud de las secuencias, porque la memoria limita además cuántos ejemplos entran en un lote. Las mejoras de eficiencia de la época, como los trucos de factorización [21] y el cómputo condicional [32], no eliminan la restricción.

La atención ya permitía modelar dependencias sin importar la distancia entre posiciones [2, 19], pero casi siempre se usaba junto con una red recurrente (una excepción es [27]). La propuesta consiste en eliminar la recurrencia por completo. Con esa decisión, el Transformer alcanza el estado del arte en traducción después de apenas doce horas de entrenamiento en ocho GPU P100.

## 2. Antecedentes

La Extended Neural GPU [16], ByteNet [18] y ConvS2S [9] ya reducían el cómputo secuencial con convoluciones que procesan todas las posiciones en paralelo. En esos modelos, sin embargo, la cantidad de operaciones necesarias para relacionar dos posiciones crece con la distancia entre ellas, en forma lineal en ConvS2S y logarítmica en ByteNet, y eso dificulta aprender dependencias lejanas [12]. En el Transformer esa cantidad es constante. El precio es una menor resolución efectiva, porque la atención promedia posiciones ponderadas, y el artículo lo compensa con la atención multicabeza de la sección 3.2.

La autoatención relaciona posiciones de una misma secuencia para construir una representación de esa secuencia, y ya se había aplicado a comprensión lectora, resumen abstractivo, implicación textual y representaciones de oraciones [4, 27, 28, 22]. Las redes de memoria de extremo a extremo [34] usaban una atención recurrente en lugar de una recurrencia alineada con la secuencia. La novedad que reclaman los autores es que el Transformer es el primer modelo de transducción que calcula las representaciones de la entrada y de la salida solo con autoatención.

## 3. Arquitectura del modelo

El Transformer conserva el esquema de codificador y decodificador [5, 2, 35]. El codificador transforma la secuencia de entrada \((x_1, \dots, x_n)\) en una secuencia de representaciones continuas \(\mathbf{z} = (z_1, \dots, z_n)\). A partir de \(\mathbf{z}\), el decodificador genera la salida \((y_1, \dots, y_m)\) de a un símbolo por vez, en forma autorregresiva [10], es decir, cada símbolo generado se agrega a la entrada del paso siguiente. La figura 1 muestra el codificador a la izquierda y el decodificador a la derecha.

<figure class="bl-paper">
<img src="/assets/img/noticias/attention-is-all-you-need/figura-1-transformer.svg" alt="Arquitectura del Transformer. A la izquierda, el codificador: embedding de entrada más codificación posicional y una pila de N capas con atención multicabeza y red feed-forward, cada una seguida de suma y normalización. A la derecha, el decodificador: embedding de salida más codificación posicional y una pila de N capas con atención multicabeza enmascarada, atención multicabeza sobre la salida del codificador y red feed-forward, seguida de una capa lineal y softmax que dan las probabilidades de salida." width="580" height="752" loading="lazy">
<figcaption><strong>Figura 1.</strong> El Transformer: arquitectura del modelo. Adaptada de Vaswani et al. (2017), con los rótulos en castellano.</figcaption>
</figure>

### 3.1 Pilas del codificador y del decodificador

El codificador apila \(N = 6\) capas idénticas, cada una con dos subcapas. La primera es una autoatención multicabeza y la segunda, una red feed-forward que se aplica a cada posición por separado. Cada subcapa está envuelta por una conexión residual [11] seguida de una normalización de capa [1], de modo que su salida es

$$\mathrm{LayerNorm}(x + \mathrm{Sublayer}(x)),$$

donde \(\mathrm{Sublayer}(x)\) es la función que implementa la subcapa. Para que las sumas residuales sean posibles, todas las subcapas y las capas de embedding producen vectores de la misma dimensión, \(d_{\text{model}} = 512\).

El decodificador también apila \(N = 6\) capas y agrega a cada una una tercera subcapa, que aplica atención multicabeza sobre la salida del codificador. Además, la autoatención del decodificador se enmascara para que ninguna posición pueda mirar las siguientes. Como los embeddings de salida están desplazados una posición, la predicción de la posición \(i\) depende solo de las salidas conocidas en las posiciones anteriores a \(i\).

### 3.2 Atención

Una función de atención recibe una consulta y un conjunto de pares clave-valor, todos vectores, y devuelve una suma ponderada de los valores. El peso de cada valor surge de una función de compatibilidad entre la consulta y la clave correspondiente.

<figure class="bl-paper ancha">
<img src="/assets/img/noticias/attention-is-all-you-need/figura-2-atencion.svg" alt="A la izquierda, la atención por producto escalar escalado: Q y K entran a un producto matricial, siguen una escala, una máscara opcional y un softmax, y el resultado se multiplica por V. A la derecha, la atención multicabeza: V, K y Q pasan por proyecciones lineales, h atenciones por producto escalar escalado en paralelo, una concatenación y una proyección lineal final." width="660" height="450" loading="lazy">
<figcaption><strong>Figura 2.</strong> A la izquierda, la atención por producto escalar escalado. A la derecha, la atención multicabeza, que consiste en varias capas de atención en paralelo. Adaptada de Vaswani et al. (2017), con los rótulos en castellano.</figcaption>
</figure>

### 3.2.1 Atención por producto escalar escalado

Las consultas y las claves tienen dimensión \(d_k\) y los valores, dimensión \(d_v\). Se calcula el producto escalar de la consulta con cada clave, se divide por \(\sqrt{d_k}\) y se aplica softmax para obtener los pesos. En la práctica, las consultas se agrupan en una matriz \(Q\), y las claves y los valores en las matrices \(K\) y \(V\), de modo que todas las salidas se obtienen con una sola expresión:

$$\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V \tag{1}$$

Con \(n\) consultas y \(m\) pares clave-valor, \(Q \in \mathbb{R}^{n \times d_k}\), \(K \in \mathbb{R}^{m \times d_k}\) y \(V \in \mathbb{R}^{m \times d_v}\). La matriz \(QK^T\) tiene una fila por consulta y una columna por clave, el softmax se aplica fila por fila y el resultado tiene dimensión \(n \times d_v\).

Las dos funciones de atención más usadas eran la aditiva [2], que calcula la compatibilidad con una red feed-forward de una capa oculta, y la de producto escalar, que coincide con la ecuación (1) salvo por el factor \(\frac{1}{\sqrt{d_k}}\). Ambas tienen una complejidad teórica similar, pero la de producto escalar es mucho más rápida y ocupa menos memoria, porque se reduce a multiplicaciones de matrices muy optimizadas. Con \(d_k\) chico las dos funcionan parecido, y con \(d_k\) grande la aditiva supera al producto escalar sin escalar [3]. Los autores atribuyen esa diferencia a que los productos escalares crecen con \(d_k\) y llevan al softmax a zonas donde el gradiente es casi nulo, y por eso escalan por \(\frac{1}{\sqrt{d_k}}\).

Una nota al pie del artículo justifica el factor. Si las componentes de \(q\) y \(k\) son variables aleatorias independientes de media 0 y varianza 1, cada término \(q_i k_i\) tiene media 0 y varianza 1, y entonces

$$q \cdot k = \sum_{i=1}^{d_k} q_i k_i \quad \text{tiene media } 0 \text{ y varianza } d_k.$$

Dividir por \(\sqrt{d_k}\) devuelve la varianza a 1, cualquiera sea la dimensión.

### 3.2.2 Atención multicabeza

En lugar de una sola atención con vectores de dimensión \(d_{\text{model}}\), el modelo proyecta las consultas, las claves y los valores \(h\) veces, con proyecciones lineales aprendidas y distintas, a dimensiones \(d_k\), \(d_k\) y \(d_v\). Sobre cada proyección se calcula la atención en paralelo, y las \(h\) salidas se concatenan y se vuelven a proyectar (figura 2, derecha):

$$\begin{aligned}
\mathrm{MultiHead}(Q,K,V) &= \mathrm{Concat}(\mathrm{head_1}, \dots, \mathrm{head_h})W^O \\
\text{donde}\ \mathrm{head_i} &= \mathrm{Attention}(QW^Q_i, KW^K_i, VW^V_i)
\end{aligned}$$

Las proyecciones son matrices de parámetros \(W^Q_i \in \mathbb{R}^{d_{\text{model}} \times d_k}\), \(W^K_i \in \mathbb{R}^{d_{\text{model}} \times d_k}\), \(W^V_i \in \mathbb{R}^{d_{\text{model}} \times d_v}\) y \(W^O \in \mathbb{R}^{hd_v \times d_{\text{model}}}\). El artículo usa \(h = 8\) cabezas con \(d_k = d_v = d_{\text{model}}/h = 64\). Como \(h \cdot d_v = 8 \cdot 64 = 512 = d_{\text{model}}\), la concatenación vuelve a la dimensión del modelo, y el costo total queda cerca del de una sola cabeza con dimensión completa. La ventaja es que cada cabeza atiende a un subespacio de representación distinto, algo que una sola cabeza pierde al promediar.

### 3.2.3 Usos de la atención en el modelo

La atención multicabeza aparece en tres lugares de la figura 1.

- **Atención codificador-decodificador.** Las consultas vienen de la capa anterior del decodificador, y las claves y los valores, de la salida del codificador. Así, cada posición del decodificador puede atender a todas las posiciones de la entrada, como en los mecanismos de atención de los modelos secuencia a secuencia [38, 2, 9].
- **Autoatención del codificador.** Consultas, claves y valores salen de la salida de la capa anterior del codificador, y cada posición atiende a todas las posiciones de esa capa.
- **Autoatención del decodificador.** Cada posición atiende a las posiciones del decodificador hasta ella misma inclusive. Para preservar la propiedad autorregresiva, dentro de la atención por producto escalar escalado se llevan a \(-\infty\) las entradas del softmax que corresponden a conexiones no permitidas (la «Máscara» de la figura 2).

La máscara se puede escribir como una matriz \(M\) que se suma antes del softmax, con \(M_{ij} = 0\) si \(j \le i\) y \(M_{ij} = -\infty\) si \(j > i\):

$$\mathrm{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}} + M\right)V.$$

Como \(e^{-\infty} = 0\), las posiciones posteriores reciben peso nulo.

### 3.3 Redes feed-forward aplicadas por posición

Además de la atención, cada capa del codificador y del decodificador tiene una red feed-forward que se aplica a cada posición por separado y de la misma manera. Son dos transformaciones lineales con una activación ReLU en el medio:

$$\mathrm{FFN}(x) = \max(0, xW_1 + b_1)W_2 + b_2 \tag{2}$$

Los parámetros se comparten entre posiciones y cambian de una capa a otra, lo que equivale a dos convoluciones con núcleo de tamaño 1. La entrada y la salida tienen dimensión \(d_{\text{model}} = 512\) y la capa interna, \(d_{ff} = 2048\).

### 3.4 Embeddings y softmax

Como en otros modelos de transducción, embeddings aprendidos convierten los tokens de entrada y de salida en vectores de dimensión \(d_{\text{model}}\), y una transformación lineal seguida de softmax convierte la salida del decodificador en probabilidades para el próximo token. Las dos capas de embedding y la transformación lineal previa al softmax comparten la misma matriz de pesos, como en [30], y en las capas de embedding esos pesos se multiplican por \(\sqrt{d_{\text{model}}}\).

### 3.5 Codificación posicional

Sin recurrencia ni convoluciones, el modelo no tiene forma de saber en qué orden vienen los tokens. Por eso se suma a los embeddings, en la base de las dos pilas, una codificación posicional de la misma dimensión \(d_{\text{model}}\). Hay muchas opciones, aprendidas o fijas [9], y el artículo usa senos y cosenos de distintas frecuencias:

$$\begin{aligned}
PE_{(pos,2i)} &= \sin\!\left(pos/10000^{2i/d_{\text{model}}}\right) \\
PE_{(pos,2i+1)} &= \cos\!\left(pos/10000^{2i/d_{\text{model}}}\right)
\end{aligned}$$

donde \(pos\) es la posición e \(i\) es la dimensión. Cada dimensión corresponde a una sinusoide, y las longitudes de onda forman una progresión geométrica desde \(2\pi\) hasta \(10000 \cdot 2\pi\). Los autores eligieron esta función con la hipótesis de que facilitaría atender por posiciones relativas, ya que para cualquier desplazamiento fijo \(k\), \(PE_{pos+k}\) se puede expresar como una función lineal de \(PE_{pos}\).

El artículo no muestra esa función lineal. Con \(\omega_i = 1/10000^{2i/d_{\text{model}}}\) y las fórmulas del seno y del coseno de una suma, cada par de dimensiones \((2i, 2i+1)\) cumple

$$\begin{pmatrix} PE_{(pos+k,\,2i)} \\ PE_{(pos+k,\,2i+1)} \end{pmatrix} = \begin{pmatrix} \cos(\omega_i k) & \sin(\omega_i k) \\ -\sin(\omega_i k) & \cos(\omega_i k) \end{pmatrix} \begin{pmatrix} PE_{(pos,\,2i)} \\ PE_{(pos,\,2i+1)} \end{pmatrix},$$

es decir, desplazar \(k\) posiciones equivale a una rotación que depende de \(k\) pero no de \(pos\).

Los autores probaron también embeddings posicionales aprendidos [9] y obtuvieron resultados casi idénticos (tabla 3, fila E). Se quedaron con la versión sinusoidal porque podría permitir extrapolar a secuencias más largas que las vistas durante el entrenamiento.

## 4. Justificación de la autoatención

La sección compara la autoatención con las capas recurrentes y convolucionales para transformar una secuencia de longitud variable \((x_1, \dots, x_n)\) en otra de igual longitud \((z_1, \dots, z_n)\), con \(x_i, z_i \in \mathbb{R}^d\). Se usan tres criterios. El primero es la complejidad computacional total por capa. El segundo es cuánto del cómputo se puede paralelizar, medido como la cantidad mínima de operaciones secuenciales. El tercero es la longitud del camino que recorren las señales entre dos posiciones de la red, porque cuanto más corto es ese camino, más fácil resulta aprender dependencias de largo alcance [12].

<figure class="bl-paper">
<figcaption><strong>Tabla 1.</strong> Longitud máxima del camino, complejidad por capa y cantidad mínima de operaciones secuenciales para distintos tipos de capa. \(n\) es la longitud de la secuencia, \(d\) la dimensión de la representación, \(k\) el tamaño del núcleo de las convoluciones y \(r\) el tamaño del vecindario en la autoatención restringida.</figcaption>
<table>
<thead><tr><th>Tipo de capa</th><th>Complejidad por capa</th><th>Operaciones secuenciales</th><th>Longitud máxima del camino</th></tr></thead>
<tbody>
<tr><td>Autoatención</td><td>\(O(n^2 \cdot d)\)</td><td>\(O(1)\)</td><td>\(O(1)\)</td></tr>
<tr><td>Recurrente</td><td>\(O(n \cdot d^2)\)</td><td>\(O(n)\)</td><td>\(O(n)\)</td></tr>
<tr><td>Convolucional</td><td>\(O(k \cdot n \cdot d^2)\)</td><td>\(O(1)\)</td><td>\(O(\log_k(n))\)</td></tr>
<tr><td>Autoatención (restringida)</td><td>\(O(r \cdot n \cdot d)\)</td><td>\(O(1)\)</td><td>\(O(n/r)\)</td></tr>
</tbody>
</table>
</figure>

La autoatención conecta todas las posiciones con una cantidad constante de operaciones secuenciales, mientras que una capa recurrente necesita \(O(n)\). En costo, la autoatención es más barata que la recurrencia cuando \(n < d\), que es el caso habitual en traducción con representaciones por subpalabras como word-piece [38] y BPE [31]. Para secuencias muy largas, la autoatención se podría restringir a un vecindario de tamaño \(r\) alrededor de cada posición, a cambio de llevar el camino máximo a \(O(n/r)\), una línea que los autores dejan para trabajo futuro.

Una convolución con núcleo \(k < n\) no conecta todos los pares de posiciones, y para hacerlo hace falta apilar \(O(n/k)\) capas con núcleos contiguos u \(O(\log_k(n))\) con convoluciones dilatadas [18]. Las convoluciones son en general \(k\) veces más caras que las capas recurrentes. Las separables [6] bajan la complejidad a \(O(k \cdot n \cdot d + n \cdot d^2)\), pero aun con \(k = n\) igualan el costo de una capa de autoatención más una red feed-forward por posición, que es justamente la combinación del Transformer.

Como beneficio adicional, la autoatención puede dar modelos más interpretables. En el apéndice, varias cabezas muestran comportamientos asociados a la estructura sintáctica y semántica de las oraciones.

## 5. Entrenamiento

### 5.1 Datos y lotes

Para inglés-alemán se usó el conjunto estándar de WMT 2014, con unos 4,5 millones de pares de oraciones codificados con BPE [3] y un vocabulario compartido entre origen y destino de unos 37.000 tokens. Para inglés-francés se usó el conjunto de WMT 2014, mucho más grande, con 36 millones de oraciones y un vocabulario word-piece de 32.000 [38]. Los pares se agruparon en lotes por longitud aproximada, con unos 25.000 tokens de origen y 25.000 de destino por lote.

### 5.2 Hardware y cronograma

Todo se entrenó en una sola máquina con 8 GPU NVIDIA P100. Los modelos base tardaron unos 0,4 segundos por paso y se entrenaron 100.000 pasos, unas 12 horas. Los modelos grandes (última fila de la tabla 3) tardaron 1,0 segundo por paso y se entrenaron 300.000 pasos, 3,5 días.

### 5.3 Optimizador

Se usó Adam [20] con \(\beta_1 = 0{,}9\), \(\beta_2 = 0{,}98\) y \(\epsilon = 10^{-9}\), con una tasa de aprendizaje variable:

$$lrate = d_{\text{model}}^{-0.5} \cdot \min\!\left(step\_num^{-0.5},\ step\_num \cdot warmup\_steps^{-1.5}\right) \tag{3}$$

La tasa crece en forma lineal durante los primeros \(warmup\_steps\) pasos y después decrece en proporción a la inversa de la raíz cuadrada del número de paso, con \(warmup\_steps = 4000\). Los dos términos del mínimo se igualan en \(step\_num = warmup\_steps\), así que el pico es \((512 \cdot 4000)^{-0.5} \approx 7{,}0 \cdot 10^{-4}\).

### 5.4 Regularización

Se aplicaron tres formas de regularización. Con **dropout residual** [33], se aplica dropout a la salida de cada subcapa antes de sumarla a la entrada y normalizar, y también a la suma de embeddings y codificaciones posicionales en las dos pilas, con \(P_{drop} = 0{,}1\) en el modelo base. Con **suavizado de etiquetas** [36], de valor \(\epsilon_{ls} = 0{,}1\), el modelo aprende a ser menos categórico, lo que empeora la perplejidad pero mejora la exactitud y el BLEU.

## 6. Resultados

### 6.1 Traducción automática

<figure class="bl-paper">
<figcaption><strong>Tabla 2.</strong> El Transformer obtiene mejores BLEU que los modelos previos del estado del arte en las pruebas newstest2014 de inglés-alemán y de inglés-francés, con una fracción del costo de entrenamiento.</figcaption>
<table>
<thead>
<tr><th rowspan="2">Modelo</th><th colspan="2">BLEU</th><th colspan="2">Costo de entrenamiento (FLOPs)</th></tr>
<tr><th>EN-DE</th><th>EN-FR</th><th>EN-DE</th><th>EN-FR</th></tr>
</thead>
<tbody>
<tr><td>ByteNet [18]</td><td>23,75</td><td></td><td></td><td></td></tr>
<tr><td>Deep-Att + PosUnk [39]</td><td></td><td>39,2</td><td></td><td>\(1{,}0 \cdot 10^{20}\)</td></tr>
<tr><td>GNMT + RL [38]</td><td>24,6</td><td>39,92</td><td>\(2{,}3 \cdot 10^{19}\)</td><td>\(1{,}4 \cdot 10^{20}\)</td></tr>
<tr><td>ConvS2S [9]</td><td>25,16</td><td>40,46</td><td>\(9{,}6 \cdot 10^{18}\)</td><td>\(1{,}5 \cdot 10^{20}\)</td></tr>
<tr><td>MoE [32]</td><td>26,03</td><td>40,56</td><td>\(2{,}0 \cdot 10^{19}\)</td><td>\(1{,}2 \cdot 10^{20}\)</td></tr>
<tr><td>Deep-Att + PosUnk Ensemble [39]</td><td></td><td>40,4</td><td></td><td>\(8{,}0 \cdot 10^{20}\)</td></tr>
<tr><td>GNMT + RL Ensemble [38]</td><td>26,30</td><td>41,16</td><td>\(1{,}8 \cdot 10^{20}\)</td><td>\(1{,}1 \cdot 10^{21}\)</td></tr>
<tr><td>ConvS2S Ensemble [9]</td><td>26,36</td><td><strong>41,29</strong></td><td>\(7{,}7 \cdot 10^{19}\)</td><td>\(1{,}2 \cdot 10^{21}\)</td></tr>
<tr><td>Transformer (modelo base)</td><td>27,3</td><td>38,1</td><td colspan="2">\(\mathbf{3{,}3 \cdot 10^{18}}\)</td></tr>
<tr><td>Transformer (grande)</td><td><strong>28,4</strong></td><td><strong>41,8</strong></td><td colspan="2">\(2{,}3 \cdot 10^{19}\)</td></tr>
</tbody>
</table>
</figure>

En inglés-alemán, el Transformer grande supera por más de 2,0 puntos de BLEU a los mejores modelos publicados, incluidos los ensambles, y fija un nuevo máximo de 28,4 después de 3,5 días en 8 GPU P100. Incluso el modelo base supera a todos los modelos y ensambles previos, con una fracción de su costo. En inglés-francés, el modelo grande supera a todos los modelos individuales publicados con menos de un cuarto del costo del mejor modelo previo. Para esta tarea se usó \(P_{drop} = 0{,}1\) en lugar de 0,3. Conviene notar una inconsistencia del original. El texto de esta sección informa 41,0 de BLEU para inglés-francés, mientras que el resumen y la tabla 2 informan 41,8.

Para la evaluación, los modelos base promedian los últimos 5 puntos de control, guardados cada 10 minutos, y los grandes, los últimos 20. La decodificación usa búsqueda en haz con un haz de 4 y una penalización por longitud \(\alpha = 0{,}6\) [38], valores elegidos sobre el conjunto de desarrollo. La longitud máxima de la salida es la de la entrada más 50, con corte anticipado cuando es posible [38].

El costo de entrenamiento de la tabla 2 se estima como el producto del tiempo de entrenamiento, la cantidad de GPU y la capacidad sostenida de cada GPU en precisión simple, que el artículo toma como 2,8, 3,7, 6,0 y 9,5 TFLOPS para K80, K40, M40 y P100. Con esos valores se reproducen las dos cifras del Transformer. Para el modelo base, \(12\ \text{h} \cdot 8 \cdot 9{,}5\ \text{TFLOPS} \approx 3{,}3 \cdot 10^{18}\), y para el grande, \(3{,}5\ \text{días} \cdot 8 \cdot 9{,}5\ \text{TFLOPS} \approx 2{,}3 \cdot 10^{19}\).

### 6.2 Variantes del modelo

Para medir la importancia de cada componente, los autores variaron el modelo base y midieron el efecto en la traducción inglés-alemán sobre el conjunto de desarrollo newstest2013, con búsqueda en haz pero sin promediar puntos de control.

<figure class="bl-paper compacta">
<figcaption><strong>Tabla 3.</strong> Variantes de la arquitectura del Transformer. Los valores que no figuran son iguales a los del modelo base. Todas las métricas corresponden al conjunto de desarrollo de traducción inglés-alemán, newstest2013. Las perplejidades son por word-piece, según la codificación BPE, y no se deben comparar con perplejidades por palabra.</figcaption>
<table>
<thead>
<tr><th></th><th>\(N\)</th><th>\(d_{\text{model}}\)</th><th>\(d_{\text{ff}}\)</th><th>\(h\)</th><th>\(d_k\)</th><th>\(d_v\)</th><th>\(P_{drop}\)</th><th>\(\epsilon_{ls}\)</th><th>pasos de<br>entrenamiento</th><th>PPL<br>(dev)</th><th>BLEU<br>(dev)</th><th>parámetros<br>\(\times 10^6\)</th></tr>
</thead>
<tbody>
<tr><td>base</td><td>6</td><td>512</td><td>2048</td><td>8</td><td>64</td><td>64</td><td>0,1</td><td>0,1</td><td>100K</td><td>4,92</td><td>25,8</td><td>65</td></tr>
<tr><td rowspan="4">(A)</td><td></td><td></td><td></td><td>1</td><td>512</td><td>512</td><td></td><td></td><td></td><td>5,29</td><td>24,9</td><td></td></tr>
<tr><td></td><td></td><td></td><td>4</td><td>128</td><td>128</td><td></td><td></td><td></td><td>5,00</td><td>25,5</td><td></td></tr>
<tr><td></td><td></td><td></td><td>16</td><td>32</td><td>32</td><td></td><td></td><td></td><td>4,91</td><td>25,8</td><td></td></tr>
<tr><td></td><td></td><td></td><td>32</td><td>16</td><td>16</td><td></td><td></td><td></td><td>5,01</td><td>25,4</td><td></td></tr>
<tr><td rowspan="2">(B)</td><td></td><td></td><td></td><td></td><td>16</td><td></td><td></td><td></td><td></td><td>5,16</td><td>25,1</td><td>58</td></tr>
<tr><td></td><td></td><td></td><td></td><td>32</td><td></td><td></td><td></td><td></td><td>5,01</td><td>25,4</td><td>60</td></tr>
<tr><td rowspan="7">(C)</td><td>2</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>6,11</td><td>23,7</td><td>36</td></tr>
<tr><td>4</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>5,19</td><td>25,3</td><td>50</td></tr>
<tr><td>8</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>4,88</td><td>25,5</td><td>80</td></tr>
<tr><td></td><td>256</td><td></td><td></td><td>32</td><td>32</td><td></td><td></td><td></td><td>5,75</td><td>24,5</td><td>28</td></tr>
<tr><td></td><td>1024</td><td></td><td></td><td>128</td><td>128</td><td></td><td></td><td></td><td>4,66</td><td>26,0</td><td>168</td></tr>
<tr><td></td><td></td><td>1024</td><td></td><td></td><td></td><td></td><td></td><td></td><td>5,12</td><td>25,4</td><td>53</td></tr>
<tr><td></td><td></td><td>4096</td><td></td><td></td><td></td><td></td><td></td><td></td><td>4,75</td><td>26,2</td><td>90</td></tr>
<tr><td rowspan="4">(D)</td><td></td><td></td><td></td><td></td><td></td><td></td><td>0,0</td><td></td><td></td><td>5,77</td><td>24,6</td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td>0,2</td><td></td><td></td><td>4,95</td><td>25,5</td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>0,0</td><td></td><td>4,67</td><td>25,3</td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td>0,2</td><td></td><td>5,47</td><td>25,7</td><td></td></tr>
<tr><td>(E)</td><td colspan="8">embedding posicional en lugar de sinusoides</td><td></td><td>4,92</td><td>25,7</td><td></td></tr>
<tr><td>grande</td><td>6</td><td>1024</td><td>4096</td><td>16</td><td></td><td></td><td>0,3</td><td></td><td>300K</td><td><strong>4,33</strong></td><td><strong>26,4</strong></td><td>213</td></tr>
</tbody>
</table>
</figure>

Las filas (A) cambian la cantidad de cabezas y las dimensiones de claves y valores manteniendo constante el cómputo, como en la sección 3.2.2. Con una sola cabeza, el BLEU queda 0,9 puntos por debajo de la mejor configuración, y con demasiadas cabezas también cae. Las filas (B) muestran que achicar \(d_k\) empeora el modelo, lo que sugiere que determinar la compatibilidad no es trivial y que una función más elaborada que el producto escalar podría ayudar. Las filas (C) y (D) confirman que los modelos más grandes rinden mejor y que el dropout es muy útil contra el sobreajuste. La fila (E) reemplaza la codificación sinusoidal por embeddings posicionales aprendidos [9], con resultados casi idénticos a los del modelo base.

### 6.3 Análisis sintáctico de constituyentes en inglés

Para ver si el Transformer generaliza a otras tareas, los autores lo probaron en análisis sintáctico de constituyentes. La tarea tiene dos dificultades particulares, una salida con fuertes restricciones estructurales y bastante más larga que la entrada, y además los modelos secuencia a secuencia con RNN no habían alcanzado el estado del arte con pocos datos [37].

Se entrenó un Transformer de 4 capas con \(d_{model} = 1024\) sobre la porción del Wall Street Journal (WSJ) del Penn Treebank [25], unas 40.000 oraciones de entrenamiento. También se entrenó en un escenario semisupervisado, con los corpus de alta confianza y de BerkeleyParser de [37], de unos 17 millones de oraciones. El vocabulario fue de 16.000 tokens en el escenario con solo WSJ y de 32.000 en el semisupervisado. Solo se ajustaron, con pocos experimentos sobre la sección 22 (desarrollo), el dropout de atención y residual, la tasa de aprendizaje y el tamaño del haz. El resto de los parámetros quedó igual que en el modelo base de inglés-alemán. En la inferencia, la longitud máxima de la salida se llevó a la de la entrada más 300, con un haz de 21 y \(\alpha = 0{,}3\) en los dos escenarios.

<figure class="bl-paper">
<figcaption><strong>Tabla 4.</strong> El Transformer generaliza bien al análisis sintáctico de constituyentes en inglés (resultados sobre la sección 23 del WSJ).</figcaption>
<table>
<thead><tr><th>Analizador</th><th>Entrenamiento</th><th>F1 en WSJ 23</th></tr></thead>
<tbody>
<tr><td>Vinyals &amp; Kaiser et al. (2014) [37]</td><td>solo WSJ, discriminativo</td><td>88,3</td></tr>
<tr><td>Petrov et al. (2006) [29]</td><td>solo WSJ, discriminativo</td><td>90,4</td></tr>
<tr><td>Zhu et al. (2013) [40]</td><td>solo WSJ, discriminativo</td><td>90,4</td></tr>
<tr><td>Dyer et al. (2016) [8]</td><td>solo WSJ, discriminativo</td><td>91,7</td></tr>
<tr><td>Transformer (4 capas)</td><td>solo WSJ, discriminativo</td><td>91,3</td></tr>
<tr><td>Zhu et al. (2013) [40]</td><td>semisupervisado</td><td>91,3</td></tr>
<tr><td>Huang &amp; Harper (2009) [14]</td><td>semisupervisado</td><td>91,3</td></tr>
<tr><td>McClosky et al. (2006) [26]</td><td>semisupervisado</td><td>92,1</td></tr>
<tr><td>Vinyals &amp; Kaiser et al. (2014) [37]</td><td>semisupervisado</td><td>92,1</td></tr>
<tr><td>Transformer (4 capas)</td><td>semisupervisado</td><td>92,7</td></tr>
<tr><td>Luong et al. (2015) [23]</td><td>multitarea</td><td>93,0</td></tr>
<tr><td>Dyer et al. (2016) [8]</td><td>generativo</td><td>93,3</td></tr>
</tbody>
</table>
</figure>

Sin ajustes específicos para la tarea, el modelo supera a todos los modelos publicados salvo la Recurrent Neural Network Grammar [8]. A diferencia de los modelos secuencia a secuencia con RNN [37], el Transformer supera a BerkeleyParser [29] aun entrenando solo con las 40.000 oraciones de WSJ.

## 7. Conclusión

El Transformer es el primer modelo de transducción de secuencias basado por completo en atención, en el que la autoatención multicabeza reemplaza a las capas recurrentes de las arquitecturas de codificador y decodificador. En traducción se entrena mucho más rápido que las arquitecturas recurrentes o convolucionales y fija un nuevo estado del arte en inglés-alemán e inglés-francés de WMT 2014. En la primera tarea, el mejor modelo supera incluso a todos los ensambles publicados.

Como trabajo futuro, los autores anuncian la aplicación a otras tareas y a modalidades distintas del texto, el estudio de mecanismos de atención locales y restringidos para manejar entradas y salidas grandes como imágenes, audio y video, y una generación menos secuencial. El código de entrenamiento y evaluación se publicó en [tensor2tensor](https://github.com/tensorflow/tensor2tensor). El artículo agradece a Nal Kalchbrenner y a Stephan Gouws por sus comentarios, correcciones e inspiración.

## Visualizaciones de la atención (apéndice)

El apéndice del original muestra tres ejemplos de la autoatención del codificador en la capa 5 de 6. Cada figura dibuja una oración en inglés dos veces, una frente a la otra, y une las palabras con líneas cuyo grosor indica el peso de la atención y cuyo color identifica la cabeza.

<figure class="bl-paper ancha">
<a href="/assets/img/noticias/attention-is-all-you-need/figura-3-visualizacion.png"><picture><source srcset="/assets/img/noticias/attention-is-all-you-need/figura-3-visualizacion.webp" type="image/webp"><img src="/assets/img/noticias/attention-is-all-you-need/figura-3-visualizacion.png" alt="La oración It is in this spirit that a majority of American governments have passed new laws since 2009 making the registration or voting process more difficult, escrita dos veces. Desde la palabra making salen líneas de varios colores hacia more y difficult, y otras más tenues hacia laws, 2009, making y EOS." width="1133" height="575" loading="lazy"></picture></a>
<figcaption><strong>Figura 3.</strong> Varias cabezas atienden desde el verbo <em>making</em> a una dependencia lejana y completan la frase <em>making… more difficult</em>. Solo se muestran las atenciones que salen de <em>making</em>, y cada color corresponde a una cabeza. Tomada de Vaswani et al. (2017).</figcaption>
</figure>

<figure class="bl-paper">
<a href="/assets/img/noticias/attention-is-all-you-need/figura-4-visualizacion.png"><picture><source srcset="/assets/img/noticias/attention-is-all-you-need/figura-4-visualizacion.webp" type="image/webp"><img src="/assets/img/noticias/attention-is-all-you-need/figura-4-visualizacion.png" alt="Dos paneles con la oración The Law will never be perfect, but its application should be just - this is what we are missing, in my opinion, escrita dos veces. Arriba, muchas líneas violetas entre las palabras. Abajo, desde its salen solo dos líneas, hacia Law y hacia application." width="1094" height="1244" loading="lazy"></picture></a>
<figcaption><strong>Figura 4.</strong> Dos cabezas de la capa 5 que parecen intervenir en la resolución de anáforas. Arriba, todas las atenciones de la cabeza 5. Abajo, solo las que salen de la palabra <em>its</em> en las cabezas 5 y 6, que se concentran casi por completo en <em>Law</em> y <em>application</em>. Tomada de Vaswani et al. (2017).</figcaption>
</figure>

<figure class="bl-paper">
<a href="/assets/img/noticias/attention-is-all-you-need/figura-5-visualizacion.png"><picture><source srcset="/assets/img/noticias/attention-is-all-you-need/figura-5-visualizacion.webp" type="image/webp"><img src="/assets/img/noticias/attention-is-all-you-need/figura-5-visualizacion.png" alt="Dos paneles con la misma oración escrita dos veces. Arriba, las atenciones de una cabeza en verde; abajo, las de otra cabeza en rojo, con patrones de líneas distintos." width="1094" height="1178" loading="lazy"></picture></a>
<figcaption><strong>Figura 5.</strong> Dos cabezas distintas de la autoatención del codificador en la capa 5, con comportamientos asociados a la estructura de la oración. Según los autores, las cabezas aprendieron claramente a resolver tareas diferentes. Tomada de Vaswani et al. (2017).</figcaption>
</figure>

## Referencias

La numeración es la del original, que es la que usan las citas de esta entrada.

<details>
<summary>Las 40 referencias del artículo</summary>
<ol>
<li>Jimmy Lei Ba, Jamie Ryan Kiros y Geoffrey E. Hinton. Layer normalization. arXiv:1607.06450, 2016.</li>
<li>Dzmitry Bahdanau, Kyunghyun Cho y Yoshua Bengio. Neural machine translation by jointly learning to align and translate. CoRR, abs/1409.0473, 2014.</li>
<li>Denny Britz, Anna Goldie, Minh-Thang Luong y Quoc V. Le. Massive exploration of neural machine translation architectures. CoRR, abs/1703.03906, 2017.</li>
<li>Jianpeng Cheng, Li Dong y Mirella Lapata. Long short-term memory-networks for machine reading. arXiv:1601.06733, 2016.</li>
<li>Kyunghyun Cho, Bart van Merrienboer, Caglar Gulcehre, Fethi Bougares, Holger Schwenk y Yoshua Bengio. Learning phrase representations using RNN encoder-decoder for statistical machine translation. CoRR, abs/1406.1078, 2014.</li>
<li>Francois Chollet. Xception: Deep learning with depthwise separable convolutions. arXiv:1610.02357, 2016.</li>
<li>Junyoung Chung, Çaglar Gülçehre, Kyunghyun Cho y Yoshua Bengio. Empirical evaluation of gated recurrent neural networks on sequence modeling. CoRR, abs/1412.3555, 2014.</li>
<li>Chris Dyer, Adhiguna Kuncoro, Miguel Ballesteros y Noah A. Smith. Recurrent neural network grammars. En Proc. of NAACL, 2016.</li>
<li>Jonas Gehring, Michael Auli, David Grangier, Denis Yarats y Yann N. Dauphin. Convolutional sequence to sequence learning. arXiv:1705.03122v2, 2017.</li>
<li>Alex Graves. Generating sequences with recurrent neural networks. arXiv:1308.0850, 2013.</li>
<li>Kaiming He, Xiangyu Zhang, Shaoqing Ren y Jian Sun. Deep residual learning for image recognition. En Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pp. 770–778, 2016.</li>
<li>Sepp Hochreiter, Yoshua Bengio, Paolo Frasconi y Jürgen Schmidhuber. Gradient flow in recurrent nets: the difficulty of learning long-term dependencies, 2001.</li>
<li>Sepp Hochreiter y Jürgen Schmidhuber. Long short-term memory. Neural Computation, 9(8):1735–1780, 1997.</li>
<li>Zhongqiang Huang y Mary Harper. Self-training PCFG grammars with latent annotations across languages. En Proceedings of the 2009 Conference on Empirical Methods in Natural Language Processing, pp. 832–841. ACL, agosto de 2009.</li>
<li>Rafal Jozefowicz, Oriol Vinyals, Mike Schuster, Noam Shazeer y Yonghui Wu. Exploring the limits of language modeling. arXiv:1602.02410, 2016.</li>
<li>Łukasz Kaiser y Samy Bengio. Can active memory replace attention? En Advances in Neural Information Processing Systems (NIPS), 2016.</li>
<li>Łukasz Kaiser e Ilya Sutskever. Neural GPUs learn algorithms. En International Conference on Learning Representations (ICLR), 2016.</li>
<li>Nal Kalchbrenner, Lasse Espeholt, Karen Simonyan, Aaron van den Oord, Alex Graves y Koray Kavukcuoglu. Neural machine translation in linear time. arXiv:1610.10099v2, 2017.</li>
<li>Yoon Kim, Carl Denton, Luong Hoang y Alexander M. Rush. Structured attention networks. En International Conference on Learning Representations, 2017.</li>
<li>Diederik Kingma y Jimmy Ba. Adam: A method for stochastic optimization. En ICLR, 2015.</li>
<li>Oleksii Kuchaiev y Boris Ginsburg. Factorization tricks for LSTM networks. arXiv:1703.10722, 2017.</li>
<li>Zhouhan Lin, Minwei Feng, Cicero Nogueira dos Santos, Mo Yu, Bing Xiang, Bowen Zhou y Yoshua Bengio. A structured self-attentive sentence embedding. arXiv:1703.03130, 2017.</li>
<li>Minh-Thang Luong, Quoc V. Le, Ilya Sutskever, Oriol Vinyals y Lukasz Kaiser. Multi-task sequence to sequence learning. arXiv:1511.06114, 2015.</li>
<li>Minh-Thang Luong, Hieu Pham y Christopher D. Manning. Effective approaches to attention-based neural machine translation. arXiv:1508.04025, 2015.</li>
<li>Mitchell P. Marcus, Mary Ann Marcinkiewicz y Beatrice Santorini. Building a large annotated corpus of English: The Penn Treebank. Computational Linguistics, 19(2):313–330, 1993.</li>
<li>David McClosky, Eugene Charniak y Mark Johnson. Effective self-training for parsing. En Proceedings of the Human Language Technology Conference of the NAACL, Main Conference, pp. 152–159. ACL, junio de 2006.</li>
<li>Ankur Parikh, Oscar Täckström, Dipanjan Das y Jakob Uszkoreit. A decomposable attention model. En Empirical Methods in Natural Language Processing, 2016.</li>
<li>Romain Paulus, Caiming Xiong y Richard Socher. A deep reinforced model for abstractive summarization. arXiv:1705.04304, 2017.</li>
<li>Slav Petrov, Leon Barrett, Romain Thibaux y Dan Klein. Learning accurate, compact, and interpretable tree annotation. En Proceedings of the 21st International Conference on Computational Linguistics and 44th Annual Meeting of the ACL, pp. 433–440. ACL, julio de 2006.</li>
<li>Ofir Press y Lior Wolf. Using the output embedding to improve language models. arXiv:1608.05859, 2016.</li>
<li>Rico Sennrich, Barry Haddow y Alexandra Birch. Neural machine translation of rare words with subword units. arXiv:1508.07909, 2015.</li>
<li>Noam Shazeer, Azalia Mirhoseini, Krzysztof Maziarz, Andy Davis, Quoc Le, Geoffrey Hinton y Jeff Dean. Outrageously large neural networks: The sparsely-gated mixture-of-experts layer. arXiv:1701.06538, 2017.</li>
<li>Nitish Srivastava, Geoffrey E. Hinton, Alex Krizhevsky, Ilya Sutskever y Ruslan Salakhutdinov. Dropout: a simple way to prevent neural networks from overfitting. Journal of Machine Learning Research, 15(1):1929–1958, 2014.</li>
<li>Sainbayar Sukhbaatar, Arthur Szlam, Jason Weston y Rob Fergus. End-to-end memory networks. En C. Cortes, N. D. Lawrence, D. D. Lee, M. Sugiyama y R. Garnett (eds.), Advances in Neural Information Processing Systems 28, pp. 2440–2448. Curran Associates, 2015.</li>
<li>Ilya Sutskever, Oriol Vinyals y Quoc V. Le. Sequence to sequence learning with neural networks. En Advances in Neural Information Processing Systems, pp. 3104–3112, 2014.</li>
<li>Christian Szegedy, Vincent Vanhoucke, Sergey Ioffe, Jonathon Shlens y Zbigniew Wojna. Rethinking the inception architecture for computer vision. CoRR, abs/1512.00567, 2015.</li>
<li>Vinyals &amp; Kaiser, Koo, Petrov, Sutskever y Hinton. Grammar as a foreign language. En Advances in Neural Information Processing Systems, 2015.</li>
<li>Yonghui Wu, Mike Schuster, Zhifeng Chen, Quoc V. Le, Mohammad Norouzi, Wolfgang Macherey, Maxim Krikun, Yuan Cao, Qin Gao, Klaus Macherey et al. Google's neural machine translation system: Bridging the gap between human and machine translation. arXiv:1609.08144, 2016.</li>
<li>Jie Zhou, Ying Cao, Xuguang Wang, Peng Li y Wei Xu. Deep recurrent models with fast-forward connections for neural machine translation. CoRR, abs/1606.04199, 2016.</li>
<li>Muhua Zhu, Yue Zhang, Wenliang Chen, Min Zhang y Jingbo Zhu. Fast and accurate shift-reduce constituent parsing. En Proceedings of the 51st Annual Meeting of the ACL (Volume 1: Long Papers), pp. 434–443. ACL, agosto de 2013.</li>
</ol>
</details>

## Fuente y créditos

Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser e Illia Polosukhin. Attention Is All You Need. En Advances in Neural Information Processing Systems 30 (NIPS 2017). [arXiv:1706.03762](https://arxiv.org/abs/1706.03762).

Las tablas y las figuras se reproducen con el permiso que Google otorga en la primera página del artículo para usarlas en trabajos académicos o periodísticos con la atribución correspondiente. Las figuras 1 y 2 se redibujaron con los rótulos traducidos. Las figuras 3 a 5 son recortes del PDF de arXiv (versión 7), sin cambios; al tocarlas se abren en tamaño completo.
