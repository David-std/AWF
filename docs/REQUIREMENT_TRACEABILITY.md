# Matriz de trazabilidad de AWF — planificación v0.1

**Alcance:** esta tabla captura los requisitos expresados por el usuario y las decisiones del diseño AWF. NO afirma la migración individual de los 184 requisitos históricos de AWS: ese mapeo debe realizarse en S2 contra el ZIP original por ID, estado y evidencia. No confundir compromiso documental con código verificado.

Estados: `DESIGNED` (especificado), `OPEN` (requiere decisión), `IMPLEMENTED` (solo tras test automatizado + demostración), `RESEARCH` (hipótesis). Los estados son independientes por sprint. La importación S2 parcial no demuestra adjudicación del corpus ni ejecución de todas las reglas.

| ID | Requerimiento/decisión | Fuente del proyecto | Evidencia de aceptación prevista | Sprint | Estado |
|---|---|---|---|---|---|
| AWF-R001 | Conservar AWS 3.19.1 exacto con SHA/licencia/provenance, sin importar a ciegas | TDP/AWS y conversación | SHA del ZIP + manifest; derechos de redistribución por revisar | S0/S2 | IMPLEMENTED_PARTIAL |
| AWF-R002 | Mantener arquitectura para migración entre chats/agentes sin pérdida | Solicitud explícita del usuario | Spec completa, ADR, README, handoff, estado verificable | S0 | DESIGNED |
| AWF-R003 | Tipar reglas deterministas/probabilísticas/contextuales, evitar if masivos | Pregunta sobre skills ineficientes | Metadatos de 184 IDs conservados; adjudicación manual y tests por regla pendientes | S2 | IMPLEMENTED_PARTIAL |
| AWF-R004 | Evaluar redundancia, obsolescencia y contradicción de fuentes | Pregunta sobre investigación acumulada | Detectados duplicados normalizados; evaluación semántica/obsolescencia pendiente | S2/S6 | IMPLEMENTED_PARTIAL |
| AWF-R005 | Evitar que LLM se otorgue un PASS sin evidencia | Auditoría AWS | Inyección de falso recibo falla; verificación real sobre bytes | S3 | DESIGNED |
| AWF-R006 | Preservar causalidad, certeza, alcance, tiempo, cifras, citas y atribución | GDText/Meaning Audit | Mutaciones adversariales + gold + medición de falsos negativos | S3 | DESIGNED |
| AWF-R007 | Mantener originales inmutables con hash y rollback | Blueprint | Bytes originales intactos y SHA validado; rollback/diff aún pendiente | S1 | IMPLEMENTED_PARTIAL |
| AWF-R008 | Editor neuronal especializado y baselines abiertos | Comparación Stealth/Phrasly/CoEdIT | Mismo benchmark sobre modelo base y modelo de edición | S4 | DESIGNED |
| AWF-R009 | Entrenar adaptador propio SFT/LoRA/QLoRA, no de cero | Interés ML del usuario | Adapter versionado, dataset card y métricas vs baseline | S5 | DESIGNED |
| AWF-R010 | DPO únicamente con preferencias verificadas y no contaminadas | Literatura sobre rewards | Auditoría de preferencias + ablation; decisión go/no-go | S6 | DESIGNED |
| AWF-R011 | Holdout sellado por grupos y permisos de datasets | Riesgo de contaminación | Tests de no filtración a train/evaluador/embeddings | S3–S6 | DESIGNED |
| AWF-R012 | Editores/modelos intercambiables; sin vendor lock-in | Diseño hexagonal | Pruebas contractuales Dummy/Transformers/API | S1/S4 | DESIGNED |
| AWF-R013 | CQRS ligero, monolito modular, dominio puro | Preferencia de arquitectura estándar | Test de imports/capas + ADR sobre cambio | S0–S2 | DESIGNED |
| AWF-R014 | Calidad académica primero, detectores independientes de aceptación | Objetivos del proyecto | Ningún score de detector revierte falla crítica | S3/S8 | DESIGNED |
| AWF-R015 | Evidencia externa calificada por fecha/snapshot/autoría | Deep Research y fuentes | Source registry y model card con límites | S2/S4 | DESIGNED |
| AWF-R016 | ES/EN medidos por separado y sin trasferencia automática | Proyecto TDP | Reportes separados por idioma/género | S4–S6 | DESIGNED |
| AWF-R017 | Sprint demostrable, testado, sin archivos decorativos | Solicitud del usuario | Demo, tests, changelog, evidencia de CI por sprint | S0–S7 | DESIGNED |
| AWF-R018 | Escalable sin elegir stack web genérico por inercia | Solicitud del usuario | ADR con alternativas/trigger de migración | Continuo | DESIGNED |
| AWF-R019 | Ejecutable local con RTX 4050 y opción de Notebook/Google | Hardware comunicado por usuario | Perfil real de VRAM, OOM, throughput, quotas | S4–S5 | OPEN |
| AWF-R020 | Sin necesidad de compras ni suscripciones en S0–S3 | Restricción de viabilidad | Core/CI/offline ejecutables sin API keys/GPU | S0–S3 | DESIGNED |
| AWF-R021 | Investigación científica y benchmark reproducible, resultados negativos | Comparación de técnicas | Protocolos ablation + CI + reportes con CIs | S4–S8 | DESIGNED |
| AWF-R022 | Licencias, derechos de datasets y privacidad de manuscritos | Riesgo legal | Dataset Cards, permiso por fuente, local_only default | S0–S5 | OPEN |
| AWF-R023 | Código higiénico, tipado y test con principios SOLID aplicados | Solicitud de estándares | Ruff, pyright, pytest, hypothesis, quality gate CI | S0 | DESIGNED |
| AWF-R024 | No exigir una GUI antes de validar núcleo y benchmark | Riesgo de scope | CLI inicial, API posterior, sin React por defecto | S0–S7 | DESIGNED |
| AWF-R025 | Vincular dictámenes S2 a claves y roles de revisores autorizados | Riesgo de suplantación en ledger | Firma Ed25519, política externa fijada por SHA, caducidad/revocación, test de intercambio y CLI | S2 | IMPLEMENTED_PARTIAL |
| AWF-R026 | Detectar truncamiento/reconstrucción SQLite aunque conserve hashes internos | Riesgo de rollback del ledger tras firma de auditoría | Checkpoint externo Ed25519 con policy SHA-pinned, cadena de prefijos y pruebas de rollback/replay; custodia real sigue externa | S2 | IMPLEMENTED_PARTIAL |
| AWF-R027 | Recuperar sin pérdida silenciosa de WAL ni snapshots de revisión, nunca sobrescribiendo un ledger activo | Durabilidad/cutover S2 | `sqlite3.backup`, head firmado exacto, replay íntegro de revisiones y publicación create-only; test WAL/race/tamper/fallo | S2 | IMPLEMENTED_PARTIAL |
| AWF-R028 | Verificar múltiples fragmentos, auditorías y estados sin repetir la validación completa del ledger para cada recibo ni mezclar heads concurrentes | Rendimiento e integridad S2 | `verified_read` en una transacción, auditoría única, pruebas de carreras y medición 16/64/128/256 eventos | S2 | PROTOTYPED_TESTED_CI |
| AWF-R029 | Registrar lotes de fragmentos observados de forma indivisible sin auditar todo el ledger por cada evento ni aceptar esquemas cambiados entre bloqueo y verificación | Rendimiento y atomicidad S2 | `append_batch` con límite y head esperado, esquema bajo bloqueo, manifest por fragmento, rollback, concurrencia y benchmark | S2 | PROTOTYPED_TESTED_CI |
| AWF-R030 | Caracterizar latencia y memoria de replay/recovery según revisiones y eventos sin reducir garantías para mejorar throughput | Recuperación S2 posterior a #27 | Benchmark sintético por distribuciones, separación replay/audit, perfil de llamadas y registro de límites | S2 | PROFILED_TESTED_CI |
| AWF-R031 | Persistir barridos críticos e iteraciones externas con observación actual, replay tipado e idempotencia, sin atribuir independencia científica a la identidad local | Continuidad S2 posterior a #28 | Intent/commit/snapshot atómicos, eventos run/revisión/tipo/orden, scopes actuales, CAS, reinicio, rollback y pruebas adversariales | S2 | PROTOTYPED_TESTED_CI |
| AWF-R032 | Autorizar barridos críticos durables mediante atestaciones Ed25519 ligadas a observaciones reales, actores y política externa, sin equiparar firma con independencia | S2 posterior a PR #29, riesgo de suplantación de críticos | Inventario completo de atestaciones; head fijado, replay causal, firma/rol/run/subject/actor, caducidad/revocación, reinicio, carreras y snapshot único | S2 | PROTOTYPED_TESTED_CI |

## Procedimiento para implementar cada fila

Cada cambio crea relación verificable: `AWF-Rxxx → ADR → código/archivo → tests → commit → demo`. El PR registra evidencias ejecutadas, fallos y exclusiones. Nunca convertir DESIGNED en IMPLEMENTED solo porque existe un módulo vacío.

**AWF-R026:** [ADR-0017](adr/0017-externally-signed-ledger-checkpoints.md) → `domain/checkpoints.py`, `application/commands/checkpoints.py`, `SQLiteEvidenceLedger.verify_anchors` → `tests/integration/test_signed_checkpoints.py` (truncamiento de una instantánea SQLite válida, sustitución de bytes, permisos, firmas, política, JSON, historia y CLI). La aprobación interna no demuestra custodia externa real, disponibilidad de testigo ni tiempo confiable.

**AWF-R027:** [ADR-0018](adr/0018-wal-aware-signed-backup-recovery.md) → `SnapshotWriterPort`, `application/commands/verified_snapshot.py`, `adapters/persistence/sqlite_snapshots.py`, `SQLiteRevisionJournal.verify_all_revisions` → `tests/integration/test_verified_sqlite_snapshots.py` (WAL con lector retenido, race de append, estados huérfanos, tamper, destino existente, symlink, error de publicación y CLI). No implica gestor remoto de backups ni cutover seguro automático.

**AWF-R028:** [ADR-0019](adr/0019-verified-evidence-read-snapshots.md) → `VerifiedEvidenceReaderPort`, `SQLiteEvidenceLedger.verified_read`, lectores compartidos de `application/commands/bind_evidence.py` → `tests/integration/test_verified_evidence_reader.py` y `scripts/benchmark_evidence_reader.py`. El número de recorridos completos queda acotado a uno por comprobación; las mediciones sintéticas se reprodujeron en Linux/Windows con CI 4/4 para el primer SHA de la PR #25. Escalabilidad bajo contención y replay completo por documento siguen abiertos.

**AWF-R029:** [ADR-0020](adr/0020-atomic-batched-evidence-append.md) → `EvidenceAppend`, `EvidenceStorePort.append_batch`, `SQLiteEvidenceLedger.append_batch`, `record_evidenced_chunks` → `tests/integration/test_batch_evidence_append.py` y `scripts/benchmark_evidence_append.py`. Las pruebas cubren atomicidad, esquema bajo lock, carreras, bytes alterados y fragmentos incompatibles; [PR #26](https://github.com/David-std/AWF/pull/26) fusionada con CI multiplataforma 4/4 y reproducción Windows 301 PASS +2 SKIP.

**AWF-R030:** [ADR-0021](adr/0021-revision-replay-profile-before-optimization.md) → `scripts/benchmark_revision_replay.py`, `tests/unit/test_revision_replay_benchmark.py`, [registro de resultados](REVISION_REPLAY_PROFILE_S2.md). La medición describe costes sintéticos, no rendimiento en producción ni autorización para omitir replay.

**AWF-R031:** [ADR-0022](adr/0022-durable-critic-and-external-iterations.md) → `domain/revision_audit.py`, `SQLiteRevisionJournal.record_clean_sweep` / `.record_external_iteration`, `RevisionJournalPort`, tipos de eventos críticos en `domain/evidence.py` → `tests/integration/test_durable_critic_transitions.py`. Comprueba causalidad y recuperación del estado local, **no** existencia ni independencia de un revisor real. [PR #29](https://github.com/David-std/AWF/pull/29), primer SHA `4aa5d5e8`, [CI 39377288572](https://github.com/David-std/AWF/actions/runs/39377288572) **4/4** y ASUS Windows **327 PASS +2 SKIP**. La discusión de PR conserva la validación del SHA documental final.

**AWF-R032:** [ADR-0023](adr/0023-signed-critic-sweep-authorization.md) → `domain/reviewer_auth.py` (`ReviewerRole.CRITIC`), `application/commands/authorize_critics.py`, `verify_signed_review_event` con lector verificado y `tests/integration/test_authorized_critic_sweeps.py`. [PR #30](https://github.com/David-std/AWF/pull/30), SHA de código `1608f625` y [CI 39503198440](https://github.com/David-std/AWF/actions/runs/39503198440) **4/4**; ASUS con checkout exacto: **346 PASS +2 SKIP**. Autoriza claves y evidencias de un barrido local; no demuestra persona real, aislamiento, validez científica o adjudicación de las 168 reglas históricas. Se exige CI adicional para el commit documental final.

## Migración heredada AWS

La suite AWS 3.19.1 documenta 184 requisitos normativos (168 MUST, 16 lab/deferred), 22 comprobaciones semánticas atómicas y 54 casos JSON según la auditoría previa. **Estas cifras son inventario inicial, no cobertura ejecutada en AWF**. La migración exige rastrear IDs/fuentes y escoger `POLICY`, `MODEL_TRAINING`, `RETRIEVAL`, `EVAL_ONLY`, `DEPRECATED_WITH_EVIDENCE` o `UNRESOLVED` sin borrar originales. Para elementos de alto impacto, exigir prueba negativa que demuestre si la regla funciona de verdad.

## Estado verificado S0–S1 (rama de implementación)

- S0: CLI `awf --version`, empaquetado, lint, formato, tipado, tests y build ejecutados en CI (PR #11).
- S1: ingesta Markdown, IR inmutable, hashes, almacenamiento opcional e idempotencia comprobados en PR #12. No se ha implementado todavía la creación de revisiones ni un mecanismo de rollback de revisiones: el almacenamiento original permite conservar bytes, pero no demuestra un historial completo.
- Evidencia: [run S1 39076453243](https://github.com/David-std/AWF/actions/runs/39076453243), SHA `cbd05e9ba242c40eb3de0f6477a313342286860d`.
- Este progreso **no equivale a migrar los 184 requisitos históricos** ni a entrenar AWF. Mantenerlos como plan S2 en adelante.

## Avance controlado S2

- Se dispone de código y pruebas sintéticas para importar el ZIP local fijado por hash y generar un registro metadata-only. **No se han migrado decisiones de cumplimiento de las 168 reglas MUST**: permanecen `UNRESOLVED`.
- Las 16 entradas `DEFERRED_LAB` permanecen `EVAL_ONLY` y no pueden promocionarse a ejecución ni entrenamiento.
- `REVIEW_ATTESTED` documenta autor y razón de una decisión de investigación, pero no garantiza validez técnica, licencias o revisión independiente.
- Véase [ADR-0008](adr/0008-local-knowledge-import.md), [contrato S2](KNOWLEDGE_COMPILER_S2.md) y [PR #13](https://github.com/David-std/AWF/pull/13).

## Prototipo de auditorías DSR-001..015 (evidencia separada de adjudicación)

- ID fuente: `DSR-001..DSR-015` del ledger AWS 3.19.1, conservado solo localmente; archivo de evaluación propio [`STATEFUL_RUNTIME_DSR001_015.md`](reviews/STATEFUL_RUNTIME_DSR001_015.md).
- Implementación candidata: `src/awf/domain/revision_audit.py`; pruebas adversariales: `tests/unit/test_revision_audit_prototype.py`; [PR #15](https://github.com/David-std/AWF/pull/15).
- Evidencia de CI para el commit `e6c1b199599b0e31d25002225d14776eff6c2fdc`: [run 39084850246](https://github.com/David-std/AWF/actions/runs/39084850246), 4/4 jobs verdes, 61 tests por trabajo; 16 pruebas unitarias del módulo ejecutadas en la PC local.
- **Estatus correcto:** `PROTOTYPED_NOT_ADJUDICATED` en AWF, no `REVIEW_ATTESTED`; la matriz privada permanece con 168 `MUST` `UNRESOLVED` y 16 `DEFERRED_LAB` `EVAL_ONLY`.
- Bloqueadores: persistencia durable de resultados, verificación independiente de recibos, demostración de independencia de críticos, inventario completo de controles por documento y manejo de dependencias semánticas/globales.

## Knowledge integrity, DSR-016..032

- Las 17 reglas fueron contrastadas con los dos mecanismos principales y entradas del ledger del ZIP original; mapa por ID en [`KNOWLEDGE_INTEGRITY_DSR016_032.md`](reviews/KNOWLEDGE_INTEGRITY_DSR016_032.md).
- Prototipos independientes del corpus público: `domain/knowledge_integrity.py`, `domain/dependencies.py`, `knowledge/calibration_gate.py` y `knowledge/usage_policy.py`. Se preservó el import anterior de `knowledge/dependency_graph.py` para no romper consumidores.
- Validación del código `5f2f1ac373ca836bd89c21cd5135ae3b0abff1b2`: [CI 39090959008](https://github.com/David-std/AWF/actions/runs/39090959008), 4/4 combinaciones aprobadas, 96 pytest PASS por entorno, lint/tipado/build.
- **No cerrar por conteo de tests:** los 17 siguen `PROTOTYPED_NOT_ADJUDICATED` y el registro privado conserva los 168 `MUST` sin resolución. El modelo comprueba integridad de metadatos, no lectura/competencia, calidad de fuentes, propiedad intelectual ni fidelidad semántica independiente.

## Evidencia durable (S2, infraestructura horizontal)

| Contrato propuesto | Implementación | Evidencia requerida | Estado |
|---|---|---|---|
| Bytes locales por SHA y evento atómico | `domain/evidence.py`, `adapters/persistence/sqlite_evidence.py` | Reabrir después de reinicio; fallos de escritura sin objeto huérfano | PROTOTYPED_TESTED |
| Cadena y autenticidad relativa a checkpoint | `verify(expected_head)` | Tampering, borrado parcial y checkpoint externo divergente | PROTOTYPED_TESTED |
| No equivaler recibo con prueba académica | `external_authenticity_proven=false` en CLI; ADR-0012 | Análisis de límites y tests | STRUCTURAL_BOUNDARY |

Este corte no adjudica automáticamente ningún DSR de las 168 `MUST`; primero debe comprobarse la integración real con los controladores de revisión.

**Evidencia de CI:** commit `e168f482b153ccb172293fd6d8ddfbf91ab780a1`, [run 39096421735](https://github.com/David-std/AWF/actions/runs/39096421735), matriz 4/4 aprobada con 116 tests por trabajo; ver también [ADR-0012](adr/0012-local-evidence-ledger.md). Estado `PROTOTYPED_TESTED` se refiere a integridad y recuperación del almacén, **no** al juicio del revisor ni a las 168 reglas del corpus.

## Enlace a evidencias: recibos de revisión y conocimiento (PR #18)

| Contrato | Código | Evidencia del corte | Estado |
|---|---|---|---|
| Identificar evento completo, no solo checksum de bytes | `EvidenceStorePort.resolve_event`, `SQLiteEvidenceLedger.resolve_event` | Rechazo por run, subject, kind, hash o checkpoint divergente | PROTOTYPED_TESTED |
| Recibos de auditoría no intercambiables ni obsoletos | `record_evidenced_audit`, `verify_audit_receipts` | Slot/alcance, edición conservadora, falta de checks, fallo de persistencia | PROTOTYPED_TESTED |
| Fuentes y fragmentos enlazados a eventos privados reales | `record_evidenced_chunk`, `verify_chunk_coverage` | Inventario completo, source/run/fragment, swap y bare hash | PROTOTYPED_TESTED |
| Etapas `READ` y adjudicaciones con referencias verificables | `record_stage_claim`, `verify_progress_claims` | READ sin inventario, fuente ajena, adjudicación ausente, reinicio y replay | PROTOTYPED_TESTED |
| Independencia, autoría, comprensión y calidad científica | **Fuera del alcance del verificador local** | Exigir juez externo, revisión humana y derechos de datos | UNRESOLVED |

**Pruebas:** código `10352f0369060ba5c08d4b363f8dd2c7f878afd1`; [CI push 39098241783](https://github.com/David-std/AWF/actions/runs/39098241783) y [CI PR 39098245104](https://github.com/David-std/AWF/actions/runs/39098245104), 128 PASS × 4 entornos; PC Windows Python 3.12, 126 PASS, 1 SKIP con pruebas unitarias/integración. Estos resultados no constituyen cumplimiento de las 168 reglas históricas ni evaluación de modelo. [ADR-0013](adr/0013-evidence-bound-receipts.md).

## Persistencia coordinada de estado y evidencia (incremento S2 posterior a PR #18)

| Contrato | Implementación | Evidencia necesaria | Estado |
|---|---|---|---|
| Evidencia de auditoría y snapshot se confirman o revierten juntos | `SQLiteRevisionJournal.record_audit` sobre `SQLiteEvidenceLedger` | Trigger de error y terminación del proceso antes del COMMIT; sin evento huérfano | PROTOTYPED_TESTED_CI |
| Reintento seguro por operación | `operation_id`, huella de solicitud e índice único | Replay tras pérdida de respuesta; misma clave con otros parámetros | PROTOTYPED_TESTED_CI |
| Conflictos de dos escritores | Versiones monotónicas, `BEGIN IMMEDIATE` | Dos escritores con la misma versión; solo un commit | PROTOTYPED_TESTED_CI |
| Recuperación y comprobación del historial | Instantáneas inmutables vinculadas a `REVISION_TRANSITION` | Reinicio, alteración de bytes, trigger ausente o snapshot borrado | PROTOTYPED_TESTED_CI |
| Edición, findings, barridos y juicio académico durable | **No implementados en este corte** | Diseñar comandos independientes y verificar sus dependencias | UNRESOLVED |

No se promocionan DSR-001..032 ni otras reglas a `REVIEW_ATTESTED`. Véanse [ADR-0014](adr/0014-atomic-revision-journal.md) y [contrato de recuperación](DURABLE_REVISION_S2.md). Evidencia: código `88bd75bbfdc218225176dfcc64c4e77a93cf12a8`, [CI 39169111258](https://github.com/David-std/AWF/actions/runs/39169111258), 4/4 entornos, 139 PASS en Ubuntu y 138 PASS + 1 SKIP POSIX en Windows.

## Extensión durable de ediciones y hallazgos S2

| Contrato | Implementación | Caso adversarial | Estado |
|---|---|---|---|
| Ediciones invalidan recibos globales y scopes locales afectados | `SQLiteRevisionJournal.accept_edit` y rutina pura de fingerprints | Vecino alterado, documento obsoleto, presupuesto agotado | PROTOTYPED_TESTED_CI |
| Hallazgos permanecen abiertos hasta resolución explícita | `open_finding` y `resolve_finding` | ID duplicado, resolución inexistente, distinto run | PROTOTYPED_TESTED_CI |
| Intención, commit y estado tienen destino transaccional único | `revision_intent` y `revision_commit` schema 2 | Crash, trigger de fallo, replay, concurrencia, intención huérfana | PROTOTYPED_TESTED_CI |
| Veracidad académica, identidad/roles y sweep independiente | Fuera del corte | Exige firma, permisos, juzgado externo | UNRESOLVED |

Véanse [ADR-0015](adr/0015-durable-edit-and-finding-transitions.md) y
[guía de recuperación](DURABLE_REVISION_S2.md). **0/168 `MUST` adjudicadas**;
16 `DEFERRED_LAB` siguen solo `EVAL_ONLY`.


## AWF-R033 — Inspección privada de dossiers de revisión (Sprint 2)

- Problema: el workbench privado permitía anotar fichas, pero no auditarlas exhaustivamente contra la fuente inmóvil antes de proponer una clasificación.
- Entrega: `awf knowledge inspect-review`, `knowledge/adjudication_dossiers.py`, pruebas unitarias/adversariales e integración CLI, [PR #31](https://github.com/David-std/AWF/pull/31), [ADR-0024](adr/0024-private-review-dossier-inspection.md).
- Verificable: cotejo de los 184 IDs, estructura/sha del ZIP, inventario de lotes, metadatos inmutables, conflictos, derechos declarados, propuestas parciales y escalada lab prohibida.
- Garantía **LIMITADA A METADATOS**: `PROPOSAL_DOCUMENTED` no equivale a calidad científica ni `REVIEW_ATTESTED`. El estado sustantivo permanece `0/168 MUST` adjudicadas.
- Evidencia: [CI 39510436138](https://github.com/David-std/AWF/actions/runs/39510436138) 4/4 plataformas/intérpretes, con 364 PASS en Ubuntu 3.12 sobre `be9df691`. La comprobación final del commit documental se registra separadamente.


## AWF-R034 — Binding of private dossier evidence links (candidate after PR #31)

- **Historical precondition:** AWF-R033 `inspect-review` checks immutable source fields before this independent opt-in gate; [ADR-0025](adr/0025-dossier-evidence-links.md).
- **Candidate implementation:** `application/commands/verify_dossier_evidence.py`, `domain/evidence.py` `RULE_SUPPORT` kind, CLI optional `--evidence-database/--review-run-id/--expected-head`; [guide](DOSSIER_EVIDENCE_LINKS_S2.md).
- **Acceptance:** actual stored SHA-bound event bytes in one verified snapshot; exact event kind/run/subject/source/rule SHA/purpose; invalid refs and stale head fail; old dossiers remain compatible when verification not requested; no private source in Git/stdout.
- **Formal state:** `PROTOTYPED_TESTED_CI_NOT_ADJUDICATED` at functional commit `5f10015e0f30fa4d4b81acdfbba674bfd527726f`, [push CI 39523923437](https://github.com/David-std/AWF/actions/runs/39523923437) and [PR CI 39523930876](https://github.com/David-std/AWF/actions/runs/39523930876), each 4/4 green; 383 tests passed Ubuntu 3.12, 381 passed + 2 skipped Windows 3.13, Pyright 0 errors. Draft PR #32 is NOT merged; documentary SHA still needs its own CI. Not `REVIEW_ATTESTED`, not independent reviewer authorization or scientific validation, and 0/168 MUST remain adjudicated.
- **PR #31 final CI correction:** [39510767394](https://github.com/David-std/AWF/actions/runs/39510767394) (PR final), replacing the intermediate reference as a current milestone; historic CI links remain historical.

## AWF-R035 — Signed knowledge-review proposal authorization (stacked PR #33)

- **Dependency:** PR #32 (unmerged) AWF-R034, signed reviewer infrastructure ADR-0016/0023; new [ADR-0026](adr/0026-signed-knowledge-review-proposals.md).
- **Implementation:** `KNOWLEDGE_REVIEWER` role maps only to `KNOWLEDGE_REVIEW_PROPOSAL`; exact source/rule/complete private review-template SHA bound to a committed event; separate `REVIEW_ATTESTATION` Ed25519 authorization; one verified snapshot and independently pinned head/policy. CLI optionally consumes private canonical per-rule attestation inventory.
- **Negative gates:** changed disposition, reason, evidence IDs, proposed tests, declared rights and version; wrong signer/role/subject/run, expired/revoked grant, swapped/extra/missing inventory, altered policy, stale head. No private source or keys in public output.
- **Formal status:** `PROTOTYPED_TESTED_CI_PENDING_INDEPENDENT_REVIEW` at SHA `994456d3d423f2a9bc59fbf560bbbe3a2c3d0542`. [Push CI 39527598797](https://github.com/David-std/AWF/actions/runs/39527598797) and [PR CI 39527604600](https://github.com/David-std/AWF/actions/runs/39527604600) both 4/4 green, Ubuntu 3.12 **409 passed**, Windows 3.13 **407 passed + 2 skipped**, Pyright 0 errors. All 168 MUST remain unresolved; cryptographic authorization does not constitute `REVIEW_ATTESTED`, content-level correctness, external permissions or training eligibility. Draft PR #33 targets draft PR #32, not develop; final documentation-only SHA requires separate CI.

## AWF-R036 — Signed independent scientific assessment receipts (candidate after PR #33)

- **Scope:** SHA/rule/source/run binding and second *credential-distinct* scoped Ed25519 signature over a persisted scientific assessment of a previously signed proposal. [ADR-0027](adr/0027-independent-scientific-assessment-receipts.md).
- **Implementation:** `domain/evidence.py`, `domain/reviewer_auth.py`, `application/commands/scientific_assessments.py`, adversarial integration suite `test_independent_scientific_assessments.py`, and [operator notes](INDEPENDENT_SCIENTIFIC_ASSESSMENTS_S2.md). Application-only gate initially; no new public CLI.
- **Gate:** all documented rules need exact signed proposal/assessment pair; roles, scope, source/version/head/order, revocation and non-self actor identity are checked; content notes exist in the local ledger. Fail closed on mismatch or stale head.
- **State:** `PROTOTYPED_TESTED_CI_NOT_ADJUDICATED` at functional SHA `86f71659a47df3ce75b0f4845aa5d8f6a0b86d46`, [push CI 39531181324](https://github.com/David-std/AWF/actions/runs/39531181324) and [PR CI 39531184711](https://github.com/David-std/AWF/actions/runs/39531184711), both 4/4 green: 420 PASS Ubuntu 3.12, 418 PASS + 2 SKIP Windows 3.13, Pyright 0 errors. Final documentation SHA `34b192a32efd0841a6149d93493d3aa1b19147b3` also passed [push CI 39531777710](https://github.com/David-std/AWF/actions/runs/39531777710) and [PR CI 39531782917](https://github.com/David-std/AWF/actions/runs/39531782917), 4/4. Draft PR #34 is **not merged** or scientifically adjudicated; `all_credentials_verified` never means `REVIEW_ATTESTED` or genuine human independence. Rights verification, resolution of scientific disagreement, formal disposition, training and model rollout remain blocked. 168 MUST unresolved, 16 DEFERRED_LAB EVAL_ONLY.

## AWF-R037 — Source-specific rights and provenance boundary (stacked PR #35)

- **Dependency:** draft PR #34 (HEAD `1c8f729e75e9fdcb1a6e9054854baabdad8f8f24`), therefore PR #33 → PR #32 → `develop`.
- **Contract:** separately typed `READ/EVALUATE/TRANSFORM/REDISTRIBUTE/TRAIN`
  permissions over exact source file SHA-256 and half-open byte span; externally pinned
  canonical inventory and independent source/fragment bytes; caller-supplied trusted
  time, actual evidence bytes, independent verifier and externally pinned authority
  policy are required for a conditional positive result.
- **Adversarial checks:** absent issuer authority, cross-source, partial source, explicit
  denial, revoked/expired grant, contradictory overlaps, missing/modified evidence,
  duplicate IDs, modified manifest hash and wrong source/fragment hash all fail closed.
- **Status:** `IMPLEMENTED_PARTIAL_REVIEW_PENDING` on draft PR #35; code SHA `cd6c2c885efd1f54da5b9804a41c2a3cc314a5f2` passed [push CI 39540058673](https://github.com/David-std/AWF/actions/runs/39540058673) 4/4 (Ubuntu/Windows × Python 3.12/3.13), Ubuntu Python 3.12 440 pytest PASS and Pyright 0 errors; any subsequent documentation SHA needs its own CI. the source-of-truth
  and non-escalation controls are implemented but no independently qualified legal
  authority adapter or genuine source rights corpus is present. See
  [ADR-0028](adr/0028-source-rights-evidence-gate.md) and
  [source rights guide](SOURCE_RIGHTS_GATE_S2.md).
- **Non-result:** still 0/168 MUST adjudicated, all 16 DEFERRED_LAB EVAL_ONLY;
  no new review attestation or permission to train.

## AWF-R038 — Independent scientific disagreement triage (stacked PR #36)

- **Dependency:** draft PR #35 (rights/provenance) based on #34 assessment receipts.
- **Service:** authenticated paired assessments of each `PROPOSAL_DOCUMENTED` rule,
  signed by distinct authorized actor IDs under the same externally pinned ledger
  head, policy and run; compares `SUPPORT/CONTEST/INCONCLUSIVE` conservatively.
- **Additional case contract:** only disputed/inconclusive rules require independent
  SHA-pinned private dockets recording a substantive scientific question,
  evidence gaps, methodological differences and a proposed next action.
- **Negative gates:** same signer, same event, swapped/missing references, changed
  source/proposal, extra docket, tampered canonical case, expired/revoked role,
  untrusted/stale head. No language model or claimed expertise automatically verifies truth.
- **Current state:** `PROTOTYPED_TESTED_CI_PENDING_INDEPENDENT_REVIEW` in draft PR #36.
  Code SHA `55f1c03a1904148e7c7360da4a2dd05ee695f49b` passed
  [push CI 39542413641](https://github.com/David-std/AWF/actions/runs/39542413641)
  and [PR CI 39542418761](https://github.com/David-std/AWF/actions/runs/39542418761),
  4/4 Ubuntu/Windows × Python 3.12/3.13; Ubuntu 3.12 449 tests passed, Pyright zero errors.
  A documentation follow-up requires its own CI. Tests and final
  CI must be recorded only after their actual execution. All outcomes leave
  `scientific_adjudications=0`, `training_authorized=false`,
  `review_attestation_authorized=false`, `source_rights_verified=false`.
- **Next step:** independent panel governance, signed resolution decisions
  and a reversible formal state transition, as separate increments once actual
  human-review/authority criteria and independent evidence standards are agreed.

## AWF-R039 — Third-party scientific arbitration and reconsideration

- **Parent:** PR #36 signed disagreement protocol. State on draft PR #37:
  `ENGINEERING_TESTED_CI_PASS_INDEPENDENT_REVIEW_PENDING`.
- **Inputs:** exact signed proposer, two independently authenticated reviewer
  assessments, SHA-pinned private disagreement case, externally pinned
  evidence-ledger head, existing Ed25519 reviewer trust policy and trusted time.
- **Receipt:** `SCIENTIFIC_ARBITRATION` source- and requirement-bound event
  signed with `SCIENTIFIC_ARBITER` role; includes reasoning, limitations,
  and prior source support references. Repeatable reconsideration chain
  requires a distinct authorized actor, `supersedes_ref`, explicit new
  grounds and independently recorded new support after prior signed decision.
- **External trust:** `ExternalQualificationPort` requires independent
  qualification/identity/conflict-of-interest evidence and policy SHA; no
  production adapter is included, so `procedure_verified` remains false
  without a genuinely trusted verifier.
- **Safety outcomes:** zero automated formal adjudications, no automatic
  review-attestation, dataset rights, training permission or historical-rule
  disposition transitions. Still 0/168 MUST adjudicated and 16 DEFERRED_LAB
  EVAL_ONLY. No corpus or reviewer identity uploaded.
- **Negative gates:** self-review, duplicate actor, revoked role, stale head,
  missing/cross-source case, tampered signatures, invalid chronology,
  old evidence disguised as new and wrong appeal chain fail closed.
  See [ADR-0030](adr/0030-third-party-scientific-arbitration.md)
  and [private API guide](SCIENTIFIC_ARBITRATION_S2.md).

### AWF-R039 engineering verification checkpoint

- Functional SHA `0205780d2f5e0139db2ed6db3585e58efdd79f40` completed
  [push CI 39544667960](https://github.com/David-std/AWF/actions/runs/39544667960)
  and [PR CI 39544672301](https://github.com/David-std/AWF/actions/runs/39544672301):
  each SUCCESS on all 4 Ubuntu/Windows × Python 3.12/3.13 combinations.
- Ubuntu Python 3.12: 459 pytest PASS, Pyright 0 errors/0 warnings,
  Ruff 0.14 lint/format PASS and package build PASS. Tests use synthetic
  signers, simulated qualification authority and synthetic SQLite evidence,
  not actual qualified human arbitrators.
- This confirms an executable procedural prototype, **not** science
  adjudication, employment credentials, IP ownership or training permission.
- The subsequent documentation reconciliation must be verified at its own
  exact SHA; this record is the code checkpoint only.

## AWF-R040 — Independent scientific governance quorum and reversible procedural status

- **Parent:** draft PR #37 signed independent arbitration and reconsideration.
  Implementation in [draft PR #38](https://github.com/David-std/AWF/pull/38)
  on `feat/s2-governance-transitions`; status
  `ENGINEERING_TESTED_DEPENDS_ON_REAL_GOVERNANCE_AUTHORITY`.
- **Contract:** canonical, externally SHA-pinned governance policy with quorum
  2–5 and max actions 1–16; exact run, source, archive SHA, requirement SHA,
  disagreement case SHA, last signed arbitration ref, predecessor ref and
  signed `GOVERNANCE_APPROVER` quorum (Ed25519).
- **Procedural states:** `OPEN→RATIFIED_PROCEDURAL→SUSPENDED→OPEN`, append-only
  and bounded; suspend/reopen require primary RULE_SUPPORT recorded after the
  previous action signatures. Invalid jumps or same actors fail closed.
- **Independent qualification:** no production `ExternalGovernanceAuthorityPort`.
  Actors/keys must be independently authorized by an appointed institution
  with real human qualification and conflict evidence. Without the authority
  OR independently qualified arbiter, result remains `OPEN` with
  `applied_actions=0`. A local hash or two signed keys is not enough.
- **Invariants:** all historic knowledge requirements remain unchanged;
  `scientific_adjudications=0`, `training_authorized=false`,
  `source_rights_verified=false`, `review_attestation_authorized=false`.
  0/168 MUST adjudicated and 16 DEFERRED_LAB still EVAL_ONLY.
- **Checkpoint:** `edd2301e235c2f0214ab56666dbae30d179c214e` passed
  [push CI 39623798093](https://github.com/David-std/AWF/actions/runs/39623798093)
  4/4, Ubuntu 3.12 472 pytest PASS / Pyright 0 errors.
  [PR CI 39623808300](https://github.com/David-std/AWF/actions/runs/39623808300)
  and subsequent documentation SHA need independent validation.
  See [ADR-0031](adr/0031-scientific-governance-register.md).

## AWF-R041 — Owner-governed two-agent review for evaluation-only pilots

- **Intent:** avoid a compulsory outside academic authority for a privately owned
  ML engineering experiment, without defeating external certification contracts
  in PR #35–#38.
- **Status:** ENGINEERING_TESTED_CI_PASS_REVIEW_PENDING (draft PR #39).
- **Scope:** the existing Ed25519 reviewer infrastructure authenticates
  `PROJECT_OWNER` over `OWNER_EVALUATION_DECISION` (may also be a
  `KNOWLEDGE_REVIEWER` proposer). Agent reports are distinct
  `AGENT_REVIEW_REPORT` ledger events with task/requirement/source
  binding, model/execution *claims*, verdict, reason, limitations and
  independently resolvable RULE_SUPPORT references.
- **Allowed:** owner sign-off to conduct an **EVAL_ONLY pilot**.
- **Not allowed:** no formal scientific adjudication; no rights,
  training, rule-disposition or externally independent governance status.
  Signature ≠ independence; distinct agent run IDs ≠ proven model execution.
- **Tests:** source/task mismatch, duplicated reviewer, forged owner actor,
  changed policy, stale head, swapped source references, owner dual role,
  disagreement preserved and negative decisions.
- **Next task:** map historical 184 rules to source-linked tests and
  instrumented agent runs with independently checked outputs.
  See [ADR-0032](adr/0032-owner-governed-agent-evaluation.md).

### AWF-R041 engineering checkpoint

- Code commit `b72de165412759e62737a0c64afb3cdc276e675a`
  passed [push CI 39630505998](https://github.com/David-std/AWF/actions/runs/39630505998)
  and [PR CI 39630513081](https://github.com/David-std/AWF/actions/runs/39630513081):
  **4/4 matrix jobs each**, Ubuntu/Windows × Python 3.12/3.13.
  Ubuntu Python 3.12: 482 pytest PASS and Pyright 0 errors/0 warnings.
- Scope remains **EVAL_ONLY on otherwise authorized datasets**. No actual
  model execution was performed in CI, no human scientific independence was
  asserted, and no source-rights or training permission was granted.
- Final documentation SHA must receive its own separate CI receipt.


## AWF-R042 — Actual-byte exact-invariant pilot after owner evaluation

- **Dependency:** PR #39 owner-governed pilot gates; this checker does not change that approval contract. Draft PR stacked on #39.
- **Behavior:** source SHA-bound protected literal/context checks for QUANTITY/CITATION/QUOTE/SOURCE_ID, global numeric/modal drift as `NEEDS_REVIEW`, and `document_acceptance=NEEDS_REVIEW` regardless of syntactic PASS.
- **Negative fixtures:** changed/duplicated quantity, moved value, wrong SHA, ambiguous anchor, unsupported schema, unlisted number, causal marker change, non-regular input and mismatched pinned contract.
- **Evidence limits:** synthetic engineering tests; no licensed real corpus or actual LLM output verified. 0/168 MUST adjudicated; 16 laboratory items EVAL_ONLY; no TRAIN.
- **Usage and decision:** `docs/EXACT_INVARIANT_PROBE_S2.md`, ADR-0033. Code SHA `ea384f46d1312baf10961934738e43154d15425a`, [push CI 39644665209](https://github.com/David-std/AWF/actions/runs/39644665209) + [PR CI 39644672812](https://github.com/David-std/AWF/actions/runs/39644672812): 4/4 SUCCESS each, Ubuntu/3.12: 498 tests passed, 0 Pyright errors/warnings, Ruff/build PASS. This demonstrates only synthetic software checks; docs final commit requires separate CI.

## AWF-R043 — Private, real-ledger syntax scope pilot

- **Implementation:** `awf knowledge pilot`, `verification/historical_pilot.py`, `adapters/knowledge/pilot_evidence.py`; reuses AWF-R042 checker and SHA-pinned `PinnedAwsArchive`.
- **Source evidence:** authentic AWS 3.19.1 ZIP at SHA `ccff7d4f8c672a6ec1305faa128540893c44ee6c373941eece72a61880bb6d3c`; six actual DSR rule IDs; 25 historical code files, 10 directories and 14 research source pointers resolved by **presence only**.
- **Experiment (local):** 6 × 5 = 30 controlled mutations; 12 PASS, 12 NEEDS_REVIEW, 6 FAIL. In six cases a contradictory distant sentence produced a syntactic PASS, and every case remains `document_acceptance=NEEDS_REVIEW`. No independently reviewed semantic accuracy label or training authorization.
- **Engineering acceptance:** code SHA `9f9d2467b0b7cabd88c3181d96dd12251cd1ddf8` push [39656095522](https://github.com/David-std/AWF/actions/runs/39656095522), PR [39656102213](https://github.com/David-std/AWF/actions/runs/39656102213), 4/4 SUCCESS each; 503 Ubuntu/3.12 tests, Pyright 0 errors/warnings, Ruff/build pass.
- **Limits:** no 168 MUST adjudicated; 16 DEFERRED_LAB EVAL_ONLY; no real model runs, private text in GitHub, independent gold dataset or original legacy code execution. Documented in [PR #41 pilot handoff](handoffs/2026-10-21-S2-PR41-HISTORICAL-PILOT.md).

## AWF-R044 — Instrumented local model invocation, not model-report self-attestation

- **Code:** `AgentExecutionPort`, `AgentTask`, `ProviderObservation`, `run_instrumented_agent`, strict Ollama localhost adapter, offline fake, opt-in CLI `awf agent-run`, private SHA-bound output/receipt.
- **Observed real provider on authorized ASUS:** Qwen2.5 7B instruct via local Ollama on code SHA `b0274f7f126300913897f36222a46885b9ac6883`: arithmetic prompt only, output matched `4`, generated tokens reported 2, client elapsed 28295942700ns, model digest reported `845dbda0ea48ed749caafd9e6037047aa19acfcfd82e704d7ca97d631a0b697e`. Real inference occurred within Ollama service as observed by local HTTP exchange; independent cryptographic attestation of weights **not** established.
- **Security / negative controls:** explicit CLI flag, bounded input/output/timeout, loopback-only, reported digest consistency pre/post, model mismatch, malformed output, invalid timing, symlink path rejection and no content in stdout/receipt; `training_authorized=false` / `document_acceptance=NEEDS_REVIEW` hard-coded.
- **Synthetic CI:** functional SHA push [39659983350](https://github.com/David-std/AWF/actions/runs/39659983350), PR [39659995545](https://github.com/David-std/AWF/actions/runs/39659995545); 522 tests Ubuntu/3.12, Pyright 0 errors, Ruff/build PASS; full matrix status must be checked before claiming 4/4.
- **Next:** independently reviewed, rights-cleared text benchmark and offline-vs-model comparisons; 0/168 historical MUST adjudicated, 16 laboratory items EVAL_ONLY. [Handoff](handoffs/2026-10-21-S2-PR42-LOCAL-AGENT.md), ADR-0034.

## AWF-R045 — Explicitly synthetic, source-bound checker diagnostic (S3)

- **Status:** engineering implementation, **not** independent semantic gold. Code `evaluation/synthetic_scope.py` + CLI `awf evaluate-synthetic DATASET --expected-sha256`, actual checker invocation and output free of original/candidate prose, data pinned to caller-supplied SHA.
- **Test material:** 8 fictional synthetic-only ES/EN examples (4 per language) with developer-authored labels; no historical AWS text, human-reviewed manuscripts, third-party dataset, external API or training. Input refuses `HOLDOUT`, `TRAIN`, `REVIEWED_GOLD`, and any claim of `INDEPENDENT_REVIEWED` without a separately authorized protocol.
- **Measured syntactic behavior on synthetic fixtures:** 2 FAIL-on-DRIFT, 2 PASS-on-DRIFT (false clear), 1 NEEDS_REVIEW-on-DRIFT; 2 PASS-on-PRESERVED, 1 NEEDS_REVIEW-on-PRESERVED; no FAIL-on-PRESERVED. Strict detection 2/5=0.4, false clear 2/5=0.4, review escalation 2/8=0.25. **These percentages are NOT model quality/generalization estimates.**
- **Engineering verification:** functional SHA `d44b289b119891730e0a8ea08c31913e6f69477b`; push CI [39666512041](https://github.com/David-std/AWF/actions/runs/39666512041), PR CI [39666522033](https://github.com/David-std/AWF/actions/runs/39666522033). Ubuntu/3.12: 534 tests PASS, Ruff format/lint PASS, Pyright 0 errors/warnings, wheel/sdist build PASS. Separate final documentation SHA to be verified.
- **Future:** independently labeled, rights-cleared document gold with reviewer provenance and group-isolated sealed holdout; future NLI/model comparisons without false `PASS`. No 168 MUST ratified, 16 DEFERRED_LAB remain EVAL_ONLY. [Handoff](handoffs/2026-10-21-S3-PR43-SYNTHETIC-SCOPE.md), [ADR-0035](adr/0035-synthetic-evaluation-boundary.md).

## AWF-R046 — Local LoRA artefact independently checked (2026-10-21)

- **Prior code SHA:** `68a7a3143415672faafb7f908ae44e8d790825c8`, PR #45, 4/4 green [push 39683381527](https://github.com/David-std/AWF/actions/runs/39683381527), 4/4 green [PR 39683389762](https://github.com/David-std/AWF/actions/runs/39683389762), 546 Ubuntu/3.12 tests, Pyright 0 errors, Ruff/build PASS.
- **Actual gradient-run:** RTX 4050, Qwen2.5-0.5B-Instruct at source SHA `7ae557604adf67be50417f59c2c2f167def9a775`, synthetic manifest SHA `73c1c93971dcdfecd783bd16c747f70a77b04158e05e54af00a9716958770fda`. Eight observed updates, loss 0.9749333; max GPU memory 1,268,997,632 bytes. Saved seven files with matching receipt hashes and 2,175,168-byte `adapter_model.safetensors` in ignored private local storage. Re-loaded PEFT adapter offline and generated eight tokens. 96/96 adapter tensors nonzero. No manuscript/holdout read.
- **Observed defect:** previous PEFT adapter configuration saved `revision:null`; the present increment explicitly stores `MODEL_REVISION` in new LoRA configs and supplies a stdlib, bytes-only `verify_adapter` CLI for independent hash/config verification. Original run receipt remains unmodified. Verify the new commit CI and any post-fix run separately.
- **Boundaries:** self-authored synthetic examples only, zero adjudicated AWS MUST, 16 DEFERRED_LAB EVAL_ONLY, no human-reviewed gold, no validated quality improvement, no detector efficacy, no training on source manuscripts, no weights in Git. [Handoff](handoffs/2026-10-21-S3-PR45-LORA-TRAINING.md).

### AWF-R046 — Post-fix LoRA artifact evidence (append-only)

- Code commit `6d31a353d58bc48139ef78b2f199237c73821f30` tested: [push 39691797573](https://github.com/David-std/AWF/actions/runs/39691797573), [PR 39691803895](https://github.com/David-std/AWF/actions/runs/39691803895), both **4/4 SUCCESS**, 555 Ubuntu/3.12 tests PASS, 0 Pyright errors.
- Postfix local synthetic run `f4e66e7e8e3b420d8dd74dfab79536fc`: 8 observed gradient updates, loss 0.9806; receipt SHA `2b37cc7f8376be93ade5da3429f1445a8298fb33cf28c9de849e45a80b7c28e1`, adapter SHA `8261a513e3a2fa517f13814bf422669d4763f62b5ff1f3fcacbf94a3dd26f319`; 7/7 artifact hashes valid, `adapter_config.revision` equals pinned Qwen base SHA, offline PEFT reload success, 96 nonzero tensors, eight new tokens generated privately.
- No source-text rights, semantic gold, quality improvement or human authorship verification. No weights or dataset released. #44 is a distinct experimental PR, #45 remains owner-governed draft on #43.

## AWF-R047 — Private paired base-vs-adapter diagnostic (2026-10-21)

- **Purpose:** compare an existing pinned Qwen 0.5B baseline and an authentic receipt-verified LoRA on exactly matched development-only validation prompts without replaying training, accessing a sealed holdout, exporting private prose, or making unsupported academic quality claims.
- **Artifacts:** [draft PR #46](https://github.com/David-std/AWF/pull/46), `src/awf/evaluation/paired_lora.py`, `tests/unit/test_paired_lora.py`, [ADR-0037](adr/0037-paired-adapter-diagnostic.md), [private evaluation docs](PAIRED_LORA_EVALUATION_S3.md), [gold protocol](INDEPENDENT_GOLD_PROTOCOL_S3.md).
- **Observed execution:** 2 synthetic validation prompts, one changed model output, zero academic labels, local RTX 4050, process success. Private receipt SHA `c340de7458b9898749a226b23759d2ba43d46d3b054aa2f656ad603d062559aa`; both receipt and raw output file have been preserved and verified against scratch. Prior failed `BatchEncoding` handling remains a negative record.
- **Pending:** final SHA CI; independent reviewer and source-rights verification; blind academic gold, paired semantic/error metrics with sufficient sample; 168 historical MUST still unadjudicated and 16 DEFERRED_LAB still evaluation-only.
- **Epistemic classification:** `ENGINEERING_SMOKE_MEASURED`, `SCHOLARLY_GOLD_NOT_MEASURED`. Differences in generated bytes do not imply improved preservation or meaningful quality.

## AWF-R048 — Candidate-gold intake and blinded review diagnostic (2026-10-21)

- **Stack:** draft [PR #47](https://github.com/David-std/AWF/pull/47) on draft #46 → #45 → #43. #44 remains experimental and parallel; no merges or retraining.
- **Contract:** metadata-only, SHA-pinned `gold_intake.py`, exact role/split/rights-claim fields, A/B conditions and immutable source identifiers. Detects author/document/source **and content-hash** split collisions. Holds sealed-test annotations out of development. Two distinct declared reviewers per criterion, unknown/disagreement not treated as PASS, confirmed critical drift dominates unknown.
- **Evidence:** 15 local synthetic tests PASS including parser/CLI negative checks; Ruff lint local PASS. CI at exact code SHA `98b52c959ad1c747e5c8997c8597985ce1aaed91` must be checked separately, as must the documentation commit. See [ADR-0038](adr/0038-blind-gold-candidate-intake.md), [usage](GOLD_INTAKE_S3.md), [reviewer instructions](GOLD_REVIEWER_INSTRUCTIONS_S3.md) and [handoff](handoffs/2026-10-21-S3-PR47-GOLD-INTAKE.md).
- **Never upgraded:** rights source material **not** opened or independently verified, two real qualified humans **not** evidenced, no gold adjudication, no semantic/citation accuracy result, no meaningful paired academic benchmark. 168 legacy MUST remain UNRESOLVED; 16 DEFERRED_LAB remain EVAL_ONLY.


## AWF-R049 — External-corpus candidate import and bilingual pilot (2026-12-09)

- Code: `training/external_corpus.py`, opt-in v2 branch in `training/manifest.py`, preflight/execute separation in `training/runner.py`, and explicit `external_candidate_mix_v1.json` tracks.
- Private execution: 8,800 candidate train + 750 development + 450 previously curated reserved records; real content/provenance hashes and source/objective/language labels. No automatic EN→ES translation or assumed detector transfer.
- Tests cover source/file tampering, strict JSON, quotas, metadata schema, source/group isolation, path traversal/symlinks, no overwrite, deterministic selection, no reserved-text/provenance reads and candidate rejection before ML imports. Existing schema-1 smoke/owner cases remain tested.
- Boundaries: `EXTERNAL_CANDIDATE` is preflight-only; no legal/scientific/semantic promotion, independent gold, new SFT or detector benchmark. Public Git contains no corpus text or weights.
- Decisions and usage: [ADR-0039](adr/0039-external-corpus-candidate-pilot.md), [external-corpus guide](EXTERNAL_CORPUS_S3.md).


## AWF-R050 — Source-declared noncommercial research and exact context (2026-12-09)

- `training/research_data.py` verifies pinned dataset/model card declarations, limits use scope and filters unknown generators and context overflows; `token_budget.py` measures the actual runner conversational format without weights or reserve reads.
- Schema 2.1 `EXTERNAL_RESEARCH` requires explicit research opt-in and operator authorization; current context must match the prepared policy and is recomputed before model weights. Legacy contracts and non-executable candidates remain supported.
- Actual private subset: 8,219 train / 712 development, including 229 direct expert-edited AI training pairs and 1,993 Spanish training pairs, all fitting 1,024 tokens. Source-declared rights are not independent certification, and the old reserve remains previously curated material.
- Evidence: [guide](EXTERNAL_RESEARCH_S3.md), [ADR-0040](adr/0040-source-declared-research-and-context.md), metadata-only readiness report in `provenance/`, synthetic/adversarial unit tests and current handoff. No gradient/quality/detector result is claimed.
