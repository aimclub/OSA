# Mistral OCR and Marker parser comparison

This report measures agreement between the Mistral OCR and Marker outputs. Marker is the comparison reference; it is not treated as ground truth. OSA's `MarkdownSectionParser` defines each section as the text below one Markdown heading and before the next heading.

Comparison copies remove chunk comments, `<file name="...">` wrapper lines, and lines containing only an integer. The source Markdown files are left unchanged. Exact titles use OSA's canonical section name. Normalized titles additionally casefold and collapse whitespace. Body WER/CER use visible rendered Markdown text, and are calculated only for exact-title pairs, with Marker as reference and Mistral as hypothesis. WER tokenizes Unicode word sequences; CER compares case-sensitive characters after Unicode NFC normalization and whitespace collapse. Pooled rates divide total edit distances by total Marker reference units; macro rates average per-thesis rates.

These are agreement metrics, not accuracy metrics.

## Overall

- Documents: **10**
- Sections: Mistral **455**, Marker **483**
- Exact title matches: **407** (Mistral precision 89.45%, Marker recall 84.27%, F1 86.78%)
- Case-insensitive normalized title matches: **407** (Mistral precision 89.45%, Marker recall 84.27%, F1 86.78%)
- Exact matches preserving relative order (LCS): **407**; normalized matches preserving relative order: **407**
- Numbering differs in **1 / 407** normalized title pairs; heading level differs in **242 / 407**
- Body agreement for **407** exact-title pairs: pooled WER **23.61%**, macro per-thesis WER **22.02%**; pooled CER **20.27%**, macro per-thesis CER **19.76%**
- Exact-title pairs with an empty Marker reference body: **35** (no rate is defined for an empty reference denominator)

## Per thesis

| Thesis | Sections Mistral / Marker | Exact title matches | Normalized title matches | Exact order (LCS) | Numbering differs | Level differs | Pooled WER | Pooled CER |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| thesis_001 | 63 / 45 | 45 | 45 | 45 | 0 / 45 | 34 / 45 | 7.79% | 7.70% |
| thesis_002 | 64 / 76 | 63 | 63 | 63 | 0 / 63 | 39 / 63 | 7.74% | 7.16% |
| thesis_003 | 46 / 49 | 43 | 43 | 43 | 0 / 43 | 25 / 43 | 4.02% | 3.14% |
| thesis_004 | 45 / 51 | 45 | 45 | 45 | 0 / 45 | 25 / 45 | 7.12% | 7.60% |
| thesis_005 | 24 / 42 | 24 | 24 | 24 | 0 / 24 | 24 / 24 | 46.85% | 48.91% |
| thesis_006 | 45 / 46 | 37 | 37 | 37 | 0 / 37 | 15 / 37 | 40.84% | 34.92% |
| thesis_007 | 27 / 29 | 24 | 24 | 24 | 0 / 24 | 13 / 24 | 18.89% | 15.87% |
| thesis_008 | 70 / 71 | 63 | 63 | 63 | 1 / 63 | 31 / 63 | 10.22% | 8.56% |
| thesis_009 | 28 / 34 | 24 | 24 | 24 | 0 / 24 | 5 / 24 | 40.04% | 34.86% |
| thesis_010 | 43 / 40 | 39 | 39 | 39 | 0 / 39 | 31 / 39 | 36.73% | 28.84% |

## Unmatched headings

### thesis_001

- Mistral-only (18): Concrete Architecture of the AI4Epi Grounded Reporting System; Conceptual Overview of the Grounded Analytical Reporting Framework; Factual Evaluator: Claim-Level Scoring Principle; Grammar Evaluator: Fragment-Level Scoring Principle; Style Evaluator: Fragment-Level Scoring Principle; Orthotypography Evaluator: Fragment-Level Scoring Principle; Tautology Evaluator: Claim-Repetition Scoring Principle; TeKyuJa cHTyaa; KaueCTBO MoJeIu n OgraHueHnI; KaueCTBO Ha TeCTOBoB BbIbOpKe; OrpanuHnMa MoJIeN; Сравнение трёх последних эпидемических волн; Возрастная структура заболеваемости ОРВИ; Интерпретация модели (SHAP); Краткосочные факторе (1 недели); Догосочные факторе (4 недели); Общий вышид; OnncaHne MoJeJn
- Marker-only (0): None

### thesis_002

- Mistral-only (1): Раздел «Чаты»
- Marker-only (13): THE MINISTRY OF SCIENCE AND HIGHER EDUCATION OF THE RUSSIAN FEDERATION; MASTER'S THESIS; ASSIGNMENT; ABSTRACT; the product manager,; the architect,; the project manager,; the engineer,; the QA engineer,; Mermaid diagrams as an accompanying artifact; dynamic context-adaptive retrieval (DCAR) to save tokens.; The continuation of Table 5; Основные переходы:

### thesis_003

- Mistral-only (3): RAG-найплайны: архитектура и задачи; PeKHMbI MapIpyTn3aIIN; AHaJIIN3pe3yJIbTaTOB: 3aJaHa IpepepaHJxHPOBaHH
- Marker-only (6): RAG-пайплайны: архитектура и задачи; Режимы маршрутизации; Общие метрики (применяются ко всем режимам и обеим задачам):; Метрики задачи reranking:; Метрики задачи context\compression:; Анализ результатов: задача переранжирования

### thesis_004

- Mistral-only (0): None
- Marker-only (6): Ministry of Science and Higher; Education of the Russian Federation; ITMO University; Metrics; Hardware and Infrastructure; Limitations

### thesis_005

- Mistral-only (0): None
- Marker-only (18): TERMS AND DEFINITIONS; ABBREVIATIONS; INTRODUCTION; RELATED WORK; Heuristic Meta-Prompt Methods; MULTI-OBJECTIVE RECEPTIVE AUTOMATIC SUFFIX TUNING; Baseline Methods; FRAMEWORK IMPLEMENTATION; EXPERIMENTAL STUDY; CONCLUSION; REFERENCES; APPENDIX A; Your goals:; Output format:; Evaluate:; Return:; Base Prompts; Optimized Prompts, Results, and Computational Environment

### thesis_006

- Mistral-only (8): 3TaII aHaJIIN3a (analysis). 3TaII aHaJIIN3a peaJIIN3OBaH KaK map-reduce KOHBeIep IIO qaJIaM peIO3HTOpHc ITepaTHBbIM IocJIoHbIM yIy6JIeHNEM, YTO Heo6XoIIMO IJIa IIpoeKTOB H3 50-150 TbICrY cTpOK KoJa: o6pa6oTaTb peIO3HTOpHc IeJIHKOM B OJHOM o6paIeHHN K J3bIKOBOH MoJeJIH HeBO3MOJHO H3-3a OgrpaHnueHHn Ha IJIInHy KOHTeKCTa. JIoRnuecka cxema IIpNBedeHa Ha pnc. 4.; IcnoJIb3yEmbIe IaTTePbI IocTpoEHnI aReHTbIX cHCTeM; Приименене 60Льших язбковьх мОделak ka K aHHOta-TOPOB; 1.7.Постановka 3aДачи проектирования; 2.3.ПpeДлaraeMbIe H3MeHeHnB JIoRnKe pa6oTbI cnCTeMbI; Pa3pa6oTka MeToIOJIoTHn TeCTnpoBaHnI TOUHOCTN; CoCTaB KOHTypOB TeCTnpoBaHnI; Эмпирическая проверка контуров D₁ и D₂ на трёх моделях-кандидатах
- Marker-only (9): СОДЕРЖАНИЕ; Используемые паттерны построения агентных систем; Применение больших языковых моделей как аннотаторов; Постановка задачи проектирования; Предлагаемые изменения в логике работы системы; Разработка методологии тестирования точности; Состав контуров тестирования; Эмпирическая проверка контуров $D1$ и $D2$ на трёх моделях-кандидатах; СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

### thesis_007

- Mistral-only (3): Список сокращений и условных обозначений; Кодогенерационная система: семиступенчатый конвейер с валидацией; PaccyJdeHne: GSM8K, MATH, HumanEval, MultiArith
- Marker-only (5): СОДЕРЖАНИЕ; <span id="page-2-0"></span>Список сокращений и условных обозначений; <span id="page-0-2"></span>3.1 Кодогенерационная система: семиступенчатый конвейер с валидацией; Рассуждение: GSM8K, MATH, HumanEval, MultiArith; Рассматриваются пять стратегий:

### thesis_008

- Mistral-only (7): Список сокращений и условных обозначений; MeToIOJIoRn; IocTaHOBKn 3aJaU OITHMn3aIIN; CnHnI o6paTHoI cBra3n I erO poJIb B IINKJIe; KJIIOueBbIe HHTepfeiCbI n fOpMaTbI daHHbIX; O6cyKdHne; O6cyKdHne
- Marker-only (8): <span id="page-3-0"></span>Список сокращений и условных обозначений; Положения, выносимые на защиту:; Методология; Постановки задач оптимизации; Сигнал обратной связи и его роль в цикле; Ключевые интерфейсы и форматы данных; Обсуждение; Обсуждение

### thesis_009

- Mistral-only (4): Метрики точности; Критерии валидации; Примеры модификации прогнозов. Каждый результат взаимодействия с системой может быть отнесен к одной из трех категорий.; Успешный результат
- Marker-only (10): СОДЕРЖАНИЕ; СПИСОК СОКРАЩЕНИЙ И УСЛОВНЫХ ОБОЗНАЧЕНИЙ; термины и определения; Положения, выносимые на защиту:; Подход 2: модификация эпидемиологических параметров PINN; Мотивация перехода от модификации функции потерь к модификации параметров; Ограничения исследования; Направления дальнейших исследований; ЗАКЛЮЧЕНИЕ; СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ

### thesis_010

- Mistral-only (4): Chapter 1 Related Work; Locality.; Forgetting.; Summary of method families
- Marker-only (1): CHAPTER 1. RELATED WORK
