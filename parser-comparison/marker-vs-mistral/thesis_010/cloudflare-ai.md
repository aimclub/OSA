<file name="thesis__p0001-0005.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
CONTENTSINTRODUCTION . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 4
1. Related work . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 6
1.1. Large Language Models and Factual Knowledge in Parameters . . . . . . 6
1.2. Knowledge Editing . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 7
1.3. Continual Learning . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 11
1.4. Main Types of Knowledge Editing Methods . . . . . . . . . . . . . . . . . . . . . . . . 13
1.4.1. Fine-tuning-based methods. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 13
1.4.2. Meta-learning and hypernetwork methods. . . . . . . . . . . . . . . . . . . . 14
1.4.3. Locate-and-edit methods . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 15
1.4.4. Memory-based and retrieval-based methods. . . . . . . . . . . . . . . . . . 16
1.4.5. Summary of method families . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 17
2. Approach for catastrophic forgetting mitigation . . . . . . . . . . . . . . . . . . . . . . . . . . 19
2.1. Baseline Method: WISE . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 19
2.2. Persistent Adam . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 20
2.2.1. Reasons why persistence may help . . . . . . . . . . . . . . . . . . . . . . . . . . 22
2.2.2. Integration with WISE . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 24
2.3. Joint optimization . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 25
2.4. Conclusion . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 27
3. Implementation Details . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
3.1. Code Implementation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
3.2. Data Preparation. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
3.3. Experimental Protocol . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 30
3.4. Hardware and Precision. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 32
3.5. Conclusion . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 33
4. Experiments . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 35
4.1. Data . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 35
4.2. Models. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 35
4.3. Persisted Adam experiments . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 36
4.3.1. Forgetting . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 37
4.3.2. Updates at important parameters. . . . . . . . . . . . . . . . . . . . . . . . . . . . . 39
4.3.3. Second-moments overlap with important weights. . . . . . . . . . . . . 42
4.3.4. Adam moments ablation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 44
4.3.5. Persistence and learning rate warm-up . . . . . . . . . . . . . . . . . . . . . . . 45
2



### Page 2
4.3.6. Persistence applied to other methods. . . . . . . . . . . . . . . . . . . . . . . . . 46
4.4. Joint optimization results . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 48
4.4.1. Joint optimization fault analysis . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 50
4.4.2. Effects of joint optimization size . . . . . . . . . . . . . . . . . . . . . . . . . . . . 53
4.5. Conclusion . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 54
CONCLUSION . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 56
REFERENCES . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . 58
3



### Page 3
INTRODUCTIONLarge language models have become an important part of modern artificial in-
telligence systems. They are used in question answering, text generation, software
development, education, search systems, and many other tasks. A large language
model stores a large amount of knowledge in its parameters during training. How-
ever, this knowledge is not always correct or up to date. Facts can change with time,
training data can contain mistakes, and a model can learn false relations between
entities. Retraining the whole model every time when one fact must be changed is
very expensive. For this reason, the problem of knowledge editing in large language
models has become an important research direction.
Knowledge editing is the task of changing a specific piece of knowledge in a
trained model without full retraining. For example, if a model answers that a person
works for an old company, knowledge editing should change this answer to the new
correct company. At the same time, the model should keep its general language
ability and should not change answers to unrelated questions. Existing methods
such as model editing with gradient updates, hypernetwork-based editing, memory-
based editing, and localization-based editing show that it is possible to change facts
inside a model.
In real applications, knowledge editing is usually sequential. A model may
need to receive many edits over time. New facts can be added every day, and some of
them can be close to facts that were edited before. In this case, the main problem is
not only whether the newest edit is successful. It is also important whether previous
edits remain stable after new edits are applied. Later edits can overwrite or damage
earlier edits, change the model behaviour in unexpected ways, or reduce the accuracy
of facts that were already corrected. This problem is close to catastrophic forgetting
from continual learning, because the model forgets or damages earlier changes after
learning new information.
Stability during sequential knowledge editing is a critical requirement for re-
liable large language models. If an edited model forgets previous corrections, then
it cannot be safely used in long-term systems. For example, a question answering
assistant, a medical information system, or a legal support tool must not lose earlier
corrections when new knowledge is added. A stable editing method should satisfy
several conditions. First, it should make the target edit successful. Second, it should
4



### Page 4
preserve previous edits after many later edits. Third, it should not change unrelated
model knowledge.
The aim of this research is to develop a method that improves stability dur-
ing sequential knowledge editing in large language models. The main focus of the
research is the problem when later edits overwrite or damage earlier edits. The pro-
posed method should reduce interference between edits and increase the retention
of previously edited facts.
During the research, the following objectives should be completed:
— conduct a literature review of existing knowledge editing methods for large
language models;
— study the problem of catastrophic forgetting in sequential model editing;
— define evaluation criteria for stability, including edit success, forgetting, and
locality;
— select datasets and baseline algorithm for further modifications;
— design a method that reduces interference between old and new edits during
sequential knowledge editing;
— conduct experimental and ablation studies on the proposed approach;
The object of this research is large language models. The subject of this re-
search is sequential knowledge editing methods and their stability under many con-
secutive factual updates.
The relevance of this research consists in the need for large language mod-
els that can be updated without full retraining and without losing previous correc-
tions. Modern language models are often used in dynamic environments where facts
change over time. Therefore, stable knowledge editing is important for building re-
liable, long-term, and cost-efficient artificial intelligence systems.
The scientific novelty of this research is the development of a method focused
specifically on stability during sequential knowledge editing. Compared to existing
literature in Knowledge Editing, we study often overlooked design choices for meth-
ods - optimizer persistence across edits and joint optimization of facts. The expected
contribution is a method that helps reduce catastrophic forgetting when later factual
updates overwrite earlier ones.
5



### Page 5
CHAPTER 1. RELATED WORK
1.1. Large Language Models and Factual Knowledge in ParametersLarge language models are neural networks trained on large text corpora to
model natural language. Most modern LLMs are based on the Transformer archi-
tecture, where self-attention and feed-forward layers are stacked into deep networks
[7]. During pre-training, such models learn to predict missing or next tokens from
context. Although this objective is not the same as direct knowledge base construc-
tion, it leads models to acquire a large amount of linguistic and factual information
from text [8, 18].
In this thesis, factual knowledge means information about entities and rela-
tions in the world. A fact can often be written as a triplet (s, r, o), where s is a
subject entity, r is a relation, and o is an object entity. For example, the statement
“The capital of France is Paris” can be represented as a triplet where the subject is
France, the relation is capital, and the object is Paris. In a language model, such a
fact is not stored as an explicit row in a database. Instead, it is reflected in the model
parameters θ, which influence the probability distribution over output tokens.
This view is often called parametric knowledge. Let fθ be a language model
with parameters θ. Given a prompt x, the model produces a distribution over possi-
ble continuations. For factual prompts, the answer extracted from this distribution
can be denoted as aθ(x). For example, if x is a prompt asking about the capital of
France, then a model that recalls the fact correctly should produce aθ(x) = Paris.
This notation is useful because it treats factual recall as observable model behavior,
without assuming that the fact is stored in one exact parameter or neuron.
The idea that language models can act as implicit knowledge bases was studied
in the LAMA benchmark, where pretrained models were queried with cloze-style
prompts such as “Dante was born in [MASK]” [19]. Later work on closed-book
question answering also showed that a model can answer many factual questions
using only its parameters, without access to an external document collection at in-
ference time [36]. These results suggest that LLMs can store and retrieve factual
associations from their parameters.
However, parametric knowledge has important limits. First, factual recall de-
pends strongly on the prompt form. Two prompts with the same meaning can lead
to different answers, which shows that the stored knowledge is not always used con-
sistently [24]. Second, language models may react poorly to negation or misleading
6

</file>

<file name="thesis__p0006-0010.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
context, even when the underlying factual question is simple [14]. Therefore, fac-
tual information in LLMs should not be understood as a clean symbolic knowledge
base. It is better understood as a set of learned associations that can be activated or
suppressed depending on the input context.
Several studies try to understand where factual knowledge is represented in-
side Transformer models. Geva et al. interpret feed-forward layers as key-value
memories: the first projection detects textual patterns, while the second projection
contributes information to the output distribution [39]. Dai et al. introduce the idea
of knowledge neurons and show that some neurons are strongly related to the ex-
pression of particular factual associations [17]. ROME also supports this direction
by showing that some factual associations in autoregressive Transformers can be lo-
calized and directly edited in middle-layer feed-forward modules [21]. These works
do not prove that each fact is stored in a single component, but they show that factual
behavior can be influenced by targeted changes to model internals.
Another important distinction is between parametric and non-parametricknowledge. Parametric knowledge is stored in the model weights. Non-parametric
knowledge is stored outside the model, for example in a document collection used
by a retriever. Retrieval-augmented generation combines both: the model uses its
parameters together with retrieved passages from an external memory [35]. This
can improve factuality and make updates easier, because documents can be changed
without changing the model weights. Still, many deployed models rely heavily on
parametric knowledge, and some applications require changing the model behavior
itself.
The problem is that factual knowledge can become wrong, incomplete, or out-
dated. A model may learn an incorrect association during pre-training, or a fact may
change after the model has already been trained. Full retraining is usually expensive,
especially for large models. Simple fine-tuning can also damage unrelated behavior
because the update is not limited to the target fact. These problems motivate the
task of knowledge editing: applying small and targeted changes to a trained model
so that selected factual outputs change while the rest of the model remains stable.1.2. Knowledge EditingKnowledge editing is the task of changing specific knowledge stored in a
trained language model without full retraining and without strong damage to the
model’s other behavior. In the context of the previous section, knowledge editing
7



### Page 2
can be seen as a targeted intervention into the model’s parametric knowledge. The
goal is not to train a new model from the beginning, but to transform the original
model fθ0 into an edited model whose behavior changes only for selected facts. This
task is important because factual knowledge can be wrong, incomplete, or outdated
after pre-training. A full retraining procedure is usually expensive, so knowledge
editing studies how to apply small, targeted updates to an already trained model [9,
11, 16].
In this thesis, one edit means one desired change in the model output. For
factual knowledge, an edit is often represented as a change in a relation triplet. Let
an original fact be written as (s, r, o), where s is the subject, r is the relation, and o is
the original object. The edit asks the model to replace the original object with a new
object o∗. In prompt form, this means that for an input xe related to the pair (s, r),
the edited model should output the target answer ye = o∗. This formulation is used
in many knowledge editing benchmarks, including counterfactual editing settings
[5, 10, 21, 23].
Let fθ0 be the original language model with parameters θ0. Let aθ(x) denote
the answer extracted from model fθ for input x. A sequence of edit requests can be
written asZ = {ei = (xi, y∗i )}T
i=1, (1)
where xi is the edit prompt and y∗i is the desired target answer. Usually, the target
differs from the original model prediction, soaθ0 (xi)̸ = y∗i . (2)
A knowledge editing method can be viewed as an editing operator E. In the sequen-
tial case, this operator updates the model after each edit:θi = E(θi−1, ei), i = 1, . . . , T. (3)
The immediate reliability goal after applying edit ei isaθi (xi) = y∗i . (4)
However, this condition alone is not enough. First, a useful edited model
should generalize the edit to equivalent prompts. Let Gi be a set of prompts that
8



### Page 3
express the same edited fact as xi, for example paraphrases or different question
forms. Then the edited model should satisfyaθi (x) = y∗i , x ∈ Gi. (5)
Second, the edit should preserve unrelated behavior. Let Ui be a set of prompts
unrelated to edit ei. Locality requires that the edited model behaves similarly to the
original model on these prompts:aθi (x) ≈ aθ0 (x), x ∈ Ui. (6)
Thus, knowledge editing is commonly evaluated with reliability, generalization, and
locality [10, 13, 21].
For sequential editing, there is an additional stability requirement. After many
edits, the model should not only satisfy the latest edit, but also preserve earlier edited
facts. After T edits, the ideal condition for previous edit prompts isaθT (xj ) = y∗j , j = 1, . . . , T. (7)
In practice, this condition is difficult to satisfy. Later edits can interfere with ear-
lier edits and overwrite their effects. This failure mode is related to catastrophic
forgetting: the model may successfully learn new edited facts while losing facts
that were edited before. Therefore, the central problem studied in this thesis is how
to improve stability during sequential knowledge editing, so that later edits do not
strongly damage earlier successful edits.Reliability. Reliability measures whether the edited model gives the target answer
for the edited prompt itself. For edit ei, let Qi be the set of direct edit queries. In
the simplest case, Qi = {(xi, y∗i )}. After k edits have been applied, the reliability
of edit ei isR(k)i = 1|Qi|∑(x,y)∈Qi1 [aθk (x) = y] , k ⩾ i. (8)
A high value means that the model successfully recalls the new target fact. In some
papers, this metric is also called edit success or efficacy [13, 21].
9



### Page 4
Generalization. Generalization measures whether the edit works not only for the
exact edit prompt, but also for semantically equivalent prompts. Let Ni be a set
of neighboring or paraphrased queries for edit ei. These queries express the same
edited knowledge, but with different wording. The generalization score after k edits
isG(k)i = 1|Ni|∑(x,y)∈Ni1 [aθk (x) = y] , k ⩾ i. (9)
This metric is important because an edit should update the model’s knowledge, not
only memorize one surface form of the prompt [9, 10].Locality. Locality measures whether the edit preserves unrelated knowledge. LetLi be a set of locality queries that should not be affected by edit ei. Each pair(x, y) ∈ Li contains an unrelated input and its reference answer. The reference
answer can be a gold answer or the answer of the model before the edit. The locality
score after k edits isL(k)i = 1|Li|∑(x,y)∈Li1 [aθk (x) = y] , k ⩾ i. (10)
A high locality score means that the edit is specific and does not spread to facts that
should stay unchanged. In earlier works, locality is also called specificity, and it is
often measured with neighborhood prompts [10, 21].Forgetting. Reliability and generalization can be measured immediately after an
edit. However, in sequential editing, later edits may overwrite or weaken the effect
of earlier edits. This is the main stability problem studied in this thesis. Recent
work shows that model editing methods can suffer from gradual and catastrophic
forgetting when many edits are applied to the same model [13].
To measure this effect, let X(k)i be a score for edit ei after k edits, whereX ∈ {R, G}. (11)
The immediate score of edit ei is X(i)i , because it is measured right after ap-
plying this edit. The final score is X(T )i , because it is measured after all T edits have
been applied. We define forgetting for metric X as the difference between these two
10



### Page 5
values:
ForgetX (i, T ) = X(i)i − X(T )i . (12)
A value close to 0 means that the edit is stable. A positive value means that the final
score is lower than the immediate score, so forgetting happened. A negative value
means that the score improved after later edits, which is usually unlikely to happen.
The average forgetting over all edits can be written as
ForgetX (T ) = 1TT∑i=1ForgetX (i, T ). (13)1.3. Continual LearningCatastrophic forgetting is not specific to knowledge editing. It is one of the
central problems in continual learning, where a model learns a sequence of tasks
and should keep good performance on earlier tasks after adapting to new ones. This
setting is related to sequential knowledge editing because both problems require a
balance between plasticity, which is the ability to learn new information, and stabil-
ity, which is the ability to preserve old information.
A common group of continual learning methods is based on regularization.
These methods restrict changes to parameters that are important for previous tasks.
Elastic Weight Consolidation estimates parameter importance using the Fisher in-
formation matrix and adds a quadratic penalty for moving important weights too far
from their old values [30]. Synaptic Intelligence follows a similar idea, but esti-
mates importance from the contribution of each parameter during training [43]. In
a general form, such methods optimizeLt(θ) = Lnew(θ) + λ ∑jΩj (θj − θ∗j )2, (14)
where Ωj is the importance of parameter θj , and θ∗ is a previously learned parameter
state. For knowledge editing, this idea suggests that updates should avoid changing
parameters or memory regions that strongly support earlier edits. However, direct
use of such penalties is not always simple because edits are small fact-level updates,
not full task training stages.
Another important direction is rehearsal or replay. Replay methods store ex-
amples from previous tasks and mix them with new training data, so the model
11

</file>

<file name="thesis__p0011-0015.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
repeatedly observes old information while learning new information. Gradient
Episodic Memory uses a memory buffer and constrains gradients so that learning
a new task does not increase loss on stored old examples [22]. In sequential knowl-
edge editing, replay can be interpreted as reusing earlier edit prompts, paraphrases,
or locality examples during later edits. This can reduce forgetting, but it increases
the cost of editing and requires storing old edit data.
Distillation-based methods preserve old behavior by matching the outputs of
a previous model. Learning without Forgetting trains on new-task data while using
the old model’s predictions as soft targets for previous tasks [20]. A similar idea
can be used in knowledge editing by adding a consistency loss on locality prompts
or on earlier edited facts. The main limitation is that the old model may contain
the outdated fact that should be changed. Therefore, distillation must be applied
selectively: it should preserve unrelated behavior, but not block the target edit.
Some continual learning methods reduce interference by separating parame-
ters between tasks. This can be done with masks, adapters, task-specific modules,
or routing mechanisms. The same principle appears in memory-based knowledge
editing methods, where edited information is stored outside the main model or in
a side memory. Such separation is useful for stability because new updates do not
always overwrite the same parameters. At the same time, it creates a routing prob-
lem: the system must decide when to use the original model and when to use edited
knowledge.
Optimizer-state methods are also relevant. Optimizers such as Adam maintain
internal state, including first and second moment estimates of gradients. This state
influences the direction and scale of later updates. Kang and Lee report that reusing
Adam’s second moment across tasks can reduce forgetting in continual learning [3].
In contrast, Asadi et al. show that resetting optimizer state can help when the op-
timization objective changes strongly, as in non-stationary reinforcement learning
[1]. These results suggest that optimizer state is itself a form of training memory.
However, their setting is different from knowledge editing. Continual learning usu-
ally updates a model on task-level objectives, while knowledge editing performs lo-
calized fact-level updates under reliability, generalization, and locality constraints.
Therefore, it is not obvious whether optimizer-state persistence or reset is better for
sequential knowledge editing.
12



### Page 2
Overall, continual learning provides several useful tools for fighting forget-
ting: regularization, replay, distillation, parameter separation, and optimizer-state
control. These ideas motivate the method studied in this thesis. However, they can-
not be transferred directly, because sequential knowledge editing has a narrower
goal, each update should change a specific fact while preserving both unrelated
knowledge and earlier edits.1.4. Main Types of Knowledge Editing MethodsThe previous section defined knowledge editing as an operator that changes
the behavior of a model on selected edit requests while preserving unrelated behav-
ior. This section briefly reviews the main families of knowledge editing methods.
The goal is not to give a full survey, but to describe the most important types of
methods that are relevant for sequential editing and for the method developed in
this thesis.
Most knowledge editing methods can be grouped by where the edited knowl-
edge is stored after the edit. Some methods directly update the original parameters
of the model. Other methods keep the original parameters fixed and store edited
knowledge in an external memory or an additional module. A third group uses a
trained editor network that predicts how the model should be updated. These groups
are not fully separate, but they help to understand the main design choices.1.4.1. Fine-tuning-based methodsThe most direct way to edit a model is to fine-tune it on the edit example.
Given an edit request e = (x, y∗), the model parameters are updated by minimizing
the negative log-likelihood of the target answer:Ledit(θ) = − log pθ(y∗ | x). (15)
This approach is simple and does not require a special editor architecture. However,
naive fine-tuning often overfits to the exact edit prompt and can change unrelated
knowledge. Therefore, early fine-tuning-based editing methods usually add con-
straints or regularization terms. For example, constrained fine-tuning limits how far
the edited parameters can move from the original parameters:
minθ Ledit(θ) s.t. ∥θ − θ0∥ ⩽ ϵ. (16)
13



### Page 3
The goal is to update the desired fact while reducing damage to other facts [29].
Fine-tuning can also be localized. Instead of updating all model weights, the
editor updates only a small subset of parameters, for example one MLP layer. This
reduces the number of changed parameters and makes the update more controlled.
However, fine-tuning-based methods still face a difficult trade-off. If the update is
too small, the edit may fail. If the update is too strong, the model can forget previous
edits or damage general capabilities.
A more recent fine-tuning variant is FT-M. In contrast to older FT-L style
baselines, FT-M uses the cross-entropy loss over the full target answer while mask-
ing the prompt tokens. This makes the training objective closer to standard language
model fine-tuning and usually gives stronger edit success than supervising only the
last target token [12]. FT-M is important as a simple baseline because it tests how far
ordinary gradient-based updates can go before more complex editing mechanisms
are needed.
Recent work also argues that fine-tuning was often evaluated in an unnatu-
ral way for model editing. In many editing experiments, examples are processed in
a depth-first manner. The model is optimized on one edit until it is memorized,
and only then moves to the next edit. This can make later edits overwrite ear-
lier ones. LocFT-BF changes this view. It uses a breadth-first, epoch-based fine-
tuning pipeline with mini-batches and localized parameter updates. In this setting,
the model repeatedly sees the whole set of edit examples during training instead of
fully memorizing them one by one. LocFT-BF shows that fine-tuning can be much
stronger for model editing when it is implemented in the breadth-first way [12].1.4.2. Meta-learning and hypernetwork methodsAnother family of methods trains an editor model that learns how to edit an-
other model. Instead of directly applying standard gradient descent, a hypernetwork
receives information about the edit and predicts a parameter update. The main idea
is that the editor can learn from many editing examples how to produce updates that
are reliable and local.
KnowledgeEditor is one early example of this direction. It trains a hypernet-
work to produce constrained updates for a language model, so that a fact can be
changed without full retraining [9]. MEND extends this idea to larger models. It
takes the gradient from ordinary fine-tuning and learns to transform it into a better
14



### Page 4
low-rank update. This makes editing faster at test time, because after the editor is
trained, it can produce updates from a single edit example [11].
The advantage of meta-learning methods is that they can learn edit behavior
from data. They are not only manually designed rules. However, they also require
a separate training phase for the editor, and their quality depends on the distribution
of training edits. If the real edit is very different from the edits used to train the
hypernetwork, the update may not generalize well. In sequential editing, another
issue is that many small predicted updates can still interact with each other and
produce forgetting.1.4.3. Locate-and-edit methodsLocate-and-edit methods are based on the idea that factual associations are
partly stored in specific internal components of the Transformer. These methods
first identify where a fact is represented, and then directly modify the corresponding
weights. They are more mechanistic than ordinary fine-tuning because they use
assumptions about how the model stores factual associations.
ROME is a central method in this family. It treats an MLP module as a key-
value memory. The subject representation is viewed as a key, and the output direc-
tion that supports the object is viewed as a value. ROME applies a rank-one update
to an MLP weight matrix in order to write a new association into the model [21].
This makes ROME efficient for single-fact editing and gives strong reliability and
locality in many counterfactual editing settings.
MEMIT extends this idea from one edit to many edits. Instead of applying
a separate rank-one update for each fact, MEMIT computes updates that can insert
many associations into several MLP layers. This makes it more suitable for batch
editing and larger edit sets [23]. MEMIT is important because it shows that direct
parameter editing can scale beyond isolated single edits.
However, locate-and-edit methods also have limitations. They usually modify
the original model parameters directly. In a sequential setting, each new edit can
interfere with the effects of earlier edits. This is especially problematic when many
edits are applied over time. The model can satisfy the latest edit, but previous edits
can gradually lose reliability. This problem is close to catastrophic forgetting and is
one of the main motivations for the present thesis [13].
15



### Page 5
1.4.4. Memory-based and retrieval-based methodsAnother important family stores edits outside the original model weights, or
in an additional memory module connected to the model. During inference, the
method decides whether the input is inside the scope of an edit. If yes, it uses the
stored edit information; otherwise, it lets the original model answer normally. This
design is especially relevant for sequential editing, because new edits do not always
need to overwrite the same original parameters.
SERAC is a semi-parametric editing method. It stores edits in an explicit
memory and uses a learned classifier or counterfactual model to decide when to
apply an edit [26]. This gives a clear benefit: the original model does not need to be
changed for every edit. Also, edits can be easier to inspect or remove because they
are stored separately. However, this type of method depends strongly on the quality
of retrieval or routing. If the method does not detect that a query belongs to an edit
scope, the edit may fail. If it applies an edit to an unrelated query, locality can be
damaged.
GRACE is designed for lifelong editing. It writes new mappings into the
model’s latent space using a discrete key-value codebook, without directly changing
the original model weights [6]. This makes it more suitable for long edit streams than
methods that repeatedly overwrite the same model parameters. However, retrieval-
based methods can have weaker generalization. They may remember the edited
prompt or similar prompts, but fail to transfer the edit to more distant paraphrases.
This happens because the edit is stored as a retrieved item rather than fully integrated
into the model’s parametric knowledge.
WISE follows a related idea, but stores edited knowledge in a separate para-
metric side memory instead of only using external retrieval. The original model is
treated as the main memory, while edits are written into the side memory. A router
decides whether a query should use the original memory or the edited memory [42].
WISE also uses knowledge sharding, where different groups of edits are placed into
different subspaces before being merged. This design is important for lifelong edit-
ing because it tries to reduce interference between sequential edits. At the same
time, WISE still depends on correct routing, and different edits may still compete
inside the side memory.
MEMOIR also belongs to the memory-based direction. It adds a residual
memory module while preserving the core pretrained model [25]. The method uses
16

</file>

<file name="thesis__p0016-0020.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
sample-dependent sparse masks, so different edits update different subsets of mem-
ory parameters. During inference, MEMOIR compares the activation pattern of a
query with patterns stored during editing and activates the related memory region
when needed. Its main goal is minimal overwrite between edits, which makes it
relevant for studying stability and catastrophic forgetting in long edit sequences.
Overall, memory-based methods are attractive for sequential knowledge edit-
ing because they reduce direct changes to the original model. They can protect
pretrained knowledge and make edits easier to manage. Their main weakness is
that reliability, generalization, and locality depend on retrieval, routing, or memory
activation mechanisms.1.4.5. Summary of method familiesThe main types of knowledge editing methods can be summarized as follows:Family Main idea ExamplesFine-tuning-based
methods
Update model parameters
using gradient descent, of-
ten with constraints, local-
ization, or improved training
schedules.
FT-L, FT-M, LocFT-BF
Meta-learning
methods
Train a separate editor or hy-
pernetwork that predicts pa-
rameter updates for new edit
requests.
KnowledgeEditor,
MEND
Locate-and-edit
methods
Identify important internal
components and directly
write new factual associa-
tions into selected weights.
ROME, MEMIT
Memory-based
methods
Store edits in an external
memory, side memory, or
additional module, and acti-
vate edited knowledge only
when needed.
SERAC, GRACE,
WISE, MEMOIR
For this thesis, the most relevant family is memory-based editing. This family
usually exhibits best performance compared to other methods. Also the side mem-
17



### Page 2
ory approach itself is very appealing for sequential knowledge editing, as we try to
separate knowledge into different containers.
This work focuses mainly on WISE as the base method. WISE is a strong
lifelong editing baseline, showing great empirical results and dominantly being used
as strong baseline in modern literature. However, WISE still has open problems
with forgetting. Edits inside the side memory can still interfere with each other, and
incorrect routing can reduce reliability or locality.
The proposed in this thesis approach is compatible with WISE-style optimiza-
tion. It acts as an optimizer-level extension, it does not replace the editing objective,
but changes how the side memory is updated while the cross-entropy loss on target
facts is optimized by gradient descent. Therefore, fine-tuning-based and memory-
based methods are closer to the setting of this thesis than meta-learning or locate-
and-edit methods.
Meta-learning methods are less central because they require a separately
trained editor that predicts parameter updates [9, 11]. Locate-and-edit methods
are also less central because methods such as ROME and MEMIT usually com-
pute structured or closed-form updates for selected internal components [21, 23]. In
contrast, this thesis studies repeated gradient-based updates and how to make them
more stable.
18



### Page 3
CHAPTER 2. APPROACH FOR CATASTROPHIC FORGETTING
MITIGATION
2.1. Baseline Method: WISEThis thesis uses WISE as the baseline method for sequential knowledge edit-
ing. WISE was proposed for lifelong model editing, where a model receives many
edits one after another and must preserve both previously edited knowledge and the
original pretrained knowledge [42].
The main idea of WISE is to avoid editing the original model parameters di-
rectly. Direct parameter editing can be effective for one edit, but in a long sequence
of edits it may damage pretrained knowledge or overwrite previous edits. Instead,
WISE separates the model memory into two parts. The main memory keeps the
original pretrained knowledge, while the side memory stores edited knowledge. In
practice, the side memory is initialized as a copy of the value matrix of a selected
feed-forward network (FFN) layer. The original matrix remains unchanged, and
only the copied side memory is updated during editing.
For a selected FFN layer, the normal transformation can be written in a sim-
plified form as
FFN(h) = σ(hWk)Wv, (17)
where h is the hidden representation, Wk and Wv are the FFN matrices, and σ is the
activation function. WISE copies Wv into a side-memory matrix W ′v. The edit is
then applied to W ′v, not to Wv. This design is important for stability, because the
original model path is still available for inputs that are outside the edit scope.
WISE uses an activation-based router to choose between the main and side
memory. If the router detects that an input is related to an edited fact, the model
uses the side memory. Otherwise, it uses the main memory. This can be described
as
FFNWISE(h, x) =

σ(hWk)W ′v, a(x) > ϵ,
σ(hWk)Wv, a(x) ⩽ ϵ, (18)
where a(x) is the routing activation score and ϵ is the routing threshold. This routing
mechanism is one of the reasons why WISE is useful as a baseline for this thesis. It
gives a clear separation between edited and non-edited inputs.
For longer edit streams, WISE also introduces knowledge sharding. Instead
of writing all edits into the same dense parameter space, the method creates several
19



### Page 4
Figure 1 – Overview of WISE. The main memory stores pretrained knowledge,
while the side memory stores edited knowledge. During inference, a routing
mechanism decides whether the input should use the main memory or the side
memory. Reproduced from [42].
random parameter subspaces using binary masks. Each shard of edits is trained in
its own subspace. This reduces direct interference between edits, because different
groups of edits update different parts of the side memory. After that, WISE merges
the edited subspaces into one side memory, using a model-merging strategy based
on TIES-Merge [38].
WISE is a strong baseline for the present thesis because it already targets the
main problem of sequential editing - later edits should not destroy earlier edits or
unrelated pretrained knowledge. However, its stability still depends on how well
the side memory stores many edits and how accurately the router selects the correct
memory path. Therefore, in this thesis WISE is treated as the starting point. The
proposed add-on will focus on mitigating forgetting for in-shard edited facts, as inter
shard interference is mostly controlled by main WISE mechanisms.2.2. Persistent AdamThe previous section described WISE as a lifelong knowledge editing method.
WISE already addresses sequential editing by separating editable knowledge into a
special memory module and by using routing to select where a new edit should be
applied. This and many other iterative gradient optimization methods often overlook
the importance of optimizer’s state. In most of code implementations authors for
20



### Page 5
each new fact spin separate optimization loop with re-initialized optimizer state. We
believe that persisting optimizer state across those edits may help reduce forgetting.
This reset is natural when every edit is treated as an independent optimization
problem. After editing fact ki, the parameters are kept, but Adam’s internal state is
discarded. When the next fact ki+1 is edited, Adam starts again with zero first and
second moments. Therefore, the optimizer does not remember which parameters
were important or frequently updated during previous edits.
In this work, we modify only this part of the editing pipeline. The WISE
objective, editable memory, routing mechanism, and masking strategy remain un-
changed. The proposed method, called Persistent Adam, keeps Adam’s moment
estimates between consecutive edits. Instead of resetting the optimizer state after
each fact, we carry it forward and use it to initialize the next edit.
Figure 2 illustrates the difference between the reset-state baseline and Per-
sistent Adam. In the reset-state baseline, each edit starts with a fresh Adam state.
In Persistent Adam, the moments obtained after editing ki are reused when editingki+1.Figure 2 – Difference between reset-state Adam and Persistent Adam in sequential
knowledge editing. In the reset-state baseline, Adam’s first and second moments
are discarded after each fact edit. In Persistent Adam, the moments are carried
forward and used to initialize optimization for the next edit.
Let ϕ denote the editable parameters used by WISE. For an edit request ki, letLi(ϕ) be the edit loss and let s denote an inner optimization step. The gradient at
step s isgi,s = ∇ϕLi(ϕi,s). (19)
Adam maintains two exponential moving averages [15]:mi,s = β1mi,s−1 + (1 − β1)gi,s (20)
21

</file>

<file name="thesis__p0021-0025.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
vi,s = β2vi,s−1 + (1 − β2)(gi,s ⊙ gi,s), (21)
Here, mi,s is the first moment, which stores the average gradient direction,
and vi,s is the second moment, which stores the average squared gradient. After bias
correction, Adam updates the editable parameters asϕi,s+1 = ϕi,s − η ˆmi,s√ˆvi,s + ϵ, (22)
where η is the learning rate and ϵ is a small constant for numerical stability.
In the reset-state baseline, every edit starts withmi,0 = 0, vi,0 = 0. (23)
In Persistent Adam, the state after editing fact ki is reused for the next edit:mi+1,0 = mi,Si , vi+1,0 = vi,Si , (24)
where Si is the number of inner optimization steps used for edit ki. For the first edit,
the optimizer state is initialized from zero as usual.2.2.1. Reasons why persistence may helpThe main intuition is that Adam’s second moment can act as a soft importance
signal for parameters. If a coordinate receives large gradients during previous edits,
then its second moment becomes larger. Since Adam divides the update by √ˆv,
future updates in this coordinate become smaller. As a result, parameters that were
often used for earlier facts become more protected during later edits.
This can reduce interference between edits. Let Li(ϕ) be the loss for fact ki,
and let ϕi be the editable parameters after this fact has been edited. Now consider
a later update δ, made while editing the next fact ki+1. The damage caused to the
previous fact can be written asDi(δ) = Li(ϕi + δ) − Li(ϕi). (25)
If ϕi is close to a local minimum for Li, then∇Li(ϕi) ≈ 0. (26)
22



### Page 2
Using a second-order approximation, we obtainDi(δ) ≈ 1
2δ⊤Hiδ, (27)
whereHi = ∇2Li(ϕi) (28)
is the Hessian of the previous edit loss. With a diagonal approximationHi ≈ diag(h1, . . . , hd), (29)
the interference becomesDi(δ) ≈ 1
2d∑j=1hj δ2j . (30)
Now consider one Adam-style update for fact ki+1:δj = −η ˆmj√ˆvj + ϵ. (31)
Substituting this into the previous expression givesDi(δ) ≈ η22d∑j=1hjˆm2j(√ˆvj + ϵ)2 . (32)
This expression explains why persisting v may help. If coordinate j is impor-
tant for the previous fact, then hj is large. Changing this coordinate can strongly
increase the loss of the previous edit. This is a classical interpretation of curvature
as sensitivity or importance in continual learning [30]. However, if the same coor-
dinate also had large gradients during earlier edits, then ˆvj becomes larger. In this
case, we can say that j is important via proxy of second moment. Even though cur-
vature hj and second moment ˆvj are not same importance estimates, we may expect
that coordinates for these proxies generally align. A larger ˆvj reduces the size of the
future update δj . Therefore, Persistent Adam can reduce updates to parameters that
are important for earlier facts.
This argument is local and does not prove that forgetting is always reduced.
The full optimization trajectory contains many steps, and the gradients for the next
fact also depend on the current model state. Still, the approximation gives a useful
23



### Page 3
explanation of the expected behavior: Persistent Adam should make later edits more
conservative on parameters that were repeatedly important before.
There is also a second possible benefit. When Adam is reset for every fact, the
first few optimization steps always start with poor moment estimates. The moving
averages need several steps to adapt to the local gradient statistics [4]. Thus, each
edit begins in a short unstable phase. Persistent Adam avoids fully restarting this
process and gives the optimizer non-zero moment estimates from the first step of
the next edit.
The role of the first moment m is less clear. The first moment stores the
average gradient direction. This can be useful when consecutive edits are similar,
because the previous direction may still point toward a useful area of the parameter
space. However, if consecutive edits are unrelated, the old direction can become
misleading. In this case, carrying m forward may bias the optimizer toward a di-
rection that is not useful for the new fact. For this reason, the second moment is the
main component that is expected to improve stability.
The method may also affect generalization and locality, but these effects are
less direct. The edit loss is optimized mainly on the target prompt, so improved
reliability is the most natural expected effect. Generalization to paraphrases may
improve if more stable optimization finds a better local solution for the edited fact.
Locality may improve if the persisted second moment makes generally smaller up-
dates or we happen to have estimates of second moment aligned with sensitive pa-
rameters for original model (with respect to distribution it was trained on).2.2.2. Integration with WISEPersistent Adam is integrated into WISE without changing the main editing
mechanism. The method does not add a new loss term, does not change the model
architecture, and does not modify the routing rule. It only changes how the optimizer
state is initialized before each edit and saved after each edit.
In WISE, edits are applied inside a restricted editable subspace. For this rea-
son, optimizer-state persistence is also restricted to the same editable shard. Opti-
mizer moments are not transferred between different shards. This keeps the opti-
mizer memory aligned with the WISE memory structure.
The full procedure is as follows:
24



### Page 4
Listing 1 – WISE editing with shard-wise Adam stateRequire: Initial model f0, edit stream Dedit, irrelevant set Dirr, mask ratio ρ, number
of subspaces nGenerate n random masks with ratio ρInitialize Adam states (mj , vj ) ← (0, 0) for each subspace jfor each edit ei ∈ Dedit doLet j be the current WISE memory subspace
Edit the side memory in subspace j using Adam with (mj , vj )Save the updated Adam state (mj , vj ) for subspace jUpdate the activation threshold θif all subspaces of the side memory are full thenMerge subspaces into the side memory with Ties-Merge
Move to a new side-memory copy if using WISE-Retrieveelse if subspace j is full thenMove to the next subspaceend if
end for
return fThe reset-state baseline can be seen as a special case of this algorithm where
the loaded state is always replaced by zeros before each edit:m(ri) ← 0, v(ri) ← 0. (33)
Persistent Adam removes this reset. Therefore, the optimizer can accumulate infor-
mation about previous edits and use it to reduce harmful updates during later edits.
Overall, Persistent Adam is a small but important modification of the sequen-
tial editing process. It treats optimizer state as part of the editing history, not as
temporary information that should be discarded after every fact. This makes it suit-
able for sequential knowledge editing, where the model must preserve many earlier
edits while continuously receiving new ones.2.3. Joint optimizationAnother part of the proposed solution is joint optimization of several facts
within one editing step. This idea is motivated by recent observations that part of
the instability in fine-tuning-based model editing may come from the depth-first
editing protocol, where each fact is optimized separately before moving to the next
one [12]. Related batch-editing methods, such as MEMIT or UltraEdit, also show
25



### Page 5
that several factual associations can be inserted into a model at the same time [23,
40].
In the standard sequential editing setting, a knowledge editing method can be
viewed as an editing function E. Given a sequence of edits, the model parameters
are updated after each individual fact:θi = E(θi−1, ei), i = 1, . . . , T, (34)
where ei = (xi, y∗i ) is a single factual edit, xi is the edit prompt, and y∗i is the desired
target answer.
In this work, we extend this formulation by allowing each editing step to con-
tain a small batch of facts instead of only one fact. LetBi = {(xi,j , y∗i,j )}mij=1 (35)
be a batch of mi facts edited at step i. The update rule then becomesθi = E(θi−1, Bi), i = 1, . . . , K, (36)
where K is the number of editing steps and K < T when some edits are grouped
together. The pipeline outline is presented in figure 3,
Listing 2 presents the proposed WISE-based joint optimization procedure.
The algorithm follows the original WISE editing pipeline, but replaces single-fact
updates with batch updates. At each step, a small group of facts is optimized jointly
inside the current editable subspace. If the current subspace does not have enough
free capacity for the whole batch, the batch is split: the first part is edited in the
current subspace, and the remaining facts are edited in the next subspace.
The goal of this formulation is not to remove the sequential nature of the task.
Unlike methods that optimize all facts at once [12, 23], we still process edits over
time. However, instead of applying the editing operator to one fact at a time, we
apply it to a small group of facts. This creates an intermediate setting between purely
sequential editing and full batch editing.
We expect this strategy to improve stability for two reasons. First, optimizing
several facts jointly can reduce the number of parameter updates, which may reduce
the chance that later updates overwrite earlier ones. Second, more controversial, but
26

</file>

<file name="thesis__p0026-0030.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
Figure 3 – Difference between original WISE pipeline and proposed sequential
joint optimization pipeline.
possibly plausible, is the fact of joint optimization itself. Specifically, for selected
facts, instead of layering updates for them on top of each one, we make a single up-
date for all facts from this group at once with some middle ground gradient direction.
But this also can lead to gradient conflicts if the facts’ gradients are not aligned in
space [2]. These conflicts will lead to less effective updates for some specific facts
inside the group. In our experiments we usually use small sizes of groups (around
10 facts) and the parameter subspace is about 20% of FFN layer inside LLM, so we
expect conflict to be seldom or not expressive.2.4. ConclusionThis chapter described the methodological basis of this thesis. The starting
point is WISE, a lifelong knowledge editing method that separates pretrained knowl-
edge from edited knowledge by using a side memory and an activation-based rout-
ing mechanism. Moreover, edited knowledge is separated by subspaces inside side
memory. This design makes WISE suitable for sequential editing. However, WISE
can still suffer from forgetting when many edits are applied over time.
To address this issue, this thesis proposes Persistent Adam as a lightweight
modification to the WISE editing pipeline. Instead of resetting Adam’s optimizer
27



### Page 2
Listing 2 – WISE editing with sequential joint optimizationRequire: Initial model f0, edit stream Dedit, irrelevant set Dirr, mask ratio ρ, number
of subspaces n, batch size bGenerate n random masks with ratio ρSplit the edit stream into ordered batchesB = {B1, B2, . . . , BK }, Bi ⊂ Dedit, |Bi| ⩽ bfor each batch Bi ∈ B doLet j be the current WISE memory subspaceif batch Bi does not fit into subspace j thenSplit Bi according to the free capacity of subspace jend ifInitialize a fresh optimizer for the current batch part
Optimize the side memory in subspace j on all facts assigned to subspace jjointly
Apply the gradient mask of subspace j during optimization
Update the activation threshold θ using the edited facts in Biif all subspaces of the side memory are full thenMerge subspaces into the side memory with Ties-Merge
Move to a new side-memory copy if using WISE-Retrieveelse if subspace j is full thenMove to the next subspaceend if
end for
return fstate before every new fact, Persistent Adam carries the first and second moment
estimates across consecutive edits within the same editable shard. The main moti-
vation is that the second moment can act as a soft importance signal for parameters
that were strongly affected by previous edits. By reducing future update sizes on
such parameters, Persistent Adam may make later edits less destructive to earlier
ones. This approach does not change the WISE architecture, loss function, rout-
ing mechanism, or masking strategy. It only changes how optimization history is
handled during sequential editing.
The chapter also introduced joint optimization as a second strategy for improv-
ing stability. Rather than editing one fact at a time, several facts can be grouped into
a small batch and optimized together. This creates an intermediate setting between
fully sequential editing and full batch editing. Joint optimization may reduce forget-
28



### Page 3
ting by decreasing the number of separate update steps and by allowing the editor
to find parameter changes that satisfy multiple facts at once. At the same time, it
introduces a possible trade-off, because facts in the same batch may have conflicting
gradients.
Together, Persistent Adam and joint optimization aim to improve the stabil-
ity of sequential knowledge editing without replacing the underlying WISE frame-
work. Persistent Adam focuses on preserving useful optimization history across
edits, while joint optimization changes the granularity at which edits are applied.
29



### Page 4
CHAPTER 3. IMPLEMENTATION DETAILS
3.1. Code ImplementationThe implementation is based on the original repository used for the WISE
algorithm [45]. However, the original code was substantially refactored, since its
general-purpose structure introduced unnecessary complexity for the experimental
setting considered in this work.
The rewritten implementation removes unused knowledge editing methods
and keeps only the components required for the proposed experiments. It also adds
support for batched editing, simplifies the structure of the main functions, and in-
troduces TensorBoard logging for tracking losses and evaluation metrics during
training. These changes make the code easier to inspect, debug, and extend for se-
quential knowledge editing experiments.3.2. Data PreparationEach factual record is represented as a JSON item with the fields question,subject, object, and answer. During training, only the question andanswer fields are used directly. The subject and object fields are kept as
metadata and are used for analysis, filtering, and additional inspection of the edited
facts.
To increase context diversity, each question–answer pair is augmented fol-
lowing the strategy used in WISE. Instead of creating manual paraphrase templates,
we prepend random prefix tokens to the original question. For each edit query, ten
random token sequences of length 10 are generated by the original language model
and used as prefixes, while the target answer is kept fixed. As a result, the same
factual edit is shown to the model in several different contexts. This reduces the de-
pendence of the edit on a single fixed prompt and makes the training setting closer to
factual recall under varied input conditions. The resulting prompts are also wrapped
with the corresponding instruction chat template of the edited model, so that training
inputs follow the same format as instruction-tuned inference.3.3. Experimental ProtocolThe experimental setting is sequential editing. Facts are edited one by one,
and each new edit is applied to a model that already contains all previous edits. This
setup is used to study whether later edits damage the facts introduced earlier.
30



### Page 5
For each run, facts are sampled randomly from the available dataset. Unless
stated otherwise, each experiment is repeated with ten random seeds. This reduces
the dependence of the results on a single sampled sequence and helps account for
the influence of edit order.
Learning rates are selected using a preliminary sweep. For each candidate
learning rate, experiments are run with three random seeds. For Adam-like optimiz-
ers, the following values are tested:3 · 10−5, 10−4, 3 · 10−4, 10−3, 3 · 10−3.For SGD, the following values are tested:3 · 10−2, 10−1, 3 · 10−1, 1.0, 2.0.The best learning rate from this sweep is then used in the main experiments.
Unless stated otherwise, all metrics are reported for the final model after the
full sequence of facts has been edited. This protocol focuses on the final stability of
the edited model, which is the central property studied in this work.
Exact hyperparameters used in experiments are presented in tables 1 and 2.
Table 1 – Hyperparameter settings for experiments without joint optimization
Dataset Optimizer LR Activation ratio Alpha Beta Densities Gamma Grad. iterations Mask ration Merge frequency New shard frequency Norm constraint Target layerLlama-3.1-8B-Instructzsre SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projzsre Adam 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projwikibig SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projwikibig Adam 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projMistral-7B-Instruct-v0.3zsre SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projzsre Adam 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projwikibig SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projwikibig Adam 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projQwen-2.5-7B-Instructzsre SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projzsre Adam 1 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projwikibig SGD 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projwikibig Adam 1 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_proj
Table 2 – Hyperparameter settings for experiments with joint optimization
Dataset Optimizer Batch size LR Activation ratio Alpha Beta Densities Gamma Grad. iterations Mask ration Merge frequency New shard frequency Norm constraint Target layerLlama-3.1-8B-Instructzsre SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projzsre Adam 10 1 · 10−3 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projwikibig SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projwikibig Adam 10 1 · 10−3 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[29].mlp.down_projMistral-7B-Instruct-v0.3zsre SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projzsre Adam 10 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projwikibig SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projwikibig Adam 10 3 · 10−4 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers[27].mlp.down_projQwen-2.5-7B-Instructzsre SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projzsre Adam 10 1 · 10−3 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projwikibig SGD 10 1.0 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_projwikibig Adam 10 1 · 10−3 0.88 5.0 10.0 0.53 10.0 40 0.2 1000 500 1.0 model.layers.23.mlp.down_proj
31

</file>

<file name="thesis__p0031-0035.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
3.4. Hardware and PrecisionAll experiments are performed using bfloat16 precision. The experiments
are run on NVIDIA H100 PCIe and NVIDIA L40S GPUs, depending on hardware
availability. The use of two GPU types was caused by limited access to the primary
hardware.
The memory requirements of the editing procedure are deter-
mined not only by the base model, but also by the additional tensors
introduced by the WISE adapter. For Qwen2.5-7B, the edited layer
is model.layers.23.mlp.down_proj.weight, whose shape is3584 × 18944. Thus, the layer contains 67,895,296 parameters. Under bfloat16precision, one copy of this tensor occupies approximately 129.5 MiB of GPU mem-
ory. The implementation stores three copies of the edited layer simultaneously: the
current merged layer, the original layer, and the currently optimized shard. During
optimization, one additional gradient tensor is allocated for the optimized shard,
which requires another 129.5 MiB. In addition, the binary activation mask is stored
as an int64 tensor and occupies approximately 518.0 MiB. Therefore, the total
memory directly associated with editing one layer when using plain SGD is3 · 129.5 + 129.5 + 518.0 = 1036.0 MiB ≈ 1.01 GiB.Since one copy of the layer is already part of the loaded base model, the additional
VRAM overhead introduced by single-layer editing with plain SGD is approxi-
mately2 · 129.5 + 129.5 + 518.0 = 906.5 MiB.Plain SGD is the most memory-efficient optimizer considered here, since it is used
without momentum and therefore does not allocate optimizer-state tensors beyond
the gradient of the edited shard. By contrast, Adam-like optimizers maintain first-
and second-moment estimates for the optimized parameters. Assuming these states
are stored in bfloat16, they add two additional tensors of the same size as the
edited layer,2 · 129.5 = 259.0 MiB.32



### Page 2
Consequently, for Adam or persisted Adam, the expected additional VRAM over-
head rises to approximately906.5 + 259.0 = 1165.5 MiB ≈ 1.14 GiB,while the total memory directly associated with the edited layer becomes1036.0 + 259.0 = 1295.0 MiB ≈ 1.26 GiB.These estimates exclude activations, logits, temporary CUDA buffers, and other
runtime overheads, but provide the expected memory cost of the single-layer editing
mechanism itself.
To improve reproducibility, each run stores the random seed, sampled facts,
hyperparameters, editing method, model name, and computed metrics. Full bitwise
reproducibility across different GPU models is not assumed, even when the same
seed and configuration are used [31, 32].
For this reason, each experiment is evaluated using multiple random seeds,
and both the mean and standard deviation are reported. This makes the comparison
less sensitive to randomness from data order, initialization of optimizer states, and
hardware-level numerical differences.3.5. ConclusionThis chapter described the practical implementation of the experimental
framework used in this work. The original WISE codebase was refactored to re-
move unnecessary components, simplify the editing pipeline, and support the re-
quirements of sequential knowledge editing experiments. The resulting implemen-
tation is more focused, easier to inspect, and better suited for controlled comparisons
between editing settings.
The chapter also described the data preparation procedure, where each factual
record is converted into multiple prompt variants to reduce dependence on a single
wording. This design makes the edits less tied to exact surface forms and provides
a more realistic evaluation setting for factual recall.
Finally, the experimental protocol and hardware setup were presented. The
experiments are based on sequential editing, multiple random seeds, preliminary
learning-rate selection, and final-model evaluation. Since the experiments are run
on different GPU types and full bitwise reproducibility is not assumed, results are
33



### Page 3
reported using both means and standard deviations. Together, these implementation
choices provide a consistent and reproducible basis for evaluating the stability of
edited facts in the following experiments.
34



### Page 4
CHAPTER 4. EXPERIMENTS
4.1. DataWe use two datasets that are widely used in knowledge editing experiments:
WikiBigEdit and ZsRE. WikiBigEdit contains factual updates based on Wikidata
changes [41], while ZsRE provides question-answer facts based on relations be-
tween entities [44]. These datasets are used as sources of facts that are being edited
by our knowledge editor.
Since recent language models may already know many facts from these
datasets, we use older models in the experiments. This reduces the probability that
the target fact is already stored in the model before editing. The exact models are
described in Section 4.2.
For each dataset, we sample up to 1000 facts for editing. Each fact is treated
as one edit and contains an input prompt together with the target answer that the
model should produce after editing. For locality evaluation, we sample additional
prompts from the target dataset excluding facts, which are in editing set. As was
discussed in section 1.2, target answers for locality are evaluated online for each
LLM specifically before editing.
All samples are selected with a fixed random seed. For each dataset, the same
edit order is used for all compared methods (this is ensured by fixed random seeds).
This makes the comparison fair, because knowledge editing methods could be af-
fected by the order of incoming edits.
Table 3 shows examples of samples used in the experiments.4.2. ModelsThis work focuses on instruction-tuned large language models
from the 7B–8B parameter range: Qwen2.5-7B-Instruct [33, 34],Mistral-7B-Instruct-v0.3 [28], and Llama-3.1-8B-Instruct[27, 37]. These models were selected because they provide a practical balance
between experimental cost and model capability. They are small enough to run
repeated knowledge editing experiments with available hardware, but still strong
enough to show meaningful behavior in factual recall, instruction following, and
sequential editing.
The selected models also represent different model families and training
pipelines. Qwen2.5-7B-Instruct belongs to the Qwen2.5 model family and is re-
leased as an instruction-tuned 7B-class model [33, 34]. Mistral-7B-Instruct-v0.3 is
35



### Page 5
Table 3 – Examples of editing samples from the datasets
Dataset Prompt Target answer Type
WikiBigEdit In which geographic area
is Dimorphosciadium
shenii found?
Xinjiang Edit
WikiBigEdit Where is Dimorphoscia-
dium shenii typically lo-
cated geographically?
Xinjiang Rephrase
ZsRE Which was the position
that Karin Scheele held?
member of the Senate of
France
Edit
ZsRE Which position did Karin
Scheele hold?
member of the Senate of
France
Rephrase
WikiBigEdit What military rank did
Robert Crippen achieve?
— (evaluated for each
model separately)
Locality
ZsRE Which is the world’s
largest company in terms
of revenue?
— (evaluated for each
model separately)
Locality
an instruction-tuned version of Mistral-7B-v0.3, with support for the v3 tokenizer
and function calling [28]. Llama-3.1-8B-Instruct is part of the Llama 3.1 model
family and is optimized for multilingual dialogue use cases [27, 37]. This diversity
is important because the proposed method should not be evaluated only on a single
architecture or a single pretraining setup.
Overall, the 7B–8B instruction-tuned model class is a suitable test bed for
this thesis. It makes the experiments computationally feasible while keeping the
evaluation close to real use cases where users apply knowledge editing to capable
open-weight language models.4.3. Persisted Adam experimentsIn this section, we evaluate the effect of Adam persistence in sequential
knowledge editing. The main results are reported for ZsRE in Table 4 and for Wik-
iBigEdit in Table 5. We compare three variants: WISE with SGD, WISE with Adam,
and WISE with Adam using the proposed persistence mechanism.
For small numbers of edited facts, especially for K = 1 and K = 10, the
difference between the methods is usually small. In many cases, all methods already
achieve high scores, so catastrophic forgetting is not yet strong enough to clearly
separate them. Another possible reason is the higher variance of results when the
number of edited facts is small.
36

</file>

<file name="thesis__p0036-0040.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
The benefit of Adam persistence becomes more visible as the number of facts
increases. On ZsRE, the proposed method gives the best average score for all three
models at K = 1000. For example, on Qwen-2.5-7B-Instruct, the average score
improves from 0.681 for standard Adam and 0.664 for SGD to 0.838 with Adam
persistence. A similar pattern is observed for Mistral-7B-Instruct-v0.3 and Llama-
3.1-8B-Instruct, where Adam persistence reaches average scores of 0.942 and 0.926,
respectively. These results suggest that reusing the optimizer state helps the method
preserve earlier edits better during long editing sequences.
The results on WikiBigEdit show a similar trend. At K = 1000, Adam persis-
tence achieves the best average score for all three models. The improvement is espe-
cially clear for Mistral-7B-Instruct-v0.3 and Llama-3.1-8B-Instruct. For Qwen-2.5-
7B-Instruct, Adam persistence strongly improves reliability and generalization, al-
though locality becomes lower than for the baselines. This indicates that the method
can improve edit retention, but may sometimes introduce a trade-off with locality.
The tables report results only for a coarse grid of K ∈ {1, 10, 100, 1000}.
To better understand the dynamics of sequential editing, we addi-
tionally evaluated Qwen-2.5-7B-Instruct on ZsRE using a finer grid:K ∈ {1, 10, 20, 50, 100, 200, 300, 400, 500, 1000}. The results are shown in
Figure 4. Adam persistence consistently outperforms the baselines in reliability
and generalization, especially when the number of edits becomes large. However,
the curves still decrease as K grows. Therefore, Adam persistence should not be
viewed as a complete solution to catastrophic forgetting. Instead, it is a useful
mitigation technique that improves stability during longer editing sequences.
Table 4 – Experiment results for Persisted Adam on ZsRE
Method K = 1 K = 10 K = 100 K = 1000Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± StdQwen-2.5-7B-InstructWISE (SGD) 1.000 0.843 1.000 0.948 ± 0.058 0.913 0.837 1.000 0.917 ± 0.050 0.825 0.741 1.000 0.855 ± 0.025 0.554 0.516 0.923 0.664 ± 0.028
WISE (Adam) 1.000 1.000 1.000 1.000 ± 0.000 0.831 0.793 1.000 0.874 ± 0.086 0.876 0.800 1.000 0.892 ± 0.020 0.555 0.501 0.985 0.681 ± 0.015WISE (Adam w/ persistence) 1.000 1.000 1.000 1.000 ± 0.000 0.919 0.869 1.000 0.929 ± 0.063 0.969 0.945 1.000 0.971 ± 0.014 0.803 0.733 0.977 0.838 ± 0.051
Mistral-7B-Instruct-v0.3WISE (SGD) 0.900 0.900 1.000 0.933 ± 0.211 0.920 0.894 1.000 0.938 ± 0.055 0.945 0.913 1.000 0.953 ± 0.033 0.845 0.797 1.000 0.880 ± 0.021
WISE (Adam) 0.900 0.900 1.000 0.933 ± 0.211 0.946 0.922 1.000 0.956 ± 0.034 0.984 0.977 1.000 0.987 ± 0.010 0.856 0.805 0.999 0.887 ± 0.040WISE (Adam w/ persistence) 0.900 0.900 1.000 0.933 ± 0.211 0.960 0.946 1.000 0.968 ± 0.026 0.983 0.974 1.000 0.985 ± 0.010 0.932 0.894 0.999 0.942 ± 0.023
Llama-3.1-8B-InstructWISE (SGD, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.755 0.734 1.000 0.830 ± 0.079 0.603 0.579 1.000 0.727 ± 0.040 0.655 0.609 1.000 0.755 ± 0.017
WISE (Adam) 1.000 1.000 1.000 1.000 ± 0.000 0.748 0.726 1.000 0.825 ± 0.076 0.906 0.862 1.000 0.923 ± 0.026 0.797 0.750 1.000 0.849 ± 0.046WISE (Adam w/ persistence) 1.000 1.000 1.000 1.000 ± 0.000 0.782 0.761 1.000 0.847 ± 0.087 0.937 0.913 1.000 0.950 ± 0.019 0.908 0.871 1.000 0.926 ± 0.016
4.3.1. ForgettingIn this section, we analyze forgetting during sequential editing. The experi-
ments were conducted on ZsRE using Qwen2.5-7B. Due to the high computational
37



### Page 2
Table 5 – Experiment results for Persisted Adam on WikiBigEdit
Method K = 1 K = 10 K = 100 K = 1000Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± StdQwen-2.5-7B-InstructWISE (SGD) 1.000 0.960 0.950 0.970 ± 0.064 0.955 0.885 0.997 0.946 ± 0.048 0.842 0.756 1.000 0.866 ± 0.014 0.595 0.551 0.876 0.674 ± 0.028
WISE (Adam) 1.000 0.960 1.000 0.987 ± 0.042 0.939 0.854 0.995 0.929 ± 0.039 0.911 0.822 1.000 0.911 ± 0.019 0.627 0.570 0.797 0.665 ± 0.029WISE (Adam w/ persistence) 1.000 0.960 1.000 0.987 ± 0.042 0.941 0.889 0.995 0.942 ± 0.041 0.975 0.917 0.998 0.963 ± 0.008 0.852 0.767 0.687 0.768 ± 0.041
Mistral-7B-Instruct-v0.3WISE (SGD) 1.000 0.900 0.725 0.875 ± 0.143 0.978 0.910 0.934 0.941 ± 0.056 0.940 0.890 1.000 0.943 ± 0.054 0.857 0.791 1.000 0.883 ± 0.030
WISE (Adam) 1.000 0.900 1.000 0.967 ± 0.105 0.954 0.905 0.993 0.951 ± 0.056 0.989 0.956 1.000 0.982 ± 0.008 0.899 0.829 1.000 0.909 ± 0.034WISE (Adam w/ persistence) 1.000 0.900 1.000 0.967 ± 0.105 0.950 0.899 0.991 0.947 ± 0.046 0.989 0.954 1.000 0.981 ± 0.008 0.966 0.909 1.000 0.958 ± 0.008
Llama-3.1-8B-InstructWISE (SGD) 1.000 0.960 0.900 0.953 ± 0.109 0.799 0.754 1.000 0.851 ± 0.090 0.696 0.662 1.000 0.786 ± 0.044 0.653 0.609 1.000 0.754 ± 0.015
WISE (Adam) 1.000 0.910 0.920 0.943 ± 0.126 0.844 0.822 1.000 0.889 ± 0.070 0.933 0.874 1.000 0.936 ± 0.042 0.869 0.801 1.000 0.890 ± 0.015WISE (Adam w/ persistence) 1.000 0.910 0.920 0.943 ± 0.126 0.880 0.845 1.000 0.909 ± 0.040 0.962 0.928 1.000 0.963 ± 0.021 0.945 0.884 1.000 0.943 ± 0.007Figure 4 – Fine-grained sequential editing results on ZsRE for
Qwen-2.5-7B-Instruct. The plots show reliability, generalization, and locality as
the number of edited facts increases. Adam persistence improves stability
compared with standard Adam and SGD, but the decrease in reliability and
generalization shows that catastrophic forgetting is only mitigated, not fully
removed.
cost, we used only three random seeds. Measuring forgetting is more expensive
than measuring edit success, because after each edit step it requires evaluating all
previously edited facts. Thus, the number of additional forward passes grows up toO(n) per step and O(n2) over the full editing sequence.
Figure 5 shows the forgetting matrices for WISE with standard Adam and
WISE with Adam using persistent optimizer state. The y-axis corresponds to the
edited fact, while the x-axis corresponds to the edit step at which this fact is re-
evaluated. Therefore, each cell shows how much the model forgot fact i after later
edit step j. Only the upper triangular part of the matrix is shown, since a fact can
be evaluated for forgetting only after it has already been edited. Lower values cor-
respond to lower forgetting.
The results show that Adam with persistence leads to more stable behavior
during sequential editing. In both reliability and generalization forgetting matrices,
the persistent version contains fewer high-forgetting regions and the overall intensity
of forgetting is lower. This means that keeping optimizer state between consecutive
38



### Page 3
edits helps reduce interference between later and earlier edits. The effect is espe-
cially visible in the generalization setting, where standard Adam produces several
strong horizontal forgetting bands, while the persistent variant keeps most values
close to zero.
Overall, these results support the main hypothesis that optimizer-state persis-
tence can improve stability in sequential knowledge editing. Although the experi-
ment is limited to three seeds because of computational cost, the observed difference
is consistent across both reliability and generalization forgetting.Figure 5 – Forgetting matrices for WISE with standard Adam and Adam with
persistent optimizer state on ZsRE using Qwen2.5-7B. Rows correspond to edited
facts and columns correspond to edit steps. Darker values indicate lower
forgetting. Adam with persistence shows lower forgetting for both reliability and
generalization.4.3.2. Updates at important parametersIn this section, we study the main hypothesis of the proposed method: persist-
ing Adam’s second-moment state helps preserve parameters that are important for
previously edited facts. The intuition is that if a parameter received large gradients
during an earlier edit, its accumulated second moment becomes larger. As a result,
Adam reduces the effective step size for this parameter in later edits, which may
limit destructive changes and reduce forgetting.
39



### Page 4
Direct comparison of updates after long edit sequences is difficult, because
different methods may move the model into different regions of the loss landscape.
To make the comparison controlled, we use a branching protocol. The protocol is
organized as follows:
— First, fact i is edited using the baseline method.
— After this edit, the model parameters are saved together with the second-
moment Adam state vi.
— Then, fact i+1 is edited twice from exactly the same saved model parameters.
— In the first branch, the baseline method is used with a fresh optimizer state.
— In the second branch, persisted Adam is used and the optimizer reuses the
saved second-moment state vi.
This protocol ensures that both branches start from the same model and learn
the same next fact. Therefore, the comparison focuses only on the effect of reusing
the second-moment state.
We estimate parameter importance for fact i at the branching point, after facti has been edited and before fact i+1 is applied. Let θi be the parameters after
editing fact i, and let Xi be the set of prompt variants for this fact. We use two
importance scores. The first one is the empirical diagonal Fisher, computed from
the log-likelihood of the desired target answer y∗i :̂F(i)j = 1|Xi|∑x∈Xi( ∂
∂θjlog pθi (y∗i | x))2, (37)
where j denotes a parameter coordinate. A larger value means that the prediction
for the edited fact is more sensitive to changes in this parameter.
The second score is the average squared gradient over the optimization trajec-
tory for fact i. If g(i)t = ∇θL(i)(θt) is the gradient at step t, and Si is the number of
optimization steps, then̂G(i)j = 1Si
Si∑t=1(g(i)t,j)2. (38)
This score is especially relevant for our method, because Adam’s second moment is
also based on squared gradients.
To measure whether important parameters are changed more or less during the
next edit, we compare update magnitudes for fact i+1. Let ∆θ be the total parameter
update during this edit. For an importance score sj ∈ {̂ F(i)j ,̂ G(i)j }, let Mp be the top-
40



### Page 5
Figure 6 – Update concentration for Fisher-based importancê F(i) and
gradient-based importancê G(i). Each point compares the ratio Rp from Eq. 39) for
standard Adam and persisted Adam, with separate panels for p ∈ {10%, 1%}.
Points below the diagonal correspond to smaller relative updates under persisted
Adam.p fraction of parameters by importance, where p ∈ {0.1, 0.01}, and let ¯Mp be the
remaining parameters. We defineRp =1|Mp|∑j∈Mp |∆θj |1| ¯Mp|∑j∈ ¯Mp |∆θj |. (39)
If Rp > 1, then the method updates important parameters more strongly than the
rest. If Rp < 1, then these parameters are updated less.
Figure 6 shows that persisted Adam usually produces smaller values of Rpthan standard Adam. This means that reusing the second-moment state reduces up-
dates on parameters that were important for the previous fact. The effect is visible
for both importance scores, but it is strongest for the most important parameters. In
particular, for Fisher-based importance, persisted Adam may still give R0.1 > 1 for
the top-10% mask, but for the stricter top-1% mask the ratios are mostly below 1.
This suggests that the method mainly protects the most sensitive coordinates.
We also analyze update magnitudes across the full importance distribution.
For this, parameters are split into four quantile bins according to either̂ F(i) or̂ G(i):[0, 50%), [50, 90%), [90, 99%), and [99, 100%]. For each bin, we report the median
absolute update median(|∆θj |) while editing fact i+1.
41

</file>

<file name="thesis__p0041-0045.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
Figure 7 – Median absolute update magnitudes |∆θj | within importance quantile
bins. Importance is defined by average squared gradientŝ G(i) and empirical Fisher̂F(i). Importance is computed after editing fact i, while updates are measured
during the edit of fact i+1.
Figure 7 shows that the two methods behave almost identically for low-
importance parameters. However, the difference grows in higher-importance bins,
with the largest gap in the top 1% of parameters. Therefore, persisted Adam does
not simply reduce all updates uniformly. Instead, it selectively dampens updates to
parameters that are most important for the previous fact, which supports the stability
mechanism behind the proposed method.4.3.3. Second-moments overlap with important weightsThe previous analysis showed that persisted Adam reduces updates on param-
eters that are important for earlier facts. We now try to evaluate whether Adam’s
second-moment estimate itself overlaps with Fisher-important parameters. This is
important because the proposed method uses the saved second moment vt as a soft
proxy for parameter importance.
For each edited fact, we compare the ranking induced by Adam’s second mo-
ment ˆvj with the ranking induced by the empirical diagonal Fisher̂ Fj . Let Vp be
the top-p fraction of editable parameters by ˆvj , and let Fp be the top-p fraction by
empirical Fisher. We report three overlap metrics:
Recallp = |Vp ∩ Fp|
|Fp| , (40)
Jaccardp = |Vp ∩ Fp|
|Vp ∪ Fp|, (41)
42



### Page 2
and lift over random selection,
Liftp = Recallpp . (42)
The lift normalizes recall by the overlap expected from two random top-p sets. Thus,
Liftp = 1 corresponds to random overlap, while values larger than 1 indicate that
high-second-moment coordinates recover Fisher-important coordinates more often
than chance.
Table 6 shows that the overlap is consistently far above random for all eval-
uated models and top fractions. For the top-1% Fisher- important parameters, the
top-ˆv parameters recover 27.3% of them for Llama-3.1-8B, 17.6% for Mistral-7B,
and 38.2% for Qwen2.5-7B. Since random selection would recover only 1%, these
correspond to lift values of 27.34, 17.56, and 38.24, respectively. The effect remains
visible even for the stricter top-0.1% tail, where recall is still between 14.7% and34.0%, more than two orders of magnitude above random chance.
The Jaccard values are lower than recall, which is expected because exact
agreement between two very small top-parameter sets is a stricter criterion. How-
ever, the consistent recall and lift results show that the overlap is not caused by
random ranking noise. The strongest overlap is observed for Qwen2.5-7B, while
Mistral-7B shows a weaker but still clearly non-random pattern.
Table 6 – Overlap statisticsModel Fraction of parameters Lift Recall, % Jaccard Number of facts
Llama-3.1-8B 10% 4.33 ± 0.08 43.3 ± 0.8 0.279 100
Llama-3.1-8B 1% 27.34 ± 0.84 27.3 ± 0.8 0.161 100
Llama-3.1-8B 0.1% 243.92 ± 9.40 24.4 ± 0.9 0.142 100
Mistral-7B 10% 2.78 ± 0.07 27.8 ± 0.7 0.163 100
Mistral-7B 1% 17.56 ± 0.80 17.6 ± 0.8 0.098 100
Mistral-7B 0.1% 146.73 ± 8.09 14.7 ± 0.8 0.081 100
Qwen2.5-7B 10% 4.11 ± 0.09 41.1 ± 0.9 0.262 100
Qwen2.5-7B 1% 38.24 ± 1.15 38.2 ± 1.2 0.243 100
Qwen2.5-7B 0.1% 339.75 ± 12.49 34.0 ± 1.2 0.211 100Figure 8 complements this top-set analysis by showing the full Fisher-
importance distribution. Parameters are grouped into Fisher quantile bins, and the
median second moment log10 ˆvj is reported within each bin. The increasing trend
shows that coordinates with higher Fisher importance also tend to have larger Adam
second-moment estimates.
43



### Page 3
Figure 8 – Median Adam second moment within empirical-Fisher quantile bins.
Parameters are grouped by empirical Fisher importance after editing a fact. The
y-axis shows the median log10 ˆvj within each bin.
Overall, these results support the interpretation of Adam’s second moment as
a noisy but useful proxy for Fisher-like parameter importance. They do not imply
that ˆvj is equivalent to curvature or Fisher information. Instead, they show that
coordinates with large second moments are strongly enriched for coordinates that
empirical Fisher identifies as important for the edited fact. This provides empirical
support for the main mechanism of Persistent Adam, that reusing vt can reduce future
updates on parameters that are likely to be sensitive for previously edited knowledge.4.3.4. Adam moments ablationIn this section, we study the importance of persisting different parts of the
Adam optimizer state during sequential editing. The experiments are conducted on
Qwen-2.5-7B using the ZsRE dataset. We compare four variants: resetting both
Adam moments after each edit, persisting only the first moment mt, persisting only
the second moment vt, and persisting both moments.
Figure 9 shows the performance for different numbers of sequential edits k.
The results suggest that the second moment vt is the main source of the stability
improvement. Persisting only vt gives almost the same performance as persisting
both moments, and the two curves are nearly identical across the whole sequence of
edits. In contrast, persisting only the first moment mt gives worse results and can
even perform worse than resetting the optimizer state completely.
This result is consistent with the intuition behind the two Adam moments. The
first moment mt stores a running average of previous gradients, so it represents an
update direction. In sequential knowledge editing, later edits may target facts that
are not related to earlier ones. In this case, the stored direction can become stale and
can move the optimization toward an irrelevant part of the parameter space. The
second moment vt, however, stores information about the scale of past gradients.
44



### Page 4
Figure 9 – Ablation of Adam state persistence on Qwen-2.5-7B using ZsRE. The
plot shows performance over k sequential edits when resetting the optimizer state
between edits, persisting only mt, persisting only vt, or persisting both moments.
This information is less tied to one specific edit direction and can therefore remain
useful across edits. Overall, the ablation shows that most of the benefit comes from
persisting vt, while persisting mt alone can be harmful.4.3.5. Persistence and learning rate warm-upAnother possible explanation for the effect of persisted Adam is related to
the early stage of Adam optimization. At the beginning of optimization, Adam has
only a small number of observed gradients, so its moment estimates can be noisy. If
optimizer statistics are preserved between edits, these estimates may become more
stable over time. A common way to reduce instability in the early optimization steps
is learning rate warm-up. Therefore, we compare persisted Adam with standard
Adam using linear learning rate warm-up.
In this experiment, each edit is optimized for 40 steps. We test two warm-up
settings: 5 warm-up steps and 10 warm-up steps. These variants are compared with
original Adam and with Adam using persisted optimizer state. This comparison
helps to check whether the benefit of persistence can be explained only by smoother
early optimization, or whether preserving optimizer statistics gives an additional
effect.
The results are shown in Figure 10. Learning rate warm-up has no significant
effect, compared to baseline Adam with no warmup, and it definitely doesn’t outper-
form persisted Adam. Persisted Adam keeps higher reliability and generalization for
all tested values of K. At the same time, locality stays close to 1.0 for all methods,
which means that the observed improvements are not caused by stronger interference
45



### Page 5
Figure 10 – Effect of learning rate warm-up compared with persisted Adam.
Experiments are evaluated on Qwen2.5-7B model and ZsRE dataset
with unrelated facts. These results suggest that the advantage of persisted Adam is
not only a warm-up effect or potential mitigation of estimates’ instability.4.3.6. Persistence applied to other methodsIn this section, we study whether Adam persistence is useful only for WISE
or can also improve other sequential editing methods. For this purpose, we apply
the same persistence mechanism to three additional methods: MEMOIR, LocFT-BF,
and FT-M. The results are shown in Table 7.
Table 7 – Results on FT-M, LocFT-BF and MEMOIR (ZsRE)
Method K = 1 K = 10 K = 100 K = 1000Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± StdQwen-2.5-7B-Instruct
MEMOIRSGD 1.000 0.750 0.959 0.903 ± 0.139 0.990 0.829 0.986 0.935 ± 0.023 0.942 0.778 0.924 0.882 ± 0.020 0.623 0.501 0.590 0.571 ± 0.332
Adam 1.000 0.750 0.982 0.911 ± 0.142 0.998 0.834 0.987 0.940 ± 0.024 0.956 0.798 0.897 0.883 ± 0.022 0.639 0.496 0.560 0.565 ± 0.328Adam w/ persistence 1.000 0.750 0.982 0.911 ± 0.142 0.987 0.832 0.976 0.932 ± 0.022 0.961 0.833 0.871 0.888 ± 0.017 0.673 0.558 0.520 0.584 ± 0.375
LocFT-BFAdam 0.967 0.922 0.957 0.949 ± 0.091 0.997 0.963 0.800 0.920 ± 0.028 0.922 0.866 0.756 0.848 ± 0.013 0.897 0.867 0.601 0.788 ± 0.012Adam w/ persistence 0.967 0.922 0.957 0.949 ± 0.091 0.997 0.963 0.800 0.920 ± 0.028 0.962 0.886 0.807 0.885 ± 0.018 0.903 0.782 0.722 0.802 ± 0.014
FT-MAdam 0.967 0.922 0.957 0.949 ± 0.091 0.910 0.850 0.750 0.837 ± 0.062 0.917 0.877 0.602 0.799 ± 0.027 0.880 0.852 0.388 0.707 ± 0.022Adam w/ persistence 0.967 0.922 0.957 0.949 ± 0.091 0.963 0.896 0.809 0.889 ± 0.044 0.963 0.883 0.808 0.885 ± 0.014 0.908 0.776 0.726 0.803 ± 0.012
Mistral-7B-Instruct-v0.3
MEMOIRSGD 0.682 0.538 1.000 0.740 ± 0.288 0.817 0.548 1.000 0.788 ± 0.052 0.841 0.550 1.000 0.797 ± 0.016 0.830 0.540 1.000 0.790 ± 0.006
Adam 0.682 0.538 1.000 0.740 ± 0.288 0.820 0.551 1.000 0.790 ± 0.050 0.849 0.555 1.000 0.801 ± 0.015 0.844 0.550 1.000 0.798 ± 0.006Adam w/ persistence 0.682 0.538 1.000 0.740 ± 0.288 0.820 0.551 1.000 0.790 ± 0.050 0.850 0.556 1.000 0.802 ± 0.016 0.855 0.552 1.000 0.802 ± 0.006
LocFT-BFAdam 0.967 0.967 1.000 0.978 ± 0.070 0.997 0.969 0.935 0.967 ± 0.016 0.914 0.854 0.768 0.845 ± 0.045 0.868 0.832 0.507 0.736 ± 0.021Adam w/ persistence 0.967 0.967 1.000 0.978 ± 0.070 0.997 0.969 0.935 0.967 ± 0.016 0.947 0.893 0.839 0.893 ± 0.032 0.943 0.900 0.676 0.839 ± 0.022
FT-MAdam 0.967 0.967 1.000 0.978 ± 0.070 0.742 0.718 0.719 0.726 ± 0.230 0.743 0.690 0.499 0.644 ± 0.216 0.448 0.416 0.093 0.319 ± 0.138Adam w/ persistence 0.967 0.967 1.000 0.978 ± 0.070 0.907 0.851 0.875 0.878 ± 0.041 0.947 0.890 0.821 0.886 ± 0.018 0.926 0.865 0.694 0.828 ± 0.022
Llama-3.1-8B-Instruct
MEMOIRSGD 0.909 0.864 0.959 0.911 ± 0.199 0.964 0.955 0.933 0.951 ± 0.041 0.954 0.887 0.789 0.877 ± 0.034 0.935 0.847 0.628 0.803 ± 0.015
Adam 0.909 0.909 0.982 0.933 ± 0.200 0.975 0.963 0.948 0.962 ± 0.039 0.989 0.948 0.770 0.902 ± 0.014 0.977 0.927 0.583 0.829 ± 0.008Adam w/ persistence 0.909 0.909 0.945 0.921 ± 0.204 0.964 0.951 0.894 0.937 ± 0.038 0.988 0.968 0.787 0.914 ± 0.019 0.981 0.945 0.619 0.848 ± 0.006
LocFT-BFAdam 0.967 0.900 0.897 0.921 ± 0.107 0.997 0.916 0.670 0.861 ± 0.017 0.953 0.920 0.555 0.809 ± 0.017 0.927 0.902 0.381 0.737 ± 0.006Adam w/ persistence 0.967 0.900 0.897 0.921 ± 0.107 0.997 0.916 0.670 0.861 ± 0.017 0.960 0.928 0.577 0.822 ± 0.018 0.949 0.920 0.532 0.800 ± 0.003
FT-MAdam 0.967 0.900 0.897 0.921 ± 0.107 0.969 0.937 0.602 0.836 ± 0.039 0.948 0.911 0.420 0.760 ± 0.019 0.902 0.868 0.172 0.647 ± 0.001Adam w/ persistence 0.967 0.900 0.897 0.921 ± 0.107 0.982 0.936 0.656 0.858 ± 0.032 0.966 0.935 0.563 0.821 ± 0.015 0.950 0.925 0.534 0.803 ± 0.002The results show that the effect of persistence depends strongly on the editing
method. For MEMOIR, the improvement is small. Across all three models, per-
46

</file>

<file name="thesis__p0046-0050.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
sisted Adam gives almost the same average score as regular Adam. The difference
becomes slightly positive for larger edit sequences, for example at K = 100 andK = 1000, but the gain remains limited. This suggests that MEMOIR already has
a relatively stable update mechanism, or that the carried optimizer statistics are less
useful in its parameter space. A possible explanation is that MEMOIR distributes
different facts over different memory parameters. As a result, the optimizer state
from previous edits may not always be aligned with the parameters that are impor-
tant for later edits.
The effect is stronger for LocFT-BF. For small edit sequences, persistence
gives the same result as Adam, because there is little history for the optimizer to
reuse. However, for larger values of K, persistence consistently improves the av-
erage score. For example, on Mistral-7B-Instruct-v0.3, the average score increases
from 0.845 to 0.893 at K = 100 and from 0.736 to 0.839 at K = 1000. Similar,
but smaller, gains are also observed for Qwen-2.5-7B-Instruct and Llama-3.1-8B-
Instruct. This indicates that optimizer-state persistence can improve stability even
when the editing method already uses a locality-preserving buffer.
The largest improvements are observed for FT-M. Without persistence, FT-M
degrades strongly as the number of edits grows, especially for Mistral-7B-Instruct-
v0.3, where the average score drops to 0.319 at K = 1000. With persistence,
the score increases to 0.828, which is close to the result of LocFT-BF with per-
sistence. Similar improvements are visible for Qwen-2.5-7B-Instruct and Llama-
3.1-8B-Instruct. This means that Adam persistence can make a simple fine-tuning
method much more stable during long edit sequences.
An important observation is that persisted FT-M often becomes competitive
with LocFT-BF, even though FT-M does not use an explicit buffer. This is especially
clear for large edit batches. For example, on Qwen-2.5-7B-Instruct at K = 1000,
persisted FT-M reaches an average score of 0.803, while persisted LocFT-BF reaches0.802. On Llama-3.1-8B-Instruct at the same K, the two methods also have almost
identical scores: 0.803 for persisted FT-M and 0.800 for persisted LocFT-BF.
We also observe unusually high locality for persisted FT-M and for LocFT-BF.
This is not typical for fine-tuning-based editing methods, which often improve relia-
bility at the cost of locality. One possible reason is that persistence changes the scale
and direction of accumulated updates. In additional inspection, we found that per-
sisted FT-M can produce smaller weight changes than the non-persisted version. For
47



### Page 2
example, on Qwen-2.5-7B-Instruct edited on 100 facts, the norm of the difference
between the final and base model is about 28% of the base-model norm for persisted
FT-M, compared with about 80% for regular FT-M. This supports the interpretation
that persistence helps reduce destructive parameter drift during sequential editing.
Overall, these results show that Adam persistence is not specific to WISE.
It gives the strongest benefit to standard fine-tuning, provides moderate gains for
buffered fine-tuning, and gives only small gains for MEMOIR. This pattern suggests
that persistence is most useful when consecutive edits update overlapping parame-
ters.4.4. Joint optimization resultsIn this section, we evaluate the effect of joint optimization on the stability
of sequential knowledge editing. Instead of applying WISE to one fact at a time,
we group facts into small batches and optimize all facts inside the batch during one
editing step. In these experiments, we use batch size 10 and compare it with the
standard non-batched setting. The results on ZsRE are shown in Table 8, and the
results on WikiBig are shown in Table 9.
The results support the main motivation behind joint optimization. WhenK = 10, the batched setting contains only one editing step, because all ten facts
are edited jointly. Therefore, this setting removes sequential overwriting inside the
evaluated edit set. As expected, this leads to very strong results for most Adam-
based configurations. For example, on ZsRE, WISE with Adam and batch size 10reaches an average score of 1.000 for Qwen and Llama, while the corresponding
non-batched variants obtain 0.874 and 0.825. A similar pattern is observed on Wik-
iBig, where batching improves the average score for Qwen from 0.929 to 0.987, and
for Llama from 0.889 to 0.995. This confirms that a large part of the degradation in
the non-batched setting comes from the sequential editing protocol itself.
For longer edit sequences, batching still improves stability in many cases, but
the effect becomes more model- and optimizer-dependent. The clearest improve-
ments are observed for Qwen with Adam. On ZsRE, WISE with Adam and batch
size 10 improves the average score from 0.892 to 0.954 at K = 100, and from 0.681to 0.791 at K = 1000. With persistence, the same comparison gives an improve-
ment from 0.838 to 0.871 at K = 1000. On WikiBig, the effect is even stronger at
the longest horizon. Adam with batching improves from 0.665 to 0.846, and Adam
with persistence improves from 0.768 to 0.902. These results show that joint op-
48



### Page 3
timization can reduce long-term forgetting when it is combined with a sufficiently
stable optimizer.
However, joint optimization is not uniformly beneficial. The SGD variants are
noticeably less stable. For Qwen, SGD with batch size 10 performs worse than non-
batched SGD on both datasets, especially at K = 1000. On ZsRE, the average score
decreases from 0.664 to 0.558, and on WikiBig it decreases from 0.674 to 0.612.
Possible explanation may come from observing loss dynamics, SGD often produces
unstable optimization trajectories, so grouping several facts into one update does
not necessarily improve the final edit quality. In this case, the problem is not only
sequential forgetting, but also the difficulty of optimizing the joint objective itself.
The results for Llama are also mixed. Batching gives very strong gains atK = 10, but at K = 100 and K = 1000 it is sometimes worse than the correspond-
ing non-batched Adam with persistence configuration. For example, on ZsRE atK = 100, Adam with persistence without batching reaches 0.950, while the batched
version reaches 0.887. On WikiBig, the same comparison gives 0.963 versus 0.893.
At K = 1000, the non-batched persistent variant also remains better than the batched
one on both datasets. This suggests that Llama may be more sensitive to the chosen
joint optimization hyperparameters. Therefore, the Llama results should be treated
as an important limitation rather than as a failure of the whole idea.
An additional analysis of per-fact losses did not show clear evidence of strong
gradient conflict inside the batches. In other words, the facts inside a batch usually
do not appear to directly compete with each other during optimization. This is im-
portant because it suggests that the weaker cases are not mainly caused by incom-
patible facts being optimized together.
Overall, the experiments show that joint optimization is a useful mechanism
for improving stability, especially for Adam-based editing and for Qwen and Mistral.
Its main benefit is that it reduces the number of sequential updates and allows several
facts to be fitted under one shared objective. At the same time, the results also
show that batching is not a universal fix. It works best when the optimizer is stable,
while SGD and some Llama configurations still suffer from degradation at longer
horizons. Thus, joint optimization should be viewed as a complementary stability
mechanism: it reduces sequential forgetting, but it still needs to be combined with
stable optimization and model-specific hyperparameter tuning.
49



### Page 4
Table 8 – Results on ZsRE for joint optimization experiments
Method K = 1 K = 10 K = 100 K = 1000Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± StdQwen-2.5-7B-InstructWISE (SGD, no batching) 1.000 0.843 1.000 0.948 ± 0.058 0.913 0.837 1.000 0.917 ± 0.050 0.825 0.741 1.000 0.855 ± 0.025 0.554 0.516 0.923 0.664 ± 0.028
WISE (SGD + batch size 10) 1.000 0.868 1.000 0.956 ± 0.059 0.902 0.805 1.000 0.902 ± 0.068 0.807 0.694 1.000 0.834 ± 0.031 0.348 0.328 1.000 0.558 ± 0.058
WISE (Adam, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.831 0.793 1.000 0.874 ± 0.086 0.876 0.800 1.000 0.892 ± 0.020 0.555 0.501 0.985 0.681 ± 0.015
WISE (Adam + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.999 1.000 1.000 ± 0.001 0.949 0.912 1.000 0.954 ± 0.015 0.758 0.687 0.927 0.791 ± 0.029WISE (Adam w/ persistence, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.919 0.869 1.000 0.929 ± 0.063 0.969 0.945 1.000 0.971 ± 0.014 0.803 0.733 0.977 0.838 ± 0.051WISE (Adam w/ persistence + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.999 1.000 1.000 ± 0.001 0.973 0.960 1.000 0.977 ± 0.005 0.848 0.791 0.973 0.871 ± 0.019
Mistral-7B-Instruct-v0.3WISE (SGD, no batching) 0.900 0.900 1.000 0.933 ± 0.211 0.920 0.894 1.000 0.938 ± 0.055 0.945 0.913 1.000 0.953 ± 0.033 0.845 0.797 1.000 0.880 ± 0.021
WISE (SGD + batch size 10) 0.900 0.900 1.000 0.933 ± 0.211 1.000 0.995 1.000 0.998 ± 0.004 0.983 0.953 1.000 0.979 ± 0.012 0.843 0.784 0.998 0.875 ± 0.023
WISE (Adam, no batching) 0.900 0.900 1.000 0.933 ± 0.211 0.946 0.922 1.000 0.956 ± 0.034 0.984 0.977 1.000 0.987 ± 0.010 0.856 0.805 0.999 0.887 ± 0.040
WISE (Adam + batch size 10) 0.900 0.900 1.000 0.933 ± 0.211 1.000 0.991 1.000 0.997 ± 0.004 0.977 0.964 1.000 0.980 ± 0.012 0.940 0.900 0.998 0.946 ± 0.015
WISE (Adam w/ persistence, no batching) 0.900 0.900 1.000 0.933 ± 0.211 0.960 0.946 1.000 0.968 ± 0.026 0.983 0.974 1.000 0.985 ± 0.010 0.932 0.894 0.999 0.942 ± 0.023WISE (Adam w/ persistence + batch size 10) 0.900 0.900 1.000 0.933 ± 0.211 1.000 0.991 1.000 0.997 ± 0.004 0.975 0.961 1.000 0.979 ± 0.009 0.939 0.907 0.992 0.946 ± 0.012
Llama-3.1-8B-InstructWISE (SGD, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.755 0.734 1.000 0.830 ± 0.079 0.603 0.579 1.000 0.727 ± 0.040 0.655 0.609 1.000 0.755 ± 0.017
WISE (SGD + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.978 1.000 0.993 ± 0.016 0.810 0.758 1.000 0.856 ± 0.036 0.596 0.555 1.000 0.717 ± 0.016
WISE (Adam, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.748 0.726 1.000 0.825 ± 0.076 0.906 0.862 1.000 0.923 ± 0.026 0.797 0.750 1.000 0.849 ± 0.046
WISE (Adam + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.999 1.000 1.000 ± 0.002 0.844 0.810 1.000 0.885 ± 0.043 0.837 0.789 1.000 0.875 ± 0.025WISE (Adam w/ persistence, no batching) 1.000 1.000 1.000 1.000 ± 0.000 0.782 0.761 1.000 0.847 ± 0.087 0.937 0.913 1.000 0.950 ± 0.019 0.908 0.871 1.000 0.926 ± 0.016
WISE (Adam w/ persistence + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.999 1.000 1.000 ± 0.002 0.848 0.814 1.000 0.887 ± 0.040 0.858 0.818 1.000 0.892 ± 0.019
Table 9 – Results on WikiBig for joint optimization experiments
Method K = 1 K = 10 K = 100 K = 1000Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± Std Rel. Gen. Loc. Avg. ± StdQwen-2.5-7B-InstructWISE (SGD, no batching) 1.000 0.960 0.950 0.970 ± 0.064 0.955 0.885 0.997 0.946 ± 0.048 0.842 0.756 1.000 0.866 ± 0.014 0.595 0.551 0.876 0.674 ± 0.028
WISE (SGD + batch size 10) 1.000 0.960 0.950 0.970 ± 0.064 0.937 0.817 1.000 0.918 ± 0.036 0.821 0.711 1.000 0.844 ± 0.019 0.431 0.405 1.000 0.612 ± 0.033
WISE (Adam, no batching) 1.000 0.960 1.000 0.987 ± 0.042 0.939 0.854 0.995 0.929 ± 0.039 0.911 0.822 1.000 0.911 ± 0.019 0.627 0.570 0.797 0.665 ± 0.029
WISE (Adam + batch size 10) 1.000 1.000 0.900 0.967 ± 0.070 1.000 0.961 1.000 0.987 ± 0.018 0.968 0.905 1.000 0.958 ± 0.010 0.822 0.740 0.975 0.846 ± 0.009WISE (Adam w/ persistence, no batching) 1.000 0.960 1.000 0.987 ± 0.042 0.941 0.889 0.995 0.942 ± 0.041 0.975 0.917 0.998 0.963 ± 0.008 0.852 0.767 0.687 0.768 ± 0.041WISE (Adam w/ persistence + batch size 10) 1.000 1.000 0.900 0.967 ± 0.070 1.000 0.961 1.000 0.987 ± 0.018 0.976 0.936 1.000 0.971 ± 0.011 0.898 0.821 0.987 0.902 ± 0.010
Mistral-7B-Instruct-v0.3WISE (SGD, no batching) 1.000 0.900 0.725 0.875 ± 0.143 0.978 0.910 0.934 0.941 ± 0.056 0.940 0.890 1.000 0.943 ± 0.054 0.857 0.791 1.000 0.883 ± 0.030
WISE (SGD + batch size 10) 1.000 0.900 0.650 0.850 ± 0.151 1.000 0.964 1.000 0.988 ± 0.018 0.985 0.929 0.999 0.971 ± 0.010 0.873 0.794 1.000 0.889 ± 0.014
WISE (Adam, no batching) 1.000 0.900 1.000 0.967 ± 0.105 0.954 0.905 0.993 0.951 ± 0.056 0.989 0.956 1.000 0.982 ± 0.008 0.899 0.829 1.000 0.909 ± 0.034
WISE (Adam + batch size 10) 1.000 0.900 0.900 0.933 ± 0.141 0.999 0.962 0.992 0.985 ± 0.021 0.985 0.941 1.000 0.975 ± 0.008 0.967 0.908 1.000 0.958 ± 0.005
WISE (Adam w/ persistence, no batching) 1.000 0.900 1.000 0.967 ± 0.105 0.950 0.899 0.991 0.947 ± 0.046 0.989 0.954 1.000 0.981 ± 0.008 0.966 0.909 1.000 0.958 ± 0.008
WISE (Adam w/ persistence + batch size 10) 1.000 0.900 0.900 0.933 ± 0.141 0.999 0.962 0.992 0.985 ± 0.021 0.980 0.940 1.000 0.973 ± 0.007 0.965 0.909 1.000 0.958 ± 0.003
Llama-3.1-8B-InstructWISE (SGD, no batching) 1.000 0.960 0.900 0.953 ± 0.109 0.799 0.754 1.000 0.851 ± 0.090 0.696 0.662 1.000 0.786 ± 0.044 0.653 0.609 1.000 0.754 ± 0.015
WISE (SGD + batch size 10) 1.000 1.000 0.900 0.967 ± 0.105 1.000 0.982 1.000 0.994 ± 0.011 0.896 0.828 1.000 0.908 ± 0.020 0.662 0.600 0.999 0.754 ± 0.017
WISE (Adam, no batching) 1.000 0.910 0.920 0.943 ± 0.126 0.844 0.822 1.000 0.889 ± 0.070 0.933 0.874 1.000 0.936 ± 0.042 0.869 0.801 1.000 0.890 ± 0.015
WISE (Adam + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.984 1.000 0.995 ± 0.011 0.864 0.816 1.000 0.893 ± 0.022 0.871 0.803 1.000 0.891 ± 0.030WISE (Adam w/ persistence, no batching) 1.000 0.910 0.920 0.943 ± 0.126 0.880 0.845 1.000 0.909 ± 0.040 0.962 0.928 1.000 0.963 ± 0.021 0.945 0.884 1.000 0.943 ± 0.007
WISE (Adam w/ persistence + batch size 10) 1.000 1.000 1.000 1.000 ± 0.000 1.000 0.984 1.000 0.995 ± 0.011 0.865 0.813 1.000 0.893 ± 0.024 0.890 0.831 0.999 0.907 ± 0.0134.4.1. Joint optimization fault analysisThe batching experiments show that joint optimization can improve metrics,
but the effect is not uniform across optimizers and models. We therefore performed
an additional fault analysis to better understand why some batched configurations
underperform compared with their non-batched counterparts.
The clearest failure pattern is observed for SGD-based editing. In these runs,
the optimization process was often less stable: both gradient behaviour and train-
ing losses showed stronger fluctuations than in Adam-based runs. This provides a
plausible explanation for the weaker SGD batching results. Joint optimization re-
duces the number of sequential edits, but it also makes each optimization step solve
a larger objective. If the optimizer does not handle this objective smoothly, batching
may amplify optimization instability instead of reducing forgetting.
For Mistral, the results suggest a different explanation. Many Mistral con-
figurations already achieve high scores for K = 10 and K = 100, even without
batching. Therefore, there is less room for joint optimization to provide visible im-
50



### Page 5
Figure 11 – Per-fact losses for first batch of 10 facts while editing Qwen2.5-7B on
ZsRE. At final optimization step, per-fact losses are on the same order.
provements at shorter horizons. At K = 1000, batching still gives useful gains in
several Adam-based settings, but the effect is smaller than for Qwen. This suggests
that the weaker relative improvement for Mistral is partly caused by metric satura-
tion rather than by a clear failure of joint optimization.
We also analyzed per-fact losses inside the joint batches. This analysis did
not show clear evidence that facts inside the same batch systematically conflict with
each other (Figure 11). In other words, we did not observe a consistent pattern where
improving one fact strongly damaged another fact during the same joint optimization
step. This weakens the hypothesis that the main limitation of batching comes from
incompatible edits being optimized together.
Analysis of gradient statistics did not show systematic gradient abnormalities
in most settings, although several configurations contained clear outliers. One such
case is Llama3.1 on ZsRE with joint optimization, shown in Figure 12. The gra-
dient norm contains several sharp peaks, but these peaks are also partly present in
the non-batched run and therefore do not by themselves explain the degradation. A
more notable difference is observed in the norm of the edited weights. In the joint
setting it grows much faster than in the standard sequential setting. Even if we ac-
count for the fact, that each edit updates more than 10 time more facts than original
pipeline (1 vs 10 facts), difference is still large. This suggests that joint optimiza-
tion drives larger update in weights. The effect can also be potentially explained by
higher learning rate that was set for joint optimization, but if we would’ve set same
rate as in baseline, joint version would’ve been severely under-optimized. There-
51

</file>

<file name="thesis__p0051-0055.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
Figure 12 – Gradient statistics and edited-weight norm for Llama3.1 on the ZsRE
dataset after editing 100 facts. The plots show gradient norm, minimum gradient
value, maximum gradient value, and the norm of the edited weights. The x-axes of
the batched and non-batched curves are not directly aligned, because joint
optimization performs fewer gradient steps. For readability, the step axis is
truncated to 1000 steps.
fore, although joint optimization reduces the number of edit turns, it may also make
each edit group more aggressive, which can hurt stability and increase the risk of
forgetting.
Another likely failure mode is under-optimization of the joint objective in
some runs. In several weaker batched configurations, the final fine-tuning loss re-
mained higher than in the corresponding non-batched runs, though there were no
significant difference between facts, hence no gradient conflict. This comparison
is meaningful because the batched objective uses an averaged loss over the facts in
the batch. Thus, a higher final loss suggests that the optimizer did not fit the joint
batch objective as well as it fitted individual edits. In such cases, batching reduces
sequential overwriting, but this benefit can be partly cancelled by lower edit quality
inside each joint step.
52



### Page 2
Figure 13 – Effect of the number of jointly optimized facts on ZsRE for
Qwen2.5-7B with Adam. Results are averaged over five seeds.
Overall, the fault analysis suggests that the limitations of joint optimization
are mostly practical rather than conceptual. We did not find strong evidence that
facts inside the same batch directly conflict with each other. Gradient statistics also
did not indicate systematic gradient abnormalities, compared to baseline. The main
failure modes appear to be reduced optimizer stability, larger changes in the edited
weights, and under-optimization of the averaged joint objective. This helps explain
why batching is more effective in stable Adam-based configurations, while SGD-
based editing and some model-specific settings remain more sensitive, especially at
longer edit horizons.4.4.2. Effects of joint optimization sizeIn this section, we study how the number of jointly optimized facts affects edit-
ing stability. The experiment is conducted on the ZsRE dataset with the Qwen2.5-7B
model and Adam optimizer. All results are averaged over five seeds. We vary the
number of facts optimized in one editing step, denoted as facts per turn. The results
are shown in Figure 13.
53



### Page 3
The figure shows that increasing the joint optimization size usually improves
stability compared with the non-batched setting. The strongest difference is visible
between one fact per turn and all batched variants. When only one fact is edited per
turn, the average score decreases strongly at longer horizons. It is about 0.892 atK = 100 and about 0.764 at K = 500. In contrast, using joint optimization keeps
the average score higher for all tested batch sizes. For example, at K = 500, the
average score is 0.866 for 10 facts per turn, 0.893 for 50 facts per turn, around 0.899for 100 facts per turn, and 0.884 for 150 facts per turn.
The main source of this improvement is reliability and generalization. Lo-
cality remains almost unchanged in all configurations and stays very close to 1.0.
Therefore, changing the number of jointly optimized facts mostly affects how well
the model preserves the edited facts and their generalization, rather than how much
it damages unrelated knowledge.
The results also show that larger joint optimization size is not always better.
Moving from 10 to 50 or 100 facts per turn gives a clear improvement at K = 500,
but increasing the size further to 150 facts per turn does not improve the average
score. In fact, at K = 500, 150 facts per turn is slightly worse than 50 and 100facts per turn. This is possibly due to the fact that change of batch size changes the
optimization dynamics, so we may need to tune hyperparameters to account for the
bad consequences of large joint optimization (e.g. instability).
At K = 10, all batched variants reach almost perfect performance. This is
expected, because when the number of facts per turn is at least 10, all facts can be
optimized in a single editing step. In this case, there is no sequential overwriting
inside the evaluated set.
Overall, Figure 13 supports the use of joint optimization as a stability mech-
anism. Increasing the number of jointly optimized facts reduces the number of se-
quential updates and improves average performance, especially at longer edit hori-
zons. However, the best result in this experiment is obtained with an intermediate-
large value, around 100 facts per turn, rather than with the largest tested value. This
means that the joint optimization size should be treated as a hyperparameter. It can
reduce forgetting, but it still needs to be tuned for the model and dataset.4.5. ConclusionThis chapter evaluated the proposed stability mechanisms for sequential
knowledge editing. The experiments were conducted on WikiBigEdit and ZsRE
54



### Page 4
using three instruction-tuned models from the 7B–8B parameter range. The results
show that catastrophic forgetting becomes more visible as the number of edits grows,
especially at K = 1000, where later edits can strongly damage earlier ones.
The main experimental finding is that persisting Adam optimizer state im-
proves stability during long edit sequences. The effect is strongest when the second
moment vt is persisted. This supports the hypothesis that the accumulated squared-
gradient statistics help reduce destructive updates to parameters that were important
for previous facts. The forgetting analysis and parameter-importance experiments
confirm this mechanism. With Persisted Adam we indeed experience smalled dam-
age of earlier facts and this optimizer variant produces smaller magnitude updates
for important parameters.
The experiments also show that Adam persistence is not limited to WISE. It
gives large gains for FT-M, moderate gains for LocFT-BF, and smaller gains for
MEMOIR. This suggests that persistence is most useful when consecutive edits af-
fect overlapping parameter regions. Joint optimization provides another way to im-
prove stability by reducing the number of sequential update steps. It is especially
effective for Adam-based editing, although its benefit depends on the model, opti-
mizer, and batch size.
Overall, the results support that proposed solution increases performance and
reduces forgetting in most of the studied settings, but Adam with persistence and
joint optimization still do not fully remove catastrophic forgetting. They reduce
it in several settings and provide practical mechanisms for more stable sequential
editing.
55



### Page 5
CONCLUSIONThe aim of this thesis was to develop a method for improving stability during
sequential knowledge editing in large language models by mitigating catastrophic
forgetting, when later edits may damage or overwrite earlier edits.
A review of existing methods showed that most modern knowledge editing
approaches can successfully perform a single edit, involving one or more facts, but
their performance often degrades in a sequential editing pipeline. Memory-based
methods partially mitigate forgetting by storing edited factual knowledge in separate
parameters or external memory spaces. However, the problem remains significant.
Among these methods, WISE is one of the most prominent approaches. It introduces
a side memory for storing edited facts and distributes different sets of facts across
separate shards, or memory subspaces. Therefore, we selected WISE as the baseline
method for our research.
Starting from WISE, we introduced two approaches for mitigating catas-
trophic forgetting - Adam with persisted statistics and joint optimization of fact
groups. The key idea behind persisted Adam is that its second moment can act
as a coarse estimate of parameter importance. By accumulating this second moment
for earlier facts, later edits are expected to make more conservative updates to pa-
rameters that were important for previous edits. In the joint optimization approach,
we collect facts into groups or batches and edit each group jointly before moving to
the next one, instead of editing each fact one by one. This can potentially reduce
inter-batch forgetting because optimization is performed for several facts at once,
while the total number of update steps and editing turns is reduced. However, this
method is not trouble-free, since joint optimization may introduce additional issues,
such as larger parameter updates or conflicting gradients.
The experiments showed that persisted Adam outperforms baseline in most
settings, especially on long sequences. On ZsRE with 1000 edited facts, the method
improved the average score for all tested models. For Qwen2.5-7B-Instruct, the av-
erage score increased from 0.681 with original Adam to 0.838 with persistent Adam.
Similar improvements were observed for Mistral-7B-Instruct-v0.3 and Llama-3.1-
8B-Instruct, where Persistent Adam reached average scores of 0.942 and 0.926. Ex-
periments on WikiBigEdit also confirmed that the method improves reliability and
generalization in long edit sequences.
56

</file>

<file name="thesis__p0056-0060.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
The additional analysis of forgetting supported the main hypothesis of the
work. Forgetting matrices showed that Adam with persistence produces fewer for-
getting regions, compared to original Adam. The analysis of updates in important
parameters also supported this result. Persistent Adam applied smaller updates to
the most important parameters far frequently than baseline. Ablation study on per-
sisted moments indicated that most performance gain comes from preserving second
moment estimate, while first moment alone significantly decreases all metrics. This
ablation supported main hypothesis that preserving second moment specifically is
important for catastrophic forgetting mitigation.
The second proposed stability mechanism was joint optimization of several
facts in one editing step. The experiments showed that joint optimization can re-
duce forgetting in many settings, but not in all of them. For 10-fact sequences, the
results were often close to saturation because all facts were optimized together. For
longer sequences, joint optimization improved many Adam-based configurations,
especially for Qwen and Mistral models. However, the results were not uniform.
SGD-based joint optimization was unstable, and some Llama configurations per-
formed better without batching. This means that joint optimization is useful, but it
depends strongly on the optimizer, model, and tuning.
Overall, the thesis confirms that catastrophic forgetting can be mitigated by
applying simple extensions such as optimizer with persisted statistics and joint opti-
mization of facts. At the same time, proposed solutions are not ultimate, forgetting is
still presented in experiments. Future works can try to narrow this gap even more by
exploring several research directions. For example, we may study other importance
signals (e.g. direct Fisher Importance estimation) and apply them to optimization
loop. Also, joint optimization requires much deeper analysis on failure modes.
57



### Page 2
REFERENCES1 Asadi K., Fakoor R., Sabach S. Resetting the optimizer in deep RL: an empirical
study // Proceedings of the 37th International Conference on Neural Informa-
tion Processing Systems. — New Orleans, LA, USA : Curran Associates Inc.,
2023. — (NIPS ’23).
2 Gradient Surgery for Multi-Task Learning / T. Yu [et al.] // Advances in Neural
Information Processing Systems. Vol. 33. — 2020. — P. 5824–5836.
3 Kang L., Lee W. S. Continual Learning of Numerous Tasks from Long-tail Dis-
tributions. — 2024. — arXiv: 2404.02754 [cs.LG]. — URL: https:
//arxiv.org/abs/2404.02754.
4 On the Variance of the Adaptive Learning Rate and Beyond / L. Liu [et al.]
// International Conference on Learning Representations. — 2020. — URL:https://openreview.net/forum?id=rkgz2aEKDr.
5 A Comprehensive Study of Knowledge Editing for Large Language Models /
N. Zhang [et al.] // arXiv preprint arXiv:2401.01286. — 2024. — DOI: 10.
48550/arXiv.2401.01286. — arXiv: 2401.01286 [cs.CL].
6 Aging with GRACE: Lifelong Model Editing with Discrete Key-Value Adap-
tors / T. Hartvigsen [et al.] // Advances in Neural Information Processing Sys-
tems. Vol. 36. — 2023.
7 Attention Is All You Need / A. Vaswani [et al.] // Advances in Neural Informa-
tion Processing Systems. Vol. 30. — 2017.
8 BERT: Pre-training of Deep Bidirectional Transformers for Language Under-
standing / J. Devlin [et al.] // Proceedings of the 2019 Conference of the North
American Chapter of the Association for Computational Linguistics: Human
Language Technologies. — 2019. — P. 4171–4186. — DOI: 10 . 18653 /
v1/N19-1423.
9 De Cao N., Aziz W., Titov I. Editing Factual Knowledge in Language Models
// Proceedings of the 2021 Conference on Empirical Methods in Natural Lan-
guage Processing. — Online, Punta Cana, Dominican Republic : Association
for Computational Linguistics, 2021. — P. 6491–6506. — DOI: 10.18653/
v1/2021.emnlp- main.522. — URL: https://aclanthology.
org/2021.emnlp-main.522/.
58



### Page 3
10 Editing the Mind of Giants: An In-Depth Exploration of Pitfalls of Knowledge
Editing in Large Language Models / C.-H. Hsueh [et al.] // Findings of the
Association for Computational Linguistics: EMNLP 2024. — Miami, Florida,
USA : Association for Computational Linguistics, 2024. — P. 9417–9429. —
DOI: 10.18653/v1/2024.findings-emnlp.550. — URL: https:
//aclanthology.org/2024.findings-emnlp.550/.
11 Fast Model Editing at Scale / E. Mitchell [et al.] // International Conference
on Learning Representations. — 2022. — URL: https://openreview.
net/forum?id=0DcZxeWfOPt.
12 Fine-tuning Done Right in Model Editing / W. Yang [et al.] // arXiv preprint
arXiv:2509.22072. — 2025. — arXiv: 2509.22072 [cs.CL].
13 Gupta A., Rao A., Anumanchipalli G. Model Editing at Scale leads to Grad-
ual and Catastrophic Forgetting // Findings of the Association for Computa-
tional Linguistics: ACL 2024. — Bangkok, Thailand : Association for Com-
putational Linguistics, 2024. — P. 15202–15232. — DOI: 10.18653/v1/
2024 . findings - acl . 902. — URL: https : / / aclanthology .
org/2024.findings-acl.902/.
14 Kassner N., Schütze H. Negated and Misprimed Probes for Pretrained Lan-
guage Models: Birds Can Talk, But Cannot Fly // Proceedings of the 58th An-
nual Meeting of the Association for Computational Linguistics. — 2020. —
P. 7811–7818. — DOI: 10.18653/v1/2020.acl-main.698.
15 Kingma D. P., Ba J. Adam: A Method for Stochastic Optimization // Interna-
tional Conference on Learning Representations. — 2015. — URL: https:
//arxiv.org/abs/1412.6980.
16 Knowledge Editing for Large Language Models: A Survey / S. Wang [et al.]
// ACM Computing Surveys. — 2024. — Vol. 57, no. 3. — P. 1–37. — DOI:10.1145/3698590.
17 Knowledge Neurons in Pretrained Transformers / D. Dai [et al.] // Proceedings
of the 60th Annual Meeting of the Association for Computational Linguistics.
— 2022. — P. 8493–8502. — DOI: 10.18653/v1/2022.acl-long.
581.
59



### Page 4
18 Language Models are Few-Shot Learners / T. B. Brown [et al.] // Advances in
Neural Information Processing Systems. Vol. 33. — 2020. — P. 1877–1901.
19 Language Models as Knowledge Bases? / F. Petroni [et al.] // Proceedings of
the 2019 Conference on Empirical Methods in Natural Language Processing
and the 9th International Joint Conference on Natural Language Processing.
— 2019. — P. 2463–2473. — DOI: 10.18653/v1/D19-1250.
20 Li Z., Hoiem D. Learning without Forgetting // IEEE Transactions on Pat-
tern Analysis and Machine Intelligence. — 2018. — Vol. 40, no. 12. —
P. 2935–2947. — DOI: 10.1109/TPAMI.2017.2773081.
21 Locating and Editing Factual Associations in GPT / K. Meng [et al.] // Ad-
vances in Neural Information Processing Systems. Vol. 35. — 2022. —
URL: https : / / proceedings . neurips . cc / paper _ files /
paper / 2022 / hash / 6f1d43d5a82a37e89b0665b33bf3a182 -
Abstract-Conference.html.
22 Lopez-Paz D., Ranzato M. Gradient Episodic Memory for Continual Learning
// Advances in Neural Information Processing Systems. Vol. 30. — 2017.
23 Mass-Editing Memory in a Transformer / K. Meng [et al.] // International
Conference on Learning Representations. — 2023. — URL: https : / /
openreview.net/forum?id=MkbcAHIYgyS.
24 Measuring and Improving Consistency in Pretrained Language Models / Y.
Elazar [et al.] // Transactions of the Association for Computational Linguistics.
— 2021. — Vol. 9. — P. 1012–1031. — DOI: 10.1162/tacl_a_00410.
25 MEMOIR: Lifelong Model Editing with Minimal Overwrite and Informed Re-
tention for LLMs / K. Wang [et al.] // arXiv preprint arXiv:2506.07899. —
2025. — arXiv: 2506.07899 [cs.CL].
26 Memory-Based Model Editing at Scale / E. Mitchell [et al.] // Proceedings of
the 39th International Conference on Machine Learning. Vol. 162. — PMLR,
2022. — P. 15817–15831. — (Proceedings of Machine Learning Research). —
URL: https://proceedings.mlr.press/v162/mitchell22a.
html.
60



### Page 5
27 Meta AI. Llama-3.1-8B-Instruct [Электронный ресурс]. — 2024. — URL:https : / / huggingface . co / meta - llama / Llama - 3 . 1 - 8B -
Instruct (visited on 05/07/2026).
28 Mistral AI. Mistral-7B-Instruct-v0.3 [Электронный ресурс]. — 2024. —
URL: https : / / huggingface . co / mistralai / Mistral - 7B -
Instruct-v0.3 (visited on 05/07/2026).
29 Modifying Memories in Transformer Models / C. Zhu [et al.] // arXiv preprint
arXiv:2012.00363. — 2020. — arXiv: 2012.00363 [cs.CL].
30 Overcoming Catastrophic Forgetting in Neural Networks / J. Kirkpatrick [et
al.] // Proceedings of the National Academy of Sciences. — 2017. — Vol. 114,
no. 13. — P. 3521–3526. — DOI: 10.1073/pnas.1611835114.
31 PyTorch Contributors. Numerical Accuracy [Электронный ресурс] / PyTorch.
— 2025. — URL: https : / / docs . pytorch . org / docs / 2 . 12 /
notes/numerical_accuracy.html (visited on 05/18/2026).
32 PyTorch Contributors. Reproducibility [Электронный ресурс] / PyTorch. —
2025. — URL: https://docs.pytorch.org/docs/2.12/notes/
randomness.html (visited on 05/18/2026).
33 Qwen Team. Qwen2.5-7B-Instruct [Электронный ресурс]. — 2024. — URL:https://huggingface.co/Qwen/Qwen2.5-7B-Instruct (vis-
ited on 05/07/2026).
34 Qwen Team. Qwen2.5 Technical Report. — 2025. — arXiv: 2412 . 15115
[cs.CL].
35 Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks / P.
Lewis [et al.] // Advances in Neural Information Processing Systems. Vol. 33.
— 2020. — P. 9459–9474.
36 Roberts A., Raffel C., Shazeer N. How Much Knowledge Can You Pack Into the
Parameters of a Language Model? // Proceedings of the 2020 Conference on
Empirical Methods in Natural Language Processing. — 2020. — P. 5418–5426.
— DOI: 10.18653/v1/2020.emnlp-main.437.
37 The Llama 3 Herd of Models / A. Grattafiori [et al.]. — 2024. — arXiv: 2407.
21783 [cs.AI].
61

</file>

<file name="thesis__p0061-0061.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.5
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
38 TIES-Merging: Resolving Interference When Merging Models / P. Yadav [et
al.] // Advances in Neural Information Processing Systems. — 2023. — DOI:10.48550/arXiv.2306.01708. — arXiv: 2306.01708 [cs.LG].
39 Transformer Feed-Forward Layers Are Key-Value Memories / M. Geva [et al.]
// Proceedings of the 2021 Conference on Empirical Methods in Natural Lan-
guage Processing. — 2021. — P. 5484–5495. — DOI: 10 . 18653 / v1 /
2021.emnlp-main.446.
40 UltraEdit: Training-, Subject-, and Memory-Free Lifelong Editing in Language
Models / X. Gu [et al.]. — 2025. — DOI: 10 . 48550 / arXiv . 2505 .
14679. — arXiv: 2505.14679 [cs.CL]. — URL: https://arxiv.
org/abs/2505.14679 (visited on 05/16/2026) ; TMLR 2026.
41 Understanding the Limits of Lifelong Knowledge Editing in LLMs / L. Thede
[et al.]. — 2025. — arXiv: 2503.05683 [cs.CL].
42 WISE: Rethinking the Knowledge Memory for Lifelong Model Editing of
Large Language Models / P. Wang [et al.] // Advances in Neural Information
Processing Systems. Vol. 37. — 2024. — P. 53764–53797.
43 Zenke F., Poole B., Ganguli S. Continual Learning Through Synaptic Intelli-
gence // Proceedings of the 34th International Conference on Machine Learn-
ing. — 2017. — P. 3987–3995.
44 Zero-Shot Relation Extraction via Reading Comprehension / O. Levy [et al.]
// Proceedings of the 21st Conference on Computational Natural Language
Learning. — 2017.
45 ZJUNLP. EasyEdit: An Easy-to-use Knowledge Editing Framework for LLMs
[Электронный ресурс]. — 2024. — URL: https : / / github . com /
zjunlp/EasyEdit (visited on 05/06/2026).
62

</file>
