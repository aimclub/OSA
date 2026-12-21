<!-- chunk:1-5 source:sheet_1_14_05_Лазутов__p001-005.md -->

## **CONTENTS**

| LIST<br>OF<br>ABBREVIATIONS<br>AND<br>SYMBOLS                                                    | 3   |
|--------------------------------------------------------------------------------------------------|-----|
| TERMS<br>AND<br>DEFINITIONS                                                                      | 4   |
| INTRODUCTION                                                                                     | 8   |
| Relevance<br>of<br>the<br>Topic                                                                  | 8   |
| Degree<br>of<br>Development<br>of<br>the<br>Topic                                                | 9   |
| Problem<br>Statement                                                                             | 10  |
| Research<br>Gap                                                                                  | 10  |
| Goal<br>and<br>Objectives<br>of<br>the<br>Research                                               | 10  |
| Object<br>and<br>Subject<br>of<br>the<br>Research                                                | 11  |
| Scientific<br>Novelty                                                                            | 11  |
| Provisions<br>Submitted<br>for<br>Defense                                                        | 12  |
| Practical<br>Significance                                                                        | 12  |
| Research<br>Methods                                                                              | 12  |
| Methodological<br>and<br>Theoretical<br>Basis<br>of<br>the<br>Research                           | 13  |
| Reliability<br>and<br>Approbation<br>of<br>Results                                               | 13  |
| Structure<br>of<br>the<br>Thesis                                                                 | 13  |
| 1<br>Related<br>Work<br>and<br>Problem<br>Formulation                                            | 14  |
| 1.1<br>Epidemic<br>Surveillance<br>and<br>Analytical<br>Reporting<br>in<br>Public<br>Health      | 14  |
| 1.2<br>Early<br>Warning<br>Approaches<br>in<br>Infectious<br>Disease<br>Monitoring               | 15  |
| 1.3<br>Short-term<br>Epidemic<br>Forecasting<br>Methods                                          | 16  |
| 1.4<br>Explainable<br>Machine<br>Learning<br>in<br>Epidemiology                                  | 17  |
| 1.5<br>Grounded<br>Text<br>Generation<br>and<br>Multi-agent<br>LLM<br>Systems                    | 19  |
| 1.6<br>Comparative<br>Positioning<br>of<br>Agentic<br>Systems<br>for<br>Epidemic<br>Intelligence | and |
| Evidence-Constrained<br>Surveillance-Report<br>Generation                                        | 21  |
| 1.7<br>Research<br>Gap<br>and<br>Formal<br>Problem<br>Statement                                  | 23  |
| 2<br>Architecture<br>of<br>the<br>Proposed<br>Epidemic<br>Surveillance<br>System                 | 25  |
| 2.1<br>General<br>System<br>Logic<br>and<br>Design<br>Principles                                 | 25  |
| 2.2<br>Data<br>Layer                                                                             | 27  |

| 2.3<br>Quantitative<br>Analysis<br>Layer                                   | 29 |
|----------------------------------------------------------------------------|----|
| 2.4<br>Structured<br>Analytical<br>Context<br>Layer                        | 31 |
| 2.5<br>Report<br>Generation<br>Layer                                       | 33 |
| 2.6<br>Evaluation<br>and<br>Output<br>Layer                                | 36 |
| 3<br>Empirical<br>Quantitative<br>Analysis<br>Methodology                  | 40 |
| 3.1<br>Empirical<br>Data<br>and<br>Study<br>Scope                          | 40 |
| 3.2<br>Data<br>Preprocessing<br>and<br>Feature<br>Construction             | 41 |
| 3.3<br>Short-Term<br>Forecasting<br>and<br>Prediction<br>Intervals         | 42 |
| 3.4<br>Epidemic-Wave<br>and<br>Age-Group<br>Analysis                       | 43 |
| 3.5<br>SHAP-based<br>Interpretation<br>and<br>Model-Quality<br>Diagnostics | 44 |
| 4<br>Experimental<br>Design<br>and<br>Results                              | 47 |
| 4.1<br>Experimental<br>Protocol                                            | 47 |
| 4.2<br>Section-Level<br>Examples<br>and<br>Qualitative<br>Analysis         | 48 |
| 4.3<br>Evaluator-Based<br>Diagnostic<br>Results                            | 55 |
| 4.4<br>Discussion<br>of<br>Findings<br>and<br>Evaluation<br>Limitations    | 57 |
| CONCLUSION                                                                 | 60 |

## **LIST OF ABBREVIATIONS AND SYMBOLS**

AI – artificial intelligence

AI4Science – artificial intelligence for science

ARI – acute respiratory infection

ARIMAX – autoregressive integrated moving average with exogenous variables

COVID-19 – coronavirus disease 2019

FWHM – full width at half maximum

LLM – large language model

LSTM – long short-term memory

MAE – mean absolute error

MCP – Model Context Protocol

MEM – Moving Epidemic Method

NLP – natural language processing

R² – coefficient of determination

RAG – retrieval-augmented generation

RMSE – root mean squared error

SHAP – SHapley Additive exPlanations

XAI – explainable artificial intelligence

## **TERMS AND DEFINITIONS**

Analytical reporting – In this thesis, analytical reporting denotes the evidence-constrained preparation of surveillance-report text from structured quantitative and model-derived evidence.

Calibration – Calibration is the statistical agreement between forecast probabilities and observed outcomes; in the case of prediction intervals, it means that realized outcomes fall inside the interval about as often as the nominal coverage suggests (Angelopoulos & Bates, 2021).

Decision support system – In this thesis, a decision support system is a software system that supports expert decision-making by organizing heterogeneous evidence, structured analysis, and evaluation outputs into a reviewable workflow. It assists expert judgement by making the evidence base and generated interpretation easier to inspect.

Document-grounded generation – Document-grounded generation is a more restricted form of grounding in which the model is constrained by a defined source document or source material rather than by open-ended retrieval over a broad information space (Koga et al., 2025).

Early warning model – An early warning model is the analytical component inside an early warning system that estimates risk, predicts change, or identifies anomalous behavior in surveillance data (Hu et al., 2025; Villanueva-Miranda et al., 2025).

Early warning signal – An early warning signal is a measurable indication that a monitored epidemiological system may be approaching an unfavorable transition, such as renewed growth or instability (Southall et al., 2021; Zhang et al., 2024).

Early warning system – An early warning system is the broader operational framework that collects inputs, processes them, and issues warnings about a possible unfavorable epidemiological change (Z. Li et al., 2024; Hu et al., 2025).

Editor – In this thesis, the editor is an optional language-model agent that performs semantic-preserving editorial refinement after narrator generation and before final evaluation.

Endogenous predictors – Endogenous predictors are signals derived from the epidemic series itself, such as recent incidence levels, lagged values, short-run trends, and seasonal structure (Keshavamurthy et al., 2025; Chowell & Skums, 2024).

Epidemic wave – In this thesis, an epidemic wave means a temporally localized rise and decline in disease incidence within a surveillance series. Wave comparison in the thesis is used as a descriptive analytical tool rather than as a causal explanation of transmission dynamics.

Evaluator – In this thesis, an evaluator is a deterministic or LLM-as-a-judge component that assesses a generated report or report section against explicit criteria such as numerical fidelity, factual support, redundancy control, grammar, orthotypography, and style. Evaluators provide diagnostic support for expert epidemiological validation.

Evidential overreach – Evidential overreach means a generated statement that goes beyond the structured analytical context, for example by converting a predictive association into a causal epidemiological explanation.

Exogenous predictors – Exogenous predictors are variables external to the target epidemic series, such as temperature, humidity, mobility, holidays, or other contextual indicators that may improve prediction (Koge & Wagatsuma, 2025; Pan et al., 2025).

Explainable artificial intelligence (XAI) – Explainable artificial intelligence is the broader family of methods used to make model behavior more transparent, reviewable, and trustworthy for human users (Sadeghi et al., 2024; Mienye & Sun, 2024).

Factual consistency – Factual consistency means that each textual claim is supported by the available evidence and does not introduce unsupported details, hidden assumptions, or invented causal explanations (Croxford et al., 2025).

Feature attribution – A feature-attribution method estimates how much each input variable contributed to a model output relative to a reference state (Ponce-Bobadilla et al., 2024).

Forecast driver – In this thesis, a forecast driver is any variable that materially influences the predicted future influenza incidence, such as recent epidemiological history, seasonal descriptors, or exogenous meteorological factors (Koge & Wagatsuma, 2025; Zhuang et al., 2025).

FWHM – FWHM, short for full width at half maximum, means the width of a peak measured between the two points where the curve reaches half of its maximum height. In the thesis, this quantity is used descriptively to characterize the width of an epidemic wave or age-profile peak.

Global explanation – A global explanation describes how a model behaves across many observations and identifies variables that tend to be influential overall (Ponce-Bobadilla et al., 2024; Sadeghi et al., 2024).

Grounded text generation – Grounded text generation means the production of text under explicit dependence on an external evidence source rather than on model memory alone, so that the main statements can be checked against that evidence (Slobodkin et al., 2024; Huang & Huang, 2024; Ni et al., 2025).

Infectious disease surveillance – Infectious disease surveillance is the continuous collection, analysis, interpretation, and communication of health-related data for timely public-health action (Shen et al., 2025).

Information density – In this thesis, information density means the degree to which a surveillance report conveys analytically useful content without unnecessary filler, redundancy, or empty reformulation. This study-specific term is used as a practical reporting-quality criterion in expert review.

---

<!-- chunk:6-10 source:sheet_1_14_05_Лазутов__p006-010.md -->

Interpretability – In this thesis, interpretability means the degree to which a human analyst can understand why a model produced a given forecast and which factors influenced it most strongly (Sadeghi et al., 2024; Carriero et al., 2025).

LLM-as-a-judge – LLM-as-a-judge is the use of a large language model as an evaluator of generated outputs under explicit scoring criteria rather than as the primary generator of the text itself (Gu et al., 2024).

Local explanation – A local explanation focuses on one specific prediction and shows which variables contributed most strongly in that case (Ponce-Bobadilla et al., 2024; Sadeghi et al., 2024).

Logical consistency – Logical consistency means that the surveillance report does not contain internal contradictions between its sections and that its claims about current conditions, future outlook, and uncertainty remain mutually compatible (Tam et al., 2024; Chen et al., 2025).

Multi-agent system – In the LLM context, a multi-agent system is an architecture in which several specialized agents interact, exchange intermediate outputs, and coordinate their actions toward a shared objective (X. Li et al., 2024; Xu & Sankar, 2025).

Numerical drift – Numerical drift means a mismatch between generated text and the approved quantitative evidence, including wrong horizons, incorrect values, sign errors, or unjustified rounding that changes analytical meaning.

Numerical fidelity – In this thesis, numerical fidelity means exact agreement between the numbers stated in the surveillance report and the corresponding values in the approved analytical record. This interpretation is consistent with source-aware and factuality-oriented evaluation in medical text generation (Croxford et al., 2025).

Orchestration regime – In this thesis, an orchestration regime means a specific organization of agent roles and control steps used to produce a surveillance report under fixed evidence conditions. This use is consistent with the literature on LLM-based multi-agent workflow design and comparative evaluation (X. Li et al., 2024; Chen et al., 2025).

Point forecast – A point forecast is a single expected future value produced by a forecasting model for a given target and horizon (Chowell & Skums, 2024).

Prediction interval – A prediction interval is a range of plausible future values associated with a stated probability or coverage target, and it is used to represent forecast uncertainty explicitly (Angelopoulos & Bates, 2021; Keshavamurthy et al., 2025).

Retrieval-augmented generation (RAG) – Retrieval-augmented generation is an approach in which the model first retrieves relevant external content and then uses that content during generation in order to improve factual alignment and reduce unsupported invention (Huang & Huang, 2024; Amugongo et al., 2025).

Section-level narrator – In this thesis, a section-level narrator is a compact language-model agent that receives a bounded slice of the structured analytical context and drafts one defined section of the surveillance report.

Semantic-preserving editorial refinement – In this thesis, semantic-preserving editorial refinement means a controlled rewrite that aims to improve readability, compression, and plain-language clarity while preserving the factual meaning of the narrator draft.

SHAP – SHAP, short for SHapley Additive exPlanations, is a feature-attribution approach derived from cooperative game theory that assigns contribution values to predictors for a given prediction and can also be aggregated to characterize broader model behavior (Ponce-Bobadilla et al., 2024; Choi et al., 2025).

Short-term epidemic forecasting – Short-term epidemic forecasting means the prediction of epidemic dynamics over the next several days or weeks rather than over an entire season or a distant long-range horizon (Chowell & Skums, 2024; Keshavamurthy et al., 2025).

Structured analytical context – In this thesis, a structured analytical context is a fixed and semantically organized set of surveillance statistics, forecast outputs, uncertainty estimates, explanation signals, and model-quality indicators prepared before text generation begins. This study-specific concept extends the broader grounded-generation principle that narration should be constrained by explicit external evidence (Huang & Huang, 2024; Amugongo et al., 2025).

Surveillance report – In this thesis, a surveillance report is a structured expert-facing document that summarizes the current situation, the short-term outlook, uncertainty, forecast drivers, and model limitations in a compact and reviewable form (Rao et al., 2025; Gallifant et al., 2025).

### **INTRODUCTION**

### **Relevance of the Topic**

Infectious disease surveillance (Terms and Definitions) provides the empirical basis for timely public-health action (Shen et al., 2025). Its value depends on the ability to detect meaningful epidemiological change early enough for specialists to respond. Recent reviews show that this task has become more difficult because surveillance systems increasingly rely on heterogeneous, rapidly updated, and multi-source data streams (Shen et al., 2025; Hu et al., 2025).

Within this logic, early warning (Terms and Definitions) is used as an anticipatory function of surveillance: it supports the identification of unfavorable epidemiological change before escalation becomes evident in routine observations (Hu et al., 2025; Villanueva-Miranda et al., 2025). Influenza is a suitable empirical setting for such work because it requires regular interpretation of quantitative values under strong seasonal and short-term variability. Influenza surveillance also requires broader expert interpretation, including comparison with recent seasons and age-group patterns, as illustrated by Karpova et al. (2020). This makes influenza appropriate for studying how quantitative surveillance data can be transformed into evidence-constrained report text that supports epidemiological inference.

Short-term epidemic forecasting (Terms and Definitions) is included as one analytical source inside the reporting workflow. The thesis uses a several-week horizon because influenza forecast accuracy usually declines as the prediction horizon becomes longer, especially under irregular seasonality and rapid epidemic change (Viboud & Vespignani, 2019; Fiandrino et al., 2025). At this scale, forecasting supports situational awareness, local preparedness, and short-term risk interpretation (Keshavamurthy et al., 2025). In the proposed workflow, the forecasting component supplies structured quantitative evidence for epidemiological inference and evidence-constrained surveillance-report generation.

Interpretability (Terms and Definitions) is required as part of this interpretation of quantitative values. Specialists must be able to examine which signals influenced the analytical output and whether these signals are plausible in epidemiological terms. In healthcare, explainable artificial intelligence is used to make model behavior more transparent and reviewable (Mienye & Sun, 2024). In the present thesis, such explanations support surveillance reporting as model-derived interpretive evidence; causal claims require separate epidemiological justification.

Large language models (Terms and Definitions) create new opportunities for generating expert-facing text in medicine and public health. Recent studies examine LLMs and related NLP methods in infectious disease tasks such as prediction, diagnosis, and evidence synthesis (Omar et al., 2024). The main limitation is equally clear: LLMs can produce fluent and plausible text that is factually incorrect or unsupported by the available evidence (Huang et al., 2025; Agarwal et al., 2024). In public-health reporting, this risk is methodologically unacceptable because the final text must remain traceable to approved evidence.

This thesis therefore focuses on epidemiological inference supported by grounded generation over structured quantitative time-series evidence. The generated surveillance report must depend on an approved analytical evidence set. In this thesis, this evidence set is a structured analytical context rather than open-ended web retrieval. It is built from quantitative data and derived analytical outputs; in the empirical instantiation, these values come from influenza surveillance and aligned contextual factors. Analytical reporting denotes the evidence-constrained preparation of the surveillance-report text through which this inference is communicated. In the broader literature, retrieval-augmented generation uses external knowledge to reduce dependence on model memory alone (Huang & Huang, 2024), while trustworthy RAG research treats grounding as a reliability requirement when unsupported statements are costly (Ni et al., 2025).

Multi-agent LLM systems (Terms and Definitions) are relevant because complex surveillance-report generation tasks can be divided among specialized roles instead of being handled by one unrestricted generation step. Recent surveys describe such systems as workflows in which several agents coordinate toward a shared task (X. Li et al., 2024). In this thesis, the principle is implemented through a compact functional design. Section-level narrators generate grounded report sections, the editor performs semantic-preserving refinement, and evaluators assess the surveillance report under an LLM-as-a-judge pattern (Terms and Definitions). The thesis follows a coherent methodological sequence. Structured quantitative and model-derived evidence is first organized into a structured analytical context. Section-specific parts of this context are then assigned to compact language-model agents through role-based decomposition. The resulting surveillance report expresses epidemiological inference in a decision-oriented form suitable for expert review.

# **Degree of Development of the Topic**

The topic is developed across several adjacent research areas. Infectious disease surveillance and early warning research provides the public-health context and stresses the need for timely detection, data integration, interpretation, and communication (Shen et al., 2025; Hu et al., 2025). Short-term epidemic forecasting research provides quantitative methods for near-term outlook formation, while explainable artificial intelligence provides methods for making

model-derived signals more transparent and reviewable (Keshavamurthy et al., 2025; Mienye & Sun, 2024).

Grounded text generation and retrieval-augmented generation research addresses the problem of factual support in language-model outputs (Huang & Huang, 2024; Ni et al., 2025). Multi-agent language-model research addresses the organization of complex tasks through specialized roles (X. Li et al., 2024). However, these lines of work are usually treated separately. The present thesis connects them in one surveillance-oriented workflow: structured quantitative evidence is organized into a structured analytical context, report text is generated under evidence constraints through bounded roles, and compact LLM agents are used to support epidemiological inference.

### **Problem Statement**

Accordingly, the problem addressed in this thesis is the development of a multi-agent epidemic surveillance framework that supports epidemiological inference by transforming quantitative data and relevant analytical outputs into grounded surveillance reports suitable for expert use. Methodologically, the problem combines predictive modelling, evidence organization, controlled text generation, and evaluation. It includes the interpretation of quantitative values, the construction of a stable structured analytical context, the preservation of consistency between numerical evidence and textual interpretation, and the evaluation of whether role-based decomposition with compact language models yields reliable evidence-constrained surveillance-report generation in practice.

## **Research Gap**

The research gap lies in the limited development of reusable multi-agent architectures that use compact language models and role-based decomposition to support epidemiological inference through evidence-constrained surveillance-report generation from quantitative data. The gap is especially visible in systems that combine structured quantitative time-series evidence, section-level grounded generation, semantic-preserving editorial refinement, and evaluator-based quality assessment within one coherent reporting workflow.

Grounded text generation is the methodological mechanism that constrains report production to approved analytical evidence. The intended result is epidemiological inference expressed in a decision-oriented surveillance report: situation assessment, risk interpretation, explanation of model-derived signals, and cautious communication of uncertainty.

### **Goal and Objectives of the Research**

The goal of the thesis is to develop and evaluate a multi-agent epidemic surveillance system that supports epidemiological inference through evidence-constrained generation of

---

<!-- chunk:11-15 source:sheet_1_14_05_Лазутов__p011-015.md -->

surveillance-report text from structured quantitative time-series evidence, organized by role-based decomposition and implemented with compact language-model agents. The epidemiological surveillance case is used as the empirical validation domain.

To achieve this goal, the thesis addresses the following objectives. First, it reviews recent research on infectious disease surveillance, early warning, short-term epidemic forecasting, explainable artificial intelligence in healthcare, grounded text generation, and LLM-based multi-agent systems. Second, it develops the architecture of an integrated epidemic surveillance framework. Third, it prepares and analyzes quantitative influenza data and aligned contextual factors for Saint Petersburg as the empirical validation setting. Fourth, it develops analytical components for short-term outlook formation and interpretation of quantitative surveillance values. Fifth, it uses SHAP-based analysis to examine model-derived signals that support expert interpretation. Sixth, it constructs a deterministic structured analytical context, including both current quantitative evidence and broader surveillance context. Seventh, it designs evidence-constrained surveillance-report generation through role-based decomposition with section-level narrators and an editor. Eighth, it evaluates the resulting system using deterministic consistency checks and evaluator-based assessment under the LLM-as-a-judge pattern (Terms and Definitions).

### **Object and Subject of the Research**

The object of research is epidemic surveillance and analytical decision support in public health. The subject of research is the set of methods and architectural principles that support epidemiological inference by transforming quantitative data and domain-specific analytical outputs into grounded surveillance-report text, with epidemiological surveillance used as the validation domain.

# **Scientific Novelty**

The scientific novelty of the thesis lies in the development and evaluation of an integrated surveillance framework that combines routine monitoring, interpretation of quantitative data, structured analytical context construction, and role-based evidence-constrained surveillance-report generation within one methodological workflow. Unlike studies that focus on isolated forecasting or isolated language-generation tasks, the present work treats surveillance-report generation as an evidence-constrained process that supports epidemiological inference.

The structured analytical context provides a reproducible evidence interface for role-based grounded generation of surveillance-report text. It organizes analytical outputs into section-specific context slices, allowing compact language-model agents to generate report

sections under controlled evidence conditions. This mechanism supports traceability, scalability, and systematic evaluation of role-based decomposition in epidemic surveillance reporting.

A central empirical contribution is the study of role-based decomposition with compact language models for evidence-constrained surveillance-report generation over structured quantitative time-series evidence. In the final system, narrators generate section drafts, the editor performs semantic-preserving refinement, and evaluators implement an evidence-aware diagnostic layer. This design makes it possible to study whether role-based decomposition improves report generation under fixed evidence conditions as a mechanism for epidemiological inference.

### **Provisions Submitted for Defense**

The following provisions are submitted for defense. First, evidence-constrained preparation of surveillance-report text from structured quantitative time-series evidence can support epidemiological inference when the evidence space is organized into a structured analytical context. Second, role-based decomposition makes this reporting task more controllable for compact LLM agents because each narrator operates on a bounded section-specific context slice. Third, evaluator-based diagnostics are useful for comparative assessment of generated surveillance reports and should be interpreted together with expert epidemiological validation.

# **Practical Significance**

The practical significance of the thesis lies in the possibility of using the proposed framework as a decision-support instrument for routine epidemic monitoring. Instead of leaving analysts with isolated surveillance plots or numerical values, the system produces structured surveillance reports that summarize the current situation, relevant comparative context, age-group patterns, the near-term outlook, model-derived signals, limitations, and the broader analytical context needed for expert interpretation.

This is practically important because public-health reporting requires the traceable interpretation of quantitative values under evidence constraints. Although the empirical study is centered on Saint Petersburg and influenza surveillance, the architectural logic of the framework is not intrinsically limited to this setting. After domain-specific validation, the same role structure and structured-context interface can be adapted to other surveillance settings that require regular observations and grounded expert reporting.

### **Research Methods**

The study uses methods from infectious disease surveillance, time-series analysis, explainable artificial intelligence, and grounded natural-language generation. Its empirical basis consists of quantitative influenza data for Saint Petersburg enriched with exogenous meteorological covariates. The methodological core of the work includes analytical interpretation of quantitative values, short-term outlook construction, SHAP-based analysis of model-derived signals, deterministic structured-context construction, section-wise grounded surveillance-report generation, optional semantic-preserving editorial refinement, and evaluator-based assessment under a mixed deterministic and LLM-as-a-judge protocol.

# **Methodological and Theoretical Basis of the Research**

The methodological and theoretical basis of the research consists of five connected areas. The first is infectious disease surveillance and public-health intelligence, which define the need for timely interpretation and communication of epidemiological evidence. The second is short-term epidemic forecasting, which provides near-term quantitative evidence for surveillance interpretation. The third is explainable machine learning, which supports transparent review of model-derived signals. The fourth is grounded text generation, which constrains the generated report to approved evidence. The fifth is multi-agent LLM methodology, which provides the role-based organization used by narrators, the editor, and evaluators.

### **Reliability and Approbation of Results**

The reliability of the results is supported by a reproducible experimental workflow, fixed structured analytical contexts, deterministic numerical consistency checks, qualitative analysis of generated report sections, and evaluator-based diagnostics over 32 surveillance weeks and six compact language models. The evaluation provides diagnostic evidence about the behaviour of compact LLM agents under controlled evidence conditions; expert epidemiological validation remains a necessary future step.

The approbation of the results within this thesis is represented by the empirical validation study described in Chapter 4 and by the complete methodological workflow presented in the main chapters. External clinical or epidemiological deployment is treated as a necessary direction for future validation.

### **Structure of the Thesis**

The thesis is organized into four chapters, followed by the conclusion, and references. Chapter 1 reviews the relevant literature and formulates the research gap and the formal problem statement. Chapter 2 presents the architecture of the proposed epidemic surveillance system. Chapter 3 describes the empirical data and quantitative analysis methodology. Chapter 4 presents the experimental design and results. The conclusion summarizes the main findings, contributions, limitations, and directions for future research.

### **1 Related Work and Problem Formulation**

#### **1.1 Epidemic Surveillance and Analytical Reporting in Public Health**

Infectious disease surveillance (Terms and Definitions) is a core public-health function. It combines collection, analysis, interpretation, and communication of health-related data so that public-health action can be taken in time (Shen et al., 2025). This definition is important for the present thesis because the target system is designed to transform quantitative surveillance data into epidemiologically meaningful interpretation.

Integrated and digital surveillance research shows that this interpretive task is becoming more demanding. Lee et al. (2024) describe substantial cross-country variation in how integrated surveillance is organized and implemented, while Shen et al. (2025) discuss the movement toward intelligent, multi-source, data-driven surveillance and early warning. Liscano et al. (2025) show that infectious disease monitoring can also incorporate social media, search behaviour, and other digital traces alongside traditional epidemiological reporting. For the present thesis, this development creates a reporting problem: heterogeneous evidence has to be validated, synthesized, and expressed in a form that supports expert interpretation.

The same requirement appears in public-health intelligence and modelling-for-decision research. Parr et al. (2026) show that sub-national outbreak intelligence depends on data infrastructure, intelligence products, multisector collaboration, and communication capacity. Rao et al. (2025) identify barriers that limit the translation of infectious disease modelling into outbreak-response decisions, including data inconsistencies, fragmented decision-making, and misinterpretation of uncertainty. Hadley et al. (2025) similarly show that communicating modelling results to decision-makers is itself a substantive challenge. For this thesis, these studies motivate a practical methodological requirement: quantitative outputs should be interpreted and communicated proportionately if they are to support decision-oriented surveillance.

Analytical reporting (Terms and Definitions) is used here as a process term. It denotes the evidence-constrained preparation of surveillance-report text from structured quantitative and model-derived evidence. Its purpose is to communicate epidemiological inference to expert users through a controlled reporting mechanism.

Recent epidemic intelligence research points to the same translation bottleneck from another side. Yang et al. (2026) note that traditional epidemic intelligence relies heavily on human epidemiologists for data interpretation and reporting, which can make the process resource-intensive and slow. This observation motivates the proposed multi-agent design. Language-model agents are introduced to discipline report drafting under controlled evidence

conditions and to support epidemiological inference while preserving the role of epidemiological judgement.

Thus, epidemic surveillance and evidence-constrained report generation should be treated as connected functions. Surveillance provides the empirical basis for public-health action, while grounded generation over structured quantitative time-series evidence helps organize this basis into interpretable conclusions. The proposed system follows this logic: it uses role-based decomposition and compact language-model agents to support epidemiological inference and produce a decision-oriented surveillance report that remains faithful to structured evidence and readable for expert users. Taken together, the reviewed studies support one conclusion: timely detection is insufficient unless quantitative evidence is interpreted and communicated in a structured form (Shen et al., 2025; Parr et al., 2026; Rao et al., 2025).

#### **1.2 Early Warning Approaches in Infectious Disease Monitoring**

Early warning approaches (Terms and Definitions) are used to identify elevated risk of outbreak emergence, acceleration, or spread before full escalation becomes obvious in routine surveillance data. Their practical purpose is anticipatory action: earlier situational awareness, faster risk assessment, and more timely public-health response. In the present thesis, early warning is framed as expert early-warning-oriented interpretation supported by short-term forecasts, uncertainty information, model-quality context, and other structured evidence.

The literature describes early warning as a methodologically diverse area. Reviews discuss rule-based thresholds, statistical anomaly detection, model-based forecasting, artificial intelligence methods, and multi-source monitoring frameworks (Z. Li et al., 2024; Hu et al., 2025; Villanueva-Miranda et al., 2025). This diversity is important because epidemiological risk may appear through different quantitative patterns: a threshold exceedance, a forecasted increase, a widening prediction interval, a decline in model reliability, or a pattern that becomes visible only when several signals are interpreted together.

Threshold-based approaches form one major family of early warning methods (Z. Li et al., 2024; Shen et al., 2025). In these approaches, a warning is triggered when observed values exceed predefined limits or deviate sufficiently from historical baselines. Their advantage is operational transparency, but they may react too late when baselines are unstable, generate false alarms when reporting is noisy, or transfer poorly across diseases and local surveillance contexts.

Multi-source and digital early warning forms a second family (Z. Li et al., 2024; Liscano et al., 2025). These approaches use non-traditional sources, such as search behaviour, social media, news reports, or other digital traces, to detect epidemiological change before it is fully visible in confirmed surveillance counts. Liscano et al. (2025) show that such sources can

---

<!-- chunk:16-20 source:sheet_1_14_05_Лазутов__p016-020.md -->

improve timeliness and broaden outbreak sensing, but they also require validation because they are noisy, context-dependent, and not automatically equivalent to epidemiological evidence.

Artificial intelligence and machine-learning approaches form a third family (Hu et al., 2025; Villanueva-Miranda et al., 2025). These methods can detect nonlinear patterns, forecast short-term change, and estimate risk from heterogeneous inputs. Their limitation is that an opaque alert is difficult for specialists to evaluate. For this reason, the present thesis uses AI-based early-warning logic only as expert-facing interpretive support, together with interpretability, uncertainty representation, model-quality information, and grounded reporting.

The proposed system is closest to this third family, while its design follows an interpretable evidence-oriented logic rather than a black-box alert-generator logic. The predictive component produces point forecasts and prediction intervals, while the structured analytical context preserves model-quality information, uncertainty-related values, current surveillance evidence, and interpretation of forecast drivers. These elements support expert early-warning-oriented interpretation, and the final epidemiological judgement remains with the specialist. The system therefore supports epidemiological inference by explaining whether the available evidence indicates elevated risk, why that interpretation is plausible, and where uncertainty remains.

## **1.3 Short-term Epidemic Forecasting Methods**

Short-term epidemic forecasting (Terms and Definitions) is relevant to infectious disease surveillance because it provides near-term quantitative evidence about possible changes in incidence. Long-range influenza forecasting is difficult: as the horizon increases, predictions become more exposed to changes in seasonality, reporting behaviour, contact patterns, and other factors that are hard to anticipate. For this reason, the present thesis uses forecasting as a bounded analytical source for evidence-constrained surveillance-report generation and epidemiological inference (Chowell & Skums, 2024; Fiandrino et al., 2025).

The practical value of a short horizon lies in decision-oriented interpretation. Near-term forecasts can support situational awareness, preparedness, and short-term risk assessment while remaining close enough to current observations to preserve operational relevance. Influenza and influenza-like illness studies commonly evaluate one- to several-week targets, including horizons around one to four weeks, because this scale is useful for routine monitoring and near-term response planning (Tsang et al., 2024; Koge & Wagatsuma, 2025; Fiandrino et al., 2025).

The forecasting literature includes several methodological families, such as statistical time-series models, machine-learning models, deep learning models, and semi-mechanistic or hybrid approaches. This classification provides methodological background for the thesis. Recent influenza and infectious-disease forecasting studies support comparative and context-dependent model selection rather than reliance on one universally superior model family (Chowell & Skums, 2024; Adeoye et al., 2025; Tsang et al., 2024).

For the present work, the more important distinction is between endogenous and exogenous predictors (Terms and Definitions). Endogenous predictors describe information derived from the incidence series itself, while exogenous predictors describe external contextual variables, primarily meteorological covariates. Such variables can be informative when they are temporally aligned, measured reliably, and epidemiologically meaningful, but their inclusion should be justified by data quality and domain relevance rather than by the assumption that adding more variables always improves prediction (Keshavamurthy et al., 2025; Koge & Wagatsuma, 2025).

Point forecasts (Terms and Definitions) and prediction intervals (Terms and Definitions) play different roles in surveillance interpretation. A point forecast gives a central expected trajectory, while a prediction interval describes a plausible range of outcomes. Epidemiological inference should consider the central forecast together with uncertainty, including the possibility of worse future outcomes represented by upper interval bounds (Hao et al., 2025; Gerding et al., 2024).

Forecasting quality should therefore be assessed in relation to the surveillance task and beyond point accuracy alone. A forecast with low average error can still be difficult to use if its uncertainty range is misleading, if its drivers are opaque, or if the output is disconnected from the question faced by analysts. Ensemble approaches and forecasting hubs show one possible robustness strategy, while in this thesis they serve as literature background rather than as the methodological focus (Tsang et al., 2024; Fiandrino et al., 2025; Keshavamurthy et al., 2025).

Thus, short-term epidemic forecasting is treated as one component of structured quantitative time-series evidence. Its role is to supply near-term incidence estimates, uncertainty information, and model-derived signals for the structured analytical context. These outputs become useful for the thesis only when they are interpreted through evidence-constrained report generation, role-based decomposition, and compact LLM agents in order to support epidemiological inference and a decision-oriented surveillance report.

## **1.4 Explainable Machine Learning in Epidemiology**

In epidemiology, machine-learning models are increasingly used for prediction, risk estimation, pattern detection, and short-term forecasting (Atias et al., 2025; Sadeghi et al., 2024). Their practical value depends on predictive accuracy together with transparency, plausibility, relevance, and safety for public-health use. Recent reviews therefore emphasize explainable artificial intelligence as an important methodological direction in health-related machine learning (Sadeghi et al., 2024; Carriero et al., 2025).

Recent healthcare studies agree on a general point: opaque models may achieve strong predictive results, yet still be difficult to trust, validate, and communicate in high-stakes domains (Sadeghi et al., 2024; Carriero et al., 2025). This issue is especially relevant in epidemiology, because public-health users must evaluate predictive accuracy together with the epidemiological plausibility of the stated model drivers (Atias et al., 2025).

In this thesis, a model explanation shows how the trained model used the available variables for a prediction. Causal claims about disease dynamics require separate epidemiological evidence. Carriero et al. (2025) warn that confusion between prediction, description, and explanation can distort conclusions in healthcare, and Atias et al. (2025) make the same point for epidemiology. Therefore, explainable machine learning is used here as a tool for transparent interpretation of quantitative values within epidemiological inference.

Explainability can also be organized at different analytical levels (Sadeghi et al., 2024; Ponce-Bobadilla et al., 2024). A global explanation describes how a model behaves across many observations and identifies variables that tend to be influential overall. A local explanation focuses on one specific prediction and shows which variables contributed most strongly in that case. These two levels are complementary rather than interchangeable. Global explanation is useful for understanding the stable structure of a predictive system, whereas local explanation is useful when an expert needs to interpret one concrete forecast or risk estimate.

One of the most widely used families of explainability methods is feature-attribution analysis. A feature-attribution method estimates how much each input variable contributed to a model output relative to a reference state. Among these methods, SHAP—short for SHapley Additive exPlanations—has become especially influential. SHAP is based on Shapley values from cooperative game theory and assigns contribution values to features for a given prediction; those local contributions can then be aggregated to obtain a broader view of model behaviour. Recent methodological guidance presents SHAP as one of the main practical tools for explaining supervised machine-learning predictions in high-stakes applied domains (Ponce-Bobadilla et al., 2024).

For epidemiological forecasting, feature-attribution analysis is useful because models often combine recent incidence history, seasonal descriptors, environmental covariates, and other contextual variables. In this thesis, SHAP-based outputs provide model-derived analytical evidence inside the structured analytical context. They show how the trained model used predictors for forecasts and provide constrained interpretive material for section-level narrators by indicating which signals supported a forecast, whether their contribution was positive or

negative, and how this information should be interpreted in epidemiological terms. Recent infectious-disease studies illustrate this practical role. Koge and Wagatsuma (2025) show that influenza forecasting can benefit from the combination of surveillance and meteorological variables. Zhuang et al. (2025) use SHAP to identify influential predictors in avian-influenza early-warning modelling. Alotaibi (2026) similarly presents explainable long-sequence forecasting for infectious diseases as a way to improve transparency and operational interpretation. Together, these studies show that explanation can support operational interpretation when it is connected to the forecasting workflow (Koge & Wagatsuma, 2025; Zhuang et al., 2025; Alotaibi, 2026).

At the same time, explainable machine learning in epidemiology still faces methodological limits. Explanation quality depends on model class, feature representation, and data structure. Time-series forecasting adds one specific difficulty: neighbouring lagged predictors are often correlated and may describe one continuing epidemic process rather than separate epidemiological causes. Choi et al. (2025) discuss vector SHAP values for time-series forecasting as a way to preserve grouped temporal meaning in such settings. This limitation is important for the present thesis because SHAP values are used as cautious interpretive evidence for surveillance-report generation, while epidemiological proof requires separate domain validation.

Thus, explainable machine learning in epidemiology should be understood as an approach that makes predictive models more transparent, reviewable, and communicable without confusing prediction with causation. Four conclusions are important for this thesis. First, public-health use requires transparency as well as accuracy (Sadeghi et al., 2024; Carriero et al., 2025). Second, global and local explanations serve different but complementary purposes (Ponce-Bobadilla et al., 2024). Third, SHAP and related feature-attribution methods provide model-derived evidence that can support surveillance-report generation when interpreted cautiously (Ponce-Bobadilla et al., 2024; Choi et al., 2025). Fourth, epidemiological explanation must remain methodologically cautious, because model reasoning is not identical to causal mechanism (Atias et al., 2025; Carriero et al., 2025). These conclusions provide the conceptual basis for using interpretability outputs as one evidence source for epidemiological inference in this thesis.

## **1.5 Grounded Text Generation and Multi-agent LLM Systems**

Grounded text generation (Terms and Definitions) is treated here as evidence-constrained generation rather than free-form response generation. Its central purpose is to make generated statements verifiable against an external source. Slobodkin et al. (2024) describe locally attributable grounded text generation as a process in which generation is conditioned on selected source segments that also support later verification. This view is consistent with retrieval-augmented generation surveys, where grounding connects generation with external knowledge rather than with parametric memory alone (Huang & Huang, 2024; Ni et al., 2025).

A closely related concept is retrieval-augmented generation, usually abbreviated as RAG. In RAG systems, the model retrieves relevant external content and then uses that content during generation (Huang & Huang, 2024; Amugongo et al., 2025). This design is widely discussed as a practical way to reduce hallucinations and improve factual alignment, especially when the task depends on domain knowledge that should come from external evidence rather than model memory alone (Huang & Huang, 2024; Ni et al., 2025). At the same time, the reliability of the final output depends on retrieval quality, evidence selection, and the model's ability to use retrieved context correctly (Ni et al., 2025).

For the present thesis, another distinction is more important than open retrieval. Koga et al. (2025) distinguish retrieval-augmented generation from document-grounded generation. In document-grounded generation, the model is constrained by a defined source document or source material rather than by open-ended retrieval over a broad information space. Methodologically, the proposed surveillance system is closer to this second regime. The model receives a preconstructed structured analytical context derived from quantitative influenza data, uncertainty-related values, model-quality information, and interpretability outputs.

This distinction matters because the present study addresses evidence-bound generation of surveillance-report text. The admissible evidence space is intentionally closed, and the reporting task is to convert validated analytical artifacts into disciplined expert language. Recent healthcare literature supports this design choice. Reviews by Amugongo et al. (2025) and Miao et al. (2025) show that grounding is increasingly used in medical generation to improve factual support and reliability, and they also emphasize that the reliability of downstream text depends strongly on context construction and evaluation rather than on retrieval alone.

A second major methodological strand concerns multi-agent LLM systems. In recent literature, these systems are usually understood as architectures in which several language-model agents are assigned different roles, exchange intermediate outputs, and coordinate toward one task objective (X. Li et al., 2024). In the present thesis, this idea is implemented in a deliberately compact form. The goal is not to maximize conversational complexity among agents. The goal is to separate a difficult reporting task into bounded functions that can be evaluated more transparently than one unrestricted generation step.

This decomposition is especially relevant when the target task combines section drafting, restrained rewriting, and evidence-aware evaluation. Recent work in biomedicine and health-care AI shows that LLM agents are increasingly studied for complex tasks that require planning, tool

---

<!-- chunk:21-25 source:sheet_1_14_05_Лазутов__p021-025.md -->

use, and controlled collaboration rather than one-pass response generation (Moritz et al., 2025; Xu & Sankar, 2025). At the same time, recent evaluations warn against assuming that more agents automatically produce better outputs. Their value depends on role design, coordination quality, and the extent to which the final system remains controllable and evaluable (Chen et al., 2025).

Thus, grounded generation and multi-agent LLM systems intersect in a way that is directly relevant to this thesis. Grounding addresses the problem of evidential discipline by constraining text generation to approved analytical material. Multi-agent design addresses the problem of workflow complexity by separating section narration, optional semantic-preserving editorial refinement, and evaluator-based judgment into distinct roles. For the present work, the main scientific question is therefore not whether agentic complexity is desirable by itself, but whether decomposition with compact language models improves the reliability of surveillance-report generation under fixed evidence conditions as support for epidemiological inference.

## **1.6 Comparative Positioning of Agentic Systems for Epidemic Intelligence and Evidence-Constrained Surveillance-Report Generation**

The preceding sections reviewed the methodological components that motivate the thesis: surveillance as an interpretive public-health function, early warning, short-term forecasting, explainable machine learning, grounded text generation, and multi-agent LLM systems. A separate comparison is needed because the present work is not a direct extension of any single line of research. Its methodological line is evidence-constrained generation of surveillance-report text over structured quantitative time-series evidence, organized through role-based decomposition and implemented with compact LLM agents in order to support epidemiological inference and produce a decision-oriented surveillance report.

Recent agentic prototypes and emerging systems suggest that multi-agent designs are becoming relevant for public-health-oriented analytical workflows. ARIES is a multi-agent framework for real-time epidemiological surveillance and outbreak monitoring; it uses hierarchical orchestration and sub-agents to retrieve and synthesize information from official and scientific sources, with the purpose of identifying emerging threats and signal divergence (Wattamwar & Akwafuo, 2026). EpiPlanAgent addresses a different decision-support task: it automates the generation and validation of digital epidemic response plans through task decomposition, knowledge grounding, scenario simulation, and verification modules (Mao et al., 2025). These systems are close to the present thesis in their public-health orientation, but their outputs are epidemic intelligence or response plans rather than routine evidence-constrained surveillance reports organized by semantic sections.

Other systems use language models for automated epidemic research or context-aware forecasting. EpidemIQs organizes epidemic modelling research through a scientist agent and task-expert agents that cover literature review, analytical derivation, network and mechanistic modelling, simulation, visualization, and documentation (Samaei et al., 2025). Beyond Curve Fitting separates contextual interpretation from probabilistic forecasting: an LLM event interpreter transforms heterogeneous contextual signals into a transmission-impact signal, which is then used by a forecasting core (Chae et al., 2025). PandemicLLM reformulates real-time infectious disease forecasting as a text-reasoning task over epidemiological, genomic, policy, behavioural, and spatial evidence (Du et al., 2025). These systems connect language models with epidemiological analysis, but their central tasks are research automation or forecasting rather than reusable evidence-constrained generation of surveillance-report text from structured quantitative time-series evidence.

Compact and locally deployable language-model systems form an additional point of comparison, although not all of them are direct epidemic-surveillance counterparts. MERID-EQ is useful in this respect because it studies small and mid-sized language models for structured infection-indicator extraction from clinical notes under realistic resource constraints (Xu et al., 2025). The on-device multi-agent medical assistant proposed by Gawade et al. (2025) similarly shows that smaller task-specific agents can support healthcare workflows under privacy, latency, and resource constraints. These examples do not solve the same task as the present thesis, but they illustrate the broader design assumption that compact models become more practical when tasks are bounded, role-specific, and supported by controlled context.

Table 1.1 summarizes the comparison across output type, decomposition principle, model-scale orientation, and relation to the proposed system. The table includes the proposed system as the final row so that the distinction is visible within the same comparative frame rather than only in the surrounding text.

Table 1.1 – Comparative positioning of related agentic systems

| System                                         | Main                                                                      | Decomposition                                                                                        | Model-scale                                                                                                          | Main distinction from                                                                                                                                                                                         |
|------------------------------------------------|---------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| / approach                                     | output                                                                    | principle                                                                                            | orientation                                                                                                          | the proposed system                                                                                                                                                                                           |
| ARIE<br>S<br>(Wattamwar &<br>Akwafuo,<br>2026) | Epidemic<br>intelligence and<br>real-time threat<br>monitoring.           | Hierarchical<br>retrieval and synthesis with a<br>command structure and<br>sub-agents.               | GPT-based<br>task-specific agents as<br>reported by the authors.                                                     | Closest in agentic<br>surveillance orientation, but focused on<br>threat intelligence rather than<br>section-wise evidence-constrained<br>surveillance-report generation from<br>local quantitative evidence. |
| EpiPla<br>n<br>Agent<br>(Mao et al., 2025)     | Digital<br>epidemic response<br>plans.                                    | Functional<br>pipeline: task decomposition,<br>knowledge grounding,<br>simulation, and verification. | LLM-based<br>agentic planning system;<br>no explicit focus on<br>compact local deployment<br>in the reported design. | Close in decision-support<br>orientation, but the output is a<br>validated response plan rather than a<br>routine surveillance report.                                                                        |
| Epide<br>mIQs<br>(Samaei et al.,<br>2025)      | Scientific<br>manuscript or research<br>report for epidemic<br>modelling. | Research-phase<br>decomposition coordinated<br>by a scientist agent and<br>task-expert agents.       | Proprietary<br>GPT-4.1 and GPT-4.1 Mini<br>backbones as reported by<br>the authors.                                  | Close in multi-agent<br>research automation, but<br>decomposition follows research phases<br>and manuscript production rather than<br>surveillance-report sections.                                           |
| Beyon<br>d                                     | Context-aw<br>are probabilistic<br>forecasts with                         | Two-component<br>split between contextual                                                            | LLM event<br>interpreter combined with                                                                               | Relevant for contextual<br>interpretation of epidemic signals, but<br>forecasting remains the primary output.                                                                                                 |

| Curve Fitting<br>(Chae et al., 2025)                              | human-interpretable<br>rationale.                                                                         | event interpretation and<br>probabilistic forecasting.                                                              | a neuro-symbolic<br>forecasting core.                                                                                                              |                                                                                                                                                                                                 |
|-------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Pande<br>mic<br>LLM<br>(Du et al., 2025)                          | Real-time<br>infectious disease<br>forecasts from<br>multimodal evidence.                                 | Text-reasoning<br>formulation over<br>epidemiological, genomic,<br>policy, behavioural, and<br>spatial evidence.    | Multimodal<br>LLM-based framework for<br>infectious-disease<br>forecasting.                                                                        | Links LLMs with<br>infectious-disease time-series evidence,<br>but remains forecasting-centered rather<br>than role-decomposed<br>reporting-centered.                                           |
| MERI<br>D-EQ<br>(Xu et al., 2025)                                 | Structured<br>infection-indicator<br>extraction from clinical<br>notes.                                   | Extraction-oriente<br>d pipeline rather than report<br>decomposition.                                               | Compares<br>small and mid-sized<br>models, including<br>Flan-T5-XL,<br>LLaMA-3.1-8B, and<br>Qwen-14B, with a larger<br>LLaMA-3.3-70B<br>reference. | Supports the relevance of<br>resource-conscious small-model use<br>for infection-related evidence<br>extraction, but is not a generative<br>surveillance-reporting system.                      |
| On-de<br>vice<br>healthcare<br>agents<br>(Gawade et al.,<br>2025) | Healthcare<br>assistant functions,<br>including planning,<br>calling, monitoring, and<br>daily reporting. | Task-specific<br>on-device agents for<br>healthcare assistance.                                                     | Qwen Code<br>Instruct 2.5 7B for<br>lightweight on-device<br>deployment.                                                                           | Supports feasibility of local<br>lightweight healthcare agents, but does<br>not address public-health surveillance<br>reporting over quantitative time-series<br>evidence.                      |
| Propo<br>sed<br>system                                            | Decision-ori<br>ented surveillance<br>report that supports<br>epidemiological<br>inference.               | Section-level<br>narrators, an editor, and<br>evaluators operating over<br>controlled analytical context<br>slices. | Compact<br>locally deployed LLM<br>agents.                                                                                                         | Integrates<br>evidence-constrained<br>surveillance-report generation over<br>structured quantitative time-series<br>evidence with role-based<br>decomposition for epidemiological<br>inference. |

The comparison shows that related systems cover several adjacent directions: agentic epidemic intelligence, automated response planning, multi-agent research workflows, LLM-supported forecasting, small-model extraction from infection-related text, and lightweight healthcare agents. The distinction of the present thesis is not the use of LLM agents alone. It is the specific methodological transition from structured quantitative time-series evidence to role-decomposed, evidence-constrained surveillance-report generation with compact LLM agents, where the intended outcome is epidemiological inference and a decision-oriented surveillance report. This positioning avoids reducing the contribution to isolated forecasting, open-ended epidemic intelligence, or generic report generation.

## **1.7 Research Gap and Formal Problem Statement**

The literature reviewed in this chapter provides the components required for the present study, but these components are usually examined separately. Infectious disease surveillance and early warning research stresses timely detection, data integration, and communication for public-health action (Shen et al., 2025; Hu et al., 2025). Infectious disease forecasting research provides methods for short-term quantitative anticipation of disease dynamics (Keshavamurthy et al., 2025). Explainable machine learning addresses the interpretation of model behaviour in high-stakes settings (Mienye & Sun, 2024), while grounded generation and multi-agent LLM research address evidence-constrained text production and role separation in language-model workflows (Huang & Huang, 2024; Z. Li et al., 2024).

The comparative analysis in Section 1.6 leads to a similar conclusion at the system level. Existing agentic systems demonstrate epidemic intelligence, response planning, automated research, forecasting support, and lightweight healthcare assistance. However, their primary objectives are not the same as the one studied here. They do not examine the specific transition from structured quantitative time-series evidence to role-decomposed, evidence-constrained surveillance-report generation with compact language-model agents, and they do not study this design as a mechanism for epidemiological inference and decision-oriented surveillance reporting.

The research gap addressed in this thesis therefore lies in the limited development of reusable multi-agent architectures that use compact language models and role-based decomposition to support epidemiological inference through evidence-constrained surveillance-report generation from quantitative data. Grounded report generation and epidemiological inference are not identical tasks. Grounded generation is the method by which the report is constrained by an approved analytical context; epidemiological inference is the domain-level interpretation of incidence patterns, risk signals, uncertainty, explanatory indicators, and model limitations.

Methodologically, the problem is to organize quantitative data and analytical outputs into a structured analytical context, divide this context into section-specific slices, and assign each slice to a specialized narrator. The editor is used only for semantic-preserving refinement, while the evaluation layer checks numerical fidelity, factual support, and editorial quality. This design treats decomposition as a functional mechanism for making report generation more controllable for compact language models.

Accordingly, the formal problem addressed in this thesis is the development and evaluation of a multi-agent epidemic surveillance framework for decision support that transforms quantitative data and analytical outputs into grounded surveillance reports suitable for expert use. The epidemiological domain is used as the validation setting, where the framework supports epidemiological inference, early-warning-oriented interpretation, and decision-oriented communication without reducing the contribution to forecasting alone.

## **2 Architecture of the Proposed Epidemic Surveillance System**

## **2.1 General System Logic and Design Principles**

The proposed system is first introduced as a domain-specific framework for epidemiological inference and evidence-constrained surveillance-report generation. It receives quantitative epidemiological evidence and related analytical outputs, organizes them into a structured analytical context, and produces a surveillance report intended for expert interpretation and decision-oriented use. In this chapter, the epidemiological case is the concrete validation setting; the possibility of later domain transfer is discussed only after this system logic is established.

Figure 2.1 shows the concrete architecture used for epidemiological inference and evidence-constrained surveillance-report generation. The diagram connects epidemiological data sources, quantitative analysis tools, structured organization of analytical outputs, section-wise report generation, LLM-as-a-judge evaluation, and decision-support outputs within one workflow.

Figure 2.1 – Domain-specific architecture for epidemiological inference and evidence-constrained surveillance-report generation

The workflow begins with surveillance observations and domain-relevant exogenous information. These inputs are validated, aggregated, and transformed into analytical outputs such as near-term incidence forecasts, prediction intervals, model-quality indicators, and interpretation signals. Together, these outputs form quantitative evidence for the structured analytical context that later constrains generation and supports expert early-warning-oriented interpretation in the epidemiological validation setting (Shen et al., 2025; Keshavamurthy et al., 2025).

---

<!-- chunk:26-30 source:sheet_1_14_05_Лазутов__p026-030.md -->

The central architectural mechanism is role-based decomposition. Instead of asking one language model to write the whole report from a large heterogeneous context, the system divides the reporting task into stable semantic sections. Each section-level narrator receives only the context slice required for its section and generates a bounded analytical draft. This design is important for compact language models: the model is not required to solve the entire reporting problem at once, but only a restricted grounded-generation task.

The structured analytical context is therefore the reproducible interface between quantitative analysis and language-model generation. It contains domain-specific observations, model-derived indicators, uncertainty-related values, interpretability outputs, and report-level metadata in a form that can be checked against the generated text. In this sense, grounded text generation is implemented as an architectural constraint over what each narrator is allowed to use, with prompting instructions serving that constraint (Huang & Huang, 2024; Ni et al., 2025).

The multi-agent layer consists of section-level narrators, an optional editor, and evaluators. Narrators produce section drafts under fixed evidence conditions. The editor performs semantic-preserving refinement and should improve clarity without adding new facts. Evaluators assess numerical consistency, factual support, and editorial quality; optional diagnostic evaluators can be added in extended configurations. Where linguistic judgment is required, this layer follows the LLM-as-a-judge pattern. This makes evaluation a diagnostic part of the decision-support workflow rather than an external afterthought (X. Li et al., 2024).

Although the empirical implementation focuses on epidemiological surveillance, the same logic can be generalized. Figure 2.2 summarizes the broader evidence-constrained reporting framework for quantitative time-series evidence. A domain can use this architecture if it provides structured quantitative evidence, if relevant analytical outputs can be organized into a structured analytical context, and if the final report can be decomposed into stable semantic sections. Under these conditions, domain transfer requires new context-construction rules and new narrator instructions, not a redesign of the multi-agent reporting principle.

Figure 2.2 – Generalized evidence-constrained reporting framework for quantitative time-series evidence

At a broader AI4Science level, this architecture is compatible with tool-oriented CoScientist-style frameworks. The public CoScientist repository describes a multi-agent system for scientific task automation with specialized agents, tool retrieval, and MCP server discovery (AIM Club, 2026). In the present thesis, the implemented contribution is narrower: an evidence-constrained surveillance-report generation mechanism for epidemiological inference. Future work can expose context construction, section narration, editorial refinement, and evaluation as MCP-server tools.

## **2.2 Data Layer**

The data layer defines the empirical boundary of the proposed epidemiological validation setting. Its task is to transform raw source records into stable quantitative evidence that can later be analysed, structured, and used for evidence-constrained surveillance-report generation. In this sense, the data layer is not a secondary technical component. It determines whether later epidemiological inference, uncertainty interpretation, and language-model narration remain connected to verifiable observations (Shen et al., 2025; Hu et al., 2025).

In a full multi-agent surveillance system, source discovery, source selection, source validation, and conflict resolution should ideally be handled by a dedicated source-management agent. Such an agent would decide which epidemiological, environmental, behavioural, clinical, or administrative data streams are relevant for a given reporting task and would maintain the provenance of each stream. The present thesis uses a reduced system configuration. The main epidemiological evidence is taken from one institutional influenza and acute respiratory infection database of the Research Institute of Influenza in Saint Petersburg, and the external covariates are limited to meteorological observations. This restriction is methodological rather than architectural: it keeps the evidence space controlled while allowing the study to focus on role-based decomposition, compact language models, and evidence-constrained surveillance-report generation over structured quantitative evidence.

The primary epidemiological source provides temporally indexed observations for a selected territorial unit. In the implemented validation setting, these observations include population-related values, estimated influenza-related case counts, incidence per 10,000 population, strain-related quantities, and age-group indicators. The data layer normalizes these records into a stable tabular contract with explicit dates, calendar identifiers, target incidence values, and variables that can support later age-group and seasonal interpretation. The purpose of this normalization is not to produce a report directly, but to create a consistent quantitative basis for the analytical layers that follow.

The second source group consists of meteorological covariates aligned with the same territorial unit and temporal grid. In the current implementation, hourly weather observations are transformed into weekly summaries of temperature and relative humidity. These covariates are used as contextual quantitative signals that may support forecasting and help interpret short-term changes when they are analysed together with epidemiological observations. Causal interpretation remains a matter for expert epidemiological analysis. Recent influenza studies show that meteorological variables can be informative when they are temporally aligned with surveillance series and interpreted with methodological caution (Koge & Wagatsuma, 2025; Pan et al., 2025; Zhu et al., 2024).

Temporal harmonization is therefore a central operation of the data layer. The validation setting uses weekly resolution because the epidemiological source is organized by reporting weeks and because subsequent analytical components operate on a common weekly time axis. The daily or hourly structure of external data is not passed directly to the language-model agents. It is first aggregated and synchronized with the epidemiological series. This design prevents the reporting layer from mixing incompatible time scales and makes each reported value traceable to a defined observation window.

Consistency control is performed before the construction of any structured analytical context. The data layer checks whether dates are ordered and unique, whether the epidemiological and meteorological tables can be joined one-to-one, whether the expected target values are available, and whether unresolved missing values remain in the core variables. These checks are especially important for grounded generation with compact language models: the narrators should receive bounded and verified analytical values, not ambiguous raw tables or

partially matched source records. This follows the broader requirement that downstream forecasting and decision support depend on the quality of the observational substrate (Keshavamurthy et al., 2025).

The output of the data layer is an integrated quantitative evidence base. It is ready for subsequent analysis, including forecasting, uncertainty representation, epidemic-wave comparison, age-group seasonal analysis, and interpretability-oriented model assessment. These later outputs are then organized into the structured analytical context used by the generation layer. Thus, the data layer supports the central architectural principle of the thesis: evidence-constrained epidemiological inference begins with controlled quantitative evidence before any natural-language generation step is performed.

This reduced system configuration should therefore be interpreted carefully. It does not imply that the proposed architecture is limited to one institutional database or to meteorological covariates. Rather, it defines a controlled empirical setting in which the relation between quantitative evidence, structured analytical context construction, and section-level grounded generation can be studied. In a broader deployment, the same layer could be extended by a source-management agent that selects and validates multiple data streams before they are converted into domain-specific context slices for the reporting agents.

## **2.3 Quantitative Analysis Layer**

The quantitative analysis layer transforms the prepared data layer outputs into report-relevant analytical values. In the epidemiological instantiation of the framework, this layer works with surveillance observations, environmental covariates, and age-group data. It produces the quantitative and explanatory basis from which the structured analytical context is later constructed.

A more general future implementation could assign the choice of quantitative analysis tools to a dedicated tool-selection agent. Such an agent would select forecasting, anomaly-detection, segmentation, interpretability, or domain-specific analytical procedures according to the reporting task and the available evidence. The present thesis considers a reduced system configuration, where the analytical tool set is fixed in advance. This restriction should not be interpreted as an architectural limitation. It keeps the quantitative evidence space controlled and allows the study to focus on role-based decomposition with compact language-model agents under fixed evidence conditions.

In the current epidemiological configuration, the first analytical operation is the construction of a supervised time-series representation from temporally aligned observations. The forecasting component then estimates near-future incidence dynamics over a short operational horizon. This choice is consistent with surveillance practice, where short-term forecasts support situational awareness, preparedness, and communication more directly than distant long-range estimates (Chowell & Skums, 2024; Keshavamurthy et al., 2025). The current implementation follows a direct multi-horizon design: each forecast horizon is estimated separately, and the resulting point forecasts are treated as one part of the analytical evidence rather than as the final output of the system.

The forecasting component uses both endogenous and exogenous information. Endogenous information includes recent values and derived temporal features of the incidence series. Exogenous information includes aligned environmental covariates, primarily meteorological variables in the present implementation. Influenza forecasting studies show that weather-related covariates can be useful when they are temporally aligned and epidemiologically meaningful (Koge & Wagatsuma, 2025; Tsang et al., 2024; Pan et al., 2025). Their role in this thesis is predictive and contextual; they are not interpreted as direct causal explanations of disease dynamics.

Uncertainty estimation is treated as a separate analytical requirement. The system therefore preserves prediction intervals together with point forecasts. In the current implementation, these intervals are produced by a residual-based split-conformal procedure and are clipped to respect the non-negative scale of incidence. In the surveillance report, these intervals provide the basis for risk-oriented interpretation: a forecast with the same central value can imply a different operational assessment when the plausible range of outcomes is wider or narrower. Recent infectious disease forecasting work similarly emphasizes the importance of uncertainty representation for decision support (Keshavamurthy et al., 2025; Hao et al., 2025).

The layer also includes retrospective epidemiological analysis. Epidemic-wave analysis compares the current episode with previous epidemic waves and summarizes properties such as relative intensity, peak structure, and temporal position within the season. Age-group analysis summarizes the distribution of surveillance burden across demographic groups where such data are available. These procedures are not forecasting modules. They provide epidemiological context for interpreting the current situation and for placing the forward-looking forecast into a broader analytical narrative.

Interpretability analysis is included in the same quantitative layer because the generated report must explain the model forecast and the input factors that shaped it. The current system uses SHAP-based feature attribution to summarize global and local forecast drivers (Ponce-Bobadilla et al., 2024). This interpretation is descriptive: it shows how the trained model used the available variables. Causal epidemiological mechanisms require separate evidence. This distinction is important because healthcare and epidemiological explanations can be misread when prediction, description, and causation are conflated (Carriero et al., 2025).

---

<!-- chunk:31-35 source:sheet_1_14_05_Лазутов__p031-035.md -->

Model-quality diagnostics form another part of the same layer. Forecast errors, horizon-specific metrics, interval diagnostics, and high-error cases are preserved because they affect how later text should communicate model limitations. A low-error forecast and a poorly supported forecast require different levels of confidence in the generated interpretation. For this reason, model quality is treated as report-relevant evidence rather than as a separate technical appendix.

The output of the quantitative analysis layer is therefore a set of structured analytical values: point forecasts, prediction intervals, model-quality indicators, epidemic-wave summaries, age-group summaries, and SHAP-based interpretation outputs. These values are passed to the structured analytical context layer, where they are reorganized into section-specific context slices for section-level generation. The design follows four principles: the tool set is fixed in the reduced system configuration, each analytical output must be useful for reporting, uncertainty and model limitations must be preserved, and interpretability must support grounded narration without inviting unsupported causal claims.

## **2.4 Structured Analytical Context Layer**

The structured analytical context (Terms and Definitions) is the layer that converts heterogeneous outputs of the quantitative analysis layer into a stable, report-oriented evidence structure. It functions as the evidence interface for section-level surveillance-report generation, while the central analytical result is epidemiological inference. It contains prepared analytical values that are already meaningful for evidence-constrained surveillance-report generation: the current situation, forecast outlook, uncertainty estimates, model-quality indicators, SHAP-based explanation signals, epidemic-wave comparison, age-group patterns, and report metadata. Figure 2.3 summarizes this composition.

This layer is necessary because the proposed system uses compact language models under role-based decomposition. Each narrator receives a compact, verifiable, and section-oriented context instead of a large weakly organized set of tables, diagnostics, and intermediate outputs. The structured analytical context therefore reduces unnecessary context load and makes grounded generation more controllable for small language-model agents.

Figure 2.3 – Composition of the structured analytical context used for grounded section-level generation

The context has two levels. The first level is the global structured analytical context, which serves as a common analytical basis for the whole surveillance report. It aggregates the main results produced by the previous layer and preserves their semantic role in the report. For example, the forecast component stores horizon-specific point estimates and prediction intervals, while the model-quality component stores diagnostic information needed for cautious interpretation.

The second level consists of section-specific context slices. A context slice is a bounded subset of the global context that is relevant to one section of the surveillance report. The narrator responsible for the current situation receives only the current-situation evidence; the forecast-risk narrator receives forecast, uncertainty, and risk-related values; the SHAP interpretation narrator receives the explanation-oriented summary. This design prevents each narrator from operating over the entire evidence space and makes the generation task more controlled for compact language models. Figure 2.4 illustrates this slicing mechanism.

Figure 2.4 – Context slicing mechanism for section-level grounded generation

The structured analytical context is also the main grounding mechanism of the report generation layer. In this architecture, grounding is implemented as an architectural constraint rather than only as a prompt instruction telling the model to be faithful to evidence: the narrator receives a predefined context slice and must generate its section from that slice. The explicit evidence boundary reduces unsupported generation errors and allows later evaluation to compare the generated text with the analytical values that were available to the agent.

The same mechanism supports scalability. If a new section is required, the system does not need to be redesigned as a monolithic generator. A new section can be introduced by defining an additional context slice and a corresponding narrator prompt. This is one of the main advantages of the proposed decomposition: the report can be extended through localized additions while preserving the shared analytical basis of the whole document.

Thus, the structured analytical context layer is the evidence interface between quantitative analysis and section-level surveillance-report generation. It transforms analytical outputs into a controlled evidence structure, supports compact language models by limiting the context exposed to each narrator, and makes section-wise decomposition operational rather than merely conceptual.

## **2.5 Report Generation Layer**

The report generation layer transforms the structured analytical context into a grounded surveillance report that expresses epidemiological inference. This layer is not an open-ended dialogue with a language model. It is a controlled grounded text generation stage, where the generated text must remain dependent on the approved analytical context. This principle follows the general idea of grounded text generation, where statements are produced under explicit dependence on external evidence (Slobodkin et al., 2024; Huang & Huang, 2024).

The central mechanism of this layer is role-based decomposition. Instead of asking one model to write the full report, the system assigns each stable semantic section to a section-level narrator. Each narrator receives a bounded context slice and a section-specific instruction that defines the reporting objective, the admissible analytical values, the expected output structure, and the grounding constraints. This design is consistent with the broader multi-agent LLM principle that complex tasks can be divided among specialized roles (X. Li et al., 2024).

This decomposition is especially important for compact language models. In the proposed architecture, each narrator solves a narrower grounded generation task over a compact, section-specific context slice. This reduces context load, localizes potential errors, and makes the generation process easier to inspect.

In the epidemiological validation setting, the generated surveillance report follows a stable section structure. It covers the current epidemic situation, epidemic-wave comparison, age-group seasonal overview, forecast and risk assessment, SHAP-based interpretation of forecast drivers, model-quality assessment, and concise model description. This fixed structure is not a formatting detail; it partitions the reporting task into semantically stable units that can be assigned to section-level narrators and evaluated against section-specific context slices.

The report may also include non-narrative elements, such as forecast tables, selected figures, and compact model-quality summaries. These elements provide direct access to quantitative anchors and allow expert readers to compare the written interpretation with the underlying analytical values. In this sense, report composition supports auditability as well as readability.

Figure 2.5 illustrates this principle on the forecast-risk section. The example shows how a section-level generation contract connects the section definition, the bounded context slice, and the narrator instruction used to produce the section.

Figure 2.5 – Example of a section-level grounded generation contract for forecast-risk interpretation

The example demonstrates that the narrator produces a defined set of section fields, such as point-forecast interpretation, uncertainty description, and risk assessment, using only the analytical values provided in the corresponding context slice. In this sense, the prompt functions as a structural element of the section-level reporting contract.

After the narrators generate their section drafts, the system composes them into a single surveillance report. Report composition preserves the fixed section order, combines the section outputs, and keeps the document aligned with the same global structured analytical context without adding new evidence.

The layer may also include an optional editor. The editor performs semantic-preserving refinement: it improves clarity, compression, and stylistic consistency while preserving facts, numbers, units, dates, comparisons, causal relations, and uncertainty statements. This distinction is important because editorial improvement must remain a controlled refinement step rather than an uncontrolled second generation step.

The same design also supports scalability. If a new section is required, the architecture can be extended locally by defining a new section-specific context slice and a corresponding narrator instruction, rather than by redesigning the full reporting pipeline or increasing model size. Thus, scalability is achieved through controlled extension of the report structure, while the general generation mechanism remains unchanged.

The output of this layer is a composed surveillance report, either in its direct narrator-generated form or after optional semantic-preserving editorial refinement. The quality of this output is assessed in the next layer. Therefore, generation and evaluation remain separated:

---

<!-- chunk:36-40 source:sheet_1_14_05_Лазутов__p036-040.md -->

the generation layer produces the text, while the evaluation layer judges whether the text is faithful to the structured analytical context and suitable for expert use.

## **2.6 Evaluation and Output Layer**

The evaluation and output layer receives the surveillance report after section-level generation and optional editorial refinement. It provides diagnostic assessment of whether the generated report remains faithful to the structured analytical context, preserves quantitative values, and satisfies the editorial requirements of expert-facing analytical communication. In this sense, evaluation is a diagnostic part of the reporting architecture rather than an external afterthought.

In the active configuration considered in this thesis, evaluation is organized around two quality dimensions. The first dimension is semantic integrity, which is based on numerical and factual assessment. The second dimension is editorial quality, which covers grammar, style, orthotypography, and tautology. Optional diagnostic evaluators may be added in extended configurations; the active evaluation set used here focuses on numerical fidelity, factual support, redundancy control, grammar, orthotypography, and style.

The numerical evaluator is deterministic. This design choice is intentional: numerical consistency can be assessed through direct comparison with the structured analytical context. Values such as incidence levels, forecast horizons, point forecasts, prediction intervals, model-quality metrics, age-group indicators, dates, and percentages can be checked directly against the structured analytical context. The numerical evaluator therefore treats these values as explicit anchors and verifies whether the generated report preserves them within the allowed tolerance. This prevents unnecessary use of a language model for a task that can be evaluated by direct comparison.

The factual evaluator addresses a different problem. It checks whether the main textual claims of the report are supported by the structured analytical context. This requires more than exact string matching, because the same analytical statement can be expressed in different linguistic forms. For this reason, the factual evaluator follows the LLM-as-a-judge pattern (Terms and Definitions) for claim normalization and evidence comparison, while the final scoring logic remains rule-based. This evaluator is diagnostic: it identifies whether the generated section remains grounded in the approved evidence rather than introducing unsupported epidemiological claims. Figure 2.6 summarizes this claim-level scoring principle.

Figure 2.6 – Factual evaluator: claim-level scoring principle for grounded surveillance-report generation

Editorial-quality evaluators assess whether the report is readable and formally suitable for expert use. Their role is to identify language-level defects that can reduce the practical usefulness of an otherwise grounded report. The grammar evaluator targets grammatical errors, the style evaluator identifies unclear or stylistically inappropriate fragments, the orthotypography evaluator checks formal writing conventions, and the tautology evaluator detects repeated claims that add little analytical value. Figures 2.7-2.10 illustrate these fragment-level evaluation principles.

Figure 2.7 – Grammar evaluator: fragment-level scoring principle

Figure 2.8 – Style evaluator: fragment-level scoring principle

Figure 2.9 – Orthotypography evaluator: fragment-level scoring principle

Figure 2.10 – Tautology evaluator: claim-repetition scoring principle

The use of LLM-as-a-judge evaluators must be interpreted carefully. Recent work on health-care LLM evaluation and LLM-as-a-judge methodology emphasizes task-specific evaluation, transparent criteria, and caution when automated judgments are used in high-stakes domains (Bedi et al., 2025; Chen et al., 2025; Croxford et al., 2025; Gu et al., 2024). In this system, the LLM-as-a-judge component provides diagnostic assessment rather than new epidemiological evidence. It complements the structured analytical context and expert epidemiological validation by extracting claims or problematic fragments and comparing them with predefined evaluation criteria. This keeps the evaluation layer aligned with the general grounding principle of the framework.

The layer produces an evaluated surveillance report. The rendered report can be accompanied by evaluation diagnostics that indicate whether the main numerical anchors were preserved, whether the factual claims were supported, and whether the text satisfies basic editorial standards. This supports the decision-support-oriented interpretation of the proposed framework: it provides a grounded and diagnostically assessed surveillance report for expert review.

## **3 Empirical Quantitative Analysis Methodology**

## **3.1 Empirical Data and Study Scope**

This section complements the architectural description in Chapter 2 by defining the concrete empirical study scope in which the quantitative analysis layer is evaluated. In the present thesis, the system is examined in a reduced system configuration: the epidemiological evidence comes from one institutional influenza/ARI surveillance database, and the exogenous evidence is limited to meteorological covariates. This restriction is methodological rather than architectural. A fuller multi-agent implementation could include a dedicated source-management agent responsible for source discovery, source selection, validation, and conflict resolution. Here, the fixed source set keeps the empirical evidence space controlled and allows the study to focus on role-based compact-LLM generation of surveillance-report text for epidemiological inference.

The epidemiological source is a weekly influenza/ARI surveillance table from the database of the Research Institute of Influenza. The broader source interface supports a registry of Russian cities and the national aggregate. The empirical case used in this thesis is Saint Petersburg, because it provides a stable and sufficiently long city-level series for validating the proposed reporting workflow. In the current research run, the weekly series covers the period from 3 January 2011 to 20 April 2026 and contains 799 weekly observations. Each weekly record includes the calendar week, ISO year and week number, the population denominator, the case count used for incidence calculation, and influenza/ARI incidence per 10,000 population. Age-group surveillance fields and laboratory or strain-related indicators are also available where the source table provides them.

The exogenous component consists of meteorological covariates aligned to the same weekly calendar. The current configuration uses air temperature and relative humidity, represented by weekly mean, maximum, and minimum values. These variables are used as external covariates because they add weather-related context to the weekly influenza series. Their inclusion is consistent with recent influenza forecasting studies that use temperature, humidity, and related meteorological drivers as auxiliary predictors for short-term analysis (Zhu et al., 2024; Koge & Wagatsuma, 2025; Pan et al., 2025).

After integration, each row of the analytical table corresponds to one epidemiological week and combines the epidemiological record with the aligned weather context. This temporal synchronization is necessary because later analytical operations require all values to refer to the same reporting interval. In the present system, the synchronized table supports forecasting, current-situation assessment, epidemic-wave comparison, age-group analysis, uncertainty-aware interpretation, model explanation, and model-quality diagnostics. Weekly alignment is also

---

<!-- chunk:41-45 source:sheet_1_14_05_Лазутов__p041-045.md -->

common in influenza surveillance and short-term forecasting studies, where the reporting rhythm of public-health data is naturally weekly (Koge & Wagatsuma, 2025; Shi et al., 2026).

The empirical scope of this chapter defines the validation case for the proposed architecture. The system is demonstrated on Saint Petersburg influenza/ARI surveillance data because this setting provides a realistic and interpretable public-health reporting problem. Other cities, pathogens, environmental variables, behavioural signals, or administrative data streams could be incorporated in extended configurations if they can be temporally aligned and converted into report-relevant analytical values. What is essential for the present thesis is that the data are traceable, comparable across reporting intervals, and suitable for organization into a structured analytical context for evidence-constrained surveillance-report generation.

## **3.2 Data Preprocessing and Feature Construction**

Data preprocessing and feature construction define the empirical input to the quantitative analysis layer. In this thesis, preprocessing aligns institutional influenza and acute respiratory infection observations with meteorological covariates on a common weekly calendar and converts them into a consistent analytical table. This step is not a separate architectural layer; it is the empirical implementation of the data preparation logic described in Section 2.2.

The preprocessing procedure normalizes the temporal structure of the epidemiological series and synchronizes it with the weather table. Hourly meteorological observations are aggregated to weekly descriptors, including temperature and relative-humidity summaries. The resulting table keeps the target incidence measure, calendar identifiers, and exogenous covariates on the same temporal scale. This alignment is required in the present workflow because predictors, target values, and later report elements must refer to the same epidemiological week.

Feature construction then represents several groups of quantitative information. Incidence-history features describe the recent trajectory of the target series through short lags, rolling-window means, rolling-window variability, recent differences, and acceleration-type descriptors. These features represent recent epidemic memory and short-term changes in the incidence series without treating each weekly observation as independent. Similar feature families are common in machine-learning approaches to epidemic forecasting because recent incidence remains one of the strongest sources of near-term information (Tsang et al., 2024).

Seasonal information is represented through calendar descriptors and harmonic terms. These variables encode the recurrent annual structure of respiratory infections while allowing the exact timing and magnitude of seasonal waves to vary across years. This is important for influenza-like dynamics, where seasonality is strong but not perfectly regular (Hridoy, 2025; Tsang et al., 2024).

Meteorological covariates are included as contextual exogenous information. In the implemented configuration, the main weather descriptors include weekly temperature and relative-humidity summaries, and the selected temperature series is also represented through lagged and rolling-window summaries. These variables are not interpreted as causal explanations by themselves. They provide weather-related quantitative context that can support short-term prediction and later interpretation when used together with epidemiological history (Zhu et al., 2024; Koge & Wagatsuma, 2025).

All predictors are constructed in chronological order, using only information available before the corresponding prediction target. The final result of preprocessing and feature construction is a structured quantitative representation used for forecasting, prediction-interval construction, SHAP-based interpretation, model-quality diagnostics, and the later construction of the structured analytical context.

## **3.3 Short-Term Forecasting and Prediction Intervals**

The short-term forecasting component supplies near-term quantitative evidence for epidemiological inference and surveillance-report generation. In the epidemiological validation case, these values indicate whether influenza incidence is expected to increase, stabilize, or decline over the next reporting weeks.

The forecasting target is influenza incidence per 10,000 population. The system uses a direct multi-horizon design over the next four epidemiological weeks. Instead of recursively applying one one-step model, the procedure trains a separate horizon-specific model for each forecast week. This design is useful for surveillance reporting because the meaning of the first forecast week is not identical to the meaning of the fourth week: immediate conditions and near-term development must be interpreted separately. Similar short-horizon forecasting settings are common in infectious-disease forecasting workflows intended to support public-health interpretation (Fiandrino et al., 2025; Yaari et al., 2025).

The empirical implementation uses a gradient-boosting model family for tabular time-series features. The input feature space includes incidence-history variables, rolling summaries, short-term dynamics descriptors, seasonal terms, harmonic seasonal descriptors, and meteorological covariates. The model family is used as a practical nonlinear forecasting instrument. The scientific focus of the thesis is the use of role-based decomposition and compact language-model agents to support epidemiological inference from structured quantitative evidence.

Forecast uncertainty is represented through prediction intervals. In the active configuration, the system uses split conformal prediction based on absolute residuals from a time-ordered calibration block. For each forecast horizon, the calibrated residual radius is added to and subtracted from the point forecast, with lower bounds clipped at zero when necessary. These intervals are prediction intervals, not confidence intervals: they describe a plausible range for future observed incidence, rather than uncertainty about an estimated model parameter. Because the intervals are calibrated on a time-ordered block of epidemiological observations, they are used as empirical uncertainty estimates for surveillance interpretation. This use is consistent with conformal uncertainty quantification and epidemic-forecasting research that treats uncertainty estimates as part of forecast communication (Angelopoulos & Bates, 2021; Gaskin et al., 2024). This distinction is essential for restrained early-warning-oriented interpretation and uncertainty-aware surveillance reporting.

Forecast quality is assessed under a time-based holdout design. Point forecasts are evaluated with horizon-specific and aggregate error metrics, including R², RMSE, and MAE. Prediction intervals are evaluated with coverage and average-width diagnostics. These measures characterize the quality of the forecasting component, while the quality of the generated surveillance report is assessed separately by the evaluation layer described later in the thesis. This separation is consistent with forecasting workflows that combine predictive performance, uncertainty quantification, and interpretability as distinct evidence components (Keshavamurthy et al., 2025).

This part of the quantitative analysis layer contributes a defined set of analytical values: point forecasts, prediction intervals, forecast-quality metrics, interval diagnostics, and model-related information. These values are later combined with epidemic-wave analysis, age-group analysis, SHAP-based interpretation, and model-quality diagnostics before being organized into section-specific context slices for evidence-constrained report generation.

## **3.4 Epidemic-Wave and Age-Group Analysis**

Forecasting and prediction intervals describe the expected short-term outlook, but they provide only part of the evidence needed for epidemiological inference in a surveillance report. The empirical quantitative methodology therefore also includes deterministic contextual analyses of epidemic-wave structure and age-group patterns. Such comparisons make aggregate incidence values more informative by placing them against recent seasons and population groups (Karpova et al., 2020).

Epidemic-wave analysis compares the current or most recent seasonal trajectory with recent epidemic seasons. In the present implementation, the incidence series is organized by epidemic season, smoothed at the weekly scale, and summarized through peak timing, peak height, seasonal burden, and a full-width-at-half-maximum-like width descriptor. These quantities are descriptive and remain limited to patterns present in the data, without formal epidemic thresholds, MEM intensity labels, or causal explanations.

The value of this analysis for evidence-constrained reporting lies in comparative interpretation. The resulting values help the report state whether the current episode appears higher or lower than recent waves, whether its peak occurs earlier or later, and whether the observed wave is wider or narrower when the wave is complete. If the latest season is still incomplete, the corresponding right-censoring caveat is preserved. This prevents the generated text from presenting a still-developing wave as a finalized historical episode.

Age-group analysis complements the aggregate wave comparison. It uses age-stratified ARI and influenza-related observations to summarize the current season for the total population and for separate age groups. The extracted values include seasonal cases, incidence per 10,000 population, cumulative incidence, peak timing, peak incidence, mean weekly incidence, the share of total cases, and peak-width descriptors when they can be defined from the smoothed age-group curve.

This age-specific component is important because an aggregate surveillance curve may conceal different patterns across population groups. In the empirical configuration, the analysis distinguishes early childhood groups, school-age children, working-age adults, and older adults. It provides the narrator with controlled quantitative values for describing which groups show the highest peaks, largest cumulative burden, or broader seasonal activity.

Together, epidemic-wave and age-group analyses broaden the quantitative methodology beyond short-term forecasting. Their outputs supply analytical values that later become part of the structured analytical context and support grounded sections of the surveillance report. This design is consistent with the layered architecture of the system: quantitative analysis produces interpretable values, while report generation expresses those values as evidence-faithful epidemiological interpretation.

## **3.5 SHAP-based Interpretation and Model-Quality Diagnostics**

This section describes the final component of the empirical quantitative analysis methodology. After forecasting, prediction-interval construction, epidemic-wave analysis, and age-group analysis, the system adds two diagnostic outputs that are needed for cautious epidemiological inference: SHAP-based interpretation of forecast drivers and model-quality diagnostics. These outputs complement the forecast values by showing how the forecasting model used the available predictors and how reliable its outputs are under the chosen empirical setting.

SHAP-based interpretation is used to summarize the contribution of input variables to the forecast. SHAP, or SHapley Additive exPlanations, is a feature-attribution method that assigns contribution values to predictors for a model output. In this thesis, SHAP helps the surveillance report present a short-term forecast together with model-derived information about the predictor

groups that shaped it and whether their influence was positive, negative, or unstable across forecast horizons (Ponce-Bobadilla et al., 2024; Sadeghi et al., 2024).

The interpretation is deliberately limited to model behavior. A SHAP value shows how the trained forecasting model used a predictor when producing a forecast. Causal interpretation of the observed epidemiological change requires separate epidemiological evidence. This distinction is important in epidemiological applications, where prediction, model explanation, and causal inference answer different questions (Atias et al., 2025). Therefore, SHAP outputs are treated as model-derived feature-attribution evidence rather than causal statements about influenza transmission.

The analysis is organized at two levels. Global SHAP summaries identify predictors or predictor groups that are influential across test forecasts and horizons. Local SHAP values describe the drivers of specific forecasted points. This distinction is useful for surveillance reporting because global explanations characterize the general behavior of the forecasting model, while local explanations support the interpretation of the current forecast included in the surveillance report.

Time-series forecasting requires additional caution because many predictors are lagged or rolling versions of the same underlying process. Treating every lag as a fully separate substantive factor can fragment interpretation. For this reason, the system aggregates SHAP outputs into report-oriented feature groups and horizon-level summaries. This makes the explanation more suitable for evidence-constrained reporting by translating many low-level feature contributions into a smaller set of analytical statements that can be checked and used by section-level narrators (Choi et al., 2025).

Model-quality diagnostics complement SHAP interpretation. They describe how well the forecasting component behaves on the time-based test period and how its errors should be interpreted in the report. The diagnostics include horizon-wise error metrics, such as mean absolute error, root mean squared error, and the coefficient of determination, together with summary information about first-horizon errors and difficult forecast regimes. These values help prevent overconfident reporting: a forecast with plausible direction may still require caution if the relevant horizon has weak quality indicators or if similar periods were historically difficult for the model.

The workflow computes these diagnostics as part of the quantitative analysis outputs rather than as language-model judgments. Forecast metrics and error summaries are computed directly from observed and predicted values. SHAP summaries are also computed before text generation. Thus, the language model does not invent forecast drivers or model limitations; it receives them as structured analytical values.

---

<!-- chunk:46-50 source:sheet_1_14_05_Лазутов__p046-050.md -->

This section therefore contributes a set of structured diagnostic values: global and local SHAP summaries, horizon-specific feature-group information, worst-case or high-error patterns, and model-quality indicators. These values are later organized into the structured analytical context and used by the report generation layer. In this way, interpretability and model-quality diagnostics support epidemiological inference while remaining grounded in quantitative evidence.

## **4 Experimental Design and Results**

## **4.1 Experimental Protocol**

The experimental protocol evaluates the proposed system as a framework for grounded epidemiological inference under fixed evidence conditions. The target task is to convert quantitative data and derived analytical outputs into sectioned surveillance reports that express epidemiological inference. This framing is important because evaluation of language-model systems in health-related settings must specify both the generation task and the conditions under which outputs are judged (Gallifant et al., 2025; Tam et al., 2024).

The evaluation sample consists of 32 surveillance weeks selected to cover different epidemiological situations: stable low-activity periods, early signs of epidemic growth, active epidemic increase, and declining phases. For each selected week, the system constructs a structured analytical context from the available quantitative analysis outputs. This context includes the current epidemiological situation, short-term forecasts, prediction intervals, epidemic-wave comparison, age-group information, SHAP-based summaries, model-quality indicators, and concise model information. The same evidence structure is then used as the basis for all compared generation runs.

Six compact language models are evaluated under the same reporting conditions: qwen3:1.7b, qwen3:4b, qwen3:8b, qwen3:14b, qwen3.5:4b, and qwen3.5:9b. The narrator generation temperature is fixed at 0.0 for all models, which makes the comparison less sensitive to sampling variability. Each model receives the same section-level tasks and the same bounded context slices for the corresponding surveillance week. The purpose of this design is to examine whether role-based decomposition allows compact models to produce useful epidemiological inference when the generation task is divided into stable, evidence-constrained report sections.

The protocol considers two generation regimes. In the narrator-only regime, section-level narrators generate report sections directly from their context slices. In the narrator-with-editor regime, the same narrator outputs are passed to an editor that performs semantic-preserving refinement. The editor generation temperature is also fixed at 0.0. The editor is constrained to preserve the evidence base, avoid new epidemiological claims, and retain numerical values, dates, comparisons, uncertainty statements, and causal wording. Its intended role is to improve clarity and readability while preserving the analytical content.

The active evaluation layer contains two semantic-integrity evaluators and four editorial-quality evaluators. Semantic integrity is assessed by a deterministic numerical evaluator and an LLM-as-a-judge factual evaluator. The LLM-as-a-judge evaluator uses gemma3:12b with judge temperature 0.0. The numerical evaluator is deterministic because numerical consistency can be checked directly against the structured analytical context through direct comparison.

Editorial quality is assessed through redundancy control, grammar, orthotypography, and style evaluators. The overall diagnostic score is computed as a weighted aggregate of the enabled evaluator scores. The evaluation configuration assigns the highest priority to numerical accuracy and factual accuracy, because these criteria define semantic reliability in evidence-constrained surveillance-report generation. Style has an intermediate weight, while redundancy control, grammar, and orthotypography have lower weights.

Evaluator-based assessment is treated as a diagnostic proxy rather than as expert epidemiological validation. This distinction is essential. Automated evaluators support comparison across models and regimes, while expert review remains necessary for assessing epidemiological plausibility, interpretive balance, and practical usefulness. The later sections of this chapter therefore first examine section-level examples of generated epidemiological inference and only then report aggregate evaluator-based diagnostics.

## **4.2 Section-Level Examples and Qualitative Analysis**

This section complements formal evaluation by examining representative outputs produced by the section-level narrators at the level of epidemiological meaning. The examples show both successful evidence-constrained generation and recurring failure modes. This qualitative analysis is necessary because analytical usefulness for an epidemiologist depends on meaning, synthesis, and proportionality in addition to automatic evaluator scores.

The examples are organized by report section. Each generated fragment is interpreted together with the quantitative evidence or analytical values that support it. This pairing is important: a section can be numerically grounded and still be weak if it only reproduces input values without synthesis. Conversely, a concise section can be useful when it turns quantitative data into a clear statement about the current epidemiological situation, expected short-term dynamics, or model limitations.

Figure 4.1 – Quantitative evidence for a short-term forecast instance used in evidence-constrained surveillance-report generation

Figure 4.1 shows the type of quantitative evidence that enters the structured analytical context before generation. The plot supplies analytical evidence that the generated section must interpret. It supports explicit uncertainty-aware interpretation in the surveillance report. This distinction is important for the whole experimental chapter: the evaluation concerns both value fidelity and the ability to produce a useful surveillance-oriented interpretation from plotted evidence.

Figure 4.2 – Example of concise current-situation generation with grounded analytical anchors Figure 4.2 illustrates a strong current-situation section. The text is brief, numerically grounded, and focused on epidemiological interpretation. It reports the current incidence level, the comparison with the previous week, the recent four-week growth, and the short-term forecast direction without adding unsupported statements. This example supports the central premise of the architecture: a narrow context slice can allow a compact language model to produce a concise and evidence-faithful section of a surveillance report.

Figure 4.3 – Example of model-quality reporting generated from model diagnostics

Figure 4.3 shows that the generated report can also communicate model-quality diagnostics. This section is important because epidemiological inference requires forecasts to be presented with their limitations. A useful surveillance report must explain where the model performs well, where errors are larger, and how these limitations should affect interpretation. The example demonstrates that compact models can express such limitations, although the phrasing still requires evaluation because model-quality statements can easily become too general or too reassuring.

Figure 4.4 – Quantitative epidemic-wave comparison used as analytical evidence

---

<!-- chunk:51-55 source:sheet_1_14_05_Лазутов__p051-055.md -->

Figure 4.5 – Generated epidemic-wave comparison section

Figures 4.4 and 4.5 show the transition from epidemic-wave evidence to a generated section. The quantitative plot compares recent epidemic waves, while the generated text summarizes timing, peak week, peak level, and wave width. This is a useful form of epidemiological inference because the model places the current season into a broader temporal context. The main requirement for such sections is proportionality: the generated text must avoid overstating differences between seasons or inferring mechanisms that are absent from the structured analytical context.

Figure 4.6 – Age-group incidence dynamics used as quantitative evidence

Figure 4.7 – Age-group seasonal profiles used for report-oriented interpretation

Figure 4.8 – Generated age-group interpretation section

Figures 4.6-4.8 illustrate age-group interpretation. The underlying plots provide age-specific incidence dynamics and seasonal profiles, while the generated section identifies the groups with the highest burden, the timing of peaks, and the contribution of different age groups

to the total number of cases. This example is useful because it shows that the system can move beyond a single aggregate incidence curve. It can support epidemiological inference by translating stratified quantitative data into a short narrative about population heterogeneity.

Figure 4.9 – Model interpretability summary based on SHAP values

Figure 4.10 – Generated SHAP interpretation section

Figures 4.9 and 4.10 show the most demanding type of section: interpretation of model drivers. The SHAP summary provides quantitative information about feature influence across forecast horizons, while the generated section must explain these patterns without turning model behaviour into causal epidemiological claims. The example also reveals a failure mode noted during manual inspection: the generated text deviates from the intended annotation for the

variable temp\_mean\_rollmean6. This kind of defect is important because it may not appear as a simple numerical error. It is a semantic distortion of an interpretability statement.

This SHAP example shows why grounded generation requires more than checking whether some correct numbers are present. A compact model may remain close to the supplied context and still misrepresent the role or direction of a feature. Such cases support the need for claim-level factual evaluation and, more importantly, later expert review by a domain specialist.

Figure 4.11 – Generated model-description section with grounded analytical anchors

Figure 4.11 shows a model-description section. This section gives the report reader a compact explanation of the model class, forecast horizon, input feature groups, and calibration setting used in the surveillance report. A successful model-description section should therefore be accurate, brief, and directly connected to the current reporting task.

The examples also show a recurring weakness of compact language models in evidence-constrained report generation. Some generated paragraphs remain too close to the tabular input and simply list numerical values. Such text can be factual while remaining analytically weak, because it provides limited synthesis of the values into an epidemiological statement. In this thesis, this failure mode is treated as shallow evidence-constrained generation: the model uses the evidence but provides only partial epidemiological inference.

Overall, the qualitative examples support a balanced conclusion. Role-based decomposition and compact language models can produce useful evidence-constrained sections when the context slice is narrow, report-oriented, and numerically explicit. At the same time, compact models still show failure modes: direct numerical listing, incomplete synthesis, and semantic distortion of nuanced interpretability statements. For this reason, the following sections treat evaluator scores as diagnostic evidence rather than as final proof of report quality.

## **4.3 Evaluator-Based Diagnostic Results**

This section reports evaluator-based diagnostic results for the generation experiment described in Section 4.1. The experiment used 32 selected surveillance weeks and six compact language models. For each week, the system generated sectioned surveillance reports under fixed structured analytical context conditions. The purpose of the evaluation is comparative and diagnostic: the scores indicate how different compact models and generation regimes behaved under the same reporting task, while expert epidemiological validation remains necessary for practical interpretation.

The evaluation layer separates two groups of criteria. Semantic integrity is assessed through numerical accuracy and factual accuracy. Numerical accuracy measures whether reported values, dates, comparisons, and units are preserved. Factual accuracy measures whether textual claims remain supported by the structured analytical context. Editorial quality is assessed through redundancy control, grammar, orthotypography, and writing style. Semantic integrity and editorial quality are reported as grouped diagnostic summaries. The overall score follows the weighted aggregation rule used in the evaluation configuration, with priority given to semantic reliability.

Tables 4.1 and 4.2 show the lower-level evaluator scores averaged over the 32 surveillance weeks. The results indicate that numerical accuracy is generally high across most models, while factual accuracy is more variable. This pattern is important because a generated surveillance report can preserve explicit numerical values while still making weaker contextual or interpretive claims. The weakest factual score is observed for qwen3:1.7b in the narrator-only regime, whereas qwen3.5:9b provides the most stable factual performance across narrator-only and editor-assisted regimes.

Table 4.1 – Lower-level semantic-integrity evaluator scores averaged over 32 surveillance weeks

| Model      | Numerical accuracy<br>Narrator | Numerical accuracy<br>Editor | Factual accuracy<br>Narrator | Factual accuracy<br>Editor |
|------------|--------------------------------|------------------------------|------------------------------|----------------------------|
| qwen3:1.7b | 92.30                          | 92.30                        | 70.85                        | 75.00                      |
| qwen3:4b   | 93.25                          | 93.25                        | 83.00                        | 83.45                      |
| qwen3:8b   | 98.10                          | 98.10                        | 82.25                        | 83.80                      |
| qwen3:14b  | 97.15                          | 97.15                        | 83.20                        | 77.95                      |
| qwen3.5:4b | 80.75                          | 80.75                        | 83.35                        | 75.35                      |
| qwen3.5:9b | 94.25                          | 94.25                        | 88.20                        | 88.30                      |

The editorial-quality diagnostics show a different pattern. Scores for orthotypography are high for all models, and grammar is often high as well. Writing style is lower and more model-sensitive. This result is consistent with the qualitative analysis in Section 4.2: compact models can remain grounded while still producing text that is too close to tabular input,

---

<!-- chunk:56-60 source:sheet_1_14_05_Лазутов__p056-060.md -->

stylistically compressed, or insufficiently synthesized. Redundancy control also varies after editorial refinement, showing that the editor effect on language quality is model- and section-dependent.

Table 4.2 – Lower-level editorial-quality evaluator scores averaged over 32 surveillance weeks

| Model             | Redund.<br>N | Redund.<br>E | Grammar<br>N | Grammar<br>E | Ortho.<br>N | Ortho.<br>E | Style<br>N | Style<br>E |
|-------------------|--------------|--------------|--------------|--------------|-------------|-------------|------------|------------|
| qwen3:1.7b 100.00 |              | 80.35        | 87.05        | 87.05        | 100.00      | 98.85       | 89.35      | 84.80      |
| qwen3:4b          | 100.00       | 100.00       | 91.20        | 75.75        | 100.00      | 100.00      | 87.35      | 82.10      |
| qwen3:8b          | 90.00        | 100.00       | 85.55        | 84.55        | 94.50       | 97.35       | 79.95      | 78.90      |
| qwen3:14b 89.70   |              | 95.25        | 100.00       | 93.30        | 98.80       | 97.85       | 82.55      | 79.25      |
| qwen3.5:4b 95.85  |              | 100.00       | 100.00       | 100.00       | 100.00      | 100.00      | 76.15      | 77.10      |
| qwen3.5:9b 97.35  |              | 95.00        | 99.40        | 98.15        | 100.00      | 100.00      | 79.95      | 82.40      |

Table 4.3 summarizes the higher-level diagnostic scores. The interpretation of these scores follows the weighted configuration described in Section 4.1, where numerical accuracy and factual accuracy have the strongest influence on the overall value. The best overall result is obtained by qwen3.5:9b with editor-assisted generation, where the overall diagnostic score reaches 91.00. The same model is also the most balanced option: its semantic-integrity score remains almost unchanged after editing, moving from 91.20 to 91.30, while editorial quality increases from 90.20 to 90.70. This pattern is consistent with the intended role of a semantic-preserving editor: the text becomes slightly clearer without a visible loss of content reliability.

Table 4.3 – Higher-level evaluator summary scores averaged over 32 surveillance weeks

| Model      | Semantic<br>integrity<br>Narrator | Semantic<br>integrity<br>Editor | Editorial<br>quality<br>Narrator | Editorial<br>quality<br>Editor | Overall score<br>Narrator | Overall score<br>Editor |
|------------|-----------------------------------|---------------------------------|----------------------------------|--------------------------------|---------------------------|-------------------------|
| qwen3:1.7b | 81.55                             | 83.65                           | 92.10                            | 86.80                          | 86.25                     | 85.05                   |
| qwen3:4b   | 88.15                             | 88.40                           | 92.15                            | 86.15                          | 89.90                     | 87.40                   |
| qwen3:8b   | 90.20                             | 90.95                           | 85.05                            | 86.30                          | 90.50                     | 88.85                   |
| qwen3:14b  | 90.20                             | 87.55                           | 90.20                            | 87.80                          | 90.20                     | 87.15                   |
| qwen3.5:4b | 82.05                             | 78.05                           | 88.35                            | 89.45                          | 84.85                     | 83.15                   |
| qwen3.5:9b | 91.20                             | 91.30                           | 90.20                            | 90.70                          | 90.75                     | 91.00                   |

The comparison across compact models shows a non-monotonic relation between model size and diagnostic quality. qwen3:14b performs strongly in the narrator-only regime, but its score decreases after editorial refinement. qwen3:8b is competitive in semantic integrity and achieves the highest numerical accuracy, but its overall score also decreases after editing. The smallest model, qwen3:1.7b, is limited mainly by factual accuracy, although its numerical accuracy remains high. These differences show how compact models behave under the proposed role-decomposed and evidence-constrained conditions. They support the practical feasibility of the design, while model capacity still affects the reliability of grounded interpretation.

The narrator-only and editor-assisted regimes should therefore be interpreted cautiously. The editor effect is conditional rather than uniformly positive. It slightly improves the best balanced configuration, qwen3.5:9b, but it reduces the overall score for several other models. The likely reason is that editorial refinement introduces an additional transformation step. Even when the editor is instructed to preserve semantics, it may compress, omit, or slightly distort grounded content. For this reason, the editor is useful when its contribution to readability preserves semantic integrity.

Overall, the evaluator-based results support the diagnostic value of the proposed evaluation layer. They show which models are more stable, which criteria remain weak, and whether editorial refinement is helpful under fixed evidence conditions. These scores provide automatic diagnostics of evidence-constrained generation quality and require interpretation together with epidemiological review. The implications of this limitation are discussed in Section 4.4.

## **4.4 Discussion of Findings and Evaluation Limitations**

The results of Chapter 4 support the main methodological claim of the thesis in a qualified form. The experiment shows that role-based decomposition can make evidence-constrained surveillance-report generation manageable for compact language models. When the reporting task is divided into section-level narrator roles and each narrator receives a bounded context slice, the generated text can preserve numerical values, maintain factual support, and express epidemiological interpretation in a readable form. This is the main empirical result: the system uses forecasts, uncertainty, and contextual evidence to express epidemiological inference in a sectioned surveillance report.

The qualitative examples in Section 4.2 are important for interpreting this result. They show that useful generated sections require more than fluency. A strong section compresses the structured analytical context into a short epidemiological statement, preserves uncertainty, and avoids unsupported causal language. The examples generated by qwen3:14b show this possibility clearly: some sections provide concise current-situation interpretation, risk-oriented forecast explanation, and restrained model-description text. These outputs demonstrate that compact language models can support epidemiological inference when the admissible evidence space is narrow and explicitly organized.

At the same time, the qualitative analysis also shows why automatic scores must be interpreted cautiously. Some generated fragments remain too close to the input tables and mainly list values. Such text may be numerically correct while providing limited support for

epidemiological inference. Another observed defect is local semantic drift in model-interpretation text, where the generated explanation can deviate from the intended annotation for a specific variable. These defects matter because surveillance reporting requires synthesis, proportionality, and domain plausibility in addition to formal consistency with numbers.

The evaluator-based diagnostics in Section 4.3 provide a useful diagnostic comparison across compact language models. They show which configurations are more stable, which dimensions are weaker, and whether the editor tends to preserve or damage the generated content. In this role, the evaluation layer is valuable because it makes comparison systematic. It is especially useful for identifying broad patterns such as high numerical stability, weaker factual support for some configurations, and the non-uniform effect of editorial refinement.

However, evaluator scores can be inflated. A language-model judge can reward fluent, well-structured text even when the text contains weak synthesis, omitted uncertainty, or subtle domain-level misinterpretation. The selected evaluator model may also miss defects that are obvious to an epidemiological reviewer, especially when the defect concerns the practical meaning of a statement rather than a simple factual contradiction. This limitation is methodologically important. High evaluator scores should therefore be read as evidence of diagnostic stability that still requires expert review before operational use.

The distinction between automatic evaluation and expert validation is therefore central. Deterministic numerical checks can verify whether values, dates, horizons, and units are preserved. LLM-as-a-judge evaluators can assess whether claims appear supported by the structured analytical context and whether the text is grammatically and stylistically acceptable. Expert epidemiological review is required to judge whether the interpretation is practically appropriate, whether a risk statement is proportionate, and whether the report would satisfy the needs of a real surveillance specialist. Expert epidemiological review remains the primary validation standard.

The comparison between narrator-only and editor-assisted generation also leads to a restrained conclusion. The editor can improve readability when the narrator draft is already grounded and semantically stable. It can remove local awkwardness, reduce repetition, and make the text more natural. The editor effect is conditional: if the editor compresses too aggressively or changes the balance between claims, it can introduce omissions or semantic drift. The benefit of the editor therefore depends on the narrator model, the section type, and the strictness of the evidence-preservation constraints.

The observed failures are mostly subtle: value enumeration instead of synthesis, excessive caution or excessive certainty, omission of uncertainty and model limitations, local feature-interpretation errors, and uneven usefulness across report sections. These are precisely the types of failures that can remain hidden when evaluation relies only on aggregate scores. For this reason, the final assessment of the system must combine three levels: qualitative inspection of generated sections, evaluator-based diagnostics, and expert review.

A further limitation concerns evaluator strength. The present study follows the locally deployable compact-model principle, including in the evaluation layer. This is methodologically consistent with the broader design, but it also limits the sensitivity of the automatic judge. A stronger locally deployable evaluator is a natural direction for future work. Such an evaluator should still preserve the local and reproducible deployment logic, but should be more capable of detecting unsupported interpretation, missing uncertainty, weak epidemiological synthesis, and subtle contradictions between forecast evidence and generated risk statements.

Overall, Chapter 4 supports the value of role-based decomposition with compact language models for evidence-constrained surveillance-report generation and epidemiological inference. The strongest supported conclusion is that compact LLM agents can produce diagnostically useful surveillance-report drafts when quantitative time-series evidence is organized into a structured analytical context and divided into section-specific generation tasks. The resulting system is best understood as a decision-support workflow for grounded report preparation, where automatic evaluation helps monitor quality but expert epidemiological judgment remains necessary.

## **CONCLUSION**

This thesis developed and evaluated a multi-agent epidemic surveillance system that supports epidemiological inference from structured quantitative and model-derived evidence. The system organizes this evidence into a structured analytical context, decomposes surveillance-report generation into section-level tasks, and uses compact language-model agents to produce a decision-oriented surveillance report. Surveillance-report generation serves as the controlled textual form in which epidemiological inference is expressed for expert review.

The developed framework combines several components within one coherent workflow. Quantitative surveillance data are processed into monitoring indicators, short-term forecast values, prediction intervals, model-quality descriptors, and SHAP-based explanatory summaries. These outputs are organized into a structured analytical context, which functions as a stable evidence interface between quantitative analysis and section-level generation. Forecasting results, uncertainty-related values, and interpretability outputs supply model-derived evidence for epidemiological inference and surveillance-report generation.

The main methodological contribution is a role-based compact-LLM architecture that transforms structured quantitative and model-derived evidence into epidemiological inference expressed in surveillance-report text. Instead of using one unrestricted language model to produce the whole report, the reporting task is divided into bounded section-level functions. Narrators generate separate evidence-constrained sections, the editor performs semantic-preserving refinement when this is useful, and evaluators provide diagnostic quality assessment under the LLM-as-a-judge pattern. This architecture makes the generation process more controllable and scalable: a new report section can be added by defining its analytical purpose, context slice, and narrator instructions, without changing the general logic of the system.

The empirical results support the feasibility of this design in the influenza surveillance setting. The qualitative examples show that compact language models can produce diagnostically useful surveillance-report sections when the evidence space is bounded, section-specific, and explicitly structured. The system can describe the current situation, compare epidemic-wave patterns, interpret age-group structure, explain forecast direction and uncertainty, and discuss model-derived signals in a grounded form. The diagnostic evaluation over 32 surveillance weeks and six compact language models also shows that evaluator scores are useful for comparing generation regimes, lower-level semantic reliability, and editorial quality. These scores should be interpreted as diagnostic evidence for expert review.

Several limitations remain. First, the empirical validation is based on one epidemiological setting, so broader generalization requires testing on other cities, diseases, and surveillance

---

<!-- chunk:61-65 source:sheet_1_14_05_Лазутов__p061-065.md -->

regimes. Second, the final report depends on the quality and completeness of the structured analytical context; missing evidence in the context limits what the generated report can legitimately discuss. Third, evaluator-based diagnostics can overestimate quality when fluent text contains weak epidemiological synthesis. Fourth, the editor can improve readability, but it can also introduce omissions or semantic drift if the original narrator draft is already strong or if compression is too aggressive. Finally, SHAP-based explanations and forecast outputs require cautious interpretation, because model-derived signals do not constitute causal epidemiological proof.

Future work should therefore proceed in several directions. The next essential step is expert epidemiological review of generated surveillance reports for establishing practical validity. The evaluation layer should also be strengthened by using a more capable locally deployable judge model while preserving the compact and reproducible deployment principle. Further experiments should examine additional surveillance domains, broader temporal regimes, and different types of structured quantitative evidence. Another promising direction is integration with broader scientific multi-agent workflows, where context construction and section-level report generation can function as reusable tools within a larger decision-support environment.

Overall, the thesis demonstrates that structured quantitative evidence, role-based decomposition, and compact language-model agents can be combined to support epidemiological inference in epidemic surveillance. In the studied empirical setting, the proposed framework produces decision-oriented surveillance reports that remain constrained by approved quantitative and analytical evidence. The contribution is a reusable multi-agent framework for evidence-constrained surveillance-report generation, where compact language-model agents support grounded, interpretable, and decision-oriented epidemiological analysis under structured evidence constraints.

## **REFERENCES**

- Adeoye, A., Onifade, I. A., Bayode, M., Ariyibi, I. M., Akangbe, B., Akomolafe, O., Ajisafe, T., Hossain, D., & Owoeye, O. F. (2025). Artificial intelligence and computational methods for modelling and forecasting influenza and influenza-like illness: a scoping review. Beni-Suef University Journal of Basic and Applied Sciences, 14, 155.
- Agarwal, V., Jin, Y., Chandra, M., De Choudhury, M., Kumar, S., & Sastry, N. (2024). MedHalu: Hallucinations in Responses to Healthcare Queries by Large Language Models. arXiv:2409.19492.
- AIM Club. (2026). CoScientist: Framework for scientific LLM-based multi-agent systems. GitHub repository. https://github.com/aimclub/CoScientist
- Alotaibi, A. M. (2026). Explainable long-sequence time-series forecasting for infectious diseases using optimised transformer models. International Journal of Data Science and Analytics, 21, 8.
- Amugongo, L. M., Mascheroni, P., Brooks, S., Doering, S., & Seidel, J. (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health, 4(6), e0000877.
- Angelopoulos, A. N., & Bates, S. (2021). A gentle introduction to conformal prediction and distribution-free uncertainty quantification. arXiv:2107.07511.
- Atias, D., Ashri, S., Goldbourt, U., Benyamini, Y., Gilad-Bachrach, R., Hasin, T., Gerber, Y., & Obolski, U. (2025). Machine learning in epidemiology: An introduction, comparison with traditional methods, and a case study of predicting extreme longevity. Annals of Epidemiology, 110, 23-33.
- Bedi, S., Liu, Y., Orr-Ewing, L., et al. (2025). Testing and Evaluation of Health Care Applications of Large Language Models: A Systematic Review. JAMA, 333(4), 319-328.
- Carriero, A., de Hond, A., Cappers, B., Paulovich, F., Abeln, S., Moons, K. G. M., & van Smeden, M. (2025). Explainable AI in healthcare: to explain, to predict, or to describe? Diagnostic and Prognostic Research, 9(1), Article 29.
- Chae, J., Wang, R., Xiong, C., Gong, Y., Zhang, L., Ji, J., Yu, D., & Qin, P. (2025). Beyond Curve Fitting: Neuro-Symbolic Agents for Context-Aware Epidemic Forecasting. arXiv:2511.23276.
- Chen, X., Xiang, J., Lu, S., Liu, Y., He, M., & Shi, D. (2025). Evaluating large language models and agents in healthcare: key challenges in clinical applications. Intelligent Medicine, 5(2), 151-163.
- Choi, J. E., Shin, J. W., & Shin, D. W. (2025). Vector SHAP Values for Machine Learning Time Series Forecasting. Journal of Forecasting, 44(2), 635-645.

- Chowell, G., & Skums, P. (2024). Investigating and forecasting infectious disease dynamics using epidemiological and molecular surveillance data. Physics of Life Reviews, 51, 294-327.
- Croxford, E., Wadie, F., Minneci, P., et al. (2025). Current and future state of evaluation of large language models for medical summarization tasks. npj Health Systems, 2, 6.
- Du, H., Zhao, Y., Zhao, J., Xu, S., Lin, X., Chen, Y., Gardner, L. M., & Yang, H. F. (2025). Advancing real-time infectious disease forecasting using large language models. Nature Computational Science, 5, 467-480.
- Fiandrino, S., Bizzotto, A., Guzzetta, G., Merler, S., Baldo, F., Valdano, E., Urdiales, A. M., Bella, A., Celino, F., Zino, L., Rizzo, A., Li, Y., Perra, N., Gioannini, C., Milano, P., Paolotti, D., Quaggiotto, M., Rossi, L., Vismara, I., Vespignani, A., & Gozzi, N. (2025). Collaborative forecasting of influenza-like illness in Italy: The Influcast experience. Epidemics, 50, 100819.
- Gallifant, J., Afshar, M., Ameen, S., Aphinyanaphongs, Y., Chen, S., Cacciamani, G., Demner-Fushman, D., Dligach, D., Daneshjou, R., Fernandes, C., Hansen, L. H., Landman, A., Lehmann, L., McCoy, L. G., Miller, T., Moreno, A., Munch, N., Restrepo, D., Savova, G., Umeton, R., Gichoya, J. W., Collins, G. S., Moons, K. G. M., Celi, L. A., & Bitterman, D. S. (2025). The TRIPOD-LLM reporting guideline for studies using large language models. Nature Medicine, 31(1), 60-69.
- Gaskin, T., Conrad, T., Pavliotis, G. A., & Schütte, C. (2024). Neural parameter calibration and uncertainty quantification for epidemic forecasting. PLOS ONE, 19(10), e0306704.
- Gawade, S., Akhouri, S., Kulkarni, C., Samant, J., Sahu, P., Aastik, Pahal, J., & Meher, S. (2025). Multi Agent based Medical Assistant for Edge Devices. arXiv:2503.05397.
- Gerding, A., Tibshirani, R. J., Ray, E. L., & Cramer, E. Y. (2024). Evaluating infectious disease forecasts with allocation scoring. Proceedings of the National Academy of Sciences, 121(37), e2403074121.
- Gu, J., Jiang, X., Shi, Z., Tan, H., Zhai, X., Xu, C., Li, W., Shen, Y., Ma, S., Liu, H., Wang, S., Zhang, K., Wang, Y., Gao, W., Ni, L., & Guo, J. (2024). A Survey on LLM-as-a-Judge. arXiv:2411.15594.
- Hadley, L., Rich, C., Tasker, A., Restif, O., & Funk, S. (2025). Visual preferences for communicating modelling: a global analysis of COVID-19 policy and decision makers. Infectious Disease Modelling, 10(3), 924-934.
- Hao, Z., Hu, J., Hu, S., Zhang, Z., Jia, D., & Huang, J. (2025). A semi-mechanistic modeling strategy for infectious diseases forecasting: Error correction and probabilistic prediction. Biosafety and Health.

- Hridoy, M. B. (2025). An exploration of modeling approaches for capturing seasonal transmission in stochastic epidemic models. Mathematical Biosciences and Engineering, 22(4), 4142-4181.
- Hu, W.-H., Sun, H.-M., Wei, Y.-Y., & Hao, Y.-T. (2025). Global infectious disease early warning models: An updated review and lessons from the COVID-19 pandemic. Infectious Disease Modelling, 10(2), 410-422.
- Huang, L., Yu, W., Ma, W., Zhong, W., Feng, Z., Wang, H., Chen, Q., Peng, W., Feng, X., Qin, B., & Liu, T. (2025). A survey on hallucination in large language models: Principles, taxonomy, challenges, and open questions. ACM Transactions on Information Systems, 43(2), Article 42.
- Huang, Y., & Huang, J. (2024). A Survey on Retrieval-Augmented Text Generation for Large Language Models. arXiv:2404.10981.
- Karpova, L. S., Stolyarova, T. P., & Popovtseva, N. M. (2020). Parameters of the Influenza Epidemic in Russia in the 2019-2020 Season. Epidemiology and Vaccinal Prevention, 19(6), 8-17.
- Keshavamurthy, R., Pazdernik, K. T., Ham, C., Dixon, S., Erwin, S., & Charles, L. E. (2025). Meeting Global Health Needs via Infectious Disease Forecasting: Development of a Reliable Data-Driven Framework. JMIR Public Health and Surveillance, 11, e59971.
- Koga, S., Ono, D., & Obstfeld, A. (2025). Retrieval-augmented generation versus document-grounded generation: a key distinction in large language models. Journal of Pathology: Clinical Research, 11(1), e70014.
- Koge, D., & Wagatsuma, K. (2025). Long short-term memory-based forecasting of influenza epidemics using surveillance and meteorological data in Tokyo, Japan. Frontiers in Public Health, 13, 1618508.
- Lee, A. C. K., Iversen, B. G., Lynes, S., Desenclos, J.-C., Bezuidenhoudt, J. E., Flodgren, G. M., & Pyone, T. (2024). The state of integrated disease surveillance globally: synthesis report of a mixed methods study. Public Health, 228, 143-150.
- Li, X., Wang, S., Zeng, S., Wu, Y., & Yang, Y. (2024). A survey on LLM-based multi-agent systems: workflow, infrastructure, and challenges. Vicinagearth, 1, Article 9.
- Li, Z., Meng, F., Wu, B., Kong, D., Geng, M., Qiu, X., Cao, Z., Li, T., Su, Y., & Liu, S. (2024). Reviewing the progress of infectious disease early warning systems and planning for the future. BMC Public Health, 24, 3080.
- Liscano, Y., Anillo Arrieta, L. A., Montenegro, J. F., Prieto-Alvarado, D., & Ordonez, J. (2025). Early warning of infectious disease outbreaks using social media and digital data: a scoping review. International Journal of Environmental Research and Public Health, 22(7), 1104.

- Mao, K., Xu, F., Ding, J., Jiang, Y., Yao, Y., Chen, Y., Liu, J., Wu, X., Wu, Q., Huang, X., & Xu, J. (2025). EpiPlanAgent: Agentic Automated Epidemic Response Planning. arXiv:2512.10313.
- Miao, Y., Zhao, Y., Luo, Y., Wang, H., & Wu, Y. (2025). Improving large language model applications in the medical and nursing domains with retrieval-augmented generation: Scoping review. Journal of Medical Internet Research, 27, e80557.
- Mienye, I. D., & Sun, Y. (2024). A survey of explainable artificial intelligence in healthcare: Concepts, applications, and challenges. Machine Learning with Applications, 18, 100545.
- Moritz, M., Topol, E., & Rajpurkar, P. (2025). Coordinated AI agents for advancing healthcare. Nature Biomedical Engineering, 9(4), 432-438.
- Ni, B., Liu, Z., Wang, L., Lei, Y., Zhao, Y., Cheng, X., Zeng, Q., Dong, L., Xia, Y., Kenthapadi, K., Rossi, R., Dernoncourt, F., Tanjim, M. M., Ahmed, N., Liu, X., Fan, W., Blasch, E., Wang, Y., Jiang, M., & Derr, T. (2025). Towards Trustworthy Retrieval Augmented Generation for Large Language Models: A Survey. arXiv:2502.06872.
- Omar, M., Brin, D., Glicksberg, B., & Klang, E. (2024). Utilizing natural language processing and large language models in the diagnosis and prediction of infectious diseases: A systematic review. American Journal of Infection Control, 52(9), 992-1001.
- Pan, H., Liu, J., Li, F., Wang, W., Huang, X., Li, H., Yang, X., & Chen, X. (2025). Improving influenza prediction in Quanzhou, China: an ARIMAX model integrated with meteorological drivers. Frontiers in Public Health, 13, 1662775.
- Parr, J., Chen, Y. F., Damery, S., Chaudhuri, P., & Grove, A. (2026). Sub-national public health intelligence responses to disease outbreaks: a mixed-methods systematic review. Public Health, 250, 106055.
- Ponce-Bobadilla, A. V., Schmitt, V., Maier, C. S., Mensing, S., & Stodtmann, S. (2024). Practical guide to SHAP analysis: Explaining supervised machine learning model predictions in drug development. Clinical and Translational Science, 17(11), e70056.
- Rao, D., Tanveer, A., Iftekhar, E. N., Muller, S. A., Sherratt, K., Robl, K., Carrillo-Bustamante, P., Heldt, K., Fitzner, J., & Hanefeld, J. (2025). The utility of infectious disease modelling in informing decisions for outbreak response: a scoping review. PLOS Global Public Health, 5(9), e0005120.
- Sadeghi, Z., Alizadehsani, R., Cifci, M. A., Kausar, S., Rehman, R., Mahanta, P., Bora, P. K., Almasri, A., Alkhawaldeh, R. S., Hussain, S., Alatas, B., Shoeibi, A., Moosaei, H., Hladik, M., Nahavandi, S., & Pardalos, P. M. (2024). A review of Explainable Artificial Intelligence in healthcare. Computers and Electrical Engineering, 118, 109370.

---

<!-- chunk:66-67 source:sheet_1_14_05_Лазутов__p066-067.md -->

- Samaei, M. H., Darabi Sahneh, F., Cohnstaedt, L. W., & Scoglio, C. (2025). EpidemIQs: Prompt-to-Paper LLM Agents for Epidemic Modeling and Analysis. arXiv:2510.00024.
- Shen, Y., Liu, Y., Krafft, T., & Wang, Q. (2025). Progress and challenges in infectious disease surveillance and early warning. Medicine Plus, 2(1), 100071.
- Shi, H., Zhang, N., Wei, H., Liang, H., Zhang, H., Zhang, H., & Wang, B. (2026). A study on the climate-driven spatiotemporal dynamics of influenza in Lanzhou spanning the COVID-19 era. Frontiers in Cellular and Infection Microbiology, 16, 1765305.
- Slobodkin, A., Hirsch, E., Cattan, A., Schuster, T., & Dagan, I. (2024). Attribute First, then Generate: Locally-attributable Grounded Text Generation. In Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers) (pp. 3309-3344). Association for Computational Linguistics.
- Southall, E., Brett, T. S., Tildesley, M. J., & Dyson, L. (2021). Early warning signals of infectious disease transitions: a review. Journal of the Royal Society Interface, 18(182), 20210555.
- Tam, T. Y. C., Sivarajkumar, S., Kapoor, S., Stolyar, A. V., Polanska, K., McCarthy, K. R., Osterhoudt, H., Wu, X., Visweswaran, S., Fu, S., Mathur, P., Cacciamani, G. E., Sun, C., Peng, Y., & Wang, Y. (2024). A framework for human evaluation of large language models in healthcare derived from literature review. npj Digital Medicine, 7, 258.
- Tsang, T. K., Du, Q., Cowling, B. J., & Viboud, C. (2024). An adaptive weight ensemble approach to forecast influenza activity in an irregular seasonality context. Nature Communications, 15, 8625.
- Viboud, C., & Vespignani, A. (2019). The future of influenza forecasts. Proceedings of the National Academy of Sciences, 116(8), 2802-2804.
- Villanueva-Miranda, I., Xiao, G., & Xie, Y. (2025). Artificial intelligence in early warning systems for infectious disease surveillance: A systematic review. Frontiers in Public Health, 13, 1609615.
- Wattamwar, A., & Akwafuo, S. (2026). ARIES: A Scalable Multi-Agent Orchestration Framework for Real-Time Epidemiological Surveillance and Outbreak Monitoring. arXiv:2601.01831.
- Xu, X., & Sankar, R. (2025). Large Language Model Agents for Biomedicine: A Comprehensive Review of Methods, Evaluations, Challenges, and Future Directions. Information, 16(10), 894.
- Xu, Z., Song, J., Zhou, S., Scharp, D., Hobensack, M., Shang, J., & Topaz, M. (2025). MERID-EQ: Multimodal Early Risk Identification for Home Healthcare Equity in Infection Risks. Sigma Foundation for Nursing Research Grant Reports, 186.

- Yaari, R., Galanti, M., Zepeda-Tello, R., Chicumbe, S., Jani, I., Cassy, A., Macicame, I., Manafe, N., Farley, S. M., El-Sadr, W. M., & Shaman, J. (2025). Infectious disease forecasting to support public health: use of readily available methods to predict malaria and diarrhoeal diseases in Mozambique. Journal of Global Health, 15, 04114.
- Yang, L., Shan, L., Cao, X., Cui, J., Tong, M., Niu, Y., & Zhang, T. (2026). AI agents and epidemic intelligence on respiratory infectious diseases: toward a conceptual framework integrating decision support. Journal of Medical Internet Research, 28, e86936.
- Zhang, L., Li, M.-Y., Zhi, C., Zhu, M., & Ma, H. (2024). Identification of early warning signals of infectious diseases in hospitals by integrating clinical treatment and disease prevention. Current Medical Science, 44(2), 273-280.
- Zhu, H., Chen, S., Qin, W., Aynur, J., Chen, Y., Wang, X., Chen, K., Xie, Z., Li, L., Liu, Y., Chen, G., Ou, J., & Zheng, K. (2024). Study on the impact of meteorological factors on influenza in different periods and prediction based on artificial intelligence RF-Bi-LSTM algorithm: to compare the COVID-19 period with the non-COVID-19 period. BMC Infectious Diseases, 24, 878.
- Zhuang, Y. R., Liu, Y., Li, Q. F., Zhang, H. Q., Wang, C. Y., Ding, L. Y., Liu, A. Q., He, J., Meng, R., & Yu, L. G. (2025). An intelligence framework for the early warning of avian influenza in Chinese laying farms. Poultry Science, 104(11), 105822.
