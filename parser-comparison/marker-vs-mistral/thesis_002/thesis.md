<!-- chunk:1-5 source:sheet_1_14_05_Федотова__p001-005.md -->

# THE MINISTRY OF SCIENCE AND HIGHER EDUCATION OF THE RUSSIAN FEDERATION

ITMO University

Artificial Intelligence Technologies Faculty Educational program:Big Data and Machine Learning Subject area (major): 01.04.02. Applied mathematics and informatics

### MASTER'S THESIS

on the topic:

MODELING AND DEVELOPMENT OF A MULTI-AGENT SYSTEM BASED ON LARGE LANGUAGE MODELS FOR AUTOMATED SOFTWARE SPECI-FICATION AND ARCHITECTURE GENERATION

| Student:                 |                               |
|--------------------------|-------------------------------|
| Group No. J4233          | Fedotova Karina Dmitrievna    |
| Supervisor:              |                               |
| Associate Professor, PhD | Filatova Anastasia Alekseevna |

Saint Petersburg

## **ASSIGNMENT**

# **ABSTRACT**

## **TABLE OF CONTENT**

| INTRODUCTION6                                                                             |  |
|-------------------------------------------------------------------------------------------|--|
| 1<br>THEORETICAL FOUNDATIONS OF AUTOMATED SOFTWARE                                        |  |
| SPECIFICATION AND ARCHITECTURE GENERATION8                                                |  |
| 1.1 Approaches to automated generation of software architecture and design artifacts8     |  |
| 1.2<br>Large language models in software engineering<br>12                                |  |
| 1.3 Multi-agent systems and workflow orchestration for design generation<br>15            |  |
| 1.3.1<br>ChatDev15                                                                        |  |
| 1.3.2 MetaGPT<br>17                                                                       |  |
| 1.3.3<br>Croto19                                                                          |  |
| 1.3.4<br>LPW20                                                                            |  |
| 1.3.5<br>Common components of LLM agents21                                                |  |
| 1.4<br>Contract-first API specifications and architecture descriptions for code           |  |
| generation<br>22                                                                          |  |
| 1.4.1 OpenAPI as an invariant contract between development stages22                       |  |
| 1.4.2 Architectural modules, caller-provider interfaces, dependencies and traceability to |  |
| requirements<br>24                                                                        |  |
| 1.4.3 Mermaid diagrams as an accompanying artifact24                                      |  |
| 1.5<br>Evaluation methods for generating specification and architecture artifacts26       |  |
| 1.5.1 Assessment of completeness and coverage<br>26                                       |  |
| 1.5.2 Consistency assessment27                                                            |  |
| 1.5.3 OpenAPI structural quality28                                                        |  |
| 1.5.4 LLM-as-a-Judge and rubricated assessment<br>29                                      |  |
| 2 DESIGN AND IMPLEMENTATION OF THE ARCHITECT AGENT SUBSYSTEM                              |  |
| IN THE PIPELINE32                                                                         |  |

| 2.1 Source requirements, project context, and overview of the multi-agent pipeline up to |    |
|------------------------------------------------------------------------------------------|----|
| specification structuring<br>32                                                          |    |
| 2.2 Specification structuring: domain and system models, commands and queries            | 35 |
| 2.2.1 Domain entities37                                                                  |    |
| 2.2.2 System entities38                                                                  |    |
| 2.2.3 Commands and queries38                                                             |    |
| 2.3 Derivation of the REST contract in OpenAPI notation40                                |    |
| 2.4 Modular architecture and inter-module interfaces<br>43                               |    |
| 2.5 Design documentation as Mermaid diagrams<br>45                                       |    |
| 3 EXPERIMENTAL EVALUATION<br>50                                                          |    |
| 3.1 Case study50                                                                         |    |
| 3.2 Gold-standard annotation: contents, criteria for critical elements, and rationale53  |    |
| 3.2.1 Critical domain entities53                                                         |    |
| 3.2.2 Critical system entities<br>54                                                     |    |
| 3.2.3 Minimum OpenAPI intentions55                                                       |    |
| 3.3 Results: metric-based assessment and OpenAPI quality analysis56                      |    |
| 3.3.1 Coverage and consistency<br>57                                                     |    |
| 3.3.2 OpenAPI specification comparison58                                                 |    |
| 3.3.3 Comparing a pipeline with a Cursor59                                               |    |
| CONCLUSION<br>62                                                                         |    |
| LIST OF REFERENCES AND SOURCES64                                                         |    |
| APPENDIX A<br>–<br>HR CASE67                                                             |    |

---

<!-- chunk:6-10 source:sheet_1_14_05_Федотова__p006-010.md -->

## **INTRODUCTION**

Modern software system development relies on informal requirements by non-technical writers. The creation of the architectural artifacts from these requirements is time-consuming which can lead to errors and inconsistencies. Today, large language models and multi-agent systems are able to automate part of architectural artifacts preparation. The relevance of this work is due to the need of verifiable workflow generation of architectural artifacts.

The scientific literature discusses approaches to automatic generation of architecture artifacts. There are few approaches of multi-agent systems such as ChatDev and MetaGPT which demonstrate the effectiveness of agent cooperation and script flexibility. However, for establishing OpenAPI quality these approaches are not developed.

The object of the research is the processes of automated generation of software specifications and architectural artifacts based on large language models in multi-agent systems.

The subject of the research is implementation of Architect Agent with Lang-Graph graphs for generating entities, commands and queries, API contracts, modular architecture, and diagrams from user requirements.

The purpose of the work is to model, implement and experimentally evaluate the Architect Agent of a multi-agent LLM system for the automated generation of the OpenAPI contract and an architectural description of the system.

The objectives of the research are the following:

- 1) to define the role of the Architect Agent in the multi-agent system;
- 2) to design and implement the API contract generation subsystem;
- 3) to design and implement the modular architecture generation subsystem;
- 4) to design and implement module dependency analysis and interface generation between caller-provider modules;
  - 5) to design and implement the diagram generation subsystem;

6) to define an experimental methodology and conduct experiments to measure generation quality by submodules.

The practical significance of the work is to reduce the labor required to move from an application requirement to the agreed API contract and architecture artifacts which are suitable for coding.

The scientific novelty is that the graph-orchestrated Architect Agent pipeline is proposed with semantic decomposition of application requirements and architectural modules generation. In addition, the end-to-end traceability is provided from use cases to architecture modules generation.

The research methods include analysis of scientific and technical literature, software system design and agent graph orchestration (LangGraph).

The methodological and theoretical basis of the research includes research on multi-agent systems and agent-based workflows, OpenAPI specification, Lang-Graph and LangChain documentation.

## **1 THEORETICAL FOUNDATIONS OF AUTOMATED SOFTWARE SPECIFICATION AND ARCHITECTURE GENERATION**

In this chapter, the approaches to automated generation of architectural artifacts are reviewed. The role of large language models is identified. Four multi-agent systems are compared with identified advantages and limitations (ChatDev, MetaGPT, Croto and LPW). Finally, architectural artifacts and evaluation methods for generated artifacts are reviewed.

## **1.1 Approaches to automated generation of software architecture and design artifacts**

Design of software architecture is one of the most challenging steps in software development. The reason is that the quality of the future application depends on it: how it will be reliable or which performance it will have.

However, developers always face some difficulties in creating software architecture. These problems can be divided into external and internal ones. External problems are connected to the fact that architects always work under pressure while creating software architecture is a time-consuming process. Internal problems are connected to the human factor: the lack of experience increases the number of mistakes. That is why it is better to use automated generation.

There are some approaches for automated generation of software architecture and design artifacts. The first approach is the semi-automated generation of architectural candidates using artificial intelligence (AI) [1]. The key idea of this approach is semi-automated generation and evaluation of several options. So, architects still have the whole control and the ability to refine the architecture.

The authors suggest six steps in this approach:

- 1) generating domain models and use cases;
- 2) human refining of generated artifacts;
- 3) generating architectural candidates;
- 4) automatic evaluation of generated candidates;
- 5) human clarification of candidates;
- 6) selection of the final architecture.

On the first step, the user gives the Large Language Model (LLM) functional and non-functional requirements. LLM generates domain models and use-cases. Architect has the opportunity to edit the result by prompting models. On the second step, he can correct the generated artifacts by himself.

On the third step, the system generates the architectural candidates using domain models, use-cases and all requirements. In addition, LLM generates architectural design methods (ADM) explaining what the purpose of each generated candidate is. On the fourth step, there is the evaluation and comparison of generated candidates. On the fifth step, the architect is evaluating the results. He can ask LLM to correct some candidates. And on the last step, he selects the best candidate according to their advantages and disadvantages.

The authors conducted the exploratory experiment to investigate the ability of LLMs to generate domain models from requirements. They asked two LLMs, LLaMA2 70B and GPT-3.5, to generate domain model in PlantUML format from 91 requirements of MobSTr benchmark. Both models could highlight the key points of the requirements. However, the models misunderstood the task: instead of modelling the domain model, they started to model the system itself. There were differences between the results. LLaMA2 70B did not build links between the concepts. GPT-3.5, on the other hand, made it successful. The authors improved the results by prompting the models.

The authors believe that this approach can help architects to create a new system architecture or to correct the old one and adapt it to new requirements. They tend to think good prompted models can increase the quality of any system architecture and reduce the time.

The second approach of automated generation of software architecture differs from the previous one. The previous method is based on a six-step process and involves the active participation of a person in correcting the generated artifacts at each step. The key difference of the second method is that humans do not interfere with the generated artifacts. He only gives a set of requirements and asks models to generate the architecture artifacts. Then the model generates these artifacts without human critique.

This approach is called ARLO (Architecture from Requirements using LLMs and Optimization) [2]. This approach is automated. The key idea is to extract quality attributes and conditions for the future architecture artifacts from textural requirements. Unlike the first method, the ARLO authors identify only three steps in it:

- 1) extracting relevant information from the requirements using LLM;
- 2) grouping conditions;
- 3) selecting the best architectural conditions thought optimization.

In the first step, the textural requirements are given to LLM by the user. The model analyzes this information and gives the structed list of relevant architectural requirements with comments which include information about metrics of quality and requirements.

Each requirement has its own condition of usage. ARLO groups these conditions with the same meaning. In the second step, it uses embedding to find similar phrases and the LLM checks do they really have the same meaning. This is how the groups of conditions (CG) are created [2]. Then, LLM needs to decide which of these groups of conditions can have the same meaning at the same time. Such sets of CG are called concurrent condition groups (CCGs) [2]. After that ARLO calculates for each CCG how many requirements really 'require' a particular quality metric. These requirements are called priorities or weights.

The last step includes the usage of matrix. ARLO prepares the special matrix for each architectural solution. In this matrix it is indicated if the solution helps to the quality attribute (+) or not (-), or it does not have any effect on the attribute (0). Solutions are divided into categories (for example, deployment, data storage, user chat). Only one solution can be selected from the category. To make this choice, for each CCG a simple mathematical problem should be solved. We need to choose solutions such as the sum of weighted points is maximal. The authors highlight as a result; users can get different sets of solutions for different conditions.

---

<!-- chunk:11-15 source:sheet_1_14_05_Федотова__p011-015.md -->

ARLO is a formalized approach to automated generation and chose of software architecture. The authors believe that this approach helps to reduce the number of hallucinations and makes the choosing process clearer.

The first two approaches are aimed at automatic and semi-automatic generation of software architecture. Unlike these approaches, the last one does not generate architecture at all [3]. The authors represent the ready-to-use standard template of architecture which describes components and layers any system with LLMs should consist of. The second difference from the previous approaches is that this method does not use the textural requirements from user. It takes into account the typical problems of LLM systems such as security, data storage, chat session, monitoring etc. As a result, users get ready-made schemes from the LLM system ready-made scheme which they can use and fill it with specific information about their projected system.

The authors offer ready-to-use template for LLM systems [3]. Users need to fill in all necessary information about the systems' architecture so they decrease the chances to forget about any topics about the architecture that should be considered. This template has 4 layers and 2 additional services that work around all layers at once.

The four layers are the following:

- 1) the presentation layer is a visual representation or what the user sees (e.g. web interface). Also, it includes connectors with external services (e.g. VK) and intermediate layer that checks and cleans requests;
- 2) the applied logic layer is the orchestrator which decides what do to with a request (e.g. translate the text, transcribe the audio);
- 3) the LLM integration layer is the main part of the system. First, the preprocessor prepares the data (e.g. write the additional instructions to prompts) and then the pre-trained LLM generates a response. Last, the post-processor prepares the output data in understandable view;
- 4) the data management layer it can be called a storage of the models, adapters, vector database and the dialog memory.

There are two additional services which work around all four layers:

- 1) monitoring it monitors the response rate, errors, and stores user reviews;
- 2) guardrail checks the dangerous content in responses and compliance with law.

How do these layers and additional services work together? All these components of layers and additional services communicate with each other thought standard protocols (e.g. REST, gRPC, asynchronous message queues). In addition, the authors highlight that these components are independent so they can be changed separately.

This approach is useful as the architects have the checklist of the system architecture artifacts so they would not forget about something. It saves time and gives proven architecture.

In this paragraph, there are three approaches for generating software architecture using LLMs were discussed. Each approach solves its objectives. The first approach is for flexible domain models, the second one is for fast selection of key objects from requirements, and the third is for standardization of typical LLM systems. Together, these approaches show the evolution of creating the system architecture: from manual to fixed templates.

## **1.2 Large language models in software engineering**

Nowadays, the role of large language models (LLMs) in software engineering has become increasingly important. It is a must-have tool in software engineering. A few years ago, engineers used LLMs just for generating parts of the code. Today, they are used in all steps in software engineering: from analyzing users request with software requirements to system maintenance. This view is supported by different investigations where it is confirmed that LLMs became an inseparable part of software engineering [4].

The level of usage of LLMs in software engineering is still increasing. However, engineers face some limitations with testing the quality and completeness requirements and architectural design. A review by Wang et al. (2026) covering 178 benchmarks and 461 papers highlighted the notable imbalance: 61% of benchmarks and existing methods are focused on coding part of the projects [4]. Only 5% and 3%, respectively, are related to requirements and generation of architectural artifacts [4]. This is an undervalued sphere of using LLMs in software development which has huge potential. Unfortunately, this stage is not developed enough like code generation.

LLMs have several advantages in application development. For example, they speed the code preparation process, check mistakes and typos, and help with rough architectural design. Also, they are useful for developers with lack of experience. However, according to Huynh & Lin, large language models make mistakes which cannot be seen immediately [5]. These errors often appear in the one-shot approach when the model gets the user input and then gives a structed output: one final artifact per one request. The authors identified two types of mistakes:

- 1) syntactic (for example, incorrect code structure or indentation errors);
- 2) semantic (for example, misunderstanding the meaning and logic of user request or calling non-exist functions or variables).

The authors conducted an experiment which showed unexpected numbers: around 40% of mistakes are syntactic. Other mistakes are semantic, and the number of these errors increases with the increasing complexity of the task [5].

These conclusions from the previous work are investigated deeper in Gunawan & Amien (2026) work [6]. The authors conducted a huge investigation of 11 LLMs such as GPT-5.1, Qwen3-VL, GPT-4o etc. on five realistic tasks which are often solved by software engineers:

- 1) fixing a bug;
- 2) adding CRUD functions;
- 3) refactoring an ETL script;
- 4) technical copywriting;
- 5) research synthesis.

The key result of this experiment is that models with high scores for quality task solving had a huge variation in efficiency. Thus, the model GPT-5.1 solved the task on 18.8 seconds with 3 calls, while Gemini-3 Flash solved the same task on 625 seconds with 917 calls – both models got the excellent score [6]. The point of this work is that it is necessary to look at the efficiency of the model, not only the speed and results.

This all means that it is crucial to use controlled generation workflows which take into account the advantages and limitations of LLMs. Vogelsang & Fischbach (2024) indicated that these workflows are useful for requirements and specification tasks [7]. In addition, the authors tend to think that the quality of a result depends on the workflow organization (model architecture, input format, context and etc.). That is why they suggest four levels of control:

- 1) prompting;
- 2) fine-tuning;
- 3) RAG technique (Retrieval-Augmented Generation);
- 4) execution feedback.

In other words, the main idea of this work is to construct the controlled generation workflow properly around the model with a few levels of control. In that case, the model could be able to solve the task.

The one-shot method has some limitations. The authors of the reviewed papers identified the following limitations which often are seen in cases where the structural output is required:

- 1) duplicated operations and entities;
- 2) incomplete coverage of requirements;
- 3) internal inconsistences between result parts;
- 4) poor traceability.

Based on these paper works, it is recommended to use the controlled step-by-step generation instead of one-shot generation. In practice, the whole generation process should be divided into stages by checking the interim results between them. First, it is needed to extract and structure the semantic units, then, to do contract specification, and then to generate architectural modules and visualization.

In conclusion, the usage of LLMs in software engineering has huge potential. However, the limitations of LLMs should be considered. That is why it is better to use the managed pipeline which could help reduce the number of duplications, hallucinations and poor traceability.

## **1.3 Multi-agent systems and workflow orchestration for design generation**

A few years ago, multi-agent systems appeared. These systems are better than a single LLM because they increase sustainability and quality of generated artifacts in complex software tasks. In comparison with one-shot approach, the advantage and the key idea of multi-agent systems is the usage of the number of agents where each agent has its own role in the system. Moreover, these systems include intermediate checks after work steps and sequential transfer of artifacts between agents. As a result, the software generation process becomes more manageable and more realistic in comparison with the real development process.

The multi-agent systems could be compared with human team-work because they include task decomposition, role allocation (each agent does its part of work), and collective decision-making. That is why multi-agent systems became popular in recent years: it is much better to shift from a single smart model, which has some limitations, to multi-agent system with orchestrated workflows where:

- 1) the task is decomposed into many tasks;
- 2) these decomposed tasks are distributed among agents with their own roles;
- 3) agents share with each other the structed artifacts between all stages in the system;
  - 4) there are checks and critique mechanisms between all stages of work.

This paragraph discusses information about four approaches or multi-agent systems: ChatDev, MetaGPT, Croto, and LPW.

## 1.3.1 ChatDev

ChatDev, a Chat-powered software Development framework, is a multi-agent system with the software lifecycle with stages (design, coding, testing) and

---

<!-- chunk:16-20 source:sheet_1_14_05_Федотова__p016-020.md -->

substages [8]. Each pair of agents, an assistant and instructor, does their own subtask. In this case, an instructor gives instructions on how to do the subtask, and an assistant follows these instructions and does the task. They communicate by sending messages for several rounds: an assistant can ask an instructor to clarify the task. Then, when the round limit is exceeded, they stop doing their subtask and send the completed task to the next pair of agents. The agents' pairs like this are easy to do and do not need difficult routing. These iterations can be seen in Figure 1.

Figure 1 – The multi-turn communication between pairs of agents [8] There are some key ideas in implementing such multi-agent system:

- 1) the chat chain it is a strict consistency of phases of the work which help to avoid chaotic communication between pairs of agents;
- 2) communicative de-hallucination it helps to reduce errors in final answers. Earlier it was said that the system has many pairs of agents (instructor and assistant). Assistant can ask some additional questions to instructor, and instructor, respectively, can give some additional instructions to him.
- 3) memory sharing it is one of the key ideas in the ChatDev. There are two types of memory: short-term memory and long-term memory. The short-term memory stores the chat history of pair instructor – assistant in the current phase, while long-term memory transfers only the final artifacts or answers from one pair to another pair. It is useful as it saves the context and avoids overload.

The authors evaluated ChatDev using SRDD dataset with 1 200 tasks and 5 categories [8]. According to the special metric which is the product of

completeness, executability, and consistency, ChatDev showed the value of 0.3953. This value is higher than in MetaGPT (0.1523) which will be reviewed later in the paragraph. The authors believes that the reason is in using the iterative dialogs between pairs of agents of instructor – assistant.

However, this multi-agent system has its own limitations. The authors highlight that the sequential nature of operations can lead to unsuccessful results if the early results and decisions on previous stages were not best. Also, some phases could be done in parallel which could increase the efficiency of the system.

## 1.3.2 MetaGPT

MetaGPT, a GPT-based Meta-Programming framework, is a new approach in multi-agent system [9]. This framework is based on simulating a virtual IT company. There are five roles from IT company for agents: product manager, architect, project manager, engineer and QA engineer [9]. Each agent has a system prompt where it has a description of its role, instructions on how to act, and which input/output data it gets and gives to other agents, respectively.

There is the huge difference between MetaGPT and ChatDev. In MetaGPT, there is a common pool of massages where each agent is able to send a message. The key idea here is that the agent can subscribe to messages from the particular agent, so he would get only these messages, not all messages from the pool.

The second key idea in MetaGPT is using standard operating procedures (SOP) [9]. That is why the generation process corresponds to the real stages of the development process. The system has the five main agent roles from the actual IT process:

# 1) the product manager,

His role is analyzing the user requirements or description of the task and creating the requirement document with project description, use cases and functional and non-functional requirements.

## 2) the architect,

His role is analyzing the requirement document from the product manager and creating the system design including data formats, its structure, API interfaces, and sequence diagrams.

## 3) the project manager,

His role is analyzing and dividing the system design from the architect into tasks and sending them to the engineers.

# 4) the engineer,

His role is coding according to the task from the project manager, requirements and system design.

## 5) the QA engineer,

His role is testing the code from engineers and checking compliance with the requirements.

The MetaGPT workflow can be seen in Figure 2.

Figure 2 – The MetaGPT workflow

However, there are some limitations of this system. The authors highlight that the strict binding to the SOP may not be suitable for the task that are not aimed at generation the software system. There can be errors, so it is needed to prescribe the prompts very clearly.

## 1.3.3 Croto

Croto, Cross-Team Orchestration, introduces the new idea of organization of agent's work [10]. In this system, several groups of agents are launched in parallel. Then, all their results are aggerated into the final answer or solution.

The aggregation process consists of two following steps:

- 1) hierarchy partitioning;
- 2) greedy aggregation.

In hierarchy partitioning, the set of answers from all agent groups is divided into several groups (for 2-4 solutions per group). In the second step, greedy aggregation, the special aggregation agent analyzes the solutions from all groups, from the previous step, highlights the advantages and disadvantages of each solution, and then, generates one improved solution. The authors indicate that this process is iterative, from several solutions to one combined. The aggregation process in Croto can be seen in Figure 3.

Figure 3 – The aggregation process of different solutions in Croto [10]

This idea is useful in practice because it expands the search space, as many teams of agents are working on the same task. That is why it increases the chances of finding the best solution for the task.

However, there are some limitations in this approach too. The increasing number of teams reduces the quality of decision aggregation. The authors say that it is better to use the number of teams less than 8. Moreover, Croto does not have long-term memory like MetaGPT, for example. It is a disadvantage because many tasks require saving dialog context between operations.

## 1.3.4 LPW

LPW, a large language model programming workflow, is not a multi-agent system. It is a two-phased model with only one LLM [11]. This method is a good example of how to orchestrate the iterations between two stages: planning and coding. The LPW pipeline is shown in Figure 4.

Figure 4 – The LPW pipeline with two stages [11]

As shown in Figure 4, there are two phases in the pipeline:

- 1) solution generation;
- 2) code implementation.

In the first phase, LLM writes a solution plan. Then, the model verifies the plan on tests which are presented in the task description from user (visible tests). Here, the model derives the step-by-step outputs of intermediate values and the final output. The solution plan needs corrections if one of the tests fails.

In the second phase, the initial code is written based on the solution plan. After that, code goes through the code execution where it is tested on visible tests. If it fails, it is given to the executional trace where the model looks on intermediate values and compares them with the expected values. Then, the error analysis is performed, and this analysis goes to the code refinement. This is the cycle process which repeated until the execution code was passed or iteration limit would reach.

However, this workflow has limitations too. The authors indicate that the system is sensitive to the quality of the verification plan: if it is wrong, the whole completed task would be wrong too. In addition, this method does not have paralleled processes which can optimize time.

---

<!-- chunk:21-25 source:sheet_1_14_05_Федотова__p021-025.md -->

## 1.3.5 Common components of LLM agents

There are three universal components in considered systems: decomposition, memory sharing and using special tools. Thus, planning the next steps of works is implemented by task decomposition (for example, using chain of thoughts, tree of thoughts) and self-reflection (for example, ReAct, reflection). The memory is divided into short-term (in-context learning) and long-term (external vector storage with fast maximum product search (MIPS)). Using the tools includes calling external APIs, executing code, searching the Internet, and accessing the file system. For example, ChatDev and MetaGPT use the tools more often; LPW uses only print tracing; while Croto uses only internal aggregation. The comparison of these systems is shown in Table 1.

Table 1 – Comparison of multi-agent frameworks for design and code generation

| Characteristic                      | ChatDev                                                                         | MetaGPT                                                             | Croto                                                                           | LPW                                                                           |
|-------------------------------------|---------------------------------------------------------------------------------|---------------------------------------------------------------------|---------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| Type of or<br>chestration           | Sequential chain<br>(chat chain) with<br>instructor<br>-<br>assis<br>tant pairs | Role-based pipe<br>line, simulating<br>an IT company                | Parallel execu<br>tion of several<br>commands; hier<br>archical aggre<br>gation | Two-phase (so<br>lution genera<br>tion; code imple<br>mentation)              |
| Agent roles                         | Instructor, assis<br>tant (change on<br>each subtask)                           | Product man<br>ager, architect,<br>project manager,<br>engineer, QA | Multiple inde<br>pendent teams;<br>aggregators                                  | Planning phase<br>and coding<br>phase (one<br>LLM)                            |
| Communica<br>tion between<br>agents | Sequential dia<br>logue in pairs<br>(multi-turn)                                | Publish-sub<br>scribe via a<br>shared message<br>pool               | Sharing insights<br>between teams,<br>then aggregation                          | Missing (single<br>agent)                                                     |
| Memory                              | Short-term (within<br>the phase);<br>long-term (solu<br>tions only)             | Message pool<br>(history for sub<br>scribed agents)                 | Not provided                                                                    | Not provided                                                                  |
| Feedback<br>mechanism               | Executable feed<br>back; communica<br>tive de-hallucina<br>tion                 | Executable feed<br>back (code run,<br>up to 3<br>itera<br>tions)    | Pruning<br>low-quality solu<br>tions                                            | Plan verification<br>based on visible<br>tests; execution<br>trace comparison |
| Agents' tools                       | Web search, code<br>execution, file sys<br>tem                                  | Similar to<br>ChatDev                                               | No                                                                              | No                                                                            |

From Table 1, the key factor separating the approaches is the workflow orchestration method. Thus, ChatDev and MetaGPT are based on sequential or threaded execution. Croto, in its turn, is based on instruction-level parallelism, and LPW is based on phase-level parallelism. The role model is well done in MetaGPT, while ChatDev is limited with the only pairs of instructor – assistant. Communication is most developed in MetaGPT where agents subscribe on structed artifacts from special agents.

Memory is present only in MetaGPT and ChatDev. The feedback mechanisms are also different: from executable code launch feedback to decision pruning and formal verification of plans. The use of tools is present in ChatDev and MetaGPT, whereas Croto and LPW are focused on internal processing.

In conclusion, multi-agent systems are developed from simple sequential dialogs, like in ChatDev, to agent roles, like in MetaGPT. Then, multi-agent systems are developed to parallel commands with aggregation (Croto) and to two-phase verification processes (LPW). In is needed to be highlighted that Each approach has its own areas of application, and it is important to choose the suitable method. The general trend is the integration of executable feedback and the improvement of memory.

## **1.4 Contract-first API specifications and architecture descriptions for code generation**

Nowadays, in generation of software development, OpenAPI specifications became the standard for describing RESTful interfaces. The reason is that this format takes into account all endpoints, HTTP methods, requests and responses, parameters, data schemas etc. Today, having a well-structed specification with all artifacts helps to generate a good code. However, writing a really good and accurate OpenAPI specification is time-consuming: it can be compared with writing the text requirements for the task. That is why some methods for OpenAPI specification generation have become popular. In this paragraph, the architectural traceability, the OpenAPI role and the use of Mermaid diagrams are investigated.

## 1.4.1 OpenAPI as an invariant contract between development stages

The contract-first development means that the API specification is created before the implementation. This approach is good for all development stages as it guarantees that the code, server stubs and tests are generated from the same contract. However, the practical implementation of the contract-first approach needs to generate a specification automatically from the existing artifacts like the requirements.

There are some approaches for the contract-first development. The LRASGen framework uses LLMs for static analysis of Java, Python, and C# RESTful API code [19]. This framework has six steps which can be seen in Figure 5.

Figure 5 – The LRASGen framework [19]

These six steps are the following: identifying endpoint entry files by annotations or configurations, extracting and cleaning the code, identifying methods, parameter constraints, and responses, and then assembling the final OpenAPI document. The authors conducted the experiments and tested this approach on 20 real APIs. The results are promising, as it showed with the 99.46% precision and 99.99% recall. Also, the authors highlighted that the method find many entities that real human developers missed.

There is one similar approach to LRASGen, AutoOAS [20]. This method is focused on Java Spring Boot. AutoOAS takes into account spring profiles, correctly handling exceptions and saving the hierarchy in data models. The authors conducted experiments too which showed 100% accuracy for endpoint methods and 73% precision, 69% recall for parameters [20].

The most precise OpenAPI specification can violate the principles of RESTful design. It leads to errors during the code generation. RESTRuler can prevent this problem [18]. This approach uses static analysis of OpenAPI documents and verifies compliance with 14 rules from the Masse catalog. It includes different rules such as URI naming, HTTP methods, status codes, etc. This approach was tested on 2 300 specifications and showed 91% precision and 68% recall [18]. That is why RESTRuler ensures that the generated code will comply with all architectural standards and requirements.

1.4.2 Architectural modules, caller-provider interfaces, dependencies and traceability to requirements

The architectural contract describes syntax of the calls and the logical structure of the system. Thus, it shows which modules provide exact interfaces, their bonds, how these dependences are correlated with the initial requirements. That is why the key idea for managed and critical systems is traceability.

Traces are stored in external tools such as Jira or DOORS, and they are not involved in the project generation. It leads to the fact that the tracks can become silently, and also it becomes time-consuming too. The idea of the ReqToCode approach [25] is generating of traceable-language-native artifacts that the developer adds to the code. When a requirement is changed, Traceable is marked as deprecated and then it is deleted. It leads to errors in all dependent locations. This method helps to look through the structural property of the generated code.

There is another method, an adaptive clustering (ACM) method. This method helps to build a seamless architecture, where business architecture elements are connected to functional and data architecture through explicit decompositions. In this method, each business operation is turned into an operation service which sets requirements for automated functions. After that, sequence diagrams refine service scenarios. Then, view functions are divided into modules and classes.

The last idea is related to the R2ABench benchmark. Here, architectural diagrams are generated according to the requirements of the task. The assessment of these diagrams is multilevel hybrid. The authors conducted some experiments and showed that LLMs distinguish entities well but poorly restore relationships between them. This can lead to architecture fragmentation.

## 1.4.3 Mermaid diagrams as an accompanying artifact

Mermaid is the text markup language for creating diagrams. It is becoming the standard for showing the architectural modules.

Some work is related to the investigation of generating diagrams. Thus, in the work of Ferrari et al. [26] the quality of generated UML sequence diagrams using ChatGPT was investigated. The authors conducted experiments for the evaluation of quality generation. Thus, on 28 documents with requirements they evaluated completeness, correctness, adherence to standard, understandability, and terminological alignment. The results were promising as the models coped well with syntax and terminology. However, they had some problems with completeness and correctness. The authors solved this problem by providing iterative refinement.

There is another method. MermaidSeqBench is a benchmark for evaluating the generated Mermaid sequence diagrams [27]. This benchmark includes 132 samples hybrid method which consists of human verification, synthetic extension and rule-based variations. The evaluation of Mermaid diagrams is performed by LLM which looks thorough the following dimensions: syntax, "Mermaid only", logic, completeness, activation processing and error tracking.

The R2ABench, unlike MermaidSeqBench, uses PlantUML diagrams as reference architecture. The input data is presented by huge requirements document which includes the description of the task, goals, functional and non-functional requirements, and the description of architecture. The LLM generates a PlantUML code for each diagram. Then, this code is compared with the expert markup. The authors indicate that even the best models (GPT-5, Gemini-2.5 Pro, Qwen-Coder) demonstrate a gap between completeness (4.36/5) and accuracy (3.76/5), and agentbased frameworks (MetaGPT, OpenHands) often worsen the result due to instability.

In conclusion, nowadays there is the whole picture of the contract-first development using LLM. There are three forms:

- 1) the contract creation from the code (LRASGen, AutoOAS) or form the documentation (SpeCrawler, OASBuilder);
- 2) architectural modeling component diagrams in Mermaid language are generated from the task requirements;
- 3) requirements tracing the bidirectional connections are established between all task requirements, architectural modules and code.

---

<!-- chunk:26-30 source:sheet_1_14_05_Федотова__p026-030.md -->

The automation of the whole lifecycle from analyzing task requirements to code generation is able to increase the confidence in LLM-generated architectural artifacts.

# **1.5 Evaluation methods for generating specification and architecture artifacts**

Currently, with the increasing popularity of the use of LLMs for software architecture, the multi-agent systems need to have a reproducible assessment of all generated artifacts. There are some methods for artifacts evaluation: coverage, consistency, structural quality of contracts and LLM assignment. This paragraph introduces the main principles of these methods.

## 1.5.1 Assessment of completeness and coverage

The coverage of architecture artifacts means which generated artifacts cover the critical elements which are specified in reference specification. In software engineering, the coverage may be the assessment for many artifacts: from requirements to minimum OpenAPI contracts.

In case of assessment of architectural artifacts in software engineering using LLMs, the usage of LLMs to evaluate coverage is a must have. In TraceLLM, the authors suggest using prompt engineering and demonstration selection for traceability: data partitioning for train, validation and test sets, iterative refinement of prompts, usage an expert and domain context in prompts [32]. The authors tested their methos on four datasets related to different spheres. As a result, they conclude that quality depends on the prompting strategy and selection of demonstrations, not on the specific LLM. This also means that the assessment of coverage may be automated by LLM. However, the important note is that this process should be implemented as a semi-automatic with analyst check.

As for the OpenAPI contract, the authors of the APIstic tool suggest the usage of a set of pre-calculated metrics from 1.2 million valid OpenAPI specifications [34]. These metrics are divided into four groups: structure, data model, natural language description and security. These metrics are used for evaluating the completeness of generated OpenAPI in terms of paths, operations, parameters and schemas.

In this work, the coverage is checked by using the manually created standard by the user. This standard includes the critical domain and system entities and minimum OpenAPI intentions. The principle of choosing these entities and intentions is simple – the system would not work without them. Completeness is calculated as the ratio of the number of standard elements in generated artifacts to the total number of generated artifacts.

#### 1.5.2 Consistency assessment

Consistency is the absence of contradictions between architecture artifacts describing the same system. For example, domain entities should be consistent with system entities, all these entities should be consistent with commands and queries, which should be consistent with OpenAPI paths, and OpenAPI should be consistent with modules and diagrams.

There are some methods for consistency evaluation. The first work, by Masoudifard et al. (2024), propose the Graph-RAG over regulatory texts and prompting with Chain-of-Thoughts or Tree-of-Thoughts to check compliance with the fragments from thematic requirements [36]. The authors compared this method with RAG, the Graph-RAG improves coverage of relevant links at the similar threshold. As for other software applications, this method is similar to reconciliation with external API design rules.

The second approach is R2Code [35]. This method checks the requirements-to-code traceability through four things which are the following:

- 1) hierarchical semantic decomposition of requirements and code into layers;
- 2) bidirectional alignment network (BAN) for end-to-end and reverse alignment;
- 3) self-reflective consistency verification (SRCV) which helps to generate the explanation of the relationship and verification of its consistency with the requirement for calibration of the speed;

#### 4) dynamic context-adaptive retrieval (DCAR) to save tokens.

The authors conducted experiments on five datasets. The results are promising. R2Code reduces the number of tokens by 42%. Also, this approach outperforms string baselines.

The third method is the RESTRuler [18]. This tool provides a statistic analysis to identify violations in OpenAPI descriptions. The tool includes 14 rules which are related to simple syntax. The experiment results on more than 2 thousand OpenAPI specifications showed that this tool archives 91% accuracy and 68% completeness. This tool helps to check how generated OpenAPI specification adheres to naming conventions and other design principles.

In this work, the check of consistency is implemented by end-to-end checks from entities to architecture diagrams. Each transition from artifact to another artifact defines the expected results.

#### 1.5.3 OpenAPI structural quality

It is necessary to evaluate the OpenAPI specification for its compliance with the requirements of the application as well as for the coverage of all entities. Also, the OpenAPI assessment is needed to check the lack of absence of duplicates within modules.

One of the methods for OpenAPI structural quality is RESTRuler too [18]. In this method, the rule-based static analysis is used which is based on set of rules. This analysis meets the requirements of the detection of naming violations, duplications in paths, incorrect usage of HTTP methods and missing request-response definitions. Also, there two methods, OASQuali and validating API design requirements framework, which extend this rule-based static analysis like in RESTRuler to semantic design constraints.

In this work, the OpenAPI specification is evaluated before and after adding semantic decomposition with entities, commands and queries. This evaluation is based on rule-based and structural analysis, like in RESTRuler. Two OpenAPI specifications are evaluated: with direct OpenAPI generation using business requirements as input, and generation with semantic decomposition of business requirements into entities, commands and queries. This approach helps to remove the contribution of the semantic and look at its impact on API contract quality.

## 1.5.4 LLM-as-a-Judge and rubricated assessment

The usage of LLMs for assessment is helpful. It can be added to human evaluation so it would increase the quality of evaluation. It is performed as giving LLM instructions to evaluate the quality of architectural artifacts. It is really helpful when there is a lack of suitable benchmarks.

There are several approaches for using LLMs as a judge for evaluation. The first approach is SWE-Judge [29]. This method includes five assessment steps:

- 1) direct assess;
- 2) rethink;
- 3) equivalence to reference;
- 4) generate tests then assess;
- 5) analyze reference properties.

SWE-Judge also has the dynamic selection of a team of judges on a small sample and specific scores. The authors conducted several experiments which showed that the correlation with human evaluation and test outcomes is higher than match-based and embedding metrics for code generation and summarization tasks.

The second approach is JudgeBench [30]. The base of this method is factual and logical correctness based on complex pairs of answers. However, the experiments showed that many LLMs are slightly higher than random. That is why it is important to choose the right method for evaluation.

The third approach is named CodeJudgeBench [31]. This approach was created for coding tasks. The experiments showed that strong thinking models like Gemini-2.5-Pro or Claude-4, achieved 80% accuracy. The judges, on the other hand, achieved 60% accuracy.

LLMs as a judge should be used only in subgraphs for quick checking. It is better to use them in this case when LLM just gives acceptance after agreeing with checklist. Also, there could be subjectivity that includes preference for the answer style, positional bias in a pair-wise comparison. It is necessary to adjust a good LLM judge using prompts because a weak judge cannot save a strong artifacts and code generator – it would not understand the errors.

In conclusion, the presented approaches for assessing the quality of generated architectural artifacts help to check the whole correctness of the system. The completeness and coverage of artifacts are used with a ready specific standard which is made by the user, and they are compared. Consistency is checked by end-to-end checks along the entire artifact chain from entities to architectural diagrams. The combination of these methods allows for a reproducible and consistent assessment of the generated architectural artifacts, combining the reference comparison with the flexibility of automated analysis.

#### *Conclusions on the first chapter:*

The goal of this chapter was to investigate the theoretical foundations of automated software specifications and architecture generation. This investigation included review of different approaches to automated generation of software architecture and design artifacts, comparison of different similar multi-agent systems, review of architectural artifacts and evaluation methods for generated artifacts.

The initial data for this investigation were scientific articles in the related sphere in English language.

The study found the following conclusions:

- 1. The system quality depends on architecture, so it requires much attention from developers. However, developing a system architecture could be costly, error-prone and time-consuming. The solution is the automation of architecture artifacts generation with human control.
- 2. Large language models became a must-have in software engineering. However, there is not much attention in checking the quality of generated architectural artifacts and requirements – the whole attention is paid on coding part. These results without checking the quality may often have semantic and syntactic errors. That is why the solution is using multi-step scenarios with RAG, feedback and validation of intermediate results.

---

<!-- chunk:31-35 source:sheet_1_14_05_Федотова__p031-035.md -->

- 3. Multi-agent systems are the solution as they use agent roles, decomposition, and intermediate validation between agents. For example, ChatDev is based on sequential dialogues between many instructor/assistant pairs and memory. MetaGPT ia based on divided agent roles in a typical IT company and special operations.Croto is based on parallel commands to many groups of agents which do the same task in parallel, and then, the aggregation of the solution. LPW is based on two phases of the same model with code checking. So, it can be concluded that it is necessary to use feedback and memory sharing.
- 4. OpenAPI is the basis for code generation. It is better to automate the process of creating a contract. For example, LRASGen and AutoOAS restore a contract from the code. RESTRuler aimed to check compliance with REST rules. Weak communication between artifacts leads to architecture fragmentation. That is why traceability between all artifacts, especially with OpenAPI, is important.
- 5. The evaluation of architectural artifacts should be reproducible. The evaluation includes coverage of entities and minimum OpenAPI specifications, consistency between layers. The important idea is that methodology and prompts have an impact on artifacts quality. Consistency between layers is checked by end-to-end rules. Also, LLMs as judges are useful only with good calibration to avoid subjectivity.

The next chapter will describe the multi-agent pipeline.

## **2 DESIGN AND IMPLEMENTATION OF THE ARCHITECT AGENT SUBSYSTEM IN THE PIPELINE**

In this chapter, the general pipeline for generating architectural artifacts is reviewed. In addition, each of the four graphs from the pipeline is considered in detail (generation of specifications, OpenAPI contract, architectural modules and diagrams).

## **2.1 Source requirements, project context, and overview of the multi-agent pipeline up to specification structuring**

The generation of architectural artifacts is not a first stage in any pipeline because these artifacts should be based on task requirements and task description. That is why the first stage is collecting task requirements in a structed form. However, this structed form cannot be done by the user because it takes a lot of time, and there are a lot of questions which should be filled.

In addition, Architect agent does not prepare this structural input from the user by himself. The task description should be accurate and cover all points in application generation. All system architecture depends on the accurate task requirements, because OpenAPI contracts and architecture modules depend on it. If the task requirements are incomplete the user will get not desired applications with errors. So, the pipeline needs another agent, Analyst agent, who prepares the structed task requirements from the user input. In this chapter, the task requirements preparation stage is reviewed in an overview, and attention is focused on Architect agent.

In the case of this pipeline, the first stage is given to Analyst agent. The preparation for architectural artifacts generation is presented in Figure 6.

Figure 6 – Entry point and context preparation

It can be seen in Figure 6 that the pipeline begins when a user sends a text message to Analyst agent. This message describes the desired application in free form. This input contains the project\_task text field. This aggregation of entrance means that the user gives a command to create a specific application and gives minimum necessary guidance. After that, other work is given to orchestrated LLM procedures.

As can be seen in Figure 6, the result of the first step of Analyst agent is the SpecificationsV1 type generated by the Analyst agent. This specification contains the following five obligatory elements:

- 1) project name;
- 2) project goal;
- 3) project description;
- 4) functional requirements (FRs);
- 5) non-functional requirements (NFRs).

The example of SpecificationsV1 is presented in Figure 7.

Figure 7 – The example of SpecificationsV1

The user input is structured in a special form which contains all necessary information about the desired application. Analyst agent analyses the text input and takes the necessary information from in a structured form. Functional requirements are linked to the use case scenarios: how the user will use this application. Non-functional requirements are linked to the architectural modules.

The next step at this stage of context preparation is preparation the use cases which are stored in list of project\_use\_cases. This list includes the following parts:

- 1) name of the use case;
- 2) description of this use case scenario;
- 3) indexes of covered functional requirements because they are connected. The example of project use cases is presented in Figure 8.

Figure 8 – The example of use cases in UseCasesOutput

As can be seen in Figure 6, the combination of SpecificationsV1 and UseCasesOutput gives SpecificationsV2. This is a complete output from Analyst agent which will be used in the next steps of the pipeline.

This fully completed specification is important for two reasons. Firstly, the next generated entities, commands, queries, and OpenAPI paths and operations are connected to these requirements and use cases. That is why it is necessary for consistency verification. Secondly, it means the uniform textural representation of all produced artifacts: all artifacts will have the same semantic and syntax formulations. There will be no discrepancies.

As can be seen in Figure 6, the context preparation is prepared with iterations:

1) generation;

- 2) user editing;
- 3) critique and repair.

The number of iterations can be fixed (for example, 5 iterations). After this number Analyst will take the last edited and approved variant of application description. Then, all prepared artifacts go to the next stage.

Next, the work is parallel in two directions:

- 1) domain entities generation;
- 2) system entities generation

This parallelism is necessary because all task requirements, use cases, business objects and system entities should be refined independently of each other. However, after refinement, they must coverage each other before generation OpenAPI contracts. After domain entities generation is completed, the generation of command and queries begins. After that, command and queries, and system entities are synchronized before OpenAPI generation.

It is important to mention that the pipeline is implemented using oriented graph of states (LangGraph). Here, there are nodes and edges. Nodes are presented like computational steps. Edges, in their turn, set the allowed order. The state scheme is described through TypedDict and Pydantic.

In conclusion, it is important to mention that this stage on context preparation by Analyst agent implements the preparation step of contract design. The idea is that Architect agent does not work with user text input: he does not prepare the structed information about the project and its requirements and limitations. It is implemented by Analyst agent. The next paragraphs are related to working process of Architect agent.

## **2.2 Specification structuring: domain and system models, commands and queries**

In this paragraph, graph number 5 is reviewed which generated the whole specification. The working process is reviewed by artifact roles, prompts and critique loops. The stage of specification structuring is presented in Figure 9.

---

<!-- chunk:36-40 source:sheet_1_14_05_Федотова__p036-040.md -->

Figure 9 – Full Analyst specification generation

In previous paragraph the SpecificationsV2 were reviewed. It includes SpecificationsV1 and UseCasesOutput:

- 1) project name;
- 2) project goal;
- 3) project description;
- 4) functional requirements;
- 5) non-functional requirements;
- 6) use cases.

SpecificationsV2 is the input for graph 5 which is the start of Architect agent. Here, the full Analyst specification generation is introduced. Graph 5 decomposes the specification into three structured architectural design artifacts with semantic decomposition:

- 1) domain entities;
- 2) system entities;
- 3) atomic commands and queries.

In general, domain entities are business objects, and they answer to a question what objects exist in the domain (for example, user, chat request, vacancy or candidate). System entities, on the other hand, are runtime or control objects which highlight what system support objects are needed (for example, tool call, user authentication or vacancy publication service). Atomic commands are presented as state-changing actions (for example, publish vacancy draft). Queries, unlike commands, are read-only actions (for example, get chat context).

Graphs 5 output in the SpecificationsAnalyst which consists of four elements:

- 1) SpecificationsV2;
- 2) DomainEntitiesOutput;
- 3) SystemEntitiesOutput;
- 4) CommandsQueriesOutput.

## 2.2.1 Domain entities

DomainEntitiesOutput consists of the names of domain entities, their attributes, relations, and invariants. The example of domain entities is presented in Figure 10.

Figure 10 – The example of domain entities

First, the model creates the shortlist of domain entities where all candidates are saved after initial selection. Second, this shortlist is criticized. Last, the chosen list of domain entities is checked on consistency of the model: there cannot be any duplicates, name collisions or hierarchy violations.

This scheme was created for producing a suitable domain model by LLM in complex cases for the first time. The additional mini critic agent is useful because he finds week places in model.

In addition to this, it is important to note that the domain model is connected to the requirements from SpecificationsV2 where each functional requirement is numbered. It helps to combine requirements, use cases and entities for the OpenAPI generation.

## 2.2.2 System entities

The second element produced in graph 5 are system entities which are runtime or control objects highlighted what system support objects are needed SystemEntitiesOutput, like domain entities, includes names of system entities, purpose, the reason of selection, relations, and invariants. Like domain entities, the shortlist of potential system entities is created. Then, this shortlist is criticized too. The example of system entities is presented in Figure 11.

Figure 11 – The example of system entities

In this pipeline, the classic distinction between domain model and system context was repeated. That is why the domain model describes the rules and entities; the system entities describe implementation components.

## 2.2.3 Commands and queries

Atomic commands and queries are extracted from specifications using semantic decomposition. The difference between them is that commands are state-changing actions, and queries, on the other hand, are read-only actions.

It is seen in Figure 9 that graph 5 prepares CommandsQueriesOutput which consists of two lists: commands and queries. They are typed as CommandQueryOperationSpec. These lists include information about the names of commands and queries, description, related entities, and operation type. The examples of commands and queries are presented in Figures 12 and 13 respectively.

Figure 12 – The example of atomic commands

Figure 13 – The example of queries

It is important to note that commands and queries are extracted from specifications after domain entities. The reason is that operations should be based on types and relationships and not created from text requirements. Also, in the process of OpenAPI generation each HTTP operation should be ideally related to commands and queries.

In Figure 9, after extracting all entities, commands and queries, the SpecificationsAnalyst specification is created which includes SpecificationsV2 with project descriptions, requirements and use cases, domain and system entities, and atomic commands and queries. This new specification goes as input to the next graph 6 which generates OpenAPI specification.

## **2.3 Derivation of the REST contract in OpenAPI notation**

The task of graph 6 is to generate OpenAPI specification using SpecificationsAnalyst with requirements, use cases, domain/system entities and atomic commands and queries. This part of the pipeline is shown in Figure 14.

Figure 14 – OpenAPI specification generation

This graph, first, builds an API surface forest by creating the hierarchy of nodes related to path elements, node types and HTTP methods on endpoints. Second, it matches operations to atomic commands and requests, justifications and links inputs and outputs to components schemas. Third, the graph generates the OpenAPI components dictionary as JSON schema objects. Finally, the graph creates the final OpenAPI document with all elements.

It is important to look at APISurfaceForest because it helps to encode paths without linking to the OpenAPI text template. The nodes carry URI segment, HTTP methods, classification of nodes, relationships between commands and queries, and a text explanation of the existence of exact branch.

The usage of separate state graphs for forest, contract and component schema helps to fix errors locally without rewriting the entire document. Thus, operation schemas are created for each method and include summary, description, request and

---

<!-- chunk:41-45 source:sheet_1_14_05_Федотова__p041-045.md -->

response names, and lists of commands and queries, and justification. The generation of component schemas is centralized because it helps to avoid duplications in paths and to ensure the consistency in operation names. The example of generated OpenAPI specification is presented in Figures 15.

Figure 15 – The first example of generated OpenAPI specification The example of OpenAPI path is presented in Figure 16.

Figure 16 – The example of generated OpenAPI path

Graph 6 transforms forest into paths objects. Each end node has get, post, patch, put and delete entries in the paths with elements which can be seen in Figure 16.

- 1) operation id;
- 2) summary and description;
- 3) parameters for paths;
- 4) request body for post, put and patch paths;
- 5) responses.

Also, in each OpenAPI path, there are three fields which can be seen in Figure 16:

- 1) x-covered-commands it is a list of atomic commands covered by the operation;
  - 2) x-covered-queries it is a list of queries covered by the operation;
  - 3) x-justification it is the text justification of the operation.

The example of generated OpenAPI specification in JSON format is presented in Figure 17.

Figure 17 – The example of generated OpenAPI specification in JSON

There is a maximum number of OpenAPI refinement, like in Analyst agent, in critique and repair part. It saves responses from degradation and, in addition, reducesthe unlimited LLM API calls. In case of provider failures or failures in JSON parsing, a repeat request is added. It is important to provide a reliable pipeline.

As can be seen in Figure 14, the result of graph 6 is SpecificationsOpenAPI which consists of two specifications: SpecificationsAnalyst and OpenAPIOutput. This new specification goes to the next graph for architecture modules generation and diagrams. The next graphs should consider perfomed OpenAPI specification an invariant of the interface of external system.

## **2.4 Modular architecture and inter-module interfaces**

The SpecificationsOpenAPI from graph 6 goes to the input for graph 7 which generated architectural modules. This part of the pipeline can be seen in Figure 18.

Figure 18 – Architecture module generation

This subsystem takes an API description and decomposes it to the set of ArchitecturalModule which includes justifications, requirements coverage, dependences, caller/provider interfaces etc. To decompose API description, LLM with prompt is called, and it gets a project description, indexed requirements and YAML representation of generated OpenAPI specification from the previous graph. Thus, generated modules have information about which part of API is implemented by specific module, and which requirements are enclosed. As a result, the graph gives the ArchitectureOutput which is presented as a dictionary of modules by identifier and their implementation order. It includes the following information:

- 1) module number;
- 2) module id;
- 3) module name;
- 4) justification;
- 5) covered functional requirement indices;
- 6) covered non-functional requirement indices;

- 7) purpose;
- 8) technical stack;
- 9) composition;
- 10) interfaces;
- 11) functionality;
- 12) description.

The example of generated architectural modules is presented in Figure 19.

Figure 19 – The example of generated architectural modules

The initial stages of module generation in graph 7 enrich the Architectural-Module by purposes of each module, technical stack, embedded components and composition. In addition, there are several not obligatory to fill details like functionality, parts and modules description.

There is the topological sorting of modules to prevent cyclical dependencies of architectural modules as they make some problems with planning assembly and testing. The final order of generated modules is used in the next step.

The next step is final. Here, as can be seen in Figure 18, the ArchitectureOutput is used for creation SpecificationsV3 which consists of two elements: SpecificationsV2 and ArchitectureOutput. This new specification goes to the final graph which is related to the Architect Agent.

## **2.5 Design documentation as Mermaid diagrams**

The last graph in this pipeline stage is related to the Architect Agent generates diagrams. The graph number 8 generates component diagram, use cases and activity diagrams. This stage is presented in Figure 20.

Figure 20 – Design diagram generation

The graph takes as input SpecificationsV3 which consists of SpecificationsV2 and ArchitectureOutput. The graph generates three types of diagrams:

- 1) component diagram;
- 2) use cases diagram;
- 3) activity diagram.

These diagrams are generated in Mermaid code and stored in Diagram-Model where each diagram has name, type, Mermaid code and use case indexes. After that, the final design package of all diagrams is presented as DiagramsOutput which is part of new SpecificationsV4 consisting of SpecificationsV3 and DiagramsOutput.

Diagrams are different from API specifications, entities, commands, queries and modules. They are focused on human perception, and they are responsible for visuality of system. Their goal is to be understandable, so the user would not lose the meaning of the generated system.

As it was presented, there are three types of generated diagrams. A component diagram is the main diagram in this list. It describes the structure of the system by showing logical components and dependences between them. So, the user should be able to understand which module depends on whom. The component diagram shows the main parts of application and their connections. In this pipeline, the Architect

---

<!-- chunk:46-50 source:sheet_1_14_05_Федотова__p046-050.md -->

Agent generates a component diagram based on architectural modules, their purpose, their relationships and functional/non-functional requirements. The component diagram is one in the design.

The use cases diagrams show the external behavior of generated systems. These diagrams show scenarios of system usage and who interacts with it. These diagrams are generated based on use cases: their description, user and system stories.

The activity diagrams describe the flow of work within one use case. It shows in what exact order the actions are performed. They are based on use cases and system stories, and they should cover the whole use cases, like the use cases diagrams. That is why there is one number of use cases and activity diagrams: one use case has a pair of diagrams.

The example of generated diagrams is presented in Figure 21.

Figure 21 – The example of generated diagrams

There are two independent branches which then form the final list of generated diagrams: the component branch and use cases branch. Each branch has a critic/refinement loop. They are separated because the component diagram does not mix with several scenarios.

For generation use cases diagrams, the specific information about use cases is used: project name, its goal, the actor's name and serialized script text. They go through critique/repair loop. After successful critique, the generated use case diagram with related type and index of the use case goes to the current use case in diagrams list. The example of use case diagram is presented in Figure 22.

Figure 22 – The example of use case diagram (displaying publication errors)

The generation of activity diagrams is analogous to use cases diagrams. The example of activity diagram is presented in Figures 23.

Figure 23 – The example of activity diagram (displaying publication errors)

The component diagram is generated based on ArchitecturalModule with information about names of modules, their purposes, dependences, interfaces, and context requirements which are mentioned in LLM prompt. Like ingeneration of use cases and activity diagrams, there is a similar critique/refinement loop. The example of a component diagram is presented in Figure 24.

Figure 24 – The example of a component diagram

The indexes are used to build connections between the specific use case and its use case and activity diagrams. The component diagram is traced to architectural modules and OpenAPI.

The final output of graph 8, SpecificationsV4, has the whole information about generated system: text requirements and use cases/user stories, domain/system entities, commands and queries, OpenAPI specification, architectural modules and Mermaid diagrams. This completed new specification then goes to the Coder Agent, which is the next step in the pipeline which would not be reviewed in this work.

In conclusion, it is important to note that the graph generates a project documentation in Mermaid code: one component diagram and use case and activity diagrams for each usage scenario. The final output goes to code generation of the system.

## *Conclusions on the second chapter:*

The goal of this chapter was to describe the pipeline with Architect Agent who generated architectural artifacts: OpenAPI, architectural modules and diagrams.

The initial data was the implemented system pipeline with Architect Agent. The study found the following conclusions:

- 1. The Architect Agent does not prepare the requirements of the task; he works with these prepared requirements. The context of the task should be prepared by Analyst Agent who works with user textural input. Without this stage Architect Agent could not understand clearly all requirements and cannot generate true Open-API specifications and modules.
- 2. The specification is prepared using semantic decomposition. The agent generated domain/system entities, and atomic commands and queries. They are validated by LLM to reduce duplicates. This structured specification is used for Open-API contracts generation.
- 3. The OpenAPI specification is generated based on domain/system entities, commands and queries and project requirements.
- 4. The architectural modules are generated based on OpenAPI specifications and requirements. These modules are consistent with the contract.
- 5. For the system visualization, there are component diagram and use cases/activity diagrams: one component diagram describing the system and two for each use case scenario use case and activity diagrams.

The next chapter covers the experiments with special HR case.

## **3 EXPERIMENTAL EVALUATION**

In this chapter, the description of experiment case is reviewed. The standard of domain entities, system entities and minimum OpenAPI operations are defined. The results of comparing the coverage of the domain/system entities standard and the coverage of the minimum number of API operations are presented. The OpenAPI specification is also compared before and after the implementation of the semantic decomposition graph into domain/system entities, atomic commands and queries. The results of a comparison of work with the universal agent of the Cursor system with a pipeline on an identical case are also presented here.

## **3.1 Case study**

The experimental evaluation helps to understand are the results of the presented pipeline high-quality and verifiable. Also, it is important to compare the pipeline performance with a universal LLM agent to understand the usefulness of the pipeline with Architect Agent.

The evaluation of experiments includes several checks:

- 1) coverage of the approved benchmark;
- 2) identifying consistency;
- 3) measurement of OpenAPI specification quality;
- 4) comparison of the pipeline results with one-shot baseline of Cursor.

The initial data for the experiment conducted to check the system pipeline with Architect Agent is the HR case. This is a detailed text document with description of a web application for HR searching and screening candidates for vacancies. This task description goes as user input in the system to Analyst Agent, where agent generates project name, goal, description, functional and non-functional requirements, and use cases. After that, a prepared SpecificationsV2 goes to the Architect Agent as input to graph 5 which generates domain/system entities, commands and queries.

According to HR case description, it is a multi-user web application to search candidates for vacancies. This application has some mandatory requirements:

---

<!-- chunk:51-55 source:sheet_1_14_05_Федотова__p051-055.md -->

- 1) isolation of personal user data;
- 2) the main entity is a chat request;
- 3) resume search and publication of a vacancy draft are the two main scenarios in application;
  - 4) WebSocket for interactive dialog;
  - 5) tool calls to external search and publishing services;
  - 6) screening candidates;
  - 7) error handling of external services.

This web application should be with personal accounts for each user (HRs). In this case, each user works under their own account, and all next operations are in accounts: chat requests, chat history, search results etc.

The example of HR case description is presented in Figure 25. The whole description is in Appendix A.

Figure 25 – The example of HR case description

The working process is the following. The user logins in his own account or registered first. In his own account, the user can create a search query for candidates. There is a chat query which aggregates the name, message history, context of each vacancy specification, candidates search results. A message history should be saved in each session, so the user can go back to the specific chat history and find search

results or other information. So, the user cannot lose chat history after finishing one session.

How the application looks like. After the user logs in the system, he can see the menu on the left side of the screen the two items "Create request" and "Chats". In chats, the user can see his saved chats. In chat request, the user sees the window where he can start searching resumes. After the chat request is completed, the system saves cards with candidates in chats.

As for the chats, this window consists of two areas. On the left side of the window, the user can see the dialog with the LLM agent. On the right side, he can see the results of candidates' search. The LLM agent has two functions. The first function is preparation of a resume search specification. The second function is preparation of a vacancy specification with publication of its draft.

As for the resume search case, it includes collecting specification fields, sending a final JSON to the user in chat, editing resume search specification according to the user edits, and starting a search after editing a specification. The vacancy publication case is similar to resume search case.

After searching for candidates for a vacancy, the user can look at the candidates' cards more closely. There are two tabs: resume and screening tab. In the resume tab, the full information of each resume. The screening tab presents the service status of CVs.

There are some limitations for the application. First of all, it should be a Python web application. Secondly, it is mandatory to use WebSocket for interactive chat logic. That is why many architectural artifacts which should be included in the application like external candidate search, vacancy publication and screening services.

As for testing another benchmark, there were problems in choosing a test benchmark because they have mismatch formats, tasks and reproducibility. That is why a manually approved test benchmark is based on the same case. Thus, all mistakes and errors, completeness of coverage and logic will be identified.

For example, benchmarks of the R2ABench class generate architectural diagrams in PlantUML, and they check the completeness and accuracy only on relations in diagrams. However, in our case, the whole completeness is reviewed across all artifacts: diagrams, modules, entities, OpenAPI specification. MermaidSeqBench is focused on checking sequence diagrams, not on architectural modules, entities and OpenAPI contracts. As for APIstic and RESTRuler, they do not look at the consistency with domain model.

That is why testing the pipeline on this HR case where all necessary use cases are expected, all entities are expected too, is possible to analyze and explain in detail why each entity or module is generated and should be included to standard of entities and minimum number of necessary OpenAPI specifications. In that case, it is easier to test each layer of the pipeline for traceability.

## **3.2 Gold-standard annotation: contents, criteria for critical elements, and rationale**

The gold standard of domain and system entities and minimum number of critical OpenAPI operations is used for results evaluation in this work. The reason is that there is no single objectively correct result of entities and OpenAPI operations as different LLMs give different results with explanation why these entities or Open-API contracts are crucial.

This golden standard is the set of minimum critical domain and system entities, and minimum number of OpenAPI intentions. They were chosen by the principle that without them the system would not work how it should be in case of HR application. This standard was manually created by human.

## 3.2.1 Critical domain entities

Domain entities are business objects, and they answer to a question what objects exist in the domain (for example, user, chat request, vacancy or candidate). For HR case, nine critical domain entities were identified. They are presented in Table 2.

Table 2 – Critical domain entities

| Name of entity              | Description                                                     | Why is it critical?                                                                                                                                                                                                     |
|-----------------------------|-----------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| User                        | The user of the HR applica<br>tion                              | Without it, there is no isola<br>tion of chats, history, search<br>and screening by each appli<br>cation user                                                                                                           |
| Chat_request                | Chat request for selection<br>of<br>candidates for vacancy      | All actions are performed<br>only inside the user chat                                                                                                                                                                  |
| Chat_message                | The<br>element of the chat be<br>tween<br>user and LLM<br>agent | LLM agent should take into<br>account<br>all chat context and<br>history                                                                                                                                                |
| Resume_search_specification | JSON specification for the re<br>sume search                    | Without it, it<br>is impossible to<br>distinguish a candidate search<br>process from a vacancy draft<br>publication                                                                                                     |
| Vacancy_specification       | JSON specification for the<br>vacancy draft publication         | Without it, it<br>is impossible to<br>distinguish a candidate search<br>process from a vacancy draft<br>publication.<br>In addition, this is the second<br>of the two only business sce<br>narios of the HR application |
| Resume_search_result        | The last current resume<br>search result in the user chat       | This is the business search<br>output.<br>In addition, it is the basis of<br>candidate cards in the user<br>chat                                                                                                        |
| Candidate                   | Candidate for the vacancy                                       | It is the entry point to resume<br>review and screening process                                                                                                                                                         |
| Vacancy_draft               | The draft<br>of the vacancy                                     | It is the final outcome of the<br>vacancy publishing scenario<br>in application description                                                                                                                             |
| Screening                   | Launch and result of screen<br>ing<br>candidates resumes        | According to task description,<br>is should be an asynchronous<br>assessment<br>of candidate for<br>the vacancy in Screening tab<br>in the user chat                                                                    |

This standard of critical domain entities defines a set of HR case business objects. The user, chat request and chat message present the head of the system, chat session and saved history in user chat respectively. It is important to divide two JSON contexts into two different scenarios: resume search specification and vacancy specification.

## 3.2.2 Critical system entities

System entities, on the other hand, are runtime or control objects which highlight what system support objects are needed (for example, tool call, user authentication or vacancy publication service). For HR case, six system entities were identified. They are presented in Table 3.

Table 3 – Critical system entities

| Name of entity              | Description                                                     | Why is it critical?                |
|-----------------------------|-----------------------------------------------------------------|------------------------------------|
| LLM_agent                   | The LLM agent which de                                          | The main part of business          |
|                             | fines<br>a script, dialog, collects                             | scenarios.                         |
|                             | and edits<br>JSON specifica                                     | The entire chat logic is<br>its    |
|                             | tions, invokes<br>tools                                         | sphere of responsibility           |
| Webcocket_connection        | Real-time interactive dia<br>logue channel                      | A<br>technological limitation      |
|                             |                                                                 | precisely described in the ap      |
|                             |                                                                 | plication requirements: chats      |
|                             |                                                                 | and related logic are via          |
|                             |                                                                 | Web-Socket                         |
| Tool_call                   | The mechanism for launching                                     | It is the only way described<br>in |
|                             | external candidates search                                      | application requirements to        |
|                             | and vacancy draft publishing                                    | switch from dialogue to ac         |
|                             | after confirmation in the chat                                  | tion                               |
| Authentication              | User authentication                                             | The application requirements       |
|                             |                                                                 | clearly state that access to       |
|                             |                                                                 | personal accounts and chats is     |
|                             |                                                                 | only after authorization.          |
|                             |                                                                 | It is the basis for data isola     |
|                             |                                                                 | tion                               |
| Resume_search_service       | The external candidate search<br>service<br>called by LLM agent | The application requirements       |
|                             |                                                                 | include this implementation        |
|                             |                                                                 | of the search scenario             |
| Vacancy_publication_service | The external vacancy<br>draft                                   | The application requirements       |
|                             | publication service<br>called by                                | include the<br>implementation of   |
|                             | LLM agent                                                       | the publication scenario           |

The standard of critical system entities shows how exactly the domain model is presented. The LLM agent helps user to search thought candidates and call different tools. The user's authentication is crucial because the application requirement states the isolation between all users. External services have to be implemented, according to the application requirements, because two main scenarios cannot be completed without them.

## 3.2.3 Minimum OpenAPI intentions

The standard list, in addition to domain and system entities, includes minimum number of OpenAPI intentions which are mandatory for the system. They were chosen by the principle that without them the system would not work how it should be in case of HR application. In experiments, these intentions are used for checking coverage and consistency with atomic commands and queries and archichecture

---

<!-- chunk:56-60 source:sheet_1_14_05_Федотова__p056-060.md -->

modules. For HR case, six minimum OpenAPI intentions were identified. They are presented in Table 4.

Table 4 – Minimum OpenAPI intentions

| Name of intentions               | Description                                                                                 | Why is it critical?                                                                                                                    |
|----------------------------------|---------------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| Authenticate<br>user             | User authentication                                                                         | Without it, there is no per<br>sonal account and no isola<br>tion of chats by users<br>-<br>the<br>application<br>loses<br>its meaning |
| Create<br>chat<br>request        | Creation of a new chat re<br>quest for searching candidates<br>for vacancy                  | The two main application<br>scenarios<br>are executed only<br>inside the chat.<br>Without it, there is no dialog,<br>and actions       |
| Load<br>chat<br>request<br>state | Chat loading<br>with all history<br>and context                                             | The history and context<br>should be preserved between<br>sessions                                                                     |
| Exchange<br>chat<br>message      | Dialog with the LLM agent                                                                   | The main channel for clarifi<br>cations                                                                                                |
| Execute<br>resume<br>search      | Starting a resume search                                                                    | The first of the two main<br>business scenarios of the ap<br>plication                                                                 |
| Publish<br>vacancy<br>draft      | Publication of a vacancy draft<br>according to an agreed speci<br>fication<br>with the user | The second main scenario.<br>Without it, there is no busi<br>ness outcome of the publica<br>tion                                       |

The minimum set of OpenAPI intentions are created using the business opportunities. Execute resume search and publish vacancy draft are the two main scenarios in the HR case application. Without them, the system does not make sense.

In conclusion, nine critical domain and six system entities were extracted from HR case as gold standard for future evaluation. Also, this standard includes six minimum API intentions. All these artifacts are mandatory to be in the system. These entities and API intentions were chosen by the principle that without them the system would not work how it should be in case of HR application. Further evaluation is presented in the next paragraph.

# **3.3 Results: metric-based assessment and OpenAPI quality analysis**

This paragraph is about experimental evaluation. All checks were done on one HR case which was presented in the first paragraph. Three experiments were conducted. The first experiment was the basic run of Architect Agent part in the pipeline, where all architectural modules are generated. The second experiment was the

comparison of OpenAPI specifications before and after semantic decomposition which is performed in graph 5. The third experiment was the comparison with the results after running universal Cursor agent in one-shot request.

To compare all results and to test system consistency, a standard with fixed critical nine domain entities and six system entities, and six minimum OpenAPI intentions was created manually. This comparison was based on several metrics which are suitable for this case:

- 1) coverage how all domain/system entities, and OpenAPI intentions are covered in comparison with gold standard;
- 2) consistency of layers all artifacts should be connected to each other (use cases, atomic commands and queries, diagrams, OpenAPI specification, modules);
- 3) the structural quality of OpenAPI intentions they cannot have any duplications, naming and grouping around chat request;
- 4) end-to-end consistency of architecture all modules and interfaces are consistent with same OpenAPI specification, all generated diagrams should cover all generated use cases.

### 3.3.1 Coverage and consistency

The first experiment was conducted. The Architect Agent generated all artifacts from entities to diagrams. The results are promising: the pipeline showed full coverage of all gold standard entities and OpenAPI intentions. The results are presented in Table 5.

Table 5 – The results of the Architect Agent pipeline assessment

| Level or criterion              | Result        | Notes                               |
|---------------------------------|---------------|-------------------------------------|
| Graph 5: domain entities        | 9 / 9         | All the critical domain enti        |
|                                 |               | ties<br>are covered                 |
| Graph 5: system entities        | 6 / 6         | All the critical system<br>entities |
|                                 |               | are covered                         |
| Graph 5: commands and re        |               | All atomic commands and re          |
| quesrts<br>connected to use     | Full coverage | quests are consistent with the      |
| cases                           |               | approved use cases                  |
| Graph 6: minimal<br>API intents | 6 / 6         | All the<br>OpenAPI<br>intentions    |
|                                 |               | are presented in the contract       |

## The continuation of Table 5

| Graph 6: command and re<br>quests connected to OpenAPI  | Full tracing | Commands and requests are<br>connected to all OpenAPI in<br>tentions   |
|---------------------------------------------------------|--------------|------------------------------------------------------------------------|
| Graph 7: modules connected<br>to OpenAPI                | Full tracing | Modules and dependencies<br>are consistent with the same<br>OpenAPI    |
| Graph 8: diagrams connected<br>to modules and use cases | Full tracing | Diagrams are consistent with<br>architectural modules and use<br>cases |

In conclusion, the pipeline shows the full coverage of standard entities and minimum OpenAPI intentions. This is the advantage of this pipeline.

#### 3.3.2 OpenAPI specification comparison

The second experiment was aimed at OpenAPI specification comparison before and after integrating the semantic decomposition graph 5 into the pipeline. The results are presented in Table 6.

Table 6 – OpenAPI specification comparison before and after semantic decomposition

| Indicator                          | Before                                    | After                                                                |
|------------------------------------|-------------------------------------------|----------------------------------------------------------------------|
| HTTP operations                    | 27                                        | 15                                                                   |
| Structure                          | Parallel /chat and /vacations,<br>repeats | Grouping around chat re<br>quests<br>and scenarios; no par<br>allels |
| Naming                             | Inconsistent publication op<br>tions      | A single dictionary from<br>commands and queries                     |
| Tracing to commands and<br>queries | Weak                                      | Full on operations                                                   |

Without semantic decomposition the OpenAPI contract has the same business story which is described in different ways. There are parallel branches of the chat and job searching lifecycle. There are repeated actions, and the names of similar operations diverge. In addition, the OpenAPI specification before integration of semantic decomposition had 27 HTTP operations. After integration, the new specification has 15 operations.

The examples of OpenAPI specification problems before integration of semantic decomposition are presented in Figure 26.

Figure 26 – The example of OpenAPI problems before graph 5 integration

After integration semantic decomposition, the OpenAPI structure has 15 operations, so operations were reduced by 1.8 times. The example of OpenAPI specification after using semantic decomposition is presented in Figure 27.

Figure 27 – The example of OpenAPI specification after integration graph 5

As seen in Figure 27, visually, the chat request block dominates. There are not any duplicates and similar names in different paths.

# 3.3.3 Comparing a pipeline with a Cursor

The third experiment was conducted to compare pipeline results and Cursor results. The universal Cursor agent with one-shot request was done. The request included a detailed prompt describing which architectural artifacts needed to be created based on the case. A description of the HR case was also attached. The results are presented in Table 7.

Table 7 – Comparing a pipeline and a cursor

| Criteria                                            | Architect Agent                                              | Cursor (one-shot)                                                                                |
|-----------------------------------------------------|--------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| Domain entities gold cover<br>age (9 entities)      | Full                                                         | Incomplete: there are no ex<br>plicit roles for the search, va<br>cancy and draft specifications |
| System<br>entities gold coverage<br>(6<br>entities) | Full                                                         | Incomplete                                                                                       |
| API coverage (6<br>intents)                         | Full                                                         | Incomplete: search and publi<br>cation are not in the OpenAPI                                    |
| Commands and queries con<br>nected to<br>OpenAPI    | Consistent                                                   | There are commands, but<br>there is no REST for key ac<br>tions                                  |
| Use cases, diagrams and con<br>tract are connected  | One chain (specificica<br>tionsV2 and use cases in<br>dexes) | Its own<br>cases scenarios, weak<br>end-to-end tracing                                           |
| OpenAPI: volume and<br>quality                      | Reduced<br>operations after<br>graph 5, full reference       | More paths, but without clos<br>ing the main outcomes of the<br>case                             |
| Reproducibility                                     | Graph and the deterministic<br>assembly                      | Variable one-shot                                                                                |

As a result, Cursor agent presered more entities and HTTP operations. In terms of consistency and completeness, Cursor results are worse than the Architect Agent results. The reason is that the critical business actions such as starting search or publishing a vacancy draft remain out of contract. This is the main disadvantage of using one-shot Cursor agent.

### *Conclusions on the third chapter:*

The goal of this chapter was to test Architect Agent on a business case and to analyze the coverage and completeness of generated artifacts.

The initial data is the prepared HR case application description.

The study found the following conclusions:

- 1. A gold standard for domain and system entities, and OpenAPI specification was manually created. This standard was used for evaluation of generated artifacts to check the coverage, consistency, and OpenAPI quality.
- 2. The experiment showed that the Architect Agent part of the pipeline provided the full coverage of domain and system entities, minimum OpenAPI intentions. The atomic commands and queries are consistent with use cases.

---

<!-- chunk:61-65 source:sheet_1_14_05_Федотова__p061-065.md -->

- 3. The integration of graph 5 with semantic decomposition into entities, commands and queries improved OpenAPI structure. It reduced the number of HTTP operations from 27 to 15. There are no duplications of parallel branches. In addition, business scenarios in chat request and publication vacancy draft were improved.
- 4. The Cursor one-shot request with the same HR case showed lower completeness and consistency than the Architect Agent pipeline. The critical roles of specifications were not highlighted. Also, the intentions of searching and publishing vacancy were not reflected in OpenAPI specification.
- 5. The Architect Agent pipeline with graph orchestration is better than the universal one-shot agent.

## **CONCLUSION**

The goal of this work was to design, implement and conduct experiments on Architect Agent part of the multi-agent system based on LLMs. This part of the pipeline generates all architectural artifacts from domain and system entities, atomic commands and queries, OpenAPI specification to architectural modules and diagrams.

The first chapter involves information about problems of producing formal and well-structured requirements for applications generation. The analysis of multi-agent systems (ChatDev, MetaGPT, AutoGen, etc.) is produced. The comparison of these approaches was conducted identifying their limitations. These methods have some weaknesses in ensuring the OpenAPI contract quality. The architectural modules were identified which are needed for architecture description: domain entities, system entities, atomic commands and queries, architectural modules, Open-API contracts and diagrams.

The second chapter describes the design and implementation of the Architect Agent in the whole pipeline of application generation. The Architect Agent generated all required architectural artifacts from project description, functional and non-functional requirements and use cases. This part of the pipeline consists of four graphs. Graph 5 extracts by semantic decomposition domain and system entities, atomic commands and queries. Graph 6 generates OpenAPI specification based on previous generated information. Graph 7 generated all architectural modules. Graph 8 generates component diagram and use cases and activity diagrams.

The third chapter presents experiments and their results. The HR case which was used for experimental validation is a detailed text document with description of a web application for HR searching and screening candidates for vacancies. The manual gold standard of domain and system entities and minimum OpenAPI intentions was fixed. They were chosen by the principle that without them the system would not work how it should be in case of HR application. As a result, the Architect agent showed full coverage of the gold standard. The second experiment showed that the integration of semantic decomposition by graph 5 in the pipeline improved the OpenAPI structure. The third experiment showed that the Cursor one-shot request with the same HR case showed lower completeness and consistency than the Architect Agent pipeline.

The further work is related to expanding the set of cases and benchmarks to test the system. The second future work will be related to conduct experiments on generating backend code based on produced contracts.

## **LIST OF REFERENCES AND SOURCES**

- 1. From Requirements to Architecture: An AI-Based Journey to Semi-Automatically Generate Software Architectures - https://arxiv.org/abs/2401.14079
- 2. ARLO: A Tailorable Approach for Transforming Natural Language Software Requirements into Architecture using LLMs <https://arxiv.org/abs/2504.06143>
- 3. A Functional Software Reference Architecture for LLM-Integrated Systems - <https://arxiv.org/abs/2501.12904>
- 4. Software Development Life Cycle Perspective: A Survey of Benchmarks for Code Large Language Models and Agents <https://arxiv.org/abs/2505.05283>
- 5. Large Language Models for Code Generation: A Comprehensive Survey of Challenges, Techniques, Evaluation, and Applications <https://arxiv.org/abs/2503.01245>
- 6. Comprehensive Evaluation of Large Language Models on Software Engineering Tasks: A Multi-Task Benchmark - <https://arxiv.org/abs/2602.07079>
- 7. Using Large Language Models for Natural Language Processing Tasks in Requirements Engineering: A Systematic Guideline <https://arxiv.org/abs/2402.13823>
- 8. ChatDev: Communicative Agents for Software Development <https://aclanthology.org/2024.acl-long.810/>
- 9. MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework - <https://arxiv.org/abs/2308.00352>
- 10. Multi-Agent Collaboration via Cross-Team Orchestration <https://arxiv.org/abs/2406.08979>
- 11. Planning-Driven Programming: A Large Language Model Programming Workflow - <https://arxiv.org/abs/2411.14503>
- 12. Agent AI with LangGraph: A Modular Framework for Enhancing Machine Translation Using Large Language Models - <https://arxiv.org/abs/2412.03801>

- 13. LLM Powered Autonomous Agents [https://lili](https://lilianweng.github.io/posts/2023-06-23-agent/)[anweng.github.io/posts/2023-06-23-agent/](https://lilianweng.github.io/posts/2023-06-23-agent/)
- 14. SpeCrawler: Generating OpenAPI Specifications from API Documentation Using Large Language Models - <https://arxiv.org/abs/2402.11625>
- 15. Generating OpenAPI Specifications from Online API Documentation with Large Language Models - <https://aclanthology.org/2025.acl-industry.18/>
- 16. SpeCrawler: Generating OpenAPI Specifications from API Documentation Using Large Language Models - <https://arxiv.org/abs/2402.11625>
- 17. You Can REST Now: Automated REST API Documentation and Testing via LLM-Assisted Request Mutations - <https://arxiv.org/abs/2402.05102>
- 18. RESTRuler: Towards Automatically Identifying Violations of RESTful Design Rules in Web APIs - <https://arxiv.org/abs/2402.13710>
- 19. LRASGen: LLM-based RESTful API Specification Generation <https://arxiv.org/abs/2504.16833>
- 20. Generating Accurate OpenAPI Descriptions from Java Source Code <https://arxiv.org/abs/2410.23873>
- 21. A Layered Architecture for Developing and Enhancing Capabilities in Large Language Model-based Software Systems - <https://arxiv.org/abs/2411.12357>
- 22. NOMAD: A Multi-Agent LLM System for UML Class Diagram Generation from Natural Language Requirements - <https://arxiv.org/abs/2511.22409>
- 23. Natural Language Processing for Requirements Traceability <https://arxiv.org/abs/2405.10845>
- 24. Formation of requirements traceability in the process of information systems design - <https://arxiv.org/abs/2506.11018>
- 25. ReqToCode: Embedding Requirements Traceability as a Structural Property of the Codebase - <https://arxiv.org/abs/2603.13999>
- 26. Model Generation with LLMs: From Requirements to UML Sequence Diagrams - <https://arxiv.org/abs/2404.06371>
- 27. MermaidSeqBench: An Evaluation Benchmark for NL-to-Mermaid Sequence Diagram Generation - <https://arxiv.org/abs/2511.14967>

---

<!-- chunk:66-70 source:sheet_1_14_05_Федотова__p066-070.md -->

- 28. Benchmarking Requirement-to-Architecture Generation with Hybrid Evaluation - <https://arxiv.org/abs/2604.06683>
- 29. An LLM-as-Judge Metric for Bridging the Gap with Human Evaluation in SE Tasks - <https://arxiv.org/html/2505.20854v1>
- 30. JudgeBench: A Benchmark for Evaluating LLM-based Judges <https://arxiv.org/abs/2410.12784>
- 31. CodeJudgeBench: Benchmarking LLM-as-a-Judge for Coding Tasks <https://arxiv.org/abs/2507.10535>
- 32. TraceLLM: Leveraging Large Language Models with Prompt Engineering for Enhanced Requirements Traceability <https://arxiv.org/html/2602.01253v1>
- 33. Synergistic Enhancement of Requirement-to-Code Traceability: A Framework Combining Large Language Model based Data Augmentation and an Advanced Encoder - <https://arxiv.org/html/2509.20149v2>
- 34. APIstic: A Large Collection of OpenAPI Metrics [https://dl.acm.org/doi/10.1145/3643991.3644932?\\_\\_cf\\_chl\\_rt\\_tk=aiENtj1pm0nKN](https://dl.acm.org/doi/10.1145/3643991.3644932?__cf_chl_rt_tk=aiENtj1pm0nKN9ME8T34_MPWRTC_bGZp4bQcKQdTSsE-1778840599-1.0.1.1-leZj699yyQCtet2jf5clxNJKoRyDj3RqjONsxfd5BXE) [9ME8T34\\_MPWRTC\\_bGZp4bQcKQdTSsE-1778840599-1.0.1.1-leZj699yyQC](https://dl.acm.org/doi/10.1145/3643991.3644932?__cf_chl_rt_tk=aiENtj1pm0nKN9ME8T34_MPWRTC_bGZp4bQcKQdTSsE-1778840599-1.0.1.1-leZj699yyQCtet2jf5clxNJKoRyDj3RqjONsxfd5BXE)[tet2jf5clxNJKoRyDj3RqjONsxfd5BXE](https://dl.acm.org/doi/10.1145/3643991.3644932?__cf_chl_rt_tk=aiENtj1pm0nKN9ME8T34_MPWRTC_bGZp4bQcKQdTSsE-1778840599-1.0.1.1-leZj699yyQCtet2jf5clxNJKoRyDj3RqjONsxfd5BXE)
- 35. R2Code: A Self-Reflective LLM Framework for Requirements-to-Code Traceability - <https://arxiv.org/abs/2604.22432>
- 36. Leveraging Graph-RAG and Prompt Engineering to Enhance LLM-Based Automated Requirement Traceability and Compliance Checks <https://arxiv.org/abs/2412.08593>
- 37. LLM-Based Multi-Artifact Consistency Verification forProgramming Exercise Quality Assurance <https://dl.acm.org/doi/epdf/10.1145/3769994.3770042>

### APPENDIX A – HR CASE

# Подробное описание кейса веб-приложения для HR-поиска

# ## 1. Назначение приложения

Приложение предназначено для поддержки процесса подбора специалистов. Это **\*\*много-пользовательское web-приложение**\*\* с личными кабинетами пользователей. Каждый пользователь работает под своей учетной записью и имеет доступ только к своим данным: своим чатам-запросам, своей истории сообщений, своим результатам поиска и своим результатам скрининга.

Пользователь создает отдельный запрос на подбор, ведет диалог с системой в рамках этого запроса, а встроенный LLM-агент определяет сценарий работы по смыслу запроса пользователя. Поддерживаются только два сценария:

- подготовка \*\*спецификации поиска резюме\*\* и запуск поиска;
- подготовка **\*\*спецификации вакансии\*\*** для публикации черновика вакансии и запуск публикации.

Приложение должно быть реализовано как **\*\*web-приложение\*\***. Отдельная desktop-версия не требуется.

## 2. Технологические ограничения

Для реализации приложения необходимо учитывать следующие ограничения:

- приложение разрабатывается как web-приложение;
- основной язык разработки **\*\*Python\*\***;
- для работы с чатами и всей связанной с ними интерактивной логикой должны использоваться \*\*WebSocket-соединения\*\*.
- ## 3. Общая структура приложения

После авторизации пользователь попадает в свой личный кабинет. Основной интерфейс включает левое боковое меню и рабочую область.

В левом боковом меню доступны два пункта:

- **\*\*Создать запрос\*\***;
- \*\*Чаты\*\*.

Дополнительно в приложении присутствует блок аутентификации, включающий:

- вход;
- регистрацию.

Раздел \*\*«Чаты» \*\* является стартовым экраном после авторизации.

Разделения по ролям не предусмотрено, но приложение должно поддерживать работу нескольких пользователей с разными аккаунтами и изолированными данными.

# ## 4. Основная сущность приложения

Основной рабочей сущностью приложения является \*\*чат-запрос на подбор специалиста\*\*.

Каждый чат-запрос содержит:

- название запроса;
- историю сообщений пользователя и системы;
- текущий контекст подготовки спецификации поиска резюме, если сценарий связан с поиском резюме;
- текущий контекст подготовки спецификации вакансии, если сценарий связан с публикацией черновика вакансии;
- последний актуальный результат поиска кандидатов, если в рамках данного чата запускался поиск;
- результаты скрининга по кандидатам, если скрининг запускался.

История сообщений должна сохраняться между сессиями пользователя. Если пользователь закрыл приложение или вышел из него до завершения сценария, при повторном открытии он должен иметь возможность вернуться к существующему чату и продолжить работу.

Все данные чат-запроса принадлежат только тому пользователю, в чьем личном кабинете был создан этот чат.

Подготовленные в чате спецификации не являются самостоятельными сущностями приложения. Они не имеют отдельного жизненного цикла и не сохраняются как отдельные объекты. Агент удерживает их в контексте диалога, показывает пользователю в виде JSON и после согласования сразу использует для поиска или публикации без дополнительного подтверждения.

# ## 5. Экран аутентификации

В приложении должны быть предусмотрены отдельные экраны для:

- входа;
- регистрации.

После успешной авторизации пользователь получает доступ к своему личному кабинету и ко всей функциональности приложения без разделения по ролям.

## ## 6. Пункт меню «Создать запрос»

При нажатии на пункт меню **\*\***«**Создать запрос**»**\*\*** открывается модальное окно создания нового чата-запроса.

Модальное окно содержит:

- поле ввода названия нового чата;
- кнопку **\*\*«Создать»\*\***;
- кнопку **\*\*«Отмена»\*\***;
- кнопку закрытия окна.

Поведение модального окна:

- при нажатии **\*\*«Отмена»\*\*** или кнопки закрытия окно просто закрывается без создания нового чата;
- при нажатии **\*\*«Создать»\*\*** система создает новый чат-запрос с указанным названием в личном кабинете текущего пользователя и отображает его в разделе **\*\*«Чаты»\*\***.

```
## 7. Раздел «Чаты»
```

Раздел **\*\*«Чаты»\*\*** содержит список сохраненных чат-запросов текущего пользователя.

Каждый элемент списка представляет собой кликабельную карточку. На карточке отображаются:

- название чата-запроса;
- иконка удаления.

При нажатии на карточку пользователь открывает соответствующий чат-запрос. При нажатии на иконку удаления удаляется весь связанный с данным чатом контекст, включая:

- сам чат-запрос;
- историю сообщений;
- результаты поиска;
- результаты скрининга.

Все действия, связанные с уточнением запроса, подготовкой спецификаций, редактированием, запуском поиска и запуском публикации, выполняются **\*\*только внутри конкретного чат-запроса в разделе «Чаты»\*\***.

## 8. Экран чата-запроса

Экран конкретного чат-запроса состоит из двух основных областей:

- **\*\*левая область\*\*** чат пользователя и системы;
- **\*\*правая область\*\*** результаты поиска кандидатов.

В верхней части экрана отображается название текущего запроса.

#### ### 8.1. Левая область: чат

Левая область предназначена для последовательного диалога пользователя и отдельного LLM-агента.

Пользователь вводит текстовый запрос в свободной форме. LLM-агент анализирует смысл сообщения и самостоятельно определяет, к какому из двух сценариев относится запрос:

- сценарий подготовки \*\*спецификации поиска резюме\*\* для поиска резюме;
- сценарий подготовки \*\*спецификации вакансии\*\* для публикации черновика вакансии.

Других сценариев в приложении не предусмотрено.

Если информации недостаточно, агент задает уточняющие вопросы в том же чате. Агент должен учитывать не только последнее сообщение, но и всю доступную историю диалога данного чата.

## ### 8.2. Сценарий поиска резюме

Если пользователь пишет сообщения вида:

- «Нужно найти специалиста...»
- «Сейчас ишем...»
- «Поиск...»

или любые другие формулировки того же смысла, агент должен интерпретировать это как сценарий поиска резюме.

В этом случае агент:

- 1. собирает из диалога данные для \*\*спецификации поиска резюме\*\*;
- 2. задает уточняющие вопросы, если обязательных или важных данных не хватает;
- 3. после готовности показывает пользователю итоговую спецификацию поиска резюме в виде **\*\*JSON\*\*** в чате;
- 4. поддерживает редактирование спецификации по сообщениям пользователя;
- 5. после подтверждающего сообщения пользователя запускает поиск резюме с использованием tool-calling.

# ### 8.3. Сценарий публикации черновика вакансии

Если пользователь пишет сообщения вида:

- «Полготовь черновик вакансии...»
- «Опубликуй вакансию...»
- «Опубликуй черновик...»

---

<!-- chunk:71-73 source:sheet_1_14_05_Федотова__p071-073.md -->

или любые другие формулировки того же смысла, агент должен интерпретировать это как сценарий публикации черновика вакансии.

В этом случае агент:

- 1. собирает из диалога данные для \*\*спецификации вакансии\*\*;
- 2. задает уточняющие вопросы, если обязательных или важных данных не хватает;
- 3. после готовности показывает пользователю итоговую спецификацию вакансии в виде **\*\*JSON\*\*** в чате:
- 4. поддерживает редактирование спецификации по сообщениям пользователя;
- 5. после подтверждающего сообщения пользователя отправляет спецификацию на публикацию черновика вакансии с использованием tool-calling.

### ### 8.4. Ответственность LLM-агента

Вся логика, связанная с чатом, находится в зоне ответственности LLM-агента. Это включает:

- определение сценария по смыслу пользовательского запроса;
- сбор и уточнение данных до получения полной информации по требуемым полям спецификации:
- подготовку \*\*спецификации поиска резюме\*\*;
- подготовку \*\*спецификации вакансии\*\*;
- вывод подготовленных JSON-спецификаций в чат;
- редактирование спецификаций по сообщениям пользователя;
- запуск поиска;
- запуск публикации.

Для этой логики **\*\*не создаются отдельные пользовательские формы, отдельные пользовательские экраны, отдельные специальные компоненты интерфейса или отдельные эндпоинты, дублирующие поведение агента\*\*.** Основное взаимодействие происходит через диалог в чате и tool-calling агента.

# ### 8.5. Действия после подготовки спецификации

После того как агент показал пользователю итоговую JSON-спецификацию, пользователь может:

- внести правки текстом в том же чате;
- инициировать запуск поиска или публикации подтверждающим сообщением.

Отдельные фиксированные кнопки бизнес-действий не предусматриваются. Ключевым является то, что редактирование спецификаций и запуск команд поиска/публикации выполняются через логику LLM-агента внутри чата.

### 8.6. Обработка ошибок поиска и публикации

Если во время поиска или публикации возникла ошибка или внешний сервис недоступен, система должна возвращать в чат краткое сообщение с понятной пользователю информацией о причине сбоя или типе ошибки, если такая информация доступна. Сообщение должно помогать понять, что именно не удалось выполнить, не раскрывая внутренних технических деталей системы.

Дополнительные сложные сценарии обработки ошибок на текущем этапе не требуются.

## 9. Правая область экрана чата: результаты поиска

Правая область экрана чата используется для отображения результатов поиска кандидатов по текущему запросу, если в рамках этого чата был выполнен сценарий поиска резюме.

После успешного запуска поиска здесь отображается список кликабельных карточек кандидатов. Если поиск еще не запускался, по нему нет результата или текущий чат относится к сценарию публикации вакансии, правая область может оставаться пустой.

Каждая карточка кандидата представляет краткое представление найденного резюме и используется как точка входа в более подробный просмотр информации по кандидату.

## 10. Модальное окно кандидата из результатов поиска

При нажатии на карточку кандидата, отображаемую в результатах поиска, открывается модальное окно кандидата.

Модальное окно содержит две вкладки:

- \*\*Резюме\*\*;
- \*\*Скрининг\*\*.

### 10.1. Вкладка «Резюме»

Вкладка \*\*«Резюме»\*\* открывается первой по умолчанию. На ней отображается полная информация о кандидате, доступная из его резюме.

На этой же вкладке в нижней части доступна кнопка \*\*«Запустить скрининг»\*\*.

При нажатии на эту кнопку система инициирует скрининг по выбранному кандидату. После запуска пользователь может закрыть модальное окно и вернуться к нему позже.

### 10.2. Вкладка «Скрининг»

Если скрининг не был запущен, на вкладке \*\*«Скрининг»\*\* отображается простое служебное сообщение о том, что скрининг не был запущен. Если скрининг был запущен, но

результаты еще не получены - на вкладке отображается простое служебное сообщение о том, что скрининг был запущен, данные появятся позже.

После завершения скрининга и получения результатов, на вкладке \*\*«Скрининг»\*\* должны отображаться:

- история диалога скрининга;
- итоговая сводка по результатам скрининга.

#### ## 11. Навигационная модель

Навигационная модель web-приложения должна быть простой и постоянной.

# Основные переходы:

- после авторизации пользователь попадает в свой личный кабинет и в раздел \*\*«Чаты» \*\*;
- из левого меню может открыть \*\*«Создать запрос»\*\* или \*\*«Чаты»\*\*;
- из раздела \*\*«Чаты»\*\* открывает конкретный чат-запрос;
- весь основной сценарий работы выполняется внутри этого чата;
- из экрана чата пользователь открывает модальные окна кандидатов, попадает на вкладку **\*\*Резюме\*\***, также внутри этого же модального окна он может переключиться на вкладку **\*\*Скрининг\*\***.

Основной рабочий сценарий сосредоточен внутри конкретного чат-запроса в разделе \*\*«Чаты»\*\*.

## ## 12. Границы текущей версии

В текущую версию не входят:

- отдельный каталог спецификаций вне контекста чатов;
- дополнительные пользовательские сценарии работы с чатом, кроме двух поддерживаемых агентом сценариев;
- отдельные формы или отдельные экраны для запуска поиска;
- отдельные формы или отдельные экраны для публикации черновика вакансии;
- отдельные пользовательские формы для редактирования спецификаций вне чата;
- каталог резюме как отдельный раздел приложения;
- действия подбора вне чата;
- отдельная desktop-версия приложения.
