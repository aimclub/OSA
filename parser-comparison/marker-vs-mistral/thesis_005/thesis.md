<!-- chunk:1-5 source:sheet_1_14_05_Галин__p001-005.md -->

## TABLE OF CONTENTS

|   |                         |                                           | TERMS AND DEFINITIONS                                   | 4  |  |
|---|-------------------------|-------------------------------------------|---------------------------------------------------------|----|--|
|   |                         | ABBREVIATIONS                             |                                                         | 7  |  |
|   |                         | INTRODUCTION                              |                                                         | 8  |  |
| 1 | RELATED WORK<br>13      |                                           |                                                         |    |  |
|   | 1.1                     | Survey of the Large Language Models       |                                                         |    |  |
|   | 1.2                     | Prompt Optimization Problem Formalization |                                                         | 16 |  |
|   | 1.3                     |                                           | Automatic Prompt Engineering Methods                    |    |  |
|   |                         | 1.3.1                                     | Heuristic Meta-Prompt Methods                           | 23 |  |
|   |                         | 1.3.2                                     | Automatic Meta-Prompt Generation Methods                | 25 |  |
|   |                         | 1.3.3                                     | Strategic Search and Replanning Methods                 | 27 |  |
|   | 1.4                     |                                           | Conclusion on Related Work                              | 29 |  |
| 2 |                         |                                           | MULTI-OBJECTIVE<br>RECEPTIVE<br>AUTOMATIC<br>SUFFIX     |    |  |
|   | TUNING                  |                                           |                                                         | 31 |  |
|   | 2.1                     |                                           | Problem Statement                                       | 31 |  |
|   | 2.2<br>Baseline Methods |                                           |                                                         | 32 |  |
|   |                         | 2.2.1                                     | OPRO: Optimization by Prompting                         | 32 |  |
|   |                         | 2.2.2                                     | CriSPO: Critique-Suggestion Prompt Optimization         | 33 |  |
|   |                         | 2.2.3                                     | CriSPO-AST: Automatic Suffix Tuning                     | 35 |  |
|   | 2.3                     |                                           | From Baselines to the Multi-Metric Optimization Problem | 36 |  |
|   | 2.4                     | Research Hypotheses<br>40                 |                                                         |    |  |
|   | 2.5                     |                                           | Design Rationale and Scope                              | 41 |  |
| 3 |                         |                                           | FRAMEWORK IMPLEMENTATION                                | 45 |  |
|   | 3.1                     |                                           | Proposed Method                                         | 45 |  |
|   | 3.2                     |                                           | Optimization Procedure                                  | 46 |  |
|   | 3.3                     |                                           | Multi-Metric Ranking                                    | 49 |  |
|   | 3.4                     |                                           | Implementation Details                                  | 50 |  |
|   | 3.5                     |                                           | Discussion and Limitations                              | 51 |  |
|   | 3.6                     |                                           | Summary of the Proposed Method                          | 53 |  |
| 4 | EXPERIMENTAL STUDY      |                                           |                                                         |    |  |
|   | 4.1                     |                                           | Experimental Setup                                      | 55 |  |
|   | 4.2                     |                                           | Experimental Results                                    | 59 |  |
|   | 4.3                     |                                           | Discussion and Summary of Findings                      | 65 |  |

| CONCLUSION                                                | 69 |
|-----------------------------------------------------------|----|
| REFERENCES                                                | 74 |
| APPENDIX A                                                | 79 |
| Meta-Prompt Specifications                                | 79 |
| Base Prompts                                              | 82 |
| Optimized Prompts, Results, and Computational Environment | 82 |

## TERMS AND DEFINITIONS

Autoprompting is the process of automatically generating, refining, or optimizing prompts for large language models using algorithmic or modeldriven methods, as opposed to manual prompt engineering.

Black-box optimization is an optimization paradigm in which the internal structure and parameters of the model are inaccessible; the optimizer can only observe input-output behavior without computing gradients or modifying model weights.

Catastrophic regression is a sudden and significant degradation in prompt quality during iterative optimization, typically caused by unrestricted rewriting of the entire prompt instruction.

Chain-of-thought (CoT) prompting is a prompting technique where the model is asked to show intermediate reasoning steps before giving the final answer. This helps the model handle complex tasks that require logical, step-by-step thinking.

Convergence is the state in which the optimization process stabilizes and further iterations do not yield meaningful improvements in the objective function.

Critique is a structured textual evaluation generated by a language model that identifies specific weaknesses in a candidate prompt's outputs, providing qualitative feedback for the optimization process.

Evaluation split is a separate part of the dataset used only to measure the final performance of optimized prompts. It is kept separate from the training and development sets used during optimization.

Few-shot prompting is a prompting paradigm in which a small number of input-output examples are included in the prompt to demonstrate the desired task behavior to the model.

Frozen base prompt is a fixed, human-authored task instruction that remains unchanged during optimization; the optimizer modifies only the auxiliary suffix appended to this prompt.

Large language model (LLM) is a neural network with a large number of parameters, typically billions, pre-trained on extensive text corpora and capable of performing diverse natural language tasks via prompting without task-specific fine-tuning.

Meta-prompt is a higher-level prompt that provides instructions to a language model on how to analyze, evaluate, or improve a given task prompt; it serves as the control mechanism in autoprompting systems.

Metric conflict is a situation in which improving one evaluation metric, such as ROUGE, leads to degradation of another metric, such as AlignScore or F1, reflecting competing quality dimensions of the generated output.

Multi-objective optimization is an optimization approach that simultaneously considers multiple, potentially conflicting, objective functions, seeking solutions that represent favorable trade-offs among all objectives.

Optimization drift is the gradual, uncontrolled divergence of an optimized prompt from the intended task specification over successive optimization iterations, often caused by accumulating small semantic shifts.

Pareto frontier is the set of non-dominated solutions in a multiobjective optimization problem, where no solution can improve on one objective without degrading another; it represents the optimal trade-off surface.

Prompt is a natural language instruction or context provided to a language model to elicit a desired response for a specific task.

Prompt engineering is the practice of designing, structuring, and iteratively refining prompts to improve the quality, consistency, and relevance of language model outputs.

Prompt fragility is the phenomenon whereby minor lexical or structural modifications to a prompt cause substantial and unpredictable changes in model performance.

Rank aggregation is a method for combining multiple metric scores by converting each to a rank and computing a composite score, enabling fair comparison across metrics with different scales and distributions.

Suffix tuning is an optimization strategy in which only an auxiliary text segment, or suffix, appended after the base prompt is subject to modification, while the original prompt instruction remains unchanged.

Zero-shot prompting is a prompting paradigm in which the model receives only a task instruction without any demonstration examples, relying entirely on its pre-trained knowledge.

---

<!-- chunk:6-10 source:sheet_1_14_05_Галин__p006-010.md -->

## ABBREVIATIONS

AMPO – Automatic Multi-step Prompt Optimization

APE – Automatic Prompt Engineer

APO – Automatic Prompt Optimization (ProTeGi)

AST – Automatic Suffix Tuning

BPO – Black-box Prompt Optimization

CNN/DM – CNN/DailyMail (dataset)

CoT – Chain-of-Thought

CriSPO – Critique-guided Self-reflective Prompt Optimization

CriSPO-AST – CriSPO with Automatic Suffix Tuning

EM – Exact Match

F1 – F1-score (harmonic mean of precision and recall)

GLM – General Language Model

ICL – In-Context Learning

LCP – Language-model-based Contrastive Prompting

LLM – Large Language Model

MoP – Mixture-of-Prompts

MoRe-AST – Multi-objective Receptive Automatic Suffix Tuning

NLP – Natural Language Processing

OPRO – Optimization by PROmpting

PE2 – Prompt Engineering by Prompt Engineering

QA – Question Answering

ROUGE – Recall-Oriented Understudy for Gisting Evaluation

ROUGE-1 – ROUGE metric based on unigram overlap

ROUGE-2 – ROUGE metric based on bigram overlap

ROUGE-L – ROUGE metric based on longest common subsequence

SQuAD – Stanford Question Answering Dataset

StraGo – Strategic Goal-oriented Prompt Optimization

## INTRODUCTION

Large language models (LLMs) have fundamentally transformed the landscape of natural language processing over the past several years [1, 2]. These systems are based on transformer architectures [3] and trained on large text corpora. They can solve many different tasks: from simple classification and information extraction to complex reasoning, planning, and decision support. Modern language models adapt to each task through well-designed prompts [4, 5]. However, the quality of their outputs depends heavily on how exactly the prompt is written. Even small changes in formulation can significantly affect the result.

This effect is called prompt fragility [6, 7]. Even small changes to a prompt, such as rephrasing a sentence, changing punctuation, reordering items, or rearranging examples, can noticeably affect output quality [8]. Studies show that prompts with the same meaning may produce very different results [9]: a prompt that works well for one model version often performs poorly on another. This instability makes it difficult to use language models in real systems, especially when consistent and reliable results are required.

The usual way to deal with prompt sensitivity is manual prompt engineering: people iteratively improve prompts by trial and error [10]. They study the task, identify common failures, and gradually adjust the prompt until the results are good enough. Although this works in small-scale settings, it has several serious disadvantages.

First, it does not scale well. As the number of tasks, models, and use cases grows, the effort required to create and maintain good prompts becomes too large. Second, the process is hard to reproduce. Different people working on the same task often end up with very different prompts, making it difficult to establish consistent practices. Third, manually crafted prompts are fragile: a prompt that works well during development may stop working when the model is updated or when the input data changes. Finally, this approach requires expertise both in the subject domain and in prompt engineering, which creates barriers for users without specialized AI knowledge.

These problems have led to a new research direction called Automatic Prompt Engineering, or Autoprompting [11, 12]. The main idea is simple: instead of relying on human intuition and manual trial and error, we let the language model optimize the prompt itself [13]. In autoprompting, the model receives a meta-prompt (a high-level instruction that explains how to analyze an existing prompt, how to interpret feedback about its quality, and how to produce an improved version). The process then runs in iterations: each step generates a new candidate prompt, evaluates it on a validation set, and uses the results to guide further improvements.

In the literature, methods for automatic prompt engineering that use meta-instructions and iterative improvement procedures can be conveniently grouped according to how the control signal is formed and how the search in prompt space is organized. In this work, the following division into three classes is used:

- Heuristic Meta-Prompt: the meta-prompt and the editing protocol are fixed by a human and define an explicit procedure for analyzing and updating the prompt;
- Automatic Meta-Prompt Generation: control meta-signals (critiques, textual gradients, hints, preferences, suffixes, and others) are generated automatically and used to update the prompt;
- Strategic Search and Replanning: optimization is treated as a discrete search over the prompt space with explicit control of the trajectory: branch selection, replanning, exploration-exploitation strategies, and, when needed, external actions.

The Heuristic Meta-Prompt class includes methods in which the metainstruction is designed in advance and defines the model's editing algorithm. Typical examples are PE2, OPRO, LCP, and StraGo. These approaches use manually specified reasoning templates, error diagnosis, and structured update rules that guide the model during prompt improvement.

The Automatic Meta-Prompt Generation class includes methods in which the LLM automatically produces meta-information about how the prompt should be changed. This class includes ProTeGi/APO (textual gradients of edits), AutoHint (compressed hints extracted from errors), CriSPO (critique-suggestion signals in generative tasks), BPO (instruction rewriting based on preferences), and hybrid schemes that optimize instructions together with examples and structure, such as PromptWizard and Mixture-of-Prompts.

The Strategic Search and Replanning class includes methods in which the main factor is the organization of search: generating many candidates, selecting the most promising ones, rollback or replanning, and expanding the solution space through reasoning trajectories or agent-based actions. This group includes APE, PromptAgent, AMPO, adv-ICL, and also methods that optimize not only the instruction but also the solution process through multi-step trajectories, such as Self-Ask, ReAct, RePrompt, and Self-Refine. Population-based search methods, such as PromptBreeder and EvoPrompt, can also be highlighted separately, since they implement strategic exploration of prompt space through evolutionary operators and selection.

Despite the variety of methodologies, the general conclusion is the same: the stability of autoprompting depends on the quality and reproducibility of meta-level control. In other words, it depends on how clearly the meta-prompt or automatically generated meta-signal defines a procedure for diagnosing and modifying the prompt, and on how well the search strategy controls drift and quality regressions. This dependence makes the design of stable and structured meta-prompts a central problem for modern automatic prompt engineering systems.

Although autoprompting moves beyond manual prompt engineering, existing methods still show behaviors that limit their practical usefulness [14, 15]. The key challenge is the quality and structure of the meta-level control: the instructions and feedback mechanisms that guide optimization. When meta-prompts are poorly structured or the feedback signal is too narrow, several problems appear. The first problem is prompt drifting. During iterative optimization, the model may fix errors on some examples while breaking others that previously worked. This happens because the optimization signal does not track the full range of model behavior, so local improvements can harm overall perfor0mance. Over many iterations, the prompt drifts away from configurations that balanced multiple requirements and instead overfits to the most recent feedback. The second problem is sensitivity to randomness. Language models are inherently stochastic: even with the same input, different random seeds or sampling settings can produce different outputs. When the meta-level optimization lacks robust structure, this randomness spreads into the search process. The sequence of prompt improvements can vary significantly across runs. An optimization that looks stable in one run may not replicate in another, which undermines reliability. The third problem is metric bias. Many autoprompting methods optimize for a single metric, such as accuracy, F1 score, or ROUGE [16]. This is convenient but ignores the fact that output quality has multiple dimensions [17]. For example, in summarization, a prompt that maximizes lexical overlap with reference summaries (ROUGE) may produce summaries that are factually inconsistent with the source [18]. In question answering, optimizing for exact match or token-level F1 may lead the model to produce answers that look correct superficially but miss the true meaning. When feedback uses only one metric, the optimizer cannot detect or resolve these trade-offs.

These issues are not just theoretical. In practice, they cause optimization trajectories to oscillate rather than converge, final prompts to perform inconsistently across contexts, and systems to need extensive tuning of meta-level hyperparameters. As a result, despite the promise of automation, autoprompting often still requires significant human oversight, which partially defeats its purpose.

The goal of this thesis is to improve the quality of automatic prompt optimization by developing a novel meta-level control-based method. This method should make the optimization process more stable, reduce sensitivity to randomness, prevent task drift, and improve the generalization of optimized prompts across different tasks and benchmarks.

In order to achieve this goal, the following objectives have been set:

- Analyze current autoprompting approaches from the perspective of meta-level structure, feedback mechanisms, and sources of instability;
- Develop a new autoprompting method with a clearer and more reproducible meta-level improvement process;

---

<!-- chunk:11-15 source:sheet_1_14_05_Галин__p011-015.md -->

— Conduct a comprehensive empirical evaluation to assess robustness, stability, and generalization, and compare the proposed approach with existing techniques.

## 1 RELATED WORK

## 1.1 Survey of the Large Language Models

Modern LLMs are neural networks, typically based on the transformer architecture [3], that have been trained on vast corpora of text data using selfsupervised objectives such as next-token prediction [1]. Through this training process, these models acquire broad knowledge about language structure, factual information, reasoning patterns, and task-specific behaviors that can be activated through appropriate prompting [19].

From the perspective of a user or application developer, a language model can be understood as a black-box function : → that accepts a textual input ∈ and produces a textual output ∈ . The input typically consists of a prompt concatenated with task-specific content (such as a question, document, or query), while the output is the model's generated response. Formally, we can write:

$$y = M(p \oplus x), \tag{1.1}$$

where ⊕ denotes string concatenation and represents the prompt that conditions the model's behavior.

This black-box perspective is important for understanding the prompt optimization problem. Unlike traditional machine learning systems where model parameters are directly adjusted during training, the weights of a pre-trained language model remain fixed during deployment. Instead, the user's primary lever for controlling model behavior is the choice of prompt . This makes the prompt a critical component of the system: it must encode not only the task description but also implicit cues about the desired output format, reasoning style, and quality standards [4].

Several properties of language models are relevant to prompt optimization:

— Language models are context-sensitive, as they process inputs holistically and interpret each word or phrase depending on the surrounding context [6];

- Modern language models can follow explicit instructions provided in prompts, especially when they have been fine-tuned using instructionfollowing objectives [20, 21] or reinforcement learning from human feedback (RLHF) [22];
- Language models are capable of in-context learning, meaning that they can infer a task pattern from a small number of input-output examples and apply it to new inputs without parameter updates [1, 19];
- Language model outputs are stochastic because they are typically generated by sampling from a probability distribution over tokens, which can lead to different outputs even for identical inputs.

These properties have significant implications for prompt optimization. The contextual sensitivity and instruction-following capabilities suggest that careful prompt design can substantially influence model performance [7]. At the same time, the stochasticity introduces challenges for reliably evaluating prompt quality and for ensuring that optimization trajectories are reproducible.

Prompt engineering refers to the practice of designing and refining the textual input provided to a language model in order to elicit desired outputs [4, 10]. Over the past several years, researchers and practitioners have developed a variety of prompting techniques, each suited to different task types and model capabilities:

- In zero-shot prompting, the model receives a task description or instruction without any examples of the desired input-output mapping [23]. This approach is attractive because it requires minimal setup and no labeled examples, but its effectiveness depends heavily on the clarity of the instruction and the model's prior exposure to similar tasks during training [9];
- Few-shot prompting extends the task instruction with a small number of input-output examples that demonstrate the desired behavior [1]. By observing these demonstrations, the model can infer the task requirements and apply the same pattern to a new input. This approach often improves

performance over zero-shot prompting, especially when the desired output format or reasoning pattern is not obvious.

- The effectiveness of few-shot prompting depends strongly on the selection and ordering of examples [6, 8]. Semantically similar examples, diverse examples, or examples arranged from simple to complex can improve performance depending on the task. As a result, example selection becomes an additional factor that must be considered during prompt optimization;
- Chain-of-thought prompting encourages the model to generate intermediate reasoning steps before producing a final answer [5]. This technique is especially useful for tasks that require multi-step reasoning, such as mathematical problem solving, logical deduction, and complex question answering. It can be implemented either through explicit reasoning demonstrations or through simple trigger phrases such as "Let's think step by step"[23];
- The effectiveness of chain-of-thought prompting depends on the model's ability to produce coherent multi-step reasoning and on whether the reasoning format is appropriate for the task. Extensions such as Tree of Thoughts [24] and Least-to-Most prompting [25] further structure the reasoning process. These methods support branching exploration or decompose complex problems into simpler sub-problems.;
- Many language model APIs distinguish between system prompts and user prompts. A system prompt defines the overall context, persona, or behavioral guidelines for the model, while a user prompt contains the specific query or task input. This separation makes it easier to manage prompts in complex applications where consistent behavior, tone, or domainspecific context must be maintained across multiple user queries. System prompts can be used to specify output constraints, such as length limits, formatting requirements, or stylistic preferences. They can also establish a consistent persona or provide background information that applies across several interactions. This makes them useful for applications that require stable model behavior over repeated tasks;
- Structured output prompting is used when applications require model outputs in predefined formats such as JSON, XML, tables, or code. In such

cases, prompts typically include explicit formatting instructions and may also provide examples of the desired structure. This approach is important for integrating language model outputs into downstream systems that expect well-defined data formats. The reliability of structured output generation varies across models and depends on the complexity of the required format. Even when prompts clearly specify the desired structure, the model may produce outputs that deviate from the expected format. Therefore, postprocessing and validation steps are often necessary in practical applications.

## 1.2 Prompt Optimization Problem Formalization

Automatic prompt optimization is the process of finding a prompt that helps a language model perform better on a specific task. The quality of the prompt is measured using one or several predefined evaluation criteria. In this approach, a prompt is not seen as a fixed instruction written by a person, but as something that can be repeatedly changed, tested, and selected based on its performance.

Let denote the target language model, = {( , )} =1 a dataset of input-output pairs, and : × → R a quality metric that compares model outputs with reference outputs. The prompt optimization problem can then be formulated as follows:

$$p^* = \underset{p \in \mathcal{P}}{\operatorname{arg\,max}} \ \mathbb{E}_{(x,y) \sim \mathcal{D}} \left[ J(M(p \oplus x), y) \right], \tag{1.2}$$

where means the set of prompts that can be used, and ⊕ means that the prompt is combined with the task input. In practice, the expected value in Equation 1.2 is estimated by calculating the average performance on a limited training or validation set. Since the number of possible prompts is usually very large, it is not feasible to check all of them, so the search is performed step by step.

The structure of the prompt space depends on how the optimization method represents prompts. One possible representation is full-instruction rewriting, where the entire prompt is treated as a single unit that may be rewritten at each optimization step [11, 26]. This approach provides

---

<!-- chunk:16-20 source:sheet_1_14_05_Галин__p016-020.md -->

maximum flexibility because the optimizer can change any part of the instruction, but it also creates an effectively infinite search space and may lead to unstable updates that destroy previously useful prompt behavior.

A more constrained representation is suffix tuning, where a base prompt is fixed and only a short suffix is optimized [?]. In this case, the prompt space can be written as:

$$\mathcal{P}_{\sigma} = \{ p_{\text{base}} \oplus \sigma : \sigma \in \Sigma \}, \tag{1.3}$$

where base is the original base prompt, and Σ is the set of suffixes that can be added to it. This approach makes the search easier because only a small part of the prompt is changed, while the main meaning of the original instruction is preserved [27, 28]. Another option is to use hybrid representations, where several parts of the prompt, such as the instruction, few-shot examples, and output format, can be optimized separately or together.

These representations differ in how much freedom and control they give during optimization. Full-instruction rewriting allows the optimizer to create very different versions of the prompt, but it can also lead to large changes that make the prompt worse. Suffix tuning is a more careful approach because it changes only a small part of the prompt, which usually makes the optimization more stable, although it may miss better solutions that require changing the main instruction. Hybrid approaches try to combine these advantages by allowing only selected parts of the prompt to be modified in a structured way.

Most automatic prompt optimization methods follow an iterative framework [11, 12, 29]. At each iteration , the optimizer first proposes one or more candidate prompts based on the current prompt and the history of previous evaluations:

$$\{p_t^{(k)}\}_{k=1}^K \leftarrow \text{Propose}(p_{t-1}, \mathcal{H}_{t-1}),$$
 (1.4)

where ℋ−<sup>1</sup> denotes the history of previous prompts, scores, and feedback. Each candidate is then evaluated on a validation subset:

$$s_t^{(k)} = \text{EVAL}(p_t^{(k)}; \mathcal{D}_{\text{val}}). \tag{1.5}$$

After evaluation, the best candidate is selected and the optimization history is updated:

$$p_t \leftarrow \text{SELECT}(\{(p_t^{(k)}, s_t^{(k)})\}_{k=1}^K), \qquad \mathcal{H}_t \leftarrow \mathcal{H}_{t-1} \cup \{(p_t, s_t, \Delta_t)\}, \quad (1.6)$$

where ∆ can include extra information, such as examples of errors, critiques, or suggestions for improving the prompt. This process is repeated until the available computational resources are used up or until a convergence criterion is met. The final result is usually the best prompt found during the whole optimization process, not necessarily the prompt from the last iteration.

The effectiveness of this iterative process depends strongly on the type of feedback signal used to guide the search. The simplest form of feedback is a scalar score that summarizes the overall performance of a prompt. Methods such as OPRO [11] use histories of prompt-score pairs to generate new candidates. Although scalar feedback is straightforward and easy to aggregate, it provides limited information about why a prompt performs well or poorly, leaving the optimizer to infer improvement directions from score patterns alone.

More informative optimization signals include specific error examples where the current prompt fails. By examining such failure cases, the optimizer can identify recurring mistakes and generate more targeted prompt revisions. Methods such as PE2 [26] use the worst-performing examples as part of the meta-prompt, allowing the model to diagnose concrete failure modes and propose corrections that address them directly.

Another important type of feedback is textual critique. In this setting, the optimizer receives natural language descriptions of the weaknesses of the current prompt. These critiques can be interpreted as "textual gradients"because they indicate a direction in which the prompt should be changed. Methods such as ProTeGi and APO [12] follow this idea by generating critiques of the current prompt and using them to guide subsequent edits.

Some methods extend critique-based optimization by producing explicit suggestions or recommendations for prompt modification. In such approaches, the feedback contains both a diagnosis of the current prompt's limitations and a prescription for how the prompt should be improved. CriSPO [29], for example, combines critique generation with suggestion generation and uses multi-aspect feedback to cover different quality dimensions. This makes the optimization signal richer and potentially more actionable than scalar scores alone.

Other optimization strategies rely on contrastive feedback. Instead of analyzing only a single prompt or a set of failure cases, contrastive methods compare high-performing and low-performing prompts [30] to identify structural differences between them. These differences can then be used to guide the search toward prompt features associated with better performance. In tasks where several quality dimensions matter simultaneously, the feedback signal may also include multiple metrics [31], allowing the optimizer to track trade-offs between competing objectives and search for prompts with a balanced performance profile.

The choice of evaluation metric determines what the optimization process ultimately maximizes. For summarization tasks, ROUGE (Recall-Oriented Understudy for Gisting Evaluation) [16] is commonly used to measure lexical overlap between generated texts and reference texts. ROUGE-1 measures unigram overlap:

$$ROUGE-1 = \frac{\sum_{s \in refs} \sum_{w \in s} Count_{match}(w)}{\sum_{s \in refs} \sum_{w \in s} Count(w)},$$
(1.7)

where Countmatch() is the number of times unigram appears in both the candidate and the reference, and Count() is the count of the unigram in the reference. ROUGE-2 extends this idea to bigram overlap, capturing some aspects of fluency and word ordering, while ROUGE-L measures the longest common subsequence between the candidate and reference, providing a sentence-level measure of structural similarity. ROUGE metrics are efficient to compute and are widely used, but they capture primarily lexical similarity and may fail to recognize valid paraphrases or semantic equivalences.

For question answering tasks, SQuAD (Stanford Question Answering Dataset) F1 [32] is often used as a token-level metric. Given a predicted answer and a ground-truth answer, precision and recall are computed as:

$$Precision = \frac{|pred \cap truth|}{|pred|}, \qquad Recall = \frac{|pred \cap truth|}{|truth|}.$$
 (1.8)

The F1 score is then defined as:

$$F1 = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}.$$
 (1.9)

This metric is more forgiving than exact match because it gives partial credit for overlapping tokens. However, it treats all tokens equally and does not directly account for their semantic importance.

Lexical and token-level metrics can be used together with learned metrics, such as AlignScore [33]. AlignScore checks whether the generated text is factually consistent with the source document. Unlike ROUGE or SQuAD F1, it does not focus mainly on word overlap, but on whether the statements in the generated output are supported by the source. This is especially useful for summarization and question answering, where an answer may look similar to the reference but still contain factual mistakes or hallucinations [17].

When several metrics are used simultaneously, a method is needed to combine them into an overall ranking. A common approach is weighted averaging, but this requires specifying metric weights in advance. An alternative is rank-based aggregation [34], where candidates are ranked separately according to each metric and the ranks are then combined. For a set of candidate prompts { ()} =1 evaluated on metrics {} =1, the rank aggregation score can be written as:

$$\mathcal{R}(p^{(i)}) = -\frac{1}{k} \sum_{j=1}^{k} \operatorname{rank}_{j}(p^{(i)}), \qquad (1.10)$$

where rank ( () ) is the rank of candidate () on metric , with rank 1 corresponding to the best candidate. The negative sign ensures that lower average ranks correspond to higher aggregated scores. Rank-based aggregation is useful because it does not require metric weights and is robust to differences in metric scales. It also tends to prefer candidates that perform consistently well across all evaluation dimensions rather than candidates that excel on only one metric while performing poorly on others.

Beyond evaluation quality, stability is a central concern in iterative prompt optimization. An optimization procedure can be considered stable if it consistently converges to high-quality prompts, avoids excessive oscillation, produces reproducible results across runs, and preserves intermediate improvements instead of losing them through regressions. Stability is particularly important because language model outputs are stochastic and because prompt updates can have unpredictable effects on downstream performance.

One source of instability is variance in evaluation. Since language model outputs are often sampled from a probability distribution, the measured quality of the same prompt may vary across repeated evaluations. This noise can cause the optimizer to select prompts that appear strong due to lucky samples rather than because they genuinely improve task performance. Averaging over multiple samples or using larger validation sets can reduce this variance, but these strategies increase computational cost.

Another challenge is prompt drifting. Prompt drifting occurs when the optimization process gradually modifies a prompt to correct specific errors while degrading performance on other examples. This problem is especially likely when the feedback signal focuses on a narrow subset of difficult cases without monitoring overall task performance. Over many iterations, the prompt may move away from a balanced formulation and become overspecialized to particular failure examples.

Regressions are also common in large and noisy search spaces. A regression occurs when a prompt update decreases performance compared with the previous iteration. While occasional regressions may be unavoidable, frequent regressions can lead to oscillating optimization trajectories that fail

---

<!-- chunk:21-25 source:sheet_1_14_05_Галин__p021-025.md -->

to converge. One way to mitigate this problem is to maintain a history of all visited prompts and select the best prompt encountered across the entire trajectory. This best-so-far strategy ensures that temporary setbacks do not erase earlier improvements.

Finally, prompt optimization is often sensitive to initialization. If the initial prompt is weak, the optimization process may converge to a poor local optimum. Conversely, if the initial prompt is already strong, the search may remain too close to the starting point and fail to explore more distant but potentially better regions of the prompt space. The suffix-tuning approach partially addresses this issue by fixing a strong base prompt and optimizing only the suffix. This design allows the optimization to begin from a knowngood configuration while keeping the core instruction stable throughout the search process.

Overall, automatic prompt optimization can be understood as an iterative search problem over a structured prompt space, guided by feedback signals and evaluated with task-specific metrics. Its success depends not only on the expressiveness of the prompt representation and the informativeness of the optimization signal, but also on the stability of the search process. These considerations motivate the design of optimization methods that balance flexibility with control, use rich feedback rather than scores alone, and preserve high-performing prompts throughout the optimization trajectory.

## 1.3 Automatic Prompt Engineering Methods

Existing methods differ in three main ways. First, they optimize different parts of the prompt, such as the instruction, few-shot examples, prompt structure, or rewritten query. Second, they use different types of feedback to guide the optimization, including scores, error analysis, critiques, suggestions, preferences, or comparisons between prompts. Third, they organize the search process differently, for example through step-by-step improvement, beam search, bandit-based selection, evolutionary methods, or multi-branch routing.

## 1.3.1 Heuristic Meta-Prompt Methods

The simplest group of autoprompting methods relies on a metaprompt that asks another language model, opt, to improve the current prompt. In this setting, the optimizer receives information about the task, the current prompt, and the feedback collected from previous iterations. Using this information, it generates a new version of the prompt:

$$p_{t+1} \sim M_{\text{opt}}(P_{\text{meta}}; p_t, \mathcal{H}_t).$$
 (1.11)

The new prompt is then evaluated by an external scoring method on the validation set val, which assigns it a score +1. This score is added to the optimization history, and the process continues until the computational budget is exhausted or the results stop improving. The main idea behind these methods is that modern language models can reason about prompt quality and suggest useful changes, even without explicit gradient information. However, different methods use this idea in different ways.

One of the earliest examples of this approach is OPRO (Optimization by Prompting) [11]. In OPRO, the language model acts as an optimizer and receives a history of previous prompts together with their scores. Based on this history, it proposes a new prompt candidate:

$$\mathcal{H}_{t+1} = \mathcal{H}_t \cup \{(p_{t+1}, s_{t+1})\}, \qquad p_{t+1} \sim M_{\text{opt}}(\mathcal{H}_t).$$
 (1.12)

This method is simple because it does not require detailed explanations of errors or additional diagnostic information. The optimizer only sees which prompts performed better or worse. Despite this limited feedback, OPRO can still improve prompts, especially when several candidates are generated and evaluated at each iteration. Its main advantage is that it is easy to apply to different tasks. At the same time, the lack of detailed error analysis can make it difficult to perform precise corrections, especially in more complex settings.

PE2 [26] extends this general idea by using a more structured metaprompt and more informative feedback. The authors argue that, as language models become stronger, simply rewriting or paraphrasing the prompt is often not enough. Instead, the optimizer should analyze concrete mistakes and use them to make more targeted improvements. For this reason, PE2 stores not only previous prompts and their scores, but also examples where the model produced incorrect answers:

$$\mathcal{H}_t \supset \{(p_\tau, s_\tau, \mathcal{E}_\tau)\}_{\tau \leqslant t}, \qquad \mathcal{E}_\tau = \{(x, y, \hat{y}) \in \mathcal{D}_{\text{train}} : \hat{y} \neq y\}.$$
 (1.13)

This allows the optimizer to inspect failed examples and understand what aspects of the prompt need to be changed. Another important feature of PE2 is backtracking. Instead of always continuing from the most recent prompt, the method keeps several earlier prompts and can return to a more promising direction if a new version performs worse. This helps reduce regressions, where an updated prompt fixes some errors but harms performance on other examples.

A similar idea is used in Evoke [14], but this method organizes prompt improvement as a multi-step process. It uses two copies of the same language model with different roles. One model acts as a Reviewer: it evaluates the current prompt and analyzes its outputs. The other model acts as an Author: it uses the review and the history of previous changes to improve the prompt. Evoke also selects examples where the current prompt performs poorly, so that the optimizer can focus on the most informative failure cases. This makes the process similar to active learning, since the method pays special attention to examples that are most useful for improvement. However, focusing too much on difficult examples may also cause the prompt to become too specialized. Therefore, the improved prompt still needs to be tested on a separate validation set to make sure that the overall performance does not decrease.

A common challenge for all iterative prompt editing methods is prompt drifting. This happens when a new prompt corrects some errors but makes the model worse on examples that were previously answered correctly. StraGo (Strategic-Guided Optimization) [15] addresses this issue by adding an intermediate step based on editing strategies.

Instead of rewriting the prompt directly, the optimizer first analyzes successful and failed examples. Then it extracts general strategies that describe how the prompt should be improved. These strategies are then used to generate new prompt candidates:

$$S_t \leftarrow M_{\text{opt}}(\text{success/fail cases}, p_t)$$
 (strategy extraction), (1.14)

$$p_{t+1} \leftarrow M_{\text{opt}}(\mathcal{S}_t, p_t)$$
 (strategy application), (1.15)

where denotes a set of textual editing strategies or rules. Compared with direct prompt rewriting, this approach makes the optimization process more interpretable and can make prompt updates more stable. However, this stability comes at the cost of additional model calls.

## 1.3.2 Automatic Meta-Prompt Generation Methods

A second group of methods goes beyond simple meta-prompting. These methods do not rely only on manually written meta-prompts that directly ask a language model to rewrite the instruction. Instead, they make the optimization process more structured by asking the model to generate additional information about how the prompt should be changed. This information can take different forms, such as critiques, hints, suggestions, textual gradients, or alternative prompt candidates. It is then used to guide the next prompt update.

One important example of this approach is ProTeGi (Prompt Tuning with Textual Gradient) and its extension APO (Automatic Prompt Optimization) [12]. These methods view prompt optimization as a process similar to gradient descent. However, instead of numerical gradients, they use textual "gradients". A textual gradient is a natural language explanation that describes what is wrong with the current prompt and how it can be improved. The optimizer uses this feedback to edit the prompt and generate better versions. At the same time, the method keeps several candidate prompts and selects the most promising ones based on their performance. This makes it possible to explore different directions for improvement while still focusing on candidates that work well.

AutoHint [35] also uses error feedback, but in a more compact form. Instead of adding full error examples to the prompt, it summarizes common mistakes as short hints. These hints are then included in the prompt to guide the model without making the instruction too long. This approach shows that feedback does not always need to be detailed to be useful. In many cases, short and well-organized hints can improve performance, especially when they describe general error patterns rather than individual mistakes.

CriSPO (Critique-Suggestion-guided Prompt Optimization) [29] uses a more detailed feedback loop, especially for generative tasks. Its optimization process includes three main components: a critique module, a suggestion module, and an optimizer. The critique module analyzes the model outputs and identifies their problems. The suggestion module then proposes possible improvements, and the optimizer uses this information to create a better prompt. This type of feedback is useful when task quality depends on several factors at the same time. For example, in summarization, the method can consider both lexical overlap, measured by ROUGE [16], and factual consistency, measured by AlignScore [33]. As a result, the optimizer can make more balanced improvements instead of focusing on only one metric.

BPO (Behavioral Preference Optimization) [36] takes a different direction. Instead of optimizing one fixed prompt, it trains a rewrite module that changes user queries according to preference signals. In this case, the input is adapted before it is passed to the target language model. This makes the system more complex, because it adds an additional rewriting component. However, it also makes the method more flexible. Since the rewrite module can adjust different inputs in different ways, it may handle varied tasks better than a single static prompt.

Another line of work uses population-based optimization. Methods such as PromptBreeder [37] and EvoPrompt [38] are inspired by evolutionary algorithms. Instead of improving only one prompt at a time, they maintain a population of candidate prompts. New prompts are created by modifying and combining existing ones, and the best candidates are selected according

---

<!-- chunk:26-30 source:sheet_1_14_05_Галин__p026-030.md -->

to validation performance. This helps preserve diversity among prompt candidates and reduces the risk of getting stuck with a weak local solution. It also allows the search process to explore more distant parts of the prompt space. However, this advantage usually comes with a higher computational cost, because many prompt candidates need to be evaluated.

PromptWizard [39] combines several types of prompt optimization in one framework. It improves the instruction, selects few-shot examples, and refines the overall prompt structure. This is useful because different parts of a prompt can interact with each other. For example, a better instruction may work even better when it is paired with more suitable examples. By optimizing several components together, PromptWizard can find improvements that may be missed when only one part of the prompt is changed.

Mixture-of-Prompts (MoP) [40] follows another idea. Instead of trying to find a single prompt that works well for all inputs, it creates several expert prompts. A routing mechanism then selects the most suitable prompt for each input. This approach is based on the idea that different inputs may require different instructions. Therefore, using several specialized prompts can be more effective than relying on one universal prompt.

## 1.3.3 Strategic Search and Replanning Methods

A third group of methods focuses mainly on how the search process is organized. These methods are not limited to deciding how a prompt should be updated. They also define how different prompt candidates should be explored, compared, and selected. For this reason, they use ideas from planning, search algorithms, and game theory to make prompt optimization more systematic.

APE (Automatic Prompt Engineer) [41] is one of the simplest examples of this group. It follows a generate-evaluate-select procedure. First, the method generates many possible prompts. Then, each prompt is evaluated on a validation set, and the best-performing prompt is selected. Although this approach is simple, it can work well when the generated prompts are diverse and of high quality. However, its main limitation is that it depends strongly on the initial generation step. If the first set of prompts does not include strong candidates, evaluation alone cannot find a good solution. For this reason, later methods often combine initial prompt generation with further iterative improvement.

PromptAgent [42] makes the search process more structured by treating prompt optimization as a planning problem. It uses Monte Carlo Tree Search (MCTS) to explore different possible edits to the prompt. This allows the method to balance exploration and exploitation: it can try new directions while also continuing to improve promising prompt versions. By viewing prompt optimization as a sequence of decisions, PromptAgent can consider not only the immediate effect of a prompt edit, but also its possible long-term impact. This helps the method move away from weak directions more effectively than greedy approaches, which usually focus only on the next local improvement.

AMPO (Automatic Multi-branched Prompt Optimization) [43] extends the search space by looking for prompts with an internal branching structure. Instead of using one general instruction for all inputs, the method creates prompts that can route different inputs to different branches. Each branch can then be adapted to a specific type of input. This is useful because different examples may require different prompt formulations. As a result, AMPO can handle a wider range of cases than methods based on a single fixed prompt. At the same time, this flexibility makes both the optimization process and the final prompt more complex.

Another direction is represented by adv-ICL (Adversarial In-Context Learning) [30], which adds an adversarial objective to prompt optimization. Instead of focusing only on average validation performance, the method also considers difficult or worst-case inputs. The goal is to find prompts that remain reliable even under challenging conditions. This can improve robustness and help prompts generalize better to inputs that differ from the training data. However, there is also a possible trade-off: focusing too much on difficult cases may reduce performance on more typical examples.

Some related methods do not optimize only the prompt itself, but instead guide the whole reasoning process of the language model. For example, Self-Ask [44] breaks complex questions into smaller subquestions. ReAct [45] combines reasoning steps with external actions, while Self-Refine [13] improves outputs through repeated self-critique. These methods are not the same as static prompt optimization, because they control the model's behavior during generation rather than simply changing the prompt beforehand. However, they share the same general goal: improving language model performance through structured high-level guidance. Therefore, their ideas can also be useful for designing automatic prompt optimization systems.

## 1.4 Conclusion on Related Work

This chapter reviewed the main approaches to automatic prompt engineering and showed how the field has evolved from simple prompt selection to more structured optimization methods. Existing methods differ in what they optimize, which feedback signals they use, and how they organize the search process. Early approaches such as OPRO [11] rely mainly on scalar scores, while later methods introduce richer feedback, including error examples, textual gradients, critiques, suggestions, and contrastive signal.

The survey shows that the quality of the feedback signal plays a central role in prompt optimization. Simple score-based feedback can improve prompts, but it does not explain why a prompt fails or how it should be changed. More advanced methods, such as PE2 [26], ProTeGi/APO [12], and CriSPO [29], make optimization more targeted by using diagnostic information about errors and possible improvements.

Several practical factors also influence the stability of prompt optimization. The initial prompt, the selection of training examples, the use of difficult or failed cases, and backtracking across previous prompts can all affect the final result. These details are especially important because prompt optimization may suffer from regressions, prompt drifting, and sensitivity to model or task changes. The main research gap identified in this chapter is the lack of explicit mechanisms for stable multi-metric prompt optimization. Existing methods may improve one metric while degrading another, and they often rely on the optimizer to resolve such trade-offs implicitly. This motivates the development of new optimized method, which combines suffixrestricted search, simultaneous multi-metric evaluation, rank-based selection, and explicit conflict analysis. Overall, automatic prompt engineering is moving toward methods that not only improve task performance, but also provide better control over stability, interpretability, transferability, and computational cost.

## 2 MULTI-OBJECTIVE RECEPTIVE AUTOMATIC SUFFIX TUNING

## 2.1 Problem Statement

Automatic prompt engineering can be viewed as a search process over possible prompt formulations. Existing methods differ in how they update prompts, what feedback they use, and how they decide which prompt candidates should be kept. In this thesis, the main focus is on a specific challenge within this broader problem: prompt optimization under several evaluation metrics at the same time. This challenge is especially important for generative tasks, such as summarization or open-ended question answering. In these tasks, it is difficult to evaluate quality with only one metric. For example, a summary may receive a high lexical score because it uses many words from the reference summary. However, this does not guarantee that the summary is factually correct. At the same time, a factually correct summary may use different wording and therefore receive a lower lexical score. Because of this, prompt optimization should not only improve one metric. It should also account for trade-offs between different metrics.

The proposed approach is mainly motivated by two baseline methods: OPRO [11] and CriSPO/CriSPO-AST [29]. OPRO shows that a language model can be used as a black-box optimizer for prompts, while CriSPO extends this idea with critique and suggestion feedback. CriSPO-AST is especially relevant because it introduces suffix-based prompt optimization, where a strong base prompt remains fixed and only a short suffix is optimized.

These methods provide the foundation for the proposed approach, but they also reveal an important limitation: existing optimization procedures do not explicitly handle conflicts between several quality metrics. As a result, improving one metric may reduce the performance of another, which can make the optimization process unstable and the final prompt less balanced.

---

<!-- chunk:31-35 source:sheet_1_14_05_Галин__p031-035.md -->

### 2.2 Baseline Methods

### 2.2.1 OPRO: Optimization by Prompting

OPRO [11] is one of the first methods that treats a language model as a prompt optimizer. Its main idea is simple: instead of manually designing a prompt, another language model is asked to generate better prompt candidates. The optimizer receives a description of the task, previous prompts, and their scores. Based on this information, it proposes a new prompt that is expected to perform better. The optimization process is iterative. First, an initial prompt is evaluated on a validation set. Then this prompt and its score are added to the optimization history. At the next step, the optimizer model receives this history and generates new candidate prompts. These candidates are evaluated, the best results are added back to the history, and the process continues until the optimization budget is used or the performance stops improving. The main mechanism can be written as:

$$p_{t+1} \sim M_{\text{opt}}(\mathcal{H}_t),$$
 (2.1)

where opt is the optimizer model, +1 is the new prompt, and ℋ is the history of previous prompts and scores. In practice, the meta-prompt usually contains a task description, several examples of the target task, a list of previously evaluated prompts with their scores, and an instruction to generate a better prompt. The history is often sorted by score, so that the model can more easily see which prompts worked better.

The main advantage of OPRO is its simplicity. It does not require fine-tuning, gradients, or access to the internal parameters of the target model. The method only needs the ability to generate prompts and evaluate them. This makes OPRO easy to apply to different tasks. Another important advantage is its generality: since the feedback is represented as a scalar score, the method can be used with almost any evaluation metric. OPRO also demonstrates an important idea for automatic prompt optimization: language models can reason about prompts at a meta-level and use previous examples of better and worse prompts to generate improved instructions.

However, this simplicity also creates several limitations. The scalar score is a weak feedback signal because it shows whether a prompt performed well or poorly, but does not explain why. As a result, the optimizer has to infer possible improvements only from the history of prompts and scores. This can make the search inefficient, especially for complex tasks. Another limitation is that OPRO often explores a narrow search space. Without explicit guidance, the model may generate small variations of previous prompts instead of trying substantially different prompt structures. In addition, OPRO is mainly designed for single-metric optimization. It optimizes one scalar value and does not directly handle cases where several quality metrics must be considered at the same time. If only one metric is optimized, the prompt may improve on that metric while becoming worse on other aspects of quality. Finally, because the feedback is not very informative, OPRO may require many iterations and can be sensitive to noisy score differences.

For this thesis, OPRO is important because it introduces the general idea of using a language model as a black-box optimizer. At the same time, its limitations show that minimal score-based feedback is not enough for stable multi-metric prompt optimization.

## 2.2.2 CriSPO: Critique-Suggestion Prompt Optimization

CriSPO [29] develops the idea of prompt optimization further by adding structured textual feedback. Unlike OPRO, which gives the optimizer only a score, CriSPO asks the language model to analyze low-quality outputs and explain what went wrong. These explanations are then used to generate suggestions for improving the prompt. The optimization loop in CriSPO consists of several connected steps. First, the current prompt is applied to a batch of training examples. Then the method identifies examples where the model outputs have low quality. For these failure cases, the language model generates critiques that describe the problems in the outputs. After that, the critiques are transformed into suggestions that explain how the prompt should be changed. Finally, the optimizer uses the previous prompt, its score, the critiques, and the suggestions to produce a new prompt candidate.

This makes CriSPO more informative than OPRO. The optimizer receives not only the result of evaluation, but also an explanation of possible errors. This is especially useful for generative tasks, where output quality is difficult to describe with a single number. For example, in summarization, an output may be incomplete, too long, factually incorrect, or poorly structured. Critiques can mention these different problems and help the optimizer understand what should be improved. Suggestions make this feedback more actionable because they provide possible directions for prompt modification.

At the implementation level, CriSPO is more complex than OPRO because it requires additional model calls. It needs to generate outputs, select failure cases, produce critiques, produce suggestions, and then rewrite the prompt. This increases computational cost, but it also gives the optimizer richer information. The choice of failure examples is also important. If the method focuses only on the lowest-scoring outputs, it can identify serious problems, but it may also become too focused on rare difficult cases. Therefore, the improved prompt must be evaluated on a separate validation set to make sure that the overall performance improves.

Despite its advantages, CriSPO still has several limitations. First, even though critiques can describe multiple aspects of quality, the final selection of prompts is often still based on one main metric. This means that multiaspect feedback does not automatically become multi-objective optimization. Second, CriSPO rewrites the full prompt. This gives the method flexibility, but it also increases the risk of unstable updates. A new prompt may fix one problem but remove useful parts of the previous prompt. Since language models are sensitive to prompt wording, even small changes can strongly affect the output. Third, the textual feedback itself can be noisy. Critiques and suggestions are generated by a language model, so they can be incomplete, irrelevant, or misleading. Finally, CriSPO does not explicitly handle conflicts between metrics. For example, one suggestion may encourage the prompt to produce shorter outputs, while another may encourage it to include more details. The optimizer has to resolve such conflicts implicitly, without a separate mechanism for identifying or balancing them.

Thus, CriSPO improves over OPRO by providing richer and more diagnostic feedback. However, it still does not fully solve the problem of stable multi-metric prompt optimization.

## 2.2.3 CriSPO-AST: Automatic Suffix Tuning

CriSPO-AST [29] extends CriSPO with Automatic Suffix Tuning. The main difference is that the method does not rewrite the entire prompt. Instead, it keeps a strong base prompt fixed and optimizes only a short suffix appended to it:

$$p = p_{\text{base}} \oplus \sigma,$$
 (2.2)

where base is the fixed base prompt and is the tunable suffix. This design is important because it reduces the risk of destroying useful parts of the prompt. The base prompt contains the main task description and constraints, while the suffix is used to make smaller refinements.

The main advantage of CriSPO-AST is improved stability. Since the base prompt is not changed, the method is less likely to produce catastrophic regressions than full-prompt rewriting methods. This is especially useful when the base prompt is already strong. Another advantage is the smaller search space. Optimizing a short suffix is easier and more controlled than rewriting the full instruction. The method also preserves the semantic content of the original prompt, because the main meaning of the instruction remains stable during optimization.

In practice, CriSPO-AST usually starts from a good base prompt, which may be produced by CriSPO or by manual prompt engineering. The method then generates candidate suffixes, appends them to the base prompt, evaluates the resulting prompts, and selects the best candidates for further optimization. This means that the quality of the base prompt is very important. If the base prompt is weak or incorrect, a short suffix may not be enough to fix the problem. For this reason, CriSPO-AST is better understood as a refinement method rather than a method for discovering a prompt from scratch.

Although CriSPO-AST improves stability, it still has important limitations. The most relevant limitation for this thesis is its handling of multiple metrics. In many cases, metrics are optimized sequentially: the method may first improve one metric and then move to another. This can create instability because improving the second metric may reduce the gains achieved on the first one. Like CriSPO, CriSPO-AST also lacks an explicit mechanism for detecting and resolving conflicts between metrics. If two metrics prefer different types of outputs, the method has to handle this conflict through ordinary prompt updates. As a result, the suffix can become biased toward the metric that was optimized most recently, and the final prompt may not be balanced across all metrics.

For this thesis, CriSPO-AST is the closest baseline. The proposed method keeps its useful idea of suffix-based search, but changes the way multimetric optimization is handled. Instead of optimizing metrics sequentially and resolving conflicts implicitly, the proposed method evaluates metrics simultaneously and introduces explicit conflict analysis.

# 2.3 From Baselines to the Multi-Metric Optimization Problem

The analysis of OPRO, CriSPO, and CriSPO-AST shows a clear development in automatic prompt optimization. OPRO starts from a simple idea: the optimizer receives previous prompts and their scalar scores, and then generates a new prompt that is expected to perform better. CriSPO makes this process more informative by adding textual critiques and suggestions. Instead of relying only on scores, the optimizer receives explanations of what went wrong and how the prompt could be improved. CriSPO-AST further develops this direction by restricting the search space: rather than rewriting the whole prompt, it keeps a strong base prompt fixed and optimizes only a short suffix. This progression shows two important tendencies in prompt optimization. First, richer feedback usually makes the optimization process more targeted. A scalar score can show that one prompt is better than another, but it does not explain why. Textual critiques, suggestions, hints, or textual gradients provide more useful information because they help the

---

<!-- chunk:36-40 source:sheet_1_14_05_Галин__p036-040.md -->

optimizer understand what should be changed. Second, the structure of the search space also matters. Full-prompt rewriting gives the optimizer more freedom, but it can also make the process unstable, because useful parts of the prompt may be accidentally removed. Suffix tuning is more controlled because the main instruction remains fixed and only a short additional part is changed.

However, these improvements do not fully solve the problem considered in this thesis. Even if the optimizer receives richer feedback and works in a more stable suffix space, it still needs to handle situations where several evaluation metrics matter at the same time. This is especially difficult when the metrics are in conflict. For example, one metric may reward concise answers, while another may reward completeness. Similarly, in summarization, a metric such as ROUGE [16] may reward lexical overlap with the reference summary, while a factual consistency metric may reward faithfulness to the source document. Improving one of these metrics does not always improve the other. This creates the main research gap addressed in this thesis: existing automatic prompt optimization methods do not provide an explicit and structured mechanism for handling conflicts between multiple quality metrics. OPRO does not address this problem because it relies on a single scalar score. CriSPO gives richer feedback, but it does not explicitly analyze conflicts between metrics. CriSPO-AST improves stability through suffix tuning, but it can still handle metrics sequentially, which may cause the suffix to drift toward the most recently optimized metric. Therefore, there is a need for a method that combines the stability of suffix-based search with simultaneous multi-metric optimization and explicit conflict analysis.

Traditional prompt optimization is usually formulated as a singlemetric problem. Given a model , a dataset , and an evaluation metric , the goal is to find a prompt that maximizes the expected score:

$$p^* = \max_{p \in \mathcal{P}} \mathbb{E}_{(x,y) \sim \mathcal{D}} \left[ J(M(p \oplus x), y) \right]. \tag{2.3}$$

This formulation is simple and useful, but it is not sufficient for many real generative tasks. In summarization, for example, quality may depend on lexical similarity, factual consistency, conciseness, and readability. In question answering, it may depend on token-level overlap as well as semantic correctness. These aspects cannot always be reduced to one metric without losing important information.

For this reason, it is more realistic to evaluate a prompt with a vector of metrics:

$$\mathbf{J} = (J_1, J_2, \dots, J_k), \tag{2.4}$$

where each metric captures a different aspect of quality. In this case, the prompt receives a vector of scores rather than a single score:

$$\mathbf{s}(p) = \mathbb{E}_{(x,y)\sim\mathcal{D}} \left[ \mathbf{J}(M(p \oplus x), y) \right]. \tag{2.5}$$

The main difficulty is that these metrics may not move in the same direction. A prompt that improves one metric can reduce another. For example, a prompt that encourages the model to copy more phrases from the input may improve ROUGE, but this does not necessarily improve factual consistency. A prompt that encourages very short answers may improve conciseness, but it can reduce completeness. Therefore, the goal of multimetric prompt optimization is not simply to maximize one number. The goal is to find a prompt that gives a reasonable balance across all selected metrics.

In this thesis, the problem is considered in the suffix-based setting. A strong base prompt base is fixed, and the method searches only for a suffix :

$$p = p_{\text{base}} \oplus \sigma.$$
 (2.6)

The optimization problem can then be written as:

$$\sigma^* = \max_{\sigma \in \Sigma} \mathcal{R} \left( \mathbf{s}(p_{\text{base}} \oplus \sigma) \right), \tag{2.7}$$

where Σ is the suffix search space and ℛ is a ranking function that compares candidates across all metrics. This formulation follows the idea of CriSPO-AST by keeping the base prompt fixed, but it changes the way candidates are selected. Instead of optimizing metrics one after another, all metrics are considered at the same time.

To compare candidates across different metrics, this thesis uses rankbased aggregation. Each candidate is ranked separately for each metric, and then the average rank is used for selection:

$$\mathcal{R}(\mathbf{s}) = -\frac{1}{k} \sum_{j=1}^{k} \operatorname{rank}_{j}(p). \tag{2.8}$$

This is useful because different metrics may have different scales. For example, one metric may range from 0 to 1, while another may be given as a percentage. With a weighted average, these scores would need to be normalized or manually weighted. Rank-based aggregation avoids this problem by comparing candidates by their rank on each metric. This makes it easier to select a candidate that performs well overall, instead of choosing one that is very strong on only one metric. This also shows why prompt optimization can be unstable. A common problem is prompt drifting, where the prompt slowly moves away from a good general solution. In a multimetric setting, this can happen when the prompt becomes too focused on one metric. For example, repeated feedback about factual errors may lead the optimizer to add too many factuality-related instructions. This can improve factual consistency, but it may also make the output longer or reduce lexical similarity.

Another problem is metric overfitting. A prompt may learn to maximize a metric without truly improving output quality. For example, it may encourage the model to copy more phrases from the source text in order to increase ROUGE. However, a higher ROUGE score does not always mean that the summary is better or more faithful. Considering several metrics at the same time can reduce this risk, because the prompt cannot focus only on one narrow signal.

Catastrophic regressions are also an important source of instability. A prompt update can sometimes cause a large drop in performance, especially when the entire prompt is rewritten. Even small changes in wording can strongly affect the behavior of a language model. This is one reason why suffix tuning is useful: the base prompt remains fixed, so the optimizer is less likely to destroy the main task instruction.

Evaluation noise can also make optimization unstable. Language model outputs may vary, and small score differences do not always reflect real improvements. This is especially problematic for methods such as OPRO, where the optimizer relies heavily on score histories. If noisy differences are treated as meaningful, the search may move in the wrong direction.

The most important instability source for this thesis is implicit conflict resolution. When two metrics prefer different outputs, the optimizer has to balance them. In OPRO, this conflict is hidden inside a single score. In CriSPO and CriSPO-AST, the conflict may appear in textual feedback, but it is not handled by a dedicated mechanism. As a result, the final prompt may reflect arbitrary biases. For example, it may favor the metric that appears later in the optimization process or the metric that is described more strongly in the feedback.

These observations motivate the proposed method MoRe-AST. The method keeps the stability advantage of suffix-based search, but evaluates candidates on all metrics simultaneously and introduces explicit conflict analysis. In this way, the optimization process is designed not only to improve prompt quality, but also to make metric trade-offs visible and easier to handle.

## 2.4 Research Hypotheses

The proposed method is based three main research hypotheses. First, many failures in automatic prompt optimization may come from unresolved conflicts between quality metrics, rather than only from weak initial prompts or inefficient search. This means that instability in methods such as CriSPO-AST can appear when the optimizer tries to improve objectives that are not fully aligned with each other. If several metrics prefer different types of outputs, then the optimizer needs a way to identify these conflicts and decide how to balance them.

Second, simultaneous multi-metric optimization is expected to be more stable than sequential optimization. In a sequential setting, the final result can depend strongly on the order in which metrics are optimized. For example, if ROUGE is optimized first and factual consistency is optimized later, the final suffix may be biased toward factual consistency. If the order is reversed, the final result may change. Simultaneous optimization reduces this problem because every candidate is evaluated on all metrics from the beginning. This does not remove trade-offs, but it makes them visible throughout the optimization process.

Third, explicit conflict analysis is expected to improve both the stability and interpretability of optimization. This idea motivates the Analyzer component in MoRe-AST. Unlike a general critique module, the Analyzer focuses on relationships between metrics. It examines candidate scores, detects cases where improvement on one metric is connected with degradation on another, and gives structured feedback about how the suffix should be adjusted. For example, it may identify that candidates with higher ROUGE tend to have lower factual consistency and suggest a more balanced direction for the next update.

Together, these hypotheses motivate the main design of MoRe-AST: suffix-based search, simultaneous evaluation of all metrics, and explicit analysis of metric conflicts. The goal is to make prompt optimization more stable, more balanced, and easier to interpret.

## 2.5 Design Rationale and Scope

The proposed method MoRe-AST is designed as a response to the limitations of OPRO, CriSPO, and CriSPO-AST. It keeps the useful ideas from these methods, but changes the way multi-metric optimization is handled. In particular, it combines suffix-restricted search, simultaneous multi-metric evaluation, rank-based candidate selection, and explicit conflict analysis.

The first design choice is suffix-restricted search. Instead of rewriting the whole prompt, MoRe-AST starts with a strong base prompt and keeps it fixed. Only a short suffix is optimized. This choice is motivated by CriSPO-AST, where suffix tuning is used to make the search more stable. Full-prompt rewriting gives the optimizer more freedom, but it is also risky because a new prompt can accidentally remove important instructions. Suffix tuning

---

<!-- chunk:41-45 source:sheet_1_14_05_Галин__p041-045.md -->

reduces this risk because the main task description remains unchanged. For this reason, MoRe-AST is mainly designed for prompt refinement, not for discovering a prompt from scratch. It assumes that a reasonably good base prompt is already available, and the goal is to improve it without changing its core meaning.

The second design choice is simultaneous multi-metric optimization. Instead of optimizing one metric first and another metric later, MoRe-AST evaluates every candidate suffix on all metrics at the same time. This directly addresses the limitation of sequential optimization. In a sequential setting, the final result may depend on the order of metrics: the suffix can become biased toward the metric that was optimized last. In contrast, simultaneous optimization makes all metric scores visible from the beginning. This does not mean that all metrics will always improve together, because in many cases this is impossible. However, it helps prevent one metric from dominating the whole process and makes trade-offs easier to observe. To select candidates across several metrics, MoRe-AST uses rank-based aggregation instead of a weighted average of metric scores. A weighted average would require manually chosen weights and additional normalization, because different metrics can have different scales. Rank-based aggregation avoids this problem by comparing candidates according to their position on each metric. For example, a suffix that performs reasonably well on all metrics may be better than a suffix that is the best on one metric but weak on the others. This fits the goal of balanced optimization, where the final prompt should not be optimized for only one quality dimension.

The fourth design choice is explicit conflict analysis through the Analyzer component. The Analyzer examines the scores of candidate suffixes and identifies possible conflicts between metrics. It does not simply critique individual outputs. Instead, it focuses on relationships between metrics: which metrics improve together, which metrics move in opposite directions, and which candidate gives the most balanced trade-off. Based on this analysis, it produces structured feedback for the optimizer. This extends the critiquesuggestion idea from CriSPO, but makes it more specific to multi-metric optimization. The method does not only observe that a score changed; it also tries to understand how this change affects the other metrics.

MoRe-AST should have several advantages over the baseline methods. First, it should produce more balanced prompts, because all metrics are considered together during candidate selection. Second, it should be more stable than full-prompt rewriting methods, because the base prompt remains fixed. Third, it should be more stable than sequential multimetric optimization, because the method avoids optimizing metrics one after another. Finally, the optimization process should be more interpretable, since the Analyzer makes metric conflicts visible and explains what trade-offs the method is trying to handle.

At the same time, MoRe-AST is not intended to solve every prompt optimization problem. Its effectiveness depends on the quality of the base prompt. If the base prompt is very weak or contains a wrong task formulation, a short suffix may not be enough to fix it. The method also depends on the selected metrics. Multi-metric optimization is useful only when the metrics capture meaningful and distinct aspects of quality. If the metrics are poorly chosen or almost identical, conflict analysis will be less useful. Another important limitation is computational cost. Evaluating each candidate on several metrics is more expensive than using a single metric. In addition, the Analyzer adds an extra model call. Therefore, MoRe-AST is most suitable for settings where better stability, more balanced performance, and interpretability are worth the additional cost. Finally, like other autoprompting methods, MoRe-AST depends on the capabilities of the underlying language model. If the optimizer model cannot understand the task, interpret feedback, or generate useful suffixes, the method will be less effective.

Overall, the design of MoRe-AST follows directly from the limitations identified in the baseline methods. OPRO shows the value of using a language model as an optimizer, CriSPO shows the value of textual feedback, and CriSPO-AST shows the value of suffix-based search. MoRe-AST combines these ideas with simultaneous multi-metric optimization and explicit conflict analysis in order to make prompt optimization more stable, more balanced, and more transparent.

## 3 FRAMEWORK IMPLEMENTATION

## 3.1 Proposed Method

The goal of MoRe-AST is to optimize prompts in a setting where output quality is measured by several metrics at the same time. The method is designed for cases where a reasonably strong base prompt is already available, but its performance can still be improved. Instead of rewriting the whole prompt, MoRe-AST keeps the base prompt fixed and searches only for a short auxiliary suffix. This makes the optimization process more stable, because the main task instruction is preserved throughout the search.

Formally, let task denote the target language model that performs the downstream task, such as summarization or question answering. Let the dataset be denoted as

$$\mathcal{D} = \{(x_i, y_i)\}_{i=1}^n, \tag{3.1}$$

where is the input and is the reference output. The dataset is divided into training, development, and evaluation subsets. The training set is used during optimization, the development set is used for selecting the best candidate suffixes, and the evaluation set is kept for the final comparison.

The quality of a prompt is measured by a vector of metrics

$$\mathbf{J} = (J_1, J_2, \dots, J_k), \tag{3.2}$$

where each metric captures a different aspect of output quality. For example, in summarization, one metric may measure lexical overlap, while another may measure factual consistency. Because these metrics can reflect different and sometimes conflicting goals, the method does not optimize a single score directly. Instead, it evaluates each candidate prompt across all metrics.

The base prompt is denoted as base. It represents a known-good starting point, for example a prompt produced by CriSPO [29] or by manual prompt engineering. The method searches over a space of short textual suffixes Σ. For any suffix ∈ Σ, the full prompt is constructed as

$$p = p_{\text{base}} \oplus \sigma,$$
 (3.3)

where ⊕ denotes string concatenation. The main optimization problem is therefore to find a suffix \* that gives a good trade-off across all selected metrics:

$$\sigma^* = \max_{\sigma \in \Sigma} \mathcal{R} \left( \mathbf{s}(p_{\text{base}} \oplus \sigma) \right). \tag{3.4}$$

Here, s() is the vector of metric scores obtained by applying prompt to the dataset:

$$\mathbf{s}(p; \mathcal{D}') = \left(\frac{1}{|\mathcal{D}'|} \sum_{(x,y) \in \mathcal{D}'} J_j(M_{\text{task}}(p \oplus x), y)\right)_{j=1}^k.$$
(3.5)

The function ℛ is used to compare candidates across several metrics. Instead of using a weighted average of raw scores, MoRe-AST uses rank-based aggregation:

$$\mathcal{R}(\mathbf{s}) = -\frac{1}{k} \sum_{j=1}^{k} \operatorname{rank}_{j}(p). \tag{3.6}$$

Here, rank () is the rank of prompt on metric among all candidates. The negative sign is used because lower ranks are better, but the optimization objective is written as maximization.

This formulation reflects the main design of MoRe-AST. First, the search is restricted to suffixes, which helps preserve the base prompt and reduces the risk of catastrophic prompt changes. Second, all metrics are evaluated simultaneously, so the method does not optimize one metric first and another later. Third, rank-based selection avoids the need to manually choose metric weights or normalize scores with different scales.

## 3.2 Optimization Procedure

The optimization process is iterative. At each step, the method generates several candidate suffixes, evaluates them on all metrics, ranks them using rank aggregation, analyzes possible conflicts between metrics, and then uses this information to generate the next suffix. The same language model can be used in different roles: as the task model task when producing

---

<!-- chunk:46-50 source:sheet_1_14_05_Галин__p046-050.md -->

outputs for the downstream task, and as the optimizer model opt when generating suffixes, analyzing results, or proposing improvements.

The optimization history at step is denoted by ℋ . It stores the suffixes that have already been tested, their training and development scores, and the Analyzer reports:

$$\mathcal{H}_t = \left\{ \left( \sigma_\tau, \mathbf{s}_\tau^{\text{train}}, \mathbf{s}_\tau^{\text{dev}}, a_\tau \right) \right\}_{\tau=1}^t, \tag{3.7}$$

where is the structured analysis produced at iteration .

At the beginning of an iteration, the Candidate Generator proposes new suffix candidates. It receives the current suffix and the previous optimization history, and then generates several possible modifications:

$$\{\sigma_t^{(i)}\}_{i=1}^N \sim M_{\text{opt}}(P_{\text{gen}}; \sigma_{t-1}, \mathcal{H}_{t-1}).$$
 (3.8)

The generation prompt asks the model to consider previous scores, avoid repeating unsuccessful patterns, and propose diverse suffixes that may improve the overall balance of metrics.

Each candidate suffix is then appended to the fixed base prompt:

$$p_t^{(i)} = p_{\text{base}} \oplus \sigma_t^{(i)}. \tag{3.9}$$

The resulting prompt is evaluated on both the training and development sets:

$$\mathbf{s}_{\text{train}}^{(i)} = \mathbf{s}(p_t^{(i)}; \mathcal{D}_{\text{train}}), \tag{3.10}$$

$$\mathbf{s}_{\text{dev}}^{(i)} = \mathbf{s}(p_t^{(i)}; \mathcal{D}_{\text{dev}}). \tag{3.11}$$

The training scores and outputs are useful for analysis, while the development scores are used to select candidates. This separation helps reduce the risk of choosing a suffix only because it works well on examples used for feedback generation.

After evaluation, candidates are ranked separately for each metric. Then their average rank is computed. A suffix that performs well across all metrics is therefore preferred over a suffix that is very strong on only one metric but weak on the others. This is important because the goal of MoRe-AST is not to maximize one isolated metric, but to find a balanced solution.

The top-ranked candidates are then passed to the Analyzer. The Analyzer is the component that makes MoRe-AST different from methods that only use scores or ordinary critiques. Its role is not simply to say which candidate is better. Instead, it examines the metric profiles of the best candidates and identifies possible conflicts between metrics. For example, it may notice that suffixes with higher ROUGE tend to have lower factual consistency. It can then explain that the suffix may be encouraging the model to copy more text from the source, which improves lexical overlap but can create factual problems.

The Analyzer produces a report that explains the main conflicts between metrics and gives advice for the next update. For example, it may show that one suffix improves lexical overlap but weakens factual consistency. In this case, the Analyzer can suggest keeping the useful wording, but adding a constraint that helps prevent factual errors.

The final step of the iteration is performed by the Receptive Suffix Optimizer. The term "receptive"means that the optimizer does not work only from scores. It receives the Analyzer report and uses it as explicit guidance. The optimizer considers the current suffix, the previous history, and the Analyzer's suggestions, and then generates the next suffix:

$$\sigma_t \sim M_{\text{opt}}(P_{\text{opt}}; \sigma_{t-1}, \mathcal{H}_{t-1}, a_t).$$
 (3.12)

After the new suffix is generated, the history is updated:

$$\mathcal{H}_t \leftarrow \mathcal{H}_{t-1} \cup \{(\sigma_t, \mathbf{s}_t^{\text{train}}, \mathbf{s}_t^{\text{dev}}, a_t)\}.$$
 (3.13)

The process continues until the optimization budget is exhausted or convergence is detected. At the end, the best suffix is selected according to the rank-based aggregation score on the development set, and the final prompt is constructed as

$$p^* = p_{\text{base}} \oplus \sigma^*. \tag{3.14}$$

The overall optimization pipeline is shown in Figure 3.1. It summarizes the main steps of MoRe-AST: candidate generation, multimetric evaluation, rank-based selection, conflict analysis, and receptive suffix optimization.

## 3.3 Multi-Metric Ranking

The ranking procedure is important because it decides which suffix candidates should be treated as the most promising. Since MoRe-AST uses several metrics, it is not always convenient to combine their raw scores directly. Different metrics can have different scales: for example, one metric may range from 0 to 1, while another may be reported as a percentage. Because of this, a simple weighted average would require extra normalization and manually chosen weights.

To avoid this problem, MoRe-AST uses rank aggregation. Each candidate is ranked separately for each metric, and then these ranks are combined. This means that the method compares candidates by their relative position, not by the raw metric values. As a result, a candidate that performs well across all metrics can be preferred over a candidate that is very strong on only one metric but weak on others.

If several candidates receive the same score on one metric, they are assigned the average rank. For example, if two candidates are tied for second place, both receive rank 2.5. This makes the ranking fairer and prevents the final result from depending on an arbitrary order of tied candidates.

Other aggregation strategies are also possible, but they have drawbacks. A weighted average is simple, but it depends on score normalization and manually selected weights. Choosing candidates by their best metric may favor very specialized suffixes that perform well on only one dimension. Choosing candidates by their worst metric is more cautious, but it may reject useful candidates that make reasonable trade-offs. Mean rank aggregation is a middle ground: it prefers candidates that are consistently good across metrics, while still allowing some trade-offs.

This procedure is also close to the idea of Pareto preference. If one candidate is better than another on all metrics, it will also receive a better

Figure 3.1 — Overview of the MoRe-AST optimization pipeline.

aggregated rank. However, when several candidates are good in different ways, rank aggregation selects the one with the best overall ranking profile. This keeps the selection process simple and practical.

## 3.4 Implementation Details

The implementation of MoRe-AST is based on several meta-prompts, because different parts of the method have different roles. The first metaprompt is used by the Candidate Generator. It gives the model the task description, the current suffix, previous scores, and the optimization history. Based on this information, the model is asked to generate several different suffix candidates. The goal is not only to improve the current suffix, but also to keep some diversity in the search, so that the method does not repeat the same type of modification at every step. The second meta-prompt is used by the Analyzer. It receives the top candidates, their metric scores, and selected examples of model outputs. Its task is to look for possible conflicts between metrics. For example, it may identify that one candidate improves lexical overlap but reduces factual consistency. The Analyzer then explains this conflict and suggests how the next suffix could be changed to achieve a better balance. The third meta-prompt is used by the Optimizer. It receives the Analyzer report together with the optimization history. Unlike a simple prompt rewriting step, the Optimizer is expected to use this feedback directly. It should generate a new suffix that follows the useful suggestions from the Analyzer, while also preserving improvements that were already achieved in previous iterations. The full templates of these meta-prompts are provided in Appendix A.

The implementation also includes checkpointing after each iteration. A checkpoint stores the current iteration number, the optimization history, the best suffix found so far, and the random states needed for reproducibility. This is useful because prompt optimization can take many iterations. If the process is interrupted, it can be resumed from the latest checkpoint without losing previous results. In addition, the method saves detailed logs during optimization. These logs include all generated suffix candidates, their metric scores, Analyzer reports, Optimizer outputs, per-example predictions, and timing information. This makes the optimization process easier to inspect after the run. For example, the logs can show why a certain suffix was selected, which candidates were rejected, and whether the Analyzer correctly identified the main metric conflict. The implementation may also use early stopping. If the best development score does not improve for several iterations, the search can be stopped to avoid unnecessary computation. However, when comparing MoRe-AST with baseline methods, it is often better to use the same full optimization budget for all methods. This makes the comparison fairer, because every method receives the same number of opportunities to improve.

## 3.5 Discussion and Limitations

MoRe-AST can be understood as a continuation of OPRO, CriSPO, and CriSPO-AST. Each of these methods contributes an idea that is important for the proposed approach. OPRO shows that a language model can act as a black-box optimizer for prompts. However, it uses only scalar scores, so the optimizer receives little information about why a prompt works well or poorly. CriSPO improves this by adding critique and suggestion feedback, which makes the optimization process more informative. At the same time, CriSPO still rewrites the full prompt and does not explicitly resolve conflicts between metrics. CriSPO-AST reduces the risk of unstable

---

<!-- chunk:51-55 source:sheet_1_14_05_Галин__p051-055.md -->

updates by optimizing only a suffix, but it can still handle several metrics sequentially.

MoRe-AST keeps the main advantages of these methods while changing how multi-metric optimization is handled. Like CriSPO-AST, it restricts the search space to suffixes, which helps preserve the base prompt and makes the search more stable. Like CriSPO, it uses textual feedback, but this feedback is extended with explicit conflict analysis. The main difference is that MoRe-AST evaluates all metrics simultaneously and selects candidates using rank aggregation. This means that metric trade-offs are considered at every iteration, rather than being handled implicitly or only after one metric has already dominated the search.

This design is supported by several simple ideas. First, suffix-based search reduces the space that the optimizer needs to explore. If the suffix length is limited to tokens and the vocabulary size is , then the full suffix space is bounded by . In practice, the explored space is much smaller because the language model generates coherent text rather than arbitrary token sequences. This restriction makes the search more controlled and reduces the risk of large unexpected changes in model behavior.

Second, rank aggregation makes candidate selection less sensitive to metric scales. Since candidates are compared by their ranks rather than by raw scores, the method does not need manual normalization or metric weights. This is useful when different metrics have different numerical ranges or measure different aspects of quality. Rank aggregation also helps prefer candidates that perform consistently well across metrics, rather than candidates that are excellent on only one metric but weak on others.

Third, the Analyzer helps the optimizer focus on the most important conflicts in the current search state. Without the Analyzer, the optimizer has to interpret scores, examples, and previous suffixes on its own. With the Analyzer, the most relevant trade-offs are summarized explicitly. This makes the optimization process more interpretable and helps guide suffix updates in a more targeted way.

At the same time, MoRe-AST has several limitations. The method assumes that a reasonably strong base prompt is available. If the base prompt is very weak or contains an incorrect task formulation, a short suffix may not be enough to fix it. In such cases, a preliminary prompt optimization method, such as CriSPO, may be needed before applying MoRe-AST. The method also depends on the selected metrics. Rank aggregation treats all metrics as separate quality dimensions. If some metrics are highly correlated, the same quality aspect may influence the ranking more than intended. Therefore, the chosen metrics should ideally measure different and meaningful aspects of output quality.

Another limitation is the Analyzer itself. The Analyzer is useful only if the language model can correctly interpret metric conflicts. If it produces misleading explanations, the optimizer may follow the wrong direction. The implementation can include safeguards, such as falling back to the best-ranked candidate when the Analyzer output is malformed, but these safeguards cannot guarantee that the analysis is always correct. Finally, MoRe-AST is more expensive than simpler methods. Each candidate must be evaluated on several metrics, and the Analyzer adds an additional model call. For this reason, the method is most suitable for settings where stability, balanced performance, and interpretability are more important than minimizing computational cost. Like other autoprompting methods, it also depends on the capability of the language model used for optimization. If the model cannot generate useful suffixes, understand the Analyzer report, or reason about metric trade-offs, the quality of optimization will decrease.

## 3.6 Summary of the Proposed Method

MoRe-AST addresses multi-metric prompt optimization by combining several design choices into one optimization procedure. The method keeps a strong base prompt fixed and searches only for a short suffix. This helps preserve the main task instruction and reduces the risk of unstable prompt changes. Each candidate suffix is evaluated on all metrics at the same time, so the method does not improve one metric first and another later. Candidate selection is based on rank aggregation, which helps choose suffixes that perform well across metrics rather than only on one of them. In addition, the Analyzer makes metric conflicts explicit and gives the optimizer feedback about how the next suffix should be adjusted.

The method builds on the main strengths of previous approaches. From OPRO, it keeps the idea that a language model can be used as a prompt optimizer. From CriSPO, it adopts the use of textual feedback to make optimization more informative. From CriSPO-AST, it takes the idea of suffix-based search, which makes optimization more stable. MoRe-AST extends these ideas by adding simultaneous multi-metric evaluation and explicit conflict analysis. As a result, the method is designed to produce prompts that are more stable, more balanced across metrics, and easier to interpret.

## 4 EXPERIMENTAL STUDY

## 4.1 Experimental Setup

The experimental setup is designed to evaluate MoRe-AST from several perspectives: final prompt quality, convergence speed, optimization stability, ability to handle trade-offs between metrics, and computational cost. The main goal is to understand whether MoRe-AST can produce better prompts than the baseline methods, reach strong solutions in fewer iterations, avoid unstable optimization behavior, and balance several evaluation metrics more effectively than sequential multi-metric approaches.

The evaluation is conducted on two benchmark tasks: abstractive summarization and extractive question answering. These tasks were selected because they represent different types of natural language generation problems and require evaluation along more than one quality dimension. In summarization, lexical similarity and factual consistency may conflict with each other. In question answering, the predicted answer must match the expected format while also remaining faithful to the source passage.

For abstractive summarization, the CNN/DailyMail dataset is used. It consists of news articles paired with multi-sentence reference summaries originally written as story highlights. The task is to generate a concise summary that captures the main information from the source article. CNN/DailyMail is useful for evaluating multi-metric prompt optimization because summarization quality cannot be measured by lexical overlap alone. A generated summary may receive a high ROUGE score while still containing information that is not supported by the source article. For this reason, CNN/DailyMail outputs are evaluated using both ROUGE-1 and AlignScore. ROUGE-1 measures word-level overlap with the reference summary, while AlignScore measures factual consistency with the source article.

The dataset is divided into a small training set, a small development set, and a larger held-out evaluation set. For CNN/DailyMail, the training set contains 100 examples, the development set contains 100 examples, and the evaluation set contains 500 examples. The small training and development sets reflect the low-data setting typical for autoprompting, where prompts are optimized with limited labeled data. The larger evaluation set is used only for final assessment and provides a more reliable estimate of generalization.

For extractive question answering, SQuAD is used. Each example contains a passage, a question, and an answer span extracted from the passage. The task is to identify the exact span of text that answers the question. Compared to summarization, SQuAD is more constrained because the answer must come directly from the given context. The training set contains 50 examples, the development set contains 50 examples, and the evaluation set contains 500 examples. The smaller optimization splits are suitable for this task because the inputs and outputs are shorter and more focused than in summarization.

SQuAD is traditionally evaluated with token-level F1, which measures overlap between the predicted answer and the ground-truth answer after normalization. In addition to F1, AlignScore is used to evaluate whether the predicted answer is semantically consistent with the passage. Even in extractive question answering, the selected span may include unnecessary context, omit important words, or change the meaning of the answer. Using both F1 and AlignScore makes it possible to evaluate both surface-level answer matching and factual consistency.

All experiments use GLM-5 with 754 billion parameters as both the task model task and the meta-level optimizer or analyzer opt. This follows common autoprompting practice, where the same large language model is used both to solve the target task and to generate prompt improvements. Using one model for all components also makes the comparison cleaner, because performance differences are caused by the optimization methods rather than by differences between models.

GLM-5 was selected because it is a high-capacity language model with strong instruction-following and reasoning abilities. The model is accessed through API-based inference and supports a context length of 128K tokens. For task execution, generation is deterministic: the temperature is set to 0.0. For meta-level operations, such as candidate generation, analysis, and optimization, the temperature is set to 0.7 to encourage more diverse candidate suffixes. The maximum output length for these calls is 512 tokens.

---

<!-- chunk:56-60 source:sheet_1_14_05_Галин__p056-060.md -->

MoRe-AST is compared against two main baselines: CriSPO and CriSPO-AST. CriSPO is a strong autoprompting baseline based on a critiquesuggestion feedback loop. At each iteration, the model evaluates the outputs produced by the current prompt, identifies problems, suggests improvements, and rewrites the prompt. CriSPO optimizes the full prompt and uses a single primary metric: ROUGE-1 for CNN/DailyMail and F1 for SQuAD. It is run for 100 iterations and generates one candidate prompt per iteration.

CriSPO-AST extends CriSPO with Automatic Suffix Tuning. Instead of rewriting the whole prompt, it freezes the best prompt found by CriSPO and optimizes only a short suffix added to the base prompt. This reduces the search space and allows multiple metrics to be included in the feedback. However, CriSPO-AST handles metrics sequentially rather than through explicit simultaneous conflict analysis. For this reason, it is the most direct baseline for MoRe-AST, since both methods use suffix tuning but differ in how they handle multiple objectives.

OPRO is included only as a reference from prior literature and is not reimplemented. Published results show that CriSPO performs better than OPRO on relevant benchmarks. For example, on CNN/DailyMail with Claude Instant, OPRO achieves 39.5 ROUGE-1, while CriSPO achieves 40.1 ROUGE-1 and CriSPO with three-shot prompting reaches 42.1 ROUGE-1. These results justify using CriSPO as the main single-metric baseline.

For CNN/DailyMail, the evaluation metrics are ROUGE-1 and AlignScore. ROUGE-1 measures unigram overlap between the generated summary and the reference summary. It captures lexical similarity and is commonly used in summarization evaluation. AlignScore measures whether the claims in the generated summary are supported by the source article. For SQuAD, the evaluation metrics are token-level F1 and AlignScore. F1 measures overlap between the predicted answer and the ground-truth answer, while AlignScore measures semantic consistency with the source passage.

For MoRe-AST, candidate selection is based on rank aggregation across both metrics. For CNN/DailyMail, the two metrics are ROUGE-1 and AlignScore. For SQuAD, the two metrics are F1 and AlignScore. The rank aggregation score is defined as:

$$\mathcal{R}(p) = -\frac{1}{2} \left( \operatorname{rank}_{\text{primary}}(p) + \operatorname{rank}_{\text{AlignScore}}(p) \right). \tag{4.1}$$

This rule favors prompts that perform well across both metrics. It avoids selecting prompts that improve one metric while strongly damaging the other. CriSPO selects candidates only by the primary metric. CriSPO-AST uses multiple metrics, but handles them sequentially or treats one of them as secondary.

All methods are given the same optimization budget of 100 iterations. CriSPO and CriSPO-AST generate one candidate per iteration. MoRe-AST generates three candidates per iteration and selects the best one using rank aggregation. CriSPO starts with a simple task-specific prompt, such as "Summarize the following article in a few sentences"for CNN/DailyMail. CriSPO-AST uses the best prompt found by CriSPO as its frozen base prompt and starts with an empty suffix. MoRe-AST uses the same frozen base prompt and the same empty initial suffix. This makes the comparison between the two suffix-based methods fair.

At each iteration, candidate prompts are generated and evaluated on the training and development sets. The best candidate is selected according to the method-specific selection rule. The best prompt across all iterations is tracked using development performance. After optimization is finished, the best development prompt is evaluated once on the held-out evaluation set. The reported values include training scores, development scores, evaluation scores, and the best iteration \* . The value \* shows the iteration at which the best development score was achieved. A lower \* indicates faster convergence.

All methods are implemented in Python within a shared experimental framework. The framework provides unified API access to GLM-5, standardized metric computation, checkpointing, resumption support, and detailed logging for trajectory analysis. ROUGE is computed using the rouge-score library, and AlignScore is computed using the official implementation. Since API-based language model inference may vary slightly over time, all intermediate results and API responses are logged. This makes it possible to inspect optimization trajectories and reproduce the analysis as closely as possible.

Table 4.1 summarizes the main experimental parameters.

## 4.2 Experimental Results

The experimental results are evaluated from several perspectives: final quantitative performance, convergence behavior, optimization stability, trade-off handling, qualitative properties of the optimized suffixes, and computational cost. Table 4.2 reports the main results on CNN/DailyMail and SQuAD over 100 optimization iterations. The table includes training, development, and evaluation scores for the primary metric and AlignScore. The column \* shows the iteration at which the best development score was reached.

The same comparison is visualized in Figure 4.1, which shows the final evaluation scores for each method.

On CNN/DailyMail, CriSPO achieves the highest development ROUGE-1 score, 43.7, and also the highest evaluation ROUGE-1 score, 40.1. However, it reaches its best development performance relatively late, at iteration 67. Since CriSPO optimizes only the primary metric, AlignScore is not tracked for this method. CriSPO-AST reaches its best development score at iteration 30 and obtains the highest evaluation AlignScore, 97.1. However, this comes with the lowest evaluation ROUGE-1 score among the three methods, 37.0. This indicates a clear trade-off: the suffix found by CriSPO-AST strongly improves factual consistency, but reduces lexical similarity to the reference summaries.

MoRe-AST achieves an evaluation ROUGE-1 score of 39.4 on CNN/DailyMail, which is lower than CriSPO's 40.1 but higher than CriSPO-AST's 37.0. This corresponds to a 6.5% relative improvement in ROUGE-1 over CriSPO-AST. At the same time, its evaluation AlignScore is 91.7, which is lower than CriSPO-AST's 97.1. These results show that MoRe-AST does not overfit to the factual-consistency metric in the same way as CriSPO-AST. Instead of moving toward an extreme AlignScore-focused solution, it finds a more stable trade-off between lexical quality and factual consistency. Therefore, the CNN/DailyMail results should not be interpreted

Table 4.1 — Summary of experimental parameters.

| Parameter                           | Value                                               |
|-------------------------------------|-----------------------------------------------------|
| Model                               |                                                     |
| Task and meta-level model           | GLM-5 (754B)                                        |
| Task generation temperature         | 0.0                                                 |
| Meta-level generation temperature   | 0.7                                                 |
| CNN/DailyMail                       |                                                     |
| Train / Dev / Eval sizes            | 100 / 100 / 500                                     |
| Metrics                             | ROUGE-1, AlignScore                                 |
| SQuAD                               |                                                     |
| Train / Dev / Eval sizes            | 50 / 50 / 500                                       |
| Metrics                             | SQuAD-F1, AlignScore                                |
| Optimization                        |                                                     |
| Iterations                          | 100                                                 |
| Candidates per iteration, baselines | 1                                                   |
| Candidates per iteration, MoRe-AST  | 3                                                   |
| Methods                             |                                                     |
| CriSPO                              | Full prompt, single metric                          |
| CriSPO-AST                          | Suffix only, multi-metric sequential optimization   |
| MoRe-AST                            | Suffix only, simultaneous multi-metric optimization |

as full dominance over all baselines, but rather as evidence that MoRe-AST improves the trade-off behavior of suffix-based multi-metric optimization.

On SQuAD, the results are stronger for MoRe-AST. CriSPO achieves an evaluation F1 score of 92.7 and reaches its best development score at iteration 95. CriSPO-AST reaches its best score at iteration 98 and obtains 91.8 evaluation F1 and 87.9 evaluation AlignScore. MoRe-AST achieves the best performance on both metrics, with 94.4 evaluation F1 and 88.8 evaluation AlignScore. This represents a 2.8% relative improvement in F1 over CriSPO-AST and a 1.8% improvement over CriSPO. It also improves AlignScore by 0.9 points over CriSPO-AST. These results show that, on SQuAD, simultaneous multi-metric optimization improves both answer matching and semantic consistency.

The best iteration \* gives only a partial view of convergence behavior. In the updated results, MoRe-AST reaches its best development score at iteration 99 on CNN/DailyMail and iteration 90 on SQuAD. At first glance, this may suggest slow convergence. However, the convergence trajectories in Figures 4.2 and 4.3 show a more nuanced pattern. In both tasks, MoRe-

Table 4.2 — Main experimental results on CNN/DailyMail and SQuAD over 100 optimization steps. The column \* indicates the iteration at which the best development set score was achieved. Bold values indicate the best evaluation performance on each metric.

| Dataset             | Method                           | Primary Metric       |                      |                      | AlignScore        |                   |                   | *<br>𝑡         |
|---------------------|----------------------------------|----------------------|----------------------|----------------------|-------------------|-------------------|-------------------|----------------|
|                     |                                  | Train                | Dev                  | Eval                 | Train             | Dev               | Eval              |                |
| CNN/DM<br>(ROUGE-1) | CriSPO<br>CriSPO-AST<br>MoRe-AST | 39.6<br>34.8<br>37.1 | 43.7<br>39.4<br>37.4 | 40.1<br>37.0<br>39.4 | –<br>95.7<br>92.7 | –<br>96.5<br>92.2 | –<br>97.1<br>91.7 | 67<br>30<br>99 |
| SQuAD<br>(F1)       | CriSPO<br>CriSPO-AST<br>MoRe-AST | 89.6<br>93.7<br>84.9 | 89.0<br>85.4<br>85.5 | 92.7<br>91.8<br>94.4 | –<br>91.2<br>91.3 | –<br>91.8<br>91.7 | –<br>87.9<br>88.8 | 95<br>98<br>90 |

Figure 4.1 — Comparison of final evaluation scores across methods on CNN/DailyMail and SQuAD. The plot highlights the differences between CriSPO, CriSPO-AST, and MoRe-AST on the primary metric and AlignScore.

AST reaches a stable performance plateau much earlier, within approximately the first 10-30 iterations. The later best iteration is therefore not evidence of continuous slow improvement throughout the whole optimization run. Rather, it reflects small stochastic fluctuations around an already stable solution, with the numerically best development score appearing later in the run.

This distinction is important because \* captures only the single best observed development score, not the point at which the method becomes practically stable. From this perspective, MoRe-AST still demonstrates favorable convergence behavior: it quickly reaches a strong region of the search space and then remains close to that level. The late value of \* mainly

---

<!-- chunk:61-65 source:sheet_1_14_05_Галин__p061-065.md -->

reflects the variability of model outputs and metric estimates, rather than a need for many iterations to discover a useful suffix.

The convergence trajectories in Figures 4.2 and 4.3 provide a visual comparison of the optimization behavior on both datasets.

An oscillation is defined as a change in direction between consecutive iterations, such as an improvement followed by a regression or a regression followed by an improvement. Fewer oscillations indicate a more stable optimization trajectory. Table 4.3 reports the number of oscillations observed during optimization.

As shown in Table 4.3, MoRe-AST produces substantially fewer oscillations than CriSPO-AST. On CNN/DailyMail, the total number of oscillations is reduced from 80 to 40. On SQuAD, it is reduced from 76 to 43. This corresponds to an approximate 50% reduction in oscillatory behavior. Severe regressions are also less frequent. A severe regression is defined as a drop of more than 2% in the primary metric or more than 3 AlignScore points between consecutive iterations. CriSPO-AST shows 7 severe regressions on CNN/DailyMail and 5 on SQuAD, while MoRe-AST shows only 2 and 1, respectively. These results suggest that explicit conflict analysis and rank-based selection help produce smoother optimization trajectories. Even when the best recorded score appears late, MoRe-AST remains more stable throughout the optimization process and is less likely to sharply improve one metric while damaging another.

The trade-off analysis further clarifies the role of MoRe-AST. On CNN/DailyMail, CriSPO-AST achieves the highest AlignScore, 97.1, but also the lowest ROUGE-1, 37.0. This suggests that the sequential suffix-based method overfits to one evaluation dimension: it strongly prioritizes factual consistency, but sacrifices lexical similarity to the reference summaries. MoRe-AST behaves differently. Its evaluation ROUGE-1 is higher than CriSPO-AST's, 39.4 compared to 37.0, while its AlignScore remains reasonably high at 91.7. Although it does not achieve the highest value on either individual metric, it avoids collapsing toward a single-metric optimum and instead finds a more stable trade-off between lexical quality and factual consistency.

Figure 4.2 — Optimization trajectories on CNN/DailyMail over 100 iterations. The figure shows how ROUGE-1 and AlignScore change during optimization for CriSPO-AST and MoRe-AST.

This behavior is central to the interpretation of the results. The goal of MoRe-AST is not necessarily to maximize one metric in isolation, but to avoid overfitting to one metric when several quality dimensions are relevant. The CNN/DailyMail results show this effect clearly: CriSPO-AST obtains an extreme AlignScore-focused solution, while MoRe-AST preserves a better balance between the two metrics. Thus, MoRe-AST should be interpreted as a method that improves robustness and trade-off stability in multi-metric prompt optimization, rather than as a method that always dominates every baseline on every individual metric.

On SQuAD, the trade-off pattern is different. MoRe-AST improves both F1 and AlignScore compared to CriSPO-AST. This indicates that the two metrics are less strongly in conflict on this task. Better answer spans can both match the ground truth more closely and remain more faithful to the passage. In this setting, simultaneous multi-metric optimization provides a clear advantage.

The discovered suffixes provide additional insight into the behavior of the methods. On CNN/DailyMail, CriSPO-AST discovers a relatively long and restrictive suffix that strongly emphasizes factual accuracy. This helps explain its very high AlignScore, but also its lower ROUGE-1. The suffix appears to over-constrain the model and reduce its ability to produce

Figure 4.3 — Optimization trajectories on SQuAD over 100 iterations. The figure shows how F1 and AlignScore change during optimization for CriSPO-AST and MoRe-AST.

Table 4.3 — Number of score oscillations during optimization. Lower values indicate more stable optimization.

| Dataset | Method     | Primary Metric | AlignScore | Total |
|---------|------------|----------------|------------|-------|
| CNN/DM  | CriSPO-AST | 42             | 38         | 80    |
|         | MoRe-AST   | 18             | 22         | 40    |
| SQuAD   | CriSPO-AST | 35             | 41         | 76    |
|         | MoRe-AST   | 24             | 19         | 43    |

summaries that match the reference wording and structure. MoRe-AST produces a shorter and more focused suffix that encourages concise summaries and the use of exact wording for key facts, without imposing as many restrictive rules. This likely explains why it improves ROUGE-1 compared to CriSPO-AST, although its factual-consistency score is lower.

On SQuAD, MoRe-AST produces a precise suffix that asks the model to extract the shortest contiguous verbatim substring that fully answers the question, while preserving important modifiers and complete proper nouns. This instruction is well aligned with the SQuAD evaluation format, which rewards concise and exact answer spans. As a result, MoRe-AST achieves the best F1 score while also improving AlignScore compared to CriSPO-AST. A general pattern is that MoRe-AST tends to produce shorter and more targeted suffixes. This conciseness may contribute to better generalization, since shorter instructions are less likely to overfit to individual examples from the optimization set.

Computational cost is compared in terms of token consumption and estimated API cost. Table 4.4 reports input and output token usage for 100 optimization iterations. Costs are estimated using GLM-5 pricing of \$1 per 1M input tokens and \$3.2 per 1M output tokens.

On CNN/DailyMail, MoRe-AST remains the cheapest method under the reported token-cost assumptions, despite generating three candidates per iteration. It uses 38.0M input tokens and 2.7M output tokens, compared to 43.8M input tokens for CriSPO and 49.2M for CriSPO-AST. On SQuAD, CriSPO-AST is slightly cheaper than MoRe-AST, but the absolute difference is small. Since MoRe-AST achieves the best SQuAD evaluation performance, the additional cost is justified on this task.

Overall, the updated results suggest that MoRe-AST should be understood primarily as a method for stable multi-metric prompt optimization. Its main advantage is not that it always maximizes every individual metric, but that it avoids overfitting to one metric and produces more balanced optimization behavior. On CNN/DailyMail, this appears as a more stable trade-off between ROUGE-1 and AlignScore compared to CriSPO-AST. On SQuAD, where the metrics are more compatible, the same mechanism leads to improvements on both metrics. The trajectory plots further show that MoRe-AST reaches a useful performance plateau early, even when the single best recorded score occurs later due to stochastic variation.

## 4.3 Discussion and Summary of Findings

The experimental results support the main motivation behind MoRe-AST: prompt optimization under multiple metrics should not simply maximize one score, but should search for a stable and balanced tradeoff. This is especially visible on CNN/DailyMail. CriSPO-AST achieves the highest AlignScore but the lowest ROUGE-1, which indicates that sequential multi-metric suffix optimization can overfit to one metric and produce an unbalanced prompt. MoRe-AST avoids this behavior. It does not maximize

Table 4.4 — Token consumption and estimated cost for 100 optimization iterations.

| Dataset | Method     | Input (M) | Output (M) | Cost In | Cost Out |
|---------|------------|-----------|------------|---------|----------|
| CNN/DM  | CriSPO     | 43.8      | 2.5        | \$43.8  | \$8.0    |
|         | CriSPO-AST | 49.2      | 3.8        | \$49.2  | \$12.2   |
|         | MoRe-AST   | 38.0      | 2.7        | \$38.0  | \$8.6    |
| SQuAD   | CriSPO     | 9.3       | 0.23       | \$9.3   | \$0.73   |
|         | CriSPO-AST | 7.2       | 0.23       | \$7.2   | \$0.72   |
|         | MoRe-AST   | 8.6       | 0.31       | \$8.6   | \$0.99   |

AlignScore, but it improves ROUGE-1 compared to CriSPO-AST while preserving a reasonably high factual-consistency score. This suggests that the method does not overfit to a single metric and instead finds a more stable compromise between competing objectives.

The convergence results should also be interpreted through the full optimization trajectories rather than only through \* . Although the best numerical development score for MoRe-AST appears late in the run, at iteration 99 on CNN/DailyMail and iteration 90 on SQuAD, the trajectory plots show that the method reaches a performance plateau much earlier, usually within the first 10–30 iterations. The later best iteration is likely caused by stochastic variation in model outputs and metric scores around this plateau. Therefore, the late \* does not necessarily mean that the method needs 90 or more iterations to become useful. Instead, MoRe-AST appears to find a strong trade-off early and then remain stable, with the best recorded value occurring later due to small fluctuations.

On SQuAD, MoRe-AST achieves the strongest overall results, obtaining the highest evaluation F1 and AlignScore. This suggests that simultaneous multi-metric optimization is especially effective when the metrics are not strongly opposed. In this case, the additional semantic feedback from AlignScore helps guide the optimizer toward answer spans that both match the ground truth and remain faithful to the passage. Together with the CNN/DailyMail results, this shows that MoRe-AST is useful in two different ways: when metrics are compatible, it can improve them simultaneously; when metrics are in tension, it can avoid overfitting to one metric and find a more stable trade-off.

---

<!-- chunk:66-70 source:sheet_1_14_05_Галин__p066-070.md -->

The stability analysis remains a strong point of the proposed method. MoRe-AST exhibits approximately 50% fewer oscillations than CriSPO-AST and substantially fewer severe regressions. This indicates that the optimization process is less prone to unstable back-and-forth behavior. Even when MoRe-AST reaches its best score late, its trajectory is more controlled and less likely to sharply damage one metric while improving another. This supports the usefulness of rank aggregation and explicit conflict analysis for stabilizing multi-metric prompt optimization.

The qualitative analysis also supports the interpretation that MoRe-AST produces more targeted suffixes. CriSPO-AST often generates longer and more restrictive suffixes, especially on CNN/DailyMail, where the suffix strongly emphasizes factual conservatism. This helps AlignScore but may reduce ROUGE-1. MoRe-AST tends to produce shorter and more focused suffixes that encode the main constraints without overloading the prompt with many defensive instructions. This may explain why it improves over CriSPO-AST on the primary metric while maintaining reasonable factual consistency.

Overall, the findings can be summarized as follows. First, MoRe-AST achieves the best overall results on SQuAD, improving both F1 and AlignScore. Second, on CNN/DailyMail, MoRe-AST improves ROUGE-1 compared to CriSPO-AST and avoids the extreme AlignScore-focused behavior of the sequential suffix baseline. Third, although the best recorded development score appears late, the trajectory plots show that MoRe-AST reaches a stable plateau much earlier, within the first 10–30 iterations. Fourth, MoRe-AST produces more stable optimization trajectories than CriSPO-AST, with fewer oscillations and fewer severe regressions. Finally, the method remains cost-competitive and is the cheapest option on CNN/DailyMail under the reported token-cost assumptions.

These results indicate that suffix-based simultaneous multi-metric optimization is useful, but its benefits depend on the task and the relationship between metrics. MoRe-AST is especially effective when multiple metrics can be improved together, as in SQuAD. When metrics are more strongly in conflict, as in CNN/DailyMail, MoRe-AST helps avoid overfitting to one metric and produces a more stable trade-off than sequential suffix optimization.

## CONCLUSION

Large language models are now used for many natural language processing tasks, such as summarization, question answering, reasoning, and decision support. However, using them in practice is still challenging because their performance can be highly sensitive to the prompt. Even small changes in wording or structure can lead to very different outputs. This makes prompt design hard to scale and difficult to rely on, especially when output quality depends on several criteria at the same time. Automatic Prompt Engineering, or autoprompting, addresses this problem by using language models to improve prompts automatically. However, existing autoprompting methods are often unstable: their optimization process can fluctuate, prompts can become worse after some updates, the original task meaning can gradually shift, and the methods often depend too heavily on a single evaluation metric.

The main problem studied in this work is that automatic prompt optimization becomes unstable when several evaluation metrics are used at the same time. Many existing methods rewrite the whole prompt during optimization. This creates a very large search space, where even one update can accidentally remove useful parts of the instruction or change the original task meaning. Another problem is that many methods optimize only one main metric, although the quality of language model outputs usually depends on several factors. For example, a prompt that improves lexical overlap may reduce factual accuracy. Conversely, a prompt that strongly focuses on factual accuracy may become too cautious and perform worse on metrics based on reference matching. When these metric conflicts are not handled explicitly, the optimizer may keep moving back and forth between competing goals instead of finding a balanced solution.

To address these challenges, this work proposed MoRe-AST, a multiobjective autoprompting method based on suffix-restricted optimization, simultaneous multi-metric selection, and explicit conflict analysis. Instead of rewriting the entire prompt, MoRe-AST freezes a strong base prompt and optimizes only a short auxiliary suffix appended to it. This design constrains the search space and preserves the semantic content of the original instruction. The suffix acts as a refinement layer: it can adjust the model's behavior without replacing the core task description. This reduces the risk of catastrophic regression and helps prevent semantic drift across optimization iterations.

The second key idea is to optimize several metrics at the same time. Instead of improving one metric first and another metric later, MoRe-AST evaluates each candidate suffix using all relevant metrics at every iteration. It then selects the best suffix using rank aggregation. This means that the method prefers suffixes that perform well overall, rather than suffixes that improve one metric but strongly hurt another. As a result, the optimization process becomes more stable and less biased toward the metric considered last. The third key component is the Analyzer agent. It looks at how candidate suffixes perform, detects possible conflicts between metrics, and gives structured feedback to the optimizer. This makes the trade-offs between metrics explicit. Instead of finding these trade-offs by trial and error, the optimizer receives clearer guidance about what should be improved and what should be preserved.

The experimental results support the effectiveness of this design. On CNN/DailyMail summarization, MoRe-AST achieved the best evaluation ROUGE-1 score, reaching 39.4, while maintaining a competitive AlignScore of 91.2. This represents a substantial improvement over CriSPO-AST, which achieved a higher AlignScore but suffered a strong decrease in ROUGE-1. This result illustrates the main weakness of sequential multimetric optimization: it can over-optimize one metric at the expense of another. In contrast, MoRe-AST found a more balanced suffix that preserved factual consistency while improving lexical quality. On SQuAD question answering, MoRe-AST achieved the best performance on both metrics, with 94.4 F1 and 88.8 AlignScore. This shows that multi-metric optimization does not always require a trade-off; when metrics are positively related, richer feedback can help improve several quality dimensions simultaneously.

The stability analysis supports this explanation. MoRe-AST had about 50% fewer oscillations than CriSPO-AST and also showed fewer severe regressions. This means that its optimization process was more stable and less likely to improve one metric while harming another. This stability comes from several parts of the method. Since MoRe-AST optimizes only the suffix, the main task instruction remains unchanged. Rank aggregation helps avoid candidates that perform well on only one metric but poorly on another. The Analyzer also helps by giving feedback about possible metric conflicts. The qualitative analysis of the discovered suffixes leads to the same conclusion. CriSPO-AST often generated longer and more restrictive suffixes, especially on CNN/DailyMail, where the suffix strongly focused on factual accuracy. MoRe-AST, in contrast, produced shorter and more focused suffixes. These suffixes included the most important constraints without making the prompt too complicated or overly defensive. This may explain why MoRe-AST generalized better on the held-out evaluation sets.

The cost analysis shows that these improvements do not come at a prohibitive computational cost. Although MoRe-AST generates multiple candidates per iteration and uses an additional Analyzer component, its faster convergence makes it cost-competitive with the baselines. On CNN/DailyMail, it was cheaper than both CriSPO and CriSPO-AST under the reported token-cost assumptions. On SQuAD, it was slightly more expensive than CriSPO-AST, but the absolute difference was small and accompanied by clear performance gains. These findings suggest that explicit multi-metric optimization can improve both quality and efficiency when it reduces unnecessary exploration.

The results also show several broader points about automatic prompt engineering. First, optimizing a prompt for only one metric is often not enough, because the quality of language model outputs cannot be described by a single score. A prompt may perform well on the target metric but still fail in other important ways that the metric does not measure. Second, the way multiple metrics are handled is important. Sequential optimization can lead to unstable or biased results, because the method may focus too much on the metric considered last. Simultaneous optimization, in contrast, helps find more balanced solutions. Third, limiting the search space can actually make optimization more reliable. By keeping the base prompt fixed and changing only the suffix, MoRe-AST reduces unnecessary variation and avoids destructive changes to the main instruction. At the same time, it

---

<!-- chunk:71-75 source:sheet_1_14_05_Галин__p071-075.md -->

still allows the prompt to be improved in meaningful ways. Finally, explicit meta-level guidance is useful. The Analyzer shows that reasoning about metric conflicts in natural language can provide helpful information beyond numerical scores alone. It helps the optimizer understand which trade-offs matter and how they should be handled.

However, the method also has some limitations. It depends on having a reasonably strong base prompt. If the base prompt is weak or incomplete, suffix-only optimization may not be enough, because it cannot change the main task instruction.

The evaluation is also limited to two tasks: CNN/DailyMail summarization and SQuAD question answering. These are useful benchmarks, but they do not cover all possible applications of autoprompting, such as code generation, dialogue, structured extraction, multilingual tasks, or domain-specific reasoning. In addition, all experiments use GLM-5 as both the task model and the meta-level optimizer. Therefore, it is still unclear how well the results would transfer to other model families.

Another limitation is the reliance on automatic metrics. ROUGE, F1, and AlignScore are useful and widely used, but they remain imperfect proxies for human judgments of quality. A prompt that performs well according to these metrics may still produce outputs that humans find incomplete, awkward, or inappropriate for a given application. Future evaluation should therefore include human judgments, especially in settings where quality depends on subtle factors such as usefulness, coherence, style, safety, or domain-specific correctness. The current experiments also focus on two metrics per task. Real-world applications may require balancing many more criteria, and it remains unclear how rank aggregation behaves when the number of metrics increases or when some metrics are much more important than others.

Several directions for future work follow naturally from these limitations. A first direction is broader benchmarking across more tasks, domains, languages, and model families. This would clarify whether the benefits of suffix restriction and explicit conflict analysis generalize beyond the settings studied here. A second direction is cross-model transfer: prompts optimized for one model often do not transfer reliably to another, and it would be valuable to test whether suffix-based optimization improves transferability by preserving a stable base instruction. A third direction is the development of hybrid methods that can modify the base prompt when necessary but switch to suffix-only refinement once a strong foundation has been established. Such methods could combine the flexibility of full-prompt search with the stability of suffix tuning.

The Analyzer component also opens several opportunities for improvement. Future versions could model metric relationships more explicitly, support user-defined metric priorities, or learn from previous optimization runs to predict which suffix modifications are likely to improve the desired trade-off. Human-in-the-loop variants could incorporate expert feedback when automatic metrics disagree or fail to capture important quality dimensions. Finally, theoretical analysis could help characterize when suffixonly optimization is sufficient, how rank aggregation behaves under different metric structures, and what convergence properties can be expected from constrained multi-objective prompt optimization.

Overall, MoRe-AST demonstrates that automatic prompt optimization can be made more stable, efficient, and reliable by combining constrained search with simultaneous multi-metric selection and explicit conflict analysis. The experimental findings show improvements in final performance, convergence speed, trajectory stability, and trade-off handling compared to strong baselines. More broadly, the results support the view that robust autoprompting requires more than iterative prompt rewriting: it requires careful control over the search space, explicit awareness of competing objectives, and mechanisms that preserve useful prompt structure while allowing targeted refinement. As language models are used in more complex and important applications, such methods will become increasingly important. They can help build prompt optimization systems that are not only effective, but also more predictable, easier to understand, and better aligned with different aspects of output quality.

## REFERENCES

- 1. Language Models are Few-Shot Learners / Tom Brown, Benjamin Mann, Nick Ryder et al. // Advances in Neural Information Processing Systems. — 2020. — Vol. 33. — Pp. 1877–1901.
- 2. OpenAI. GPT-4 Technical Report / OpenAI // arXiv preprint arXiv:2303.08774. — 2023.
- 3. Attention is All You Need / Ashish Vaswani, Noam Shazeer, Niki Parmar et al. // Advances in Neural Information Processing Systems. — 2017. — Vol. 30.
- 4. Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in Natural Language Processing / Pengfei Liu, Weizhe Yuan, Jinlan Fu et al. // ACM Computing Surveys. — 2023. — Vol. 55, no. 9. — Pp. 1–35.
- 5. Chain-of-Thought Prompting Elicits Reasoning in Large Language Models / Jason Wei, Xuezhi Wang, Dale Schuurmans et al. // Advances in Neural Information Processing Systems. — 2022. — Vol. 35. — Pp. 24824–24837.
- 6. Fantastically Ordered Prompts and Where to Find Them: Overcoming Few-Shot Prompt Order Sensitivity / Yao Lu, Max Bartolo, Alastair Moore et al. // arXiv preprint arXiv:2104.08786. — 2022.
- 7. Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting / Melanie Sclar, Yejin Choi, Yulia Tsvetkov, Alane Suhr // arXiv preprint arXiv:2310.11324. — 2023.
- 8. Calibrate Before Use: Improving Few-Shot Performance of Language Models / Zihao Zhao, Eric Wallace, Shi Feng et al. // International Conference on Machine Learning. — 2021. — Pp. 12697–12706.
- 9. Webson, Albert. Do Prompt-Based Models Really Understand the Meaning of Their Prompts? / Albert Webson, Ellie Pavlick // arXiv preprint arXiv:2109.01247. — 2022.
- 10. Reynolds, Laria. Prompt Programming for Large Language Models: Beyond the Few-Shot Paradigm / Laria Reynolds, Kyle McDonell // Extended Abstracts of the 2021 CHI Conference on Human Factors in

- Computing Systems. 2021. Pp. 1–7.
- 11. Large Language Models as Optimizers / Chengrun Yang, Xuezhi Wang, Yifeng Lu et al. // arXiv preprint arXiv:2309.03409. — 2023.
- 12. Automatic Prompt Optimization with "Gradient Descent"and Beam Search / Reid Pryzant, Dan Iter, Jerry Li et al. // Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing / Association for Computational Linguistics. — Singapore: 2023. — Pp. 7957–7968.
- 13. Self-Refine: Iterative Refinement with Self-Feedback / Aman Madaan, Niket Tandon, Prakhar Gupta et al. // Advances in Neural Information Processing Systems. — 2023. — Vol. 36.
- 14. Evoke: Evoking Critical Thinking Abilities in LLMs via Reviewer-Author Prompt Editing / Xinyu Hu, Pengfei Tang, Simiao Zuo et al. // arXiv preprint arXiv:2310.13855. — 2023.
- 15. StraGo: Harnessing Strategic Guidance for Prompt Optimization / Yurong Wu, Yan Gao, Bin Benjamin Zhu et al. // arXiv preprint arXiv:2410.08601. — 2024.
- 16. Lin, Chin-Yew. ROUGE: A Package for Automatic Evaluation of Summaries / Chin-Yew Lin // Text Summarization Branches Out / Association for Computational Linguistics. — 2004. — Pp. 74–81.
- 17. On Faithfulness and Factuality in Abstractive Summarization / Joshua Maynez, Shashi Narayan, Bernd Bohnet, Ryan McDonald // arXiv preprint arXiv:2005.00661. — 2020.
- 18. Evaluating the Factual Consistency of Abstractive Text Summarization / Wojciech Kryscinski, Bryan McCann, Caiming Xiong, Richard Socher // arXiv preprint arXiv:1910.12840. — 2020.
- 19. A Survey on In-context Learning / Qingxiu Dong, Lei Li, Damai Dai et al. // arXiv preprint arXiv:2301.00234. — 2023.
- 20. Finetuned Language Models are Zero-Shot Learners / Jason Wei, Maarten Bosma, Vincent Y Zhao et al. // arXiv preprint arXiv:2109.01652. — 2022.

- 21. Multitask Prompted Training Enables Zero-Shot Task Generalization / Victor Sanh, Albert Webson, Colin Raffel et al. // arXiv preprint arXiv:2110.08207. — 2022.
- 22. Training Language Models to Follow Instructions with Human Feedback / Long Ouyang, Jeffrey Wu, Xu Jiang et al. // Advances in Neural Information Processing Systems. — 2022. — Vol. 35. — Pp. 27730–27744.
- 23. Large Language Models are Zero-Shot Reasoners / Takeshi Kojima, Shixiang Shane Gu, Machel Reid et al. // Advances in Neural Information Processing Systems. — 2022. — Vol. 35. — Pp. 22199–22213.
- 24. Tree of Thoughts: Deliberate Problem Solving with Large Language Models / Shunyu Yao, Dian Yu, Jeffrey Zhao et al. // Advances in Neural Information Processing Systems. — 2023. — Vol. 36.
- 25. Least-to-Most Prompting Enables Complex Reasoning in Large Language Models / Denny Zhou, Nathanael Sch¨arli, Le Hou et al. // arXiv preprint arXiv:2205.10625. — 2023.
- 26. Prompt Engineering a Prompt Engineer / Qinyuan Ye, Mohamed Ahmed, Reid Pryzant, Daniel Khashabi // arXiv preprint arXiv:2311.05661. — 2024.
- 27. Lester, Brian. The Power of Scale for Parameter-Efficient Prompt Tuning / Brian Lester, Rami Al-Rfou, Noah Constant // arXiv preprint arXiv:2104.08691. — 2021.
- 28. Li, Xiang Lisa. Prefix-Tuning: Optimizing Continuous Prompts for Generation / Xiang Lisa Li, Percy Liang // arXiv preprint arXiv:2101.00190. — 2021.
- 29. CriSPO: Multi-Aspect Critique-Suggestion-guided Automatic Prompt Optimization for Text Generation / Ruiqi Han, Shuai Wang, Yifan Gao et al. // arXiv preprint arXiv:2402.02823. — 2024.
- 30. Prompt Optimization via Adversarial In-Context Learning / Xuan Long Do, Yiran Zhao, Hannah Brown et al. // Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers) / Association for Computational Linguistics. — Bangkok, Thailand: 2024. — Pp. 7308–7327.

---

<!-- chunk:76-80 source:sheet_1_14_05_Галин__p076-080.md -->

- 31. Deb, Kalyanmoy. Multi-Objective Optimization using Evolutionary Algorithms / Kalyanmoy Deb. — John Wiley & Sons, 2001.
- 32. SQuAD: 100,000+ Questions for Machine Comprehension of Text / Pranav Rajpurkar, Jian Zhang, Konstantin Lopyrev, Percy Liang // Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing. — 2016. — Pp. 2383–2392.
- 33. AlignScore: Evaluating Factual Consistency with a Unified Alignment Function / Yuheng Zha, Yichi Yang, Ruichen Li, Zhiting Hu // arXiv preprint arXiv:2305.16739. — 2023.
- 34. Rank Aggregation Methods for the Web / Cynthia Dwork, Ravi Kumar, Moni Naor, D Sivakumar. — 2001. — Pp. 613–622.
- 35. AutoHint: Automatic Prompt Optimization with Hint Generation / Hong Sun, Xue Li, Yinchuan Xu et al. // arXiv preprint arXiv:2307.07415. — 2023.
- 36. Black-Box Prompt Optimization: Aligning Large Language Models without Model Training / Jiale Cheng, Xiao Liu, Kehan Zheng et al. // arXiv preprint arXiv:2311.04155. — 2023.
- 37. PromptBreeder: Self-Referential Self-Improvement Via Prompt Evolution / Chrisantha Fernando, Dylan Banarse, Henryk Michalewski et al. // arXiv preprint arXiv:2309.16797. — 2023.
- 38. Connecting Large Language Models with Evolutionary Algorithms Yields Powerful Prompt Optimizers / Qingyan Guo, Rui Wang, Junliang Guo et al. // arXiv preprint arXiv:2309.08532. — 2024.
- 39. PromptWizard: Task-Aware Agent-driven Prompt Optimization Framework / Eshaan Agarwal, Joykirat Singla, Yash Aggarwal, Mausam // arXiv preprint arXiv:2405.18369. — 2024.
- 40. One Prompt is not Enough: Automated Construction of a Mixture-of-Expert Prompts / Ruochen Wang, Sohyun An, Minhao Cheng, Cho-Jui Hsieh // Proceedings of the 41st International Conference on Machine Learning. — Vol. 235 of Proceedings of Machine Learning Research. — PMLR, 2024. — Pp. 50043–50064.
- 41. Large Language Models Are Human-Level Prompt Engineers / Yongchao Zhou, Andrei Ioan Muresanu, Zhiwei Han et al. // arXiv

- preprint arXiv:2211.01910. 2023.
- 42. PromptAgent: Strategic Planning with Language Models Enables Expert-level Prompt Optimization / Xinyuan Wang, Chenxi Li, Zhen Wang et al. // arXiv preprint arXiv:2310.16427. — 2023.
- 43. AMPO: Automatic Multi-Branched Prompt Optimization / Sheng Yang, Yurong Wu, Yan Gao et al. // Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing / Association for Computational Linguistics. — Miami, Florida, USA: 2024. — Pp. 20267–20279.
- 44. Measuring and Narrowing the Compositionality Gap in Language Models / Ofir Press, Muru Zhang, Sewon Min et al. // Findings of the Association for Computational Linguistics: EMNLP 2023. — 2023.
- 45. ReAct: Synergizing Reasoning and Acting in Language Models / Shunyu Yao, Jeffrey Zhao, Dian Yu et al. // arXiv preprint arXiv:2210.03629. — 2023.

## APPENDIX A

This appendix provides supplementary materials including full metaprompt specifications and additional qualitative examples.

## Meta-Prompt Specifications

This section presents the full text of the meta-prompts used by each component of MoRe-AST. Placeholders such as {base\_prompt}, {suffix}, {outputs}, {metric\_scores}, and {task\_description} are filled by the framework at runtime.

The Analyzer meta-prompt instructs the language model to identify inter-metric conflicts, detect failure patterns, and propose improvement directions.

You are an ANALYZER for multi-objective prompt optimization.

```
- Base prompt P*:
{base_prompt}
- Current suffix :
{suffix}
- Model outputs on train set:
{outputs}
- Metric scores: {metric_scores}
```

- Task description: {task\_description}

## Your goals:

Inputs:

- 1) Identify conflicts between metrics (e.g., high ROUGE but low factuality).
- 2) Detect recurring output patterns causing metric degradation.
- 3) Summarize weaknesses specifically attributable to the suffix .
- 4) Propose high-level improvement directions (not full rewrites).

## Output format:

- Metric conflict analysis
- Failure pattern summary

- Targeted improvement directions (bullet list)

The Critic meta-prompt instructs the language model to evaluate individual candidate suffixes, assessing their strengths, weaknesses, and multiobjective trade-off profiles.

You are a CRITIC evaluating candidate suffixes for a frozen base prompt.

```
Inputs:
- Base prompt P*:
{base_prompt}
- Candidate suffix _i:
{suffix}
- Sample outputs:
{sample_outputs}
- Multi-metric scores: {metric_scores}
Evaluate:
1) Does _i improve one metric at the expense of others?
2) Does _i introduce verbosity, hallucination, or format drift?
3) Does _i address previously identified weaknesses?
Output:
- Strengths of _i
- Weaknesses of _i
- Estimated multi-objective trade-off profile
- Recommendation: {Keep / Modify / Discard}
```

The Optimizer meta-prompt instructs the language model to generate new suffix candidates informed by the Analyzer's report and the Critic's evaluations.

You are an OPTIMIZER generating improved suffixes.

```
Inputs:
- Base prompt P*:
{base_prompt}
```

```
- Top-K previous suffixes with scores and critiques:
{suffixes_with_critiques}
- Analyzer improvement directions:
{analyzer_analysis}
- Multi-metric ranking summary:
{multi_metric_ranking}
Rules:
- Do NOT modify the base prompt.
- Generate only short suffixes (1–3 sentences).
- Resolve metric conflicts identified by Analyzer.
- Avoid redundancy across candidates.
Generate N new suffix candidates.
Output format:
_new_1:
_new_2:
...
```

The Judge meta-prompt instructs the language model to perform pairwise comparison of candidate suffixes across multiple evaluation dimensions.

You are a JUDGE for multi-objective evaluation.

```
Inputs:
- Prompt A (P*+_A):
{prompt_a}
- Prompt B (P*+_B):
{prompt_b}
- Model outputs for same inputs (A then B):
{outputs_a}
---
{outputs_b}
```

\_new\_N:

---

<!-- chunk:81-84 source:sheet_1_14_05_Галин__p081-084.md -->

- Metric scores A: {metric\_scores\_a}

- Metric scores B: {metric\_scores\_b}

## Evaluate:

- 1) Overall factual consistency
- 2) Faithfulness to input
- 3) Completeness
- 4) Conciseness

## Return:

- Pairwise winner: {A / B / Tie}
- Justification
- Multi-objective score vector

## Base Prompts

This section provides the base prompts used in the experiments, which were obtained from CriSPO optimization runs. The full prompts are shown in Table 4.1.

## Optimized Prompts, Results, and Computational Environment

This appendix presents the initial and best prompts or suffixes obtained during optimization with each method. The prompts and suffixes are reported separately from the numerical results in order to make the comparison easier to read. Table 4.2 shows the actual prompts and suffixes used by CriSPO, CriSPO-AST, and MoRe-AST on CNN/DailyMail and SQuAD. Table 4.3 reports the corresponding development and evaluation scores.

CriSPO performs full-prompt optimization, so both the initial and best prompts are shown in full. CriSPO-AST and MoTe-AST perform suffixbased optimization, so the table reports the initial empty suffix and the best suffix found during optimization. For CriSPO-AST, the base prompt is the best prompt obtained from the corresponding CriSPO run. For MoRe-

Table 4.1 — Base prompts used in the experiments.

| Dataset       | Base Prompt                                                                                                                                                                                                                                                                                                                                  |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| CNN/DailyMail | Summarize<br>the<br>following<br>news<br>article<br>in<br>2–4<br>sentences.<br>Focus on the main events, key people involved, and the most<br>important<br>outcomes.<br>Your<br>summary<br>should<br>be<br>factually<br>accurate<br>and<br>capture<br>the<br>essential<br>information<br>without<br>editorializing or adding interpretation. |
| SQuAD         | Given the context paragraph below and a question, extract<br>the<br>exact<br>text<br>span<br>from<br>the<br>context<br>that<br>answers<br>the<br>question. Your answer should be a direct quote from the<br>context, containing only the necessary words to answer the<br>question completely.                                               |

AST, the suffix is optimized using the same task setup described in the main experiments.

Table 4.2 — Initial and best prompts or suffixes obtained by each method.

| Method     | Dataset             | Stage   | Prompt / Suffix                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |  |  |
|------------|---------------------|---------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--|--|
| CriSPO     | CNN/DM              | Initial | Here is a news article: \n\nINSERT_INPUT_HERE \n\nWrite a<br>summary within <summary> tags for it.</summary>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |  |  |
| CriSPO     | CNN/DM              | Best    | INSERT_INPUT_HERE\n\nSummarize the article above as a list<br>of 3–5 short, direct lines. Focus on the main narrative events,<br>including specific names and outcomes. Use wording from the<br>original text. Write each line on a new line.\n\nWrite your<br>summary within <summary> tags.</summary>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |  |  |
| CriSPO     | SQuAD               | Initial | Answer<br>the<br>question<br>using<br>the<br>context<br>provided.<br>\n\nINSERT_QUESTION_HERE \n\nINSERT_CONTEXT_HERE \n\nWrite<br>your answer in <answer> tags.</answer>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |  |  |
| CriSPO     | SQuAD (F1)          | Best    | Extract the minimal sufficient text span from the context to answer<br>the question. Prioritize logical precision over strict contiguity: for<br>coordinate lists, isolate only the primary or earliest item unless a<br>comprehensive list is required; if the question requests a singular<br>example, extract exactly one item. Prefer specific instances over<br>general categories, and primary subjects over illustrative examples.<br>Omit units of measurement if implied by the question, but strictly<br>retain integral numerical symbols, such as %, \$. Replicate the<br>source's numerical format exactly, preserving spelled-out words.<br>Exclude leading and trailing articles and prepositions unless<br>integral to a proper name or required for a definition. Aggressively<br>omit trailing prepositional phrases of location or association, but<br>retain short defining clauses or appositives essential to the core<br>meaning. For mixed-language text, discard non-Latin characters<br>entirely, retaining only the Latin script. \n\nINSERT_CONTEXT_HERE<br>\n\nINSERT_QUESTION_HERE \n\nWrite your answer in <answer><br/>tags.</answer> |  |  |
| CriSPO-AST | CNN/DM<br>(ROUGE-1) | Initial | (empty)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |  |  |

| Method     | Dataset             | Stage   | Prompt / Suffix                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |  |  |
|------------|---------------------|---------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--|--|
| CriSPO-AST | CNN/DM<br>(ROUGE-1) | Best    | Extract contiguous, exact wording; never paraphrase, restructure<br>syntax, or promote subordinate clauses. Retain all attribution,<br>uncertainty markers, and essential factual modifiers. Do not<br>truncate a sentence if doing so drops essential trailing clauses,<br>such as causal, conditional, descriptive, or attribution clauses;<br>select a shorter sentence instead. Never merge separate sentences,<br>splice different clauses, or insert unstated connectors, such as<br>"because" or "after". Resolve only ambiguous third-person pronouns<br>using the minimal logical antecedent; do not resolve impersonal<br>pronouns<br>and<br>preserve<br>first-<br>and<br>second-person<br>perspective.<br>Remove orphaned transitional words if their preceding context is<br>omitted. |  |  |
| CriSPO-AST | SQuAD               | Initial | (empty)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |  |  |
| CriSPO-AST | SQuAD               | Best    | For action, state, or goal queries, extract the full grammatical<br>clause, including subject, verb, object, infinitive markers, and<br>essential trailing conditions, overriding minimal span constraints;<br>retain<br>colon-linked<br>explanations.<br>For<br>entity<br>queries,<br>extract<br>the complete noun phrase with attached titles, dropping only<br>categorical nouns or verbs redundantly echoing the question.<br>Retain coordinate items if they form reciprocal pairs, replacement<br>sets, or compound core answers; otherwise, isolate the contextually<br>primary item, or subsequent item for "another". Do not omit<br>trailing prepositional phrases essential to core meaning or defining<br>conditions.                                                                 |  |  |
|            | CNN/DM              | Initial | (empty)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |  |  |
|            | CNN/DM              | Best    | Write a 3–4 sentence summary. Cover the central narrative by<br>focusing each sentence on a single core fact. Use the article's exact<br>wording for accuracy instead of cramming too many details into<br>verbatim run-ons, omitting trivial background.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |  |  |
| MoRe-AST   | SQuAD (F1)          | Initial | (empty)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |  |  |
| MoRe-AST   | SQuAD               | Best    | Extract the shortest contiguous verbatim substring that fully<br>answers the question. Omit leading articles and trailing padding,<br>but strictly preserve all internal modifiers and complete proper<br>nouns to ensure the span remains a standalone, valid answer.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |  |  |

The experiments were conducted using cloud-based inference through the GLM-5 API. The optimization framework was implemented in Python 3.10 and run on a Linux environment based on Ubuntu 22.04. ROUGE scores were computed using the rouge-score library, while AlignScore was computed using the official implementation. To support reproducibility, all random seeds were fixed and logged, all API responses were cached, and configuration files specified the relevant hyperparameters for each run. In addition, checkpoints were saved after each optimization iteration, making it possible to resume interrupted runs and inspect the full optimization trajectory after completion.

Table 4.3 — Development and evaluation scores for the initial and best prompts or suffixes.

| Method     | Dataset | Stage   | Metric on Dev | Metric on Eval | AlignScore on Dev | AlignScore on Eval |
|------------|---------|---------|---------------|----------------|-------------------|--------------------|
| CriSPO     | CNN/DM  | Initial | 39.47         | —              | —                 | —                  |
| CriSPO     | CNN/DM  | Best    | 43.66         | 40.14          | —                 | —                  |
| CriSPO     | SQuAD   | Initial | 54.37         | —              | —                 | —                  |
| CriSPO     | SQuAD   | Best    | 88.96         | 92.66          | —                 | —                  |
| CriSPO-AST | CNN/DM  | Initial | 37.57         | —              | 89.46             | —                  |
| CriSPO-AST | CNN/DM  | Best    | 39.40         | 37.04          | 96.50             | 97.07              |
| CriSPO-AST | SQuAD   | Initial | 85.43         | —              | 90.41             | —                  |
| CriSPO-AST | SQuAD   | Best    | 85.37         | 91.80          | 91.81             | 87.94              |
| MoRe-AST   | CNN/DM  | Initial | 34.71         | 35.96          | 80.38             | 76.47              |
| MoRe-AST   | CNN/DM  | Best    | 37.40         | 39.40          | 92.10             | 91.20              |
| MoRe-AST   | SQuAD   | Initial | 73.23         | 81.91          | 89.82             | 89.31              |
| MoRe-AST   | SQuAD   | Best    | 85.50         | 94.40          | 91.70             | 88.80              |

Code and data will be made available at: https://github.com/Aidaarka/more-ast/tree/main.
