# Revisión narrativa: desnaturalización de proteínas del suero en el tratamiento térmico de la leche

**Fecha**: 2026-11-03 · **Modo**: `lit-review` (revisión narrativa/integrativa, ARS `deep-research`) · **Fuente de búsqueda**: OpenAlex · **Verificación**: Crossref

**Propósito**: reunir papers abiertos para alimentar la comparación MMD (Fase 4) con tablas de temperatura, tiempo y respuesta de desnaturalización, dentro de la etapa 5 del proceso de leche entera (HTST / UHT).

> **Alcance de lectura**: se leyó solo el **abstract** de cada paper. Nada aquí confirma que un paper traiga las tablas necesarias; eso se verifica al pasarlo por la Fase 1 del pipeline. Los "Method weaknesses" quedan como *not assessed* por la misma razón.

## 1. Pregunta guía y criterios

**Pregunta**: ¿qué papers reportan cómo la temperatura y el tiempo de tratamiento térmico de la leche (HTST/UHT) cambian la desnaturalización de β-lactoglobulina y α-lactalbúmina, con datos que se puedan tabular?

| Criterio | Incluir | Excluir |
|---|---|---|
| Sistema | Leche bovina (entera o descremada); como apoyo, otras especies o sistemas modelo con las mismas variables | Quesos, yogur o ingredientes en polvo sin dato de desnaturalización; proteínas ajenas al suero (lactoferrina sola) |
| Variables | Temperatura y tiempo de retención + respuesta de desnaturalización (β-lg, α-la) o indicador de severidad (furosina, lactulosa) | Tratamientos no térmicos (alta presión, pulsos eléctricos) |
| Tipo | Artículo de acceso abierto, inglés, desde 2000 | Capítulos, tesis, abstracts de congreso |
| Verificación | DOI confirmado en Crossref | Referencias que no se pueden confirmar |

## 2. Estrategia de búsqueda

OpenAlex (`title_and_abstract.search`), filtros: acceso abierto, tipo artículo, desde 2000-01-01, inglés. Búsqueda del 2026-11-03.

| Consulta | Resultados |
|---|---|
| Q1 `("beta-lactoglobulin" OR "β-lactoglobulin" OR "whey protein") AND denaturation AND milk AND (kinetics OR "heat treatment") AND temperature` | 53 |
| Q2 `denaturation AND "whey proteins" AND milk AND (UHT OR "direct steam" OR "indirect heating" OR "steam injection")` | 22 |
| Q3 `lactoglobulin AND lactalbumin AND denaturation AND milk AND heating` | 16 |
| Q4 `("whey protein denaturation" OR "beta-lactoglobulin denaturation") AND (pasteurization OR pasteurisation OR HTST) AND milk` | 11 |
| Q5 `denaturation AND lactoglobulin AND milk AND heating AND (temperature OR time)` | 17 |
| Q6 `("whey protein" OR "beta-lactoglobulin") AND denaturation AND (furosine OR lactulose OR "Maillard") AND milk AND "heat treatment"` | 5 |
| Q7 `("whey protein" OR "whey proteins") AND denaturation AND milk AND (heat OR thermal)` | 155 |

**Flujo**: 135 registros únicos → 93 tras filtro de palabras clave sobre título y abstract (leche, desnaturalización, proteínas del suero, temperatura o tiempo) → ~32 abstracts leídos → **24 incluidos** (6 de ajuste alto, 14 de apoyo, 4 revisiones) → 23 verificados por DOI en Crossref (títulos coinciden) y 1 sin DOI, confirmado solo en OpenAlex.

**Limitaciones de la búsqueda**: una sola base (OpenAlex); solo acceso abierto; la búsqueda por texto puede perder papers que usan otros términos (p. ej. "whey protein nitrogen index"). Los papers de 1980–2000 sobre cinética clásica de β-lg no entran por el filtro de fecha.

## 3. Tabla resumen

| # | Referencia corta | Sistema | T / tiempo mencionados | Ajuste Fase 4 |
|---|---|---|---|---|
| 1 | Akkerman (2016) | Leche descremada, escala piloto; intercambiador de placas (PHE), tubul | T de calentamiento, tiempo de retención, método de calentamiento, % desnaturalización de β | Alto |
| 2 | Hammershøj (2010) | Leche descremada y leche entera sin estandarizar; infusión instantánea | T de infusión 72–120 °C, tiempo de retención 100–700 ms (indirecto: 72 °C/15 s y 85 °C/30  | Alto |
| 3 | Ding (2023) | Leche bovina; DSI-IUHT vs HTST vs UHT indirecta | DSI-IUHT 143 °C/1–2 s; HTST 75 y 85 °C/15 s; IND-UHT 143 °C/3–4 s; tasa de desnaturalizaci | Alto |
| 4 | Li (2026) | Leche bovina; INF (infusión instantánea) vs pasteurización convenciona | INF 145–155 °C/0.09 s; 75–95 °C/15 s; UHT 135 °C/5 s; retención de β-lg y α-la nativas, la | Alto |
| 5 | Zhu (2012) | Leche bovina descremada calentada en laboratorio | T de calentamiento (55 °C a 95 °C, 5 min), % desnaturalización por proteína (BSA, α-la, β- | Alto |
| 6 | Villamiel et al. (2000) | Leche, planta industrial UHT indirecta | HTST 105–125 °C, 2 s; β-lg, lactulosa, furosina | Alto |
| 7 | Pan (2022) | Leche descremada de oveja (otra especie) | T 67.5–90 °C, tiempo 0.5–30 min, cinética de desnaturalización de β-LG y α-LA, asociación  | Medio |
| 8 | Halabi (2020) | Fórmulas infantiles modelo (1.3 % de proteína de leche de vaca) | T 67.5–80 °C, cinética de desnaturalización de α-la, β-lg y lactoferrina por cromatografía | Medio |
| 9 | Petit (2011) | Concentrados de lactosuero simulados (53.3 g/L de β-lg) con Ca añadido | T < 100 °C, concentración de Ca (0, 66, 132, 264 mg/kg), orden de reacción, energía de act | Medio |
| 10 | Mi (2023) | Leche de yak esterilizada por DSI | Valor z de esporas de Geobacillus stearothermophilus = 5.88 °C; > 153.86 °C por 0.116 s da | Medio |
| 11 | Meng (2024) | Leche; UHT directa nueva (D-UHT) vs UHT indirecta (ID-UHT) | D-UHT 155 °C/0.5 s vs ID-UHT; tamaño de partícula, desnaturalización de proteínas del suer | Medio |
| 12 | Mejares (2023) | Mezclas de leche descremada de búfala y bovina (0:100 a 100:0) | T 80, 85, 90, 95 °C por 5 min; pH, viscosidad, tamaño de partícula, desnaturalización de p | Medio |
| 13 | Li (2019) | Leche bovina por estación (sistema de partos estacionales, Nueva Zelan | Calentamiento a 90 °C/6 min vs UHT 140 °C/5 s; composición, calcio, glóbulo graso, desnatu | Medio |
| 14 | Xiong (2020) | Leche bovina descremada | T 65, 70, 75, 80, 85 °C por 30 min; retención de proteínas antibacterianas nativas (lactof | Bajo-Medio |
| 15 | Lin (2018) | Concentrado de proteína de leche (MPC) a partir de leche descremada | Tratamiento de la leche 72 °C/15 s vs 85 °C/30 s; desnaturalización de proteínas del suero | Medio |
| 16 | Fetahagic (2002) | Leche descremada reconstituida (8 %, 11 %, 8 % + 3 % suero desminerali | 85, 90, 95 °C por 10 min; nitrógeno en el suero (mg %), desnaturalización de proteínas del | Bajo-Medio |
| 17 | Autores n/d (2016) | Leche descremada de vaca y de búfala | 70–90 °C instantáneo; distribución de nitrógeno, desnaturalización de proteínas del suero, | Bajo-Medio |
| 18 | Haas (2025) | Leche cruda y lactosuero dulce, pasteurización HTST a escala comercial | Solubilidad a pH 4.6, hidrofobicidad (ANS), ELISA, PAGE; leche cruda, pasteurizada, suero  | Bajo-Medio |
| 19 | Lamb (2013) | Leche; calentamiento con medición óptica | Retrodispersión óptica como medida de la desnaturalización térmica de β-lg y otras proteín | Medio |
| 20 | Chen (2005) | Leches procesadas y en polvo de distintas marcas | Electroforesis nativa y dicroísmo circular; ≈ 90 % de pérdida y desnaturalización de β-lg  | Bajo-Medio |

## 4. Bibliografía anotada

### 4.1 Ajuste alto (leche bovina, T × tiempo × desnaturalización)

**1. Akkerman, M., Rauh, V., Christensen, M., Johansen, L., Hammershøj, M., & Larsen, L. (2016). Effect of heating strategies on whey protein denaturation—Revisited by liquid chromatography quadrupole time-of-flight mass spectrometry. *Journal of Dairy Science*, *99*(1), 152-166. https://doi.org/10.3168/jds.2015-9924**
- **Sistema**: Leche descremada, escala piloto; intercambiador de placas (PHE), tubular (THE) e inyección directa de vapor (DSI)
- **Variables que menciona el abstract**: T de calentamiento, tiempo de retención, método de calentamiento, % desnaturalización de β-lg y α-la (LC/MS Q-TOF), propiedades de coagulación con cuajo
- **Hallazgo / nota**: La desnaturalización aumenta con T y tiempo de retención en los tres métodos; DSI da menos desnaturalización que PHE y THE. Alta desnaturalización a T > 100 °C con PHE/THE.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S002203021500764X/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**2. HAMMERSHØJ, M., HOUGAARD, A.B., VESTERGAARD, J.S., POULSEN, O., & IPSEN, R.H. (2010). Instant infusion pasteurisation of bovine milk. II. Effects on indigenous milk enzymes activity and whey protein denaturation. *International Journal of Dairy Technology*, *63*(2), 197-208. https://doi.org/10.1111/j.1471-0307.2010.00583.x**
- **Sistema**: Leche descremada y leche entera sin estandarizar; infusión instantánea vs calentamiento indirecto
- **Variables que menciona el abstract**: T de infusión 72–120 °C, tiempo de retención 100–700 ms (indirecto: 72 °C/15 s y 85 °C/30 s), actividad de enzimas indígenas (fosfatasa alcalina, lactoperoxidasa, xantina oxidasa, GGT), % desnaturalización de β-lg, pH, tamaño de glóbulo graso
- **Hallazgo / nota**: La T de infusión determina la inactivación; la desnaturalización de β-lg sube con la T y es mayor en leche entera sin estandarizar que en descremada. Es el único de la lista con leche entera explícita en el abstract.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/j.1471-0307.2010.00583.x
- **Method weaknesses**: not assessed (read scope: abstract_only)

**3. Ding, H., Han, Z., Wang, B., Wang, Y., Ran, Y., Zhang, L., Li, Y., Lu, C., Lu, X., & Ma, L. (2023). Effect of Direct Steam Injection and Instantaneous Ultra-High-Temperature (DSI-IUHT) Sterilization on the Physicochemical Quality and Volatile Flavor Components of Milk. *Molecules*, *28*(8), 3543. https://doi.org/10.3390/molecules28083543**
- **Sistema**: Leche bovina; DSI-IUHT vs HTST vs UHT indirecta
- **Variables que menciona el abstract**: DSI-IUHT 143 °C/1–2 s; HTST 75 y 85 °C/15 s; IND-UHT 143 °C/3–4 s; tasa de desnaturalización de proteínas del suero (WPD), tamaño de partícula, viscosidad aparente, compuestos volátiles
- **Hallazgo / nota**: La WPD de la leche DSI-IUHT fue 27.52 % menor que la de IND-UHT. Aporta una comparación directa HTST / UHT directa / UHT indirecta.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: https://www.mdpi.com/1420-3049/28/8/3543/pdf?version=1681814572
- **Method weaknesses**: not assessed (read scope: abstract_only)

**4. Li, J., Kang, Z., Sheng, N., Yao, H., Feng, X., Lu, H., Hettinga, K., Zhang, L., & Zhou, P. (2026). The Impact of Instantaneous Ultra-High Temperature (INF) Versus Conventional Thermal Processing on Bovine Milk: Nutritional and Physicochemical Perspectives. *Foods*, *15*(5), 959. https://doi.org/10.3390/foods15050959**
- **Sistema**: Leche bovina; INF (infusión instantánea) vs pasteurización convencional vs UHT
- **Variables que menciona el abstract**: INF 145–155 °C/0.09 s; 75–95 °C/15 s; UHT 135 °C/5 s; retención de β-lg y α-la nativas, lactoferrina, IgG, furosina, vitamina B2
- **Hallazgo / nota**: En INF la α-la queda casi nativa y la β-lg nativa ≈ 83 % respecto a leche cruda; furosina ≈ 6–7 (INF), 15 (95 °C/15 s) y 67 (UHT) mg/100 g de proteína. Ofrece indicador de severidad (furosina) junto con T y tiempo.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: https://www.mdpi.com/2304-8158/15/5/959/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**5. Zhu, X.X., Yu, J.H., Zhao, Z., Liu, X.H., & Li, Q.Q. (2012). Distinction of Different Heat-Treated Skim Milk by RP-HPLC of their Whey Proteins. *Advanced Materials Research*, *468-471*, 1482-1485. https://doi.org/10.4028/www.scientific.net/amr.468-471.1482**
- **Sistema**: Leche bovina descremada calentada en laboratorio
- **Variables que menciona el abstract**: T de calentamiento (55 °C a 95 °C, 5 min), % desnaturalización por proteína (BSA, α-la, β-lg A y B; RP-HPLC)
- **Hallazgo / nota**: β-lg A y B desnaturalizadas ≤ 10 % a 55–65 °C y perdidas por completo a 95 °C/5 min; la BSA es la menos termoestable y la α-la la más. Serie de T con respuesta por proteína.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: https://doi.org/10.4028/www.scientific.net/amr.468-471.1482
- **Method weaknesses**: not assessed (read scope: abstract_only)

**6. Villamiel, M., Vázquez, A., Morais, F., & Corzo, N. (2000). Chemical changes during high-temperature short-time treatment of milk in an industrial-scale plant.** Registro en repositorio (DIGITAL.CSIC / CABI), 55(6), 320–322 (datos de OpenAlex W322009156). *Sin DOI; revista no confirmada, no citar en APA hasta verificarla.*
- **Sistema**: Leche en una planta industrial UHT indirecta
- **Variables que menciona el abstract**: HTST 105–125 °C por 2 s; β-lg desnaturalizada 90 % a 105 °C y 97 % a 125 °C; lactulosa hasta 140.2 mg/L a 125 °C; furosina creciente con T
- **Hallazgo / nota**: Une las tres variables (T, tiempo, % β-lg) con indicadores de severidad en una planta real. Es el que mejor calza con el proceso de leche entera.
- **Ajuste a la Fase 4**: Alto
- **Acceso abierto (según OpenAlex)**: https://www.cabdirect.org/abstracts/20000404990.html (solo resumen; el texto completo puede requerir otra fuente)
- **Method weaknesses**: not assessed (read scope: abstract_only)

### 4.2 Apoyo (otra especie, sistema modelo, o desnaturalización como resultado secundario)

**7. Pan, Z., Ye, A., Dave, A., Fraser, K., & Singh, H. (2022). Kinetics of heat-induced interactions among whey proteins and casein micelles in sheep skim milk and aggregation of the casein micelles. *Journal of Dairy Science*, *105*(5), 3871-3882. https://doi.org/10.3168/jds.2021-21444**
- **Sistema**: Leche descremada de oveja (otra especie)
- **Variables que menciona el abstract**: T 67.5–90 °C, tiempo 0.5–30 min, cinética de desnaturalización de β-LG y α-LA, asociación con micelas de caseína, tamaño de micela
- **Hallazgo / nota**: Estructura experimental T × tiempo muy compatible con la Fase 4, pero en otra especie; sirve para comparar la forma de la cinética, no los valores.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030222001527/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**8. Halabi, A., Deglaire, A., Hamon, P., Bouhallab, S., Dupont, D., & Croguennec, T. (2020). Kinetics of heat-induced denaturation of proteins in model infant milk formulas as a function of whey protein composition. *Food Chemistry*, *302*, 125296. https://doi.org/10.1016/j.foodchem.2019.125296**
- **Sistema**: Fórmulas infantiles modelo (1.3 % de proteína de leche de vaca)
- **Variables que menciona el abstract**: T 67.5–80 °C, cinética de desnaturalización de α-la, β-lg y lactoferrina por cromatografía, según composición de proteínas del suero
- **Hallazgo / nota**: Sistema modelo, no leche entera; aporta parámetros cinéticos por proteína.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: https://www.sciencedirect.com/science/article/am/pii/S0308814619314062?via%3Dihub
- **Method weaknesses**: not assessed (read scope: abstract_only)

**9. Petit, J., Herbig, A.L., Moreau, A., & Delaplace, G. (2011). Influence of calcium on β-lactoglobulin denaturation kinetics: Implications in unfolding and aggregation mechanisms. *Journal of Dairy Science*, *94*(12), 5794-5810. https://doi.org/10.3168/jds.2011-4470**
- **Sistema**: Concentrados de lactosuero simulados (53.3 g/L de β-lg) con Ca añadido
- **Variables que menciona el abstract**: T < 100 °C, concentración de Ca (0, 66, 132, 264 mg/kg), orden de reacción, energía de activación, factor de frecuencia
- **Hallazgo / nota**: Parámetros cinéticos de β-lg (orden 1.5; el mecanismo cambia de desplegamiento a agregación a 80 °C). Sistema modelo; útil para validar el fenómeno.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030211006151/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**10. Mi, L., Liang, Q., Zhang, W., Zhen, S., Song, X., Wen, P., & Zhang, Y. (2023). Sterilization of yak milk by direct steam injection (DSI) and effects on milk quality. *LWT*, *189*, 115450. https://doi.org/10.1016/j.lwt.2023.115450**
- **Sistema**: Leche de yak esterilizada por DSI
- **Variables que menciona el abstract**: Valor z de esporas de Geobacillus stearothermophilus = 5.88 °C; > 153.86 °C por 0.116 s da esterilidad; β-lg −30 %, lactoferrina −40 % tras DSI
- **Hallazgo / nota**: Otra especie, pero con T, tiempo y pérdida de β-lg en el mismo marco que la UHT directa.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: https://doi.org/10.1016/j.lwt.2023.115450
- **Method weaknesses**: not assessed (read scope: abstract_only)

**11. Meng, F., Jiang, K., Xu, K., Zhang, Z., Yang, A., Han, Z., Wang, B., & Li, Y. (2024). Physiochemical properties, volatile compounds and consumer acceptance of novel ultra-high temperature milk during storage. *LWT*, *198*, 115992. https://doi.org/10.1016/j.lwt.2024.115992**
- **Sistema**: Leche; UHT directa nueva (D-UHT) vs UHT indirecta (ID-UHT)
- **Variables que menciona el abstract**: D-UHT 155 °C/0.5 s vs ID-UHT; tamaño de partícula, desnaturalización de proteínas del suero, compuestos volátiles, aceptación del consumidor
- **Hallazgo / nota**: El abstract indica menor desnaturalización y menor tamaño de partícula con D-UHT, sin cifras; el foco es sensorial. Hay que ver si trae tabla de WPD.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: https://doi.org/10.1016/j.lwt.2024.115992
- **Method weaknesses**: not assessed (read scope: abstract_only)

**12. Mejares, C.T., Huppertz, T., & Chandrapala, J. (2023). Heat-induced changes in blends of skimmed buffalo and bovine milk. *International Dairy Journal*, *141*, 105627. https://doi.org/10.1016/j.idairyj.2023.105627**
- **Sistema**: Mezclas de leche descremada de búfala y bovina (0:100 a 100:0)
- **Variables que menciona el abstract**: T 80, 85, 90, 95 °C por 5 min; pH, viscosidad, tamaño de partícula, desnaturalización de proteínas del suero y su asociación con caseínas
- **Hallazgo / nota**: Rejilla de T con una variable de composición (proporción de leche).
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: https://doi.org/10.1016/j.idairyj.2023.105627
- **Method weaknesses**: not assessed (read scope: abstract_only)

**13. Li, S., Ye, A., & Singh, H. (2019). Seasonal variations in composition, properties, and heat-induced changes in bovine milk in a seasonal calving system. *Journal of Dairy Science*, *102*(9), 7747-7759. https://doi.org/10.3168/jds.2019-16685**
- **Sistema**: Leche bovina por estación (sistema de partos estacionales, Nueva Zelanda)
- **Variables que menciona el abstract**: Calentamiento a 90 °C/6 min vs UHT 140 °C/5 s; composición, calcio, glóbulo graso, desnaturalización de proteínas del suero, asociación con micelas
- **Hallazgo / nota**: Las dos condiciones térmicas dan una extensión similar de desnaturalización; la variación viene de la composición estacional. Solo dos condiciones térmicas.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030219306253/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**14. Xiong, L., Li, C., Boeren, S., Vervoort, J., & Hettinga, K. (2020). Effect of heat treatment on bacteriostatic activity and protein profile of bovine whey proteins. *Food Research International*, *127*, 108688. https://doi.org/10.1016/j.foodres.2019.108688**
- **Sistema**: Leche bovina descremada
- **Variables que menciona el abstract**: T 65, 70, 75, 80, 85 °C por 30 min; retención de proteínas antibacterianas nativas (lactoferrina, lactoperoxidasa), actividad bacteriostática
- **Hallazgo / nota**: El foco no es el % de β-lg; sí es una serie de T con respuesta proteica.
- **Ajuste a la Fase 4**: Bajo-Medio
- **Acceso abierto (según OpenAlex)**: https://www.sciencedirect.com/science/article/pii/S0963996919305745/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**15. Lin, Y., Kelly, A.L., O'Mahony, J.A., & Guinee, T.P. (2018). Effects of milk heat treatment and solvent composition on physicochemical and selected functional characteristics of milk protein concentrate. *Journal of Dairy Science*, *101*(8), 6799-6813. https://doi.org/10.3168/jds.2017-14300**
- **Sistema**: Concentrado de proteína de leche (MPC) a partir de leche descremada
- **Variables que menciona el abstract**: Tratamiento de la leche 72 °C/15 s vs 85 °C/30 s; desnaturalización de proteínas del suero de ~5 % a 47 %; calcio, estabilidad, coagulación
- **Hallazgo / nota**: Solo dos condiciones térmicas, pero con el % de desnaturalización explícito.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030218305162/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**16. Fetahagic, S., Macej, O., Denin-Djurdjevic, J., & Jovanovic, S. (2002). The influence of applied heat treatments on whey protein denaturation. *Journal of Agricultural Sciences, Belgrade*, *47*(2), 205-218. https://doi.org/10.2298/jas0202205f**
- **Sistema**: Leche descremada reconstituida (8 %, 11 %, 8 % + 3 % suero desmineralizado)
- **Variables que menciona el abstract**: 85, 90, 95 °C por 10 min; nitrógeno en el suero (mg %), desnaturalización de proteínas del suero
- **Hallazgo / nota**: Resultados reportados como contenido de nitrógeno en el suero, no como % de β-lg.
- **Ajuste a la Fase 4**: Bajo-Medio
- **Acceso abierto (según OpenAlex)**: http://www.doiserbia.nb.rs/ft.aspx?id=1450-81090202205F
- **Method weaknesses**: not assessed (read scope: abstract_only)

**17. [autores no disponibles en Crossref] (2016). Influence of Heat Treatments on Nitrogen Distribution in cow and Buffalo’s Skim Milk. *Assiut Journal of Agricultural Sciences*, *47*(6-1), 49-57. https://doi.org/10.21608/ajas.2016.2569**
- **Sistema**: Leche descremada de vaca y de búfala
- **Variables que menciona el abstract**: 70–90 °C instantáneo; distribución de nitrógeno, desnaturalización de proteínas del suero, tiempo de coagulación con cuajo
- **Hallazgo / nota**: Autores no figuran en Crossref. El foco principal es nitrógeno y coagulación.
- **Ajuste a la Fase 4**: Bajo-Medio
- **Acceso abierto (según OpenAlex)**: https://ajas.journals.ekb.eg/article_2569_414388ee6d8972f4bd3dd6d18a00eb13.pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**18. Haas, J., Kim, B.J., Atamer, Z., Wu, C., & Dallas, D.C. (2025). Effects of high-temperature, short-time pasteurization on milk and whey during commercial whey protein concentrate production. *Journal of Dairy Science*, *108*(1), 257-271. https://doi.org/10.3168/jds.2024-25493**
- **Sistema**: Leche cruda y lactosuero dulce, pasteurización HTST a escala comercial
- **Variables que menciona el abstract**: Solubilidad a pH 4.6, hidrofobicidad (ANS), ELISA, PAGE; leche cruda, pasteurizada, suero y suero pasteurizado
- **Hallazgo / nota**: Condiciones térmicas probablemente fijas; evalúa el efecto de dos pasteurizaciones sucesivas.
- **Ajuste a la Fase 4**: Bajo-Medio
- **Acceso abierto (según OpenAlex)**: https://www.journalofdairyscience.org/article/S0022-0302(24)01184-6/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**19. Lamb, A., Payne, F., Xiong, Y.L., & Castillo, M. (2013). Optical backscatter method for determining thermal denaturation of β-lactoglobulin and other whey proteins in milk. *Journal of Dairy Science*, *96*(3), 1356-1365. https://doi.org/10.3168/jds.2012-5791**
- **Sistema**: Leche; calentamiento con medición óptica
- **Variables que menciona el abstract**: Retrodispersión óptica como medida de la desnaturalización térmica de β-lg y otras proteínas del suero
- **Hallazgo / nota**: Método de cuantificación en línea; el abstract no detalla las condiciones de calentamiento.
- **Ajuste a la Fase 4**: Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030213000593/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

**20. Chen, W., Hwang, M., Liau, C., Ho, J., Hong, K., & Mao, S. (2005). β-Lactoglobulin is a Thermal Marker in Processed Milk as Studied by Electrophoresis and Circular Dichroic Spectra. *Journal of Dairy Science*, *88*(5), 1618-1630. https://doi.org/10.3168/jds.s0022-0302(05)72833-2**
- **Sistema**: Leches procesadas y en polvo de distintas marcas
- **Variables que menciona el abstract**: Electroforesis nativa y dicroísmo circular; ≈ 90 % de pérdida y desnaturalización de β-lg (no de α-la) en algunas marcas
- **Hallazgo / nota**: Muestras comerciales sin T ni tiempo controlados; apoya a β-lg como marcador térmico.
- **Ajuste a la Fase 4**: Bajo-Medio
- **Acceso abierto (según OpenAlex)**: http://www.journalofdairyscience.org/article/S0022030205728332/pdf
- **Method weaknesses**: not assessed (read scope: abstract_only)

### 4.3 Revisiones y contexto (sin datos primarios para la Fase 4)

**21. Jung, J.W., Jung, J., Mim, T.S., & Oh, S. (2017). Effects of Heat Treatment on the Nutritional Quality of Milk. IV. Effects of Heat Treatment on the Physical and Nutritional Properties of Milk Protein. *Journal of Milk Science and Biotechnology*, *35*(4), 270-285. https://doi.org/10.22424/jmsb.2017.35.4.270**
- **Sistema**: Revisión
- **Variables que menciona el abstract**: Efecto del tratamiento térmico en proteínas de la leche
- **Hallazgo / nota**: El abstract ordena el grado de desnaturalización como HTST > LTLT > UHT directa > UHT indirecta. **Discrepancia a validar:** un resumen interno del proyecto (no incluido en este repo) dice que la UHT indirecta tiene más desnaturalización que HTST y UHT directa.
- **Ajuste a la Fase 4**: No aplica
- **Acceso abierto (según OpenAlex)**: https://www.ejmsb.org/download/download_pdf?pid=jmsb-35-4-270
- **Method weaknesses**: not assessed (read scope: abstract_only)

**22. Čurlej, J., Zajác, P., Čapla, J., Golian, J., Benešová, L., Partika, A., Fehér, A., & Jakabová, S. (2022). The Effect of Heat Treatment on Cow’s Milk Protein Profiles. *Foods*, *11*(7), 1023. https://doi.org/10.3390/foods11071023**
- **Sistema**: Revisión
- **Variables que menciona el abstract**: Desnaturalización de proteínas del suero y formación del complejo suero–caseína en leche de vaca
- **Hallazgo / nota**: Contexto del fenómeno.
- **Ajuste a la Fase 4**: No aplica
- **Acceso abierto (según OpenAlex)**: https://www.mdpi.com/2304-8158/11/7/1023/pdf?version=1648717607
- **Method weaknesses**: not assessed (read scope: abstract_only)

**23. Freire, P., Zambrano, A., Zamora, A., & Castillo, M. (2022). Thermal Denaturation of Milk Whey Proteins: A Comprehensive Review on Rapid Quantification Methods Being Studied, Developed and Implemented. *Dairy*, *3*(3), 500-512. https://doi.org/10.3390/dairy3030036**
- **Sistema**: Revisión
- **Variables que menciona el abstract**: Métodos rápidos de cuantificación de la desnaturalización térmica de proteínas del suero
- **Hallazgo / nota**: Útil para entender qué técnica produce cada tipo de dato (y por tanto qué columnas esperar).
- **Ajuste a la Fase 4**: No aplica
- **Acceso abierto (según OpenAlex)**: https://www.mdpi.com/2624-862X/3/3/36/pdf?version=1658143300
- **Method weaknesses**: not assessed (read scope: abstract_only)

**24. Guinee, T.P. (2021). Effect of high-temperature treatment of milk and whey protein denaturation on the properties of rennet–curd cheese: A review. *International Dairy Journal*, *121*, 105095. https://doi.org/10.1016/j.idairyj.2021.105095**
- **Sistema**: Revisión
- **Variables que menciona el abstract**: Tratamiento térmico de alta temperatura de la leche y desnaturalización de proteínas del suero en quesos de cuajo
- **Hallazgo / nota**: Contexto hacia aguas abajo (queso).
- **Ajuste a la Fase 4**: No aplica
- **Acceso abierto (según OpenAlex)**: http://hdl.handle.net/11019/3529
- **Method weaknesses**: not assessed (read scope: abstract_only)

## 5. Síntesis narrativa (solo con lo que dicen los abstracts)

- **Convergencia**: la desnaturalización de β-lg y α-la aumenta con la temperatura y el tiempo de retención (Akkerman et al., 2016; Zhu et al., 2012; Villamiel et al., 2000; Pan et al., 2022). La α-la es más termoestable que la β-lg y la BSA (Zhu et al., 2012; Li et al., 2026).
- **Método de calentamiento**: la inyección directa de vapor o infusión desnaturaliza menos que los intercambiadores indirectos a igual temperatura nominal (Akkerman et al., 2016; Ding et al., 2023; Li et al., 2026; Meng et al., 2024).
- **Contradicción por validar**: Jung et al. (2017) ordena HTST > LTLT > UHT directa > UHT indirecta, y un resumen interno del proyecto (no incluido en este repo) dice lo contrario para UHT indirecta. Puede ser diferencia de definiciones o de condiciones. Se necesita la tabla original y la validación de un experto del dominio.
- **Vacío**: pocos papers con leche **entera** explícita (solo Hammershøj et al., 2010 en el abstract). La mayoría usa leche descremada.
- **Heterogeneidad de unidades**: algunos reportan % de β-lg desnaturalizada; otros nitrógeno en el suero, retención de proteína nativa o tasas cinéticas. La Fase 4 no convierte unidades, así que esas columnas no se alinearían.

## 6. Cómo usar esta lista en el pipeline

1. Descargar los PDFs de ajuste alto y medio a `papers/tratamiento_termico/`. Los enlaces abiertos están en cada entrada; algunos apuntan al DOI y pueden requerir descarga manual.
2. Ejecutar: `python main.py --entrada papers/tratamiento_termico --nombre tratamiento-termico`
3. Mirar `fase1_conversion/*/reporte_validacion.json`: si un PDF no produce tablas, la Fase 4 lo omitirá. 
4. Revisar `fase4_matematicas/resumen_mmd.json` para ver qué pares se calcularon y cuáles se omitieron por falta de variables comunes.

## 7. Registro de verificación

- 23 de 23 DOIs resueltos en Crossref; la similitud entre el título de Crossref y el de OpenAlex fue ≥ 0.70 en todos.
- Autores, revista, volumen y páginas de las citas provienen de Crossref, no de memoria.
- 1 referencia (Villamiel et al., 2000) sin DOI; verificada solo en OpenAlex.
- Ningún texto completo fue leído. Las cifras citadas (27.52 %, 83 %, 5.88 °C, etc.) son las que aparecen en los abstracts.
- **Distributional skew**: ninguna dimensión (año, revista) concentra ≥ 70 % de los incluidos; *Journal of Dairy Science* es la revista más frecuente, con 8 de 24.
- Esto es apoyo de búsqueda con IA; las decisiones de inclusión final y su uso en un modelo requieren la validación de un experto del dominio.
