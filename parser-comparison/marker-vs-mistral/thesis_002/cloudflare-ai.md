<file name="thesis__p0001-0005.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
THE MINISTRY OF SCIENCE AND HIGHER EDUCATIONOF THE RUSSIAN FEDERATIONITMO UniversityArtificial Intelligence Technologies FacultyEducational program: Big Data and Machine LearningSubject area (major): 01.04.02. Applied mathematics and informaticsMASTER’S THESISon the topic:MODELING AND DEVELOPMENT OF A MULTI-AGENT SYSTEM BASEDON LARGE LANGUAGE MODELS FOR AUTOMATED SOFTWARE SPECI-FICATION AND ARCHITECTURE GENERATIONStudent:Group No. J4233 Fedotova Karina DmitrievnaSupervisor:Associate Professor, PhD Filatova Anastasia AlekseevnaSaint Petersburg2026



### Page 2
ASSIGNMENT



### Page 3
ABSTRACT



### Page 4
4TABLE OF CONTENTINTRODUCTION ............................................................................................................... 61 THEORETICAL FOUNDATIONS OF AUTOMATED SOFTWARESPECIFICATION AND ARCHITECTURE GENERATION............................................ 81.1 Approaches to automated generation of software architecture and design artifacts ..... 81.2 Large language models in software engineering ................................................ 121.3 Multi-agent systems and workflow orchestration for design generation .................... 151.3.1 ChatDev ....................................................................................................... 151.3.2 MetaGPT .................................................................................................................. 171.3.3 Croto ............................................................................................................ 191.3.4 LPW............................................................................................................. 201.3.5 Common components of LLM agents ......................................................... 211.4 Contract-first API specifications and architecture descriptions for code
generation .......................................................................................................................... 221.4.1 OpenAPI as an invariant contract between development stages .............................. 221.4.2 Architectural modules, caller-provider interfaces, dependencies and traceability torequirements ...................................................................................................................... 241.4.3 Mermaid diagrams as an accompanying artifact ...................................................... 241.5 Evaluation methods for generating specification and architecture artifacts ....... 261.5.1 Assessment of completeness and coverage .............................................................. 261.5.2 Consistency assessment ............................................................................................ 271.5.3 OpenAPI structural quality ....................................................................................... 281.5.4 LLM-as-a-Judge and rubricated assessment ............................................................ 292 DESIGN AND IMPLEMENTATION OF THE ARCHITECT AGENT SUBSYSTEMIN THE PIPELINE ............................................................................................................ 32



### Page 5
52.1 Source requirements, project context, and overview of the multi-agent pipeline up to
specification structuring .................................................................................................... 322.2 Specification structuring: domain and system models, commands and queries ......... 352.2.1 Domain entities ......................................................................................................... 372.2.2 System entities .......................................................................................................... 382.2.3 Commands and queries............................................................................................. 382.3 Derivation of the REST contract in OpenAPI notation ............................................... 402.4 Modular architecture and inter-module interfaces ...................................................... 432.5 Design documentation as Mermaid diagrams ............................................................. 453 EXPERIMENTAL EVALUATION .............................................................................. 503.1 Case study .................................................................................................................... 503.2 Gold-standard annotation: contents, criteria for critical elements, and rationale ........ 533.2.1 Critical domain entities............................................................................................. 533.2.2 Critical system entities ............................................................................................. 543.2.3 Minimum OpenAPI intentions ................................................................................. 553.3 Results: metric-based assessment and OpenAPI quality analysis ............................... 563.3.1 Coverage and consistency ........................................................................................ 573.3.2 OpenAPI specification comparison .......................................................................... 583.3.3 Comparing a pipeline with a Cursor ......................................................................... 59CONCLUSION ................................................................................................................. 62LIST OF REFERENCES AND SOURCES ...................................................................... 64APPENDIX A – HR CASE ............................................................................................... 67

</file>

<file name="thesis__p0006-0010.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
6INTRODUCTIONModern software system development relies on informal requirements bynon-technical writers. The creation of the architectural artifacts from these require-ments is time-consuming which can lead to errors and inconsistencies. Today, largelanguage models and multi-agent systems are able to automate part of architecturalartifacts preparation. The relevance of this work is due to the need of verifiableworkflow generation of architectural artifacts.The scientific literature discusses approaches to automatic generation of ar-chitecture artifacts. There are few approaches of multi-agent systems such asChatDev and MetaGPT which demonstrate the effectiveness of agent cooperationand script flexibility. However, for establishing OpenAPI quality these approachesare not developed.The object of the research is the processes of automated generation of softwarespecifications and architectural artifacts based on large language models inmulti-agent systems.The subject of the research is implementation of Architect Agent with Lang-Graph graphs for generating entities, commands and queries, API contracts, modulararchitecture, and diagrams from user requirements.The purpose of the work is to model, implement and experimentally evaluatethe Architect Agent of a multi-agent LLM system for the automated generation ofthe OpenAPI contract and an architectural description of the system.The objectives of the research are the following:1) to define the role of the Architect Agent in the multi-agent system;2) to design and implement the API contract generation subsystem;3) to design and implement the modular architecture generation subsys-tem;4) to design and implement module dependency analysis and interfacegeneration between caller-provider modules;5) to design and implement the diagram generation subsystem;



### Page 2
76) to define an experimental methodology and conduct experiments tomeasure generation quality by submodules.The practical significance of the work is to reduce the labor required to movefrom an application requirement to the agreed API contract and architecture artifactswhich are suitable for coding.The scientific novelty is that the graph-orchestrated Architect Agent pipelineis proposed with semantic decomposition of application requirements and architec-tural modules generation. In addition, the end-to-end traceability is provided fromuse cases to architecture modules generation.The research methods include analysis of scientific and technical literature,software system design and agent graph orchestration (LangGraph).The methodological and theoretical basis of the research includes research onmulti-agent systems and agent-based workflows, OpenAPI specification, Lang-Graph and LangChain documentation.



### Page 3
81 THEORETICAL FOUNDATIONS OF AUTOMATED SOFTWARESPECIFICATION AND ARCHITECTURE GENERATIONIn this chapter, the approaches to automated generation of architectural arti-facts are reviewed. The role of large language models is identified. Four multi-agentsystems are compared with identified advantages and limitations (ChatDev,MetaGPT, Croto and LPW). Finally, architectural artifacts and evaluation methodsfor generated artifacts are reviewed.1.1 Approaches to automated generation of software architecture anddesign artifactsDesign of software architecture is one of the most challenging steps in soft-ware development. The reason is that the quality of the future application dependson it: how it will be reliable or which performance it will have.However, developers always face some difficulties in creating software archi-tecture. These problems can be divided into external and internal ones. Externalproblems are connected to the fact that architects always work under pressure whilecreating software architecture is a time-consuming process. Internal problems areconnected to the human factor: the lack of experience increases the number of mis-takes. That is why it is better to use automated generation.There are some approaches for automated generation of software architectureand design artifacts. The first approach is the semi-automated generation of archi-tectural candidates using artificial intelligence (AI) [1]. The key idea of this ap-proach is semi-automated generation and evaluation of several options. So, archi-tects still have the whole control and the ability to refine the architecture.The authors suggest six steps in this approach:1) generating domain models and use cases;2) human refining of generated artifacts;3) generating architectural candidates;4) automatic evaluation of generated candidates;5) human clarification of candidates;6) selection of the final architecture.



### Page 4
9On the first step, the user gives the Large Language Model (LLM) functionaland non-functional requirements. LLM generates domain models and use-cases. Ar-chitect has the opportunity to edit the result by prompting models. On the secondstep, he can correct the generated artifacts by himself.On the third step, the system generates the architectural candidates using do-main models, use-cases and all requirements. In addition, LLM generates architec-tural design methods (ADM) explaining what the purpose of each generated candi-date is. On the fourth step, there is the evaluation and comparison of generated can-didates. On the fifth step, the architect is evaluating the results. He can ask LLM tocorrect some candidates. And on the last step, he selects the best candidate accordingto their advantages and disadvantages.The authors conducted the exploratory experiment to investigate the ability ofLLMs to generate domain models from requirements. They asked two LLMs,LLaMA2 70B and GPT-3.5, to generate domain model in PlantUML format from91 requirements of MobSTr benchmark. Both models could highlight the key pointsof the requirements. However, the models misunderstood the task: instead of mod-elling the domain model, they started to model the system itself. There were differ-ences between the results. LLaMA2 70B did not build links between the concepts.GPT-3.5, on the other hand, made it successful. The authors improved the results byprompting the models.The authors believe that this approach can help architects to create a new sys-tem architecture or to correct the old one and adapt it to new requirements. Theytend to think good prompted models can increase the quality of any system architec-ture and reduce the time.The second approach of automated generation of software architecture differsfrom the previous one. The previous method is based on a six-step process and in-volves the active participation of a person in correcting the generated artifacts ateach step. The key difference of the second method is that humans do not interferewith the generated artifacts. He only gives a set of requirements and asks models to



### Page 5
10generate the architecture artifacts. Then the model generates these artifacts withouthuman critique.This approach is called ARLO (Architecture from Requirements using LLMsand Optimization) [2]. This approach is automated. The key idea is to extract qualityattributes and conditions for the future architecture artifacts from textural require-ments. Unlike the first method, the ARLO authors identify only three steps in it:1) extracting relevant information from the requirements using LLM;2) grouping conditions;3) selecting the best architectural conditions thought optimization.In the first step, the textural requirements are given to LLM by the user. Themodel analyzes this information and gives the structed list of relevant architecturalrequirements with comments which include information about metrics of quality andrequirements.Each requirement has its own condition of usage. ARLO groups these condi-tions with the same meaning. In the second step, it uses embedding to find similarphrases and the LLM checks do they really have the same meaning. This is how thegroups of conditions (CG) are created [2]. Then, LLM needs to decide which of thesegroups of conditions can have the same meaning at the same time. Such sets of CGare called concurrent condition groups (CCGs) [2]. After that ARLO calculates foreach CCG how many requirements really ‘require’ a particular quality metric. Theserequirements are called priorities or weights.The last step includes the usage of matrix. ARLO prepares the special matrixfor each architectural solution. In this matrix it is indicated if the solution helps tothe quality attribute (+) or not (-), or it does not have any effect on the attribute (0).Solutions are divided into categories (for example, deployment, data storage, userchat). Only one solution can be selected from the category. To make this choice, foreach CCG a simple mathematical problem should be solved. We need to choosesolutions such as the sum of weighted points is maximal. The authors highlight as aresult; users can get different sets of solutions for different conditions.

</file>

<file name="thesis__p0011-0015.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
11ARLO is a formalized approach to automated generation and chose of soft-ware architecture. The authors believe that this approach helps to reduce the numberof hallucinations and makes the choosing process clearer.The first two approaches are aimed at automatic and semi-automatic genera-tion of software architecture. Unlike these approaches, the last one does not generatearchitecture at all [3]. The authors represent the ready-to-use standard template ofarchitecture which describes components and layers any system with LLMs shouldconsist of. The second difference from the previous approaches is that this methoddoes not use the textural requirements from user. It takes into account the typicalproblems of LLM systems such as security, data storage, chat session, monitoringetc. As a result, users get ready-made schemes from the LLM system ready-madescheme which they can use and fill it with specific information about their projectedsystem.The authors offer ready-to-use template for LLM systems [3]. Users need tofill in all necessary information about the systems’ architecture so they decrease thechances to forget about any topics about the architecture that should be considered.This template has 4 layers and 2 additional services that work around all layers atonce.The four layers are the following:1) the presentation layer – is a visual representation or what the user sees(e.g. web interface). Also, it includes connectors with external services (e.g. VK)and intermediate layer that checks and cleans requests;2) the applied logic layer – is the orchestrator which decides what do towith a request (e.g. translate the text, transcribe the audio);3) the LLM integration layer – is the main part of the system. First, thepreprocessor prepares the data (e.g. write the additional instructions to prompts) andthen the pre-trained LLM generates a response. Last, the post-processor prepares theoutput data in understandable view;4) the data management layer – it can be called a storage of the models,adapters, vector database and the dialog memory.



### Page 2
12There are two additional services which work around all four layers:1) monitoring – it monitors the response rate, errors, and stores user re-views;2) guardrail – checks the dangerous content in responses and compliancewith law.How do these layers and additional services work together? All these compo-nents of layers and additional services communicate with each other thought stand-ard protocols (e.g. REST, gRPC, asynchronous message queues). In addition, theauthors highlight that these components are independent so they can be changedseparately.This approach is useful as the architects have the checklist of the system ar-chitecture artifacts so they would not forget about something. It saves time and givesproven architecture.In this paragraph, there are three approaches for generating software architec-ture using LLMs were discussed. Each approach solves its objectives. The first ap-proach is for flexible domain models, the second one is for fast selection of keyobjects from requirements, and the third is for standardization of typical LLM sys-tems. Together, these approaches show the evolution of creating the system archi-tecture: from manual to fixed templates.1.2 Large language models in software engineeringNowadays, the role of large language models (LLMs) in software engineeringhas become increasingly important. It is a must-have tool in software engineering.A few years ago, engineers used LLMs just for generating parts of the code. Today,they are used in all steps in software engineering: from analyzing users request withsoftware requirements to system maintenance. This view is supported by differentinvestigations where it is confirmed that LLMs became an inseparable part of soft-ware engineering [4].The level of usage of LLMs in software engineering is still increasing. How-ever, engineers face some limitations with testing the quality and completeness re-quirements and architectural design. A review by Wang et al. (2026) covering



### Page 3
13178 benchmarks and 461 papers highlighted the notable imbalance: 61% of bench-marks and existing methods are focused on coding part of the projects [4]. Only 5%and 3%, respectively, are related to requirements and generation of architectural ar-tifacts [4]. This is an undervalued sphere of using LLMs in software developmentwhich has huge potential. Unfortunately, this stage is not developed enough likecode generation.LLMs have several advantages in application development. For example, theyspeed the code preparation process, check mistakes and typos, and help with rougharchitectural design. Also, they are useful for developers with lack of experience.However, according to Huynh & Lin, large language models make mistakes whichcannot be seen immediately [5]. These errors often appear in the one-shot approachwhen the model gets the user input and then gives a structed output: one final artifactper one request. The authors identified two types of mistakes:1) syntactic (for example, incorrect code structure or indentation errors);2) semantic (for example, misunderstanding the meaning and logic of userrequest or calling non-exist functions or variables).The authors conducted an experiment which showed unexpected numbers:around 40% of mistakes are syntactic. Other mistakes are semantic, and the numberof these errors increases with the increasing complexity of the task [5].These conclusions from the previous work are investigated deeper in Gun-awan & Amien (2026) work [6]. The authors conducted a huge investigationof 11 LLMs such as GPT-5.1, Qwen3-VL, GPT-4o etc. on five realistic tasks whichare often solved by software engineers:1) fixing a bug;2) adding CRUD functions;3) refactoring an ETL script;4) technical copywriting;5) research synthesis.The key result of this experiment is that models with high scores for qualitytask solving had a huge variation in efficiency. Thus, the model GPT-5.1 solved the



### Page 4
14task on 18.8 seconds with 3 calls, while Gemini-3 Flash solved the same task on625 seconds with 917 calls – both models got the excellent score [6]. The point ofthis work is that it is necessary to look at the efficiency of the model, not only thespeed and results.This all means that it is crucial to use controlled generation workflows whichtake into account the advantages and limitations of LLMs. Vogelsang & Fisch-bach (2024) indicated that these workflows are useful for requirements and specifi-cation tasks [7]. In addition, the authors tend to think that the quality of a result de-pends on the workflow organization (model architecture, input format, context andetc.). That is why they suggest four levels of control:1) prompting;2) fine-tuning;3) RAG technique (Retrieval-Augmented Generation);4) execution feedback.In other words, the main idea of this work is to construct the controlled gen-eration workflow properly around the model with a few levels of control. In thatcase, the model could be able to solve the task.The one-shot method has some limitations. The authors of the reviewed papersidentified the following limitations which often are seen in cases where the structuraloutput is required:1) duplicated operations and entities;2) incomplete coverage of requirements;3) internal inconsistences between result parts;4) poor traceability.Based on these paper works, it is recommended to use the controlledstep-by-step generation instead of one-shot generation. In practice, the whole gener-ation process should be divided into stages by checking the interim results betweenthem. First, it is needed to extract and structure the semantic units, then, to do con-tract specification, and then to generate architectural modules and visualization.



### Page 5
15In conclusion, the usage of LLMs in software engineering has huge potential.However, the limitations of LLMs should be considered. That is why it is better touse the managed pipeline which could help reduce the number of duplications, hal-lucinations and poor traceability.1.3 Multi-agent systems and workflow orchestration for designgenerationA few years ago, multi-agent systems appeared. These systems are better thana single LLM because they increase sustainability and quality of generated artifactsin complex software tasks. In comparison with one-shot approach, the advantageand the key idea of multi-agent systems is the usage of the number of agents whereeach agent has its own role in the system. Moreover, these systems include interme-diate checks after work steps and sequential transfer of artifacts between agents. Asa result, the software generation process becomes more manageable and more real-istic in comparison with the real development process.The multi-agent systems could be compared with human team-work becausethey include task decomposition, role allocation (each agent does its part of work),and collective decision-making. That is why multi-agent systems became popular inrecent years: it is much better to shift from a single smart model, which has somelimitations, to multi-agent system with orchestrated workflows where:1) the task is decomposed into many tasks;2) these decomposed tasks are distributed among agents with their ownroles;3) agents share with each other the structed artifacts between all stages inthe system;4) there are checks and critique mechanisms between all stages of work.This paragraph discusses information about four approaches or multi-agentsystems: ChatDev, MetaGPT, Croto, and LPW.1.3.1 ChatDevChatDev, a Chat-powered software Development framework, is a multi-agentsystem with the software lifecycle with stages (design, coding, testing) and

</file>

<file name="thesis__p0016-0020.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
16substages [8]. Each pair of agents, an assistant and instructor, does their own sub-task. In this case, an instructor gives instructions on how to do the subtask, and anassistant follows these instructions and does the task. They communicate by sendingmessages for several rounds: an assistant can ask an instructor to clarify the task.Then, when the round limit is exceeded, they stop doing their subtask and send thecompleted task to the next pair of agents. The agents’ pairs like this are easy to doand do not need difficult routing. These iterations can be seen in Figure 1.Figure 1 – The multi-turn communication between pairs of agents [8]There are some key ideas in implementing such multi-agent system:1) the chat chain – it is a strict consistency of phases of the work whichhelp to avoid chaotic communication between pairs of agents;2) communicative de-hallucination – it helps to reduce errors in final an-swers. Earlier it was said that the system has many pairs of agents (instructor andassistant). Assistant can ask some additional questions to instructor, and instructor,respectively, can give some additional instructions to him.3) memory sharing – it is one of the key ideas in the ChatDev. There aretwo types of memory: short-term memory and long-term memory. The short-termmemory stores the chat history of pair instructor – assistant in the current phase,while long-term memory transfers only the final artifacts or answers from one pairto another pair. It is useful as it saves the context and avoids overload.The authors evaluated ChatDev using SRDD dataset with 1 200 tasks and5 categories [8]. According to the special metric which is the product of



### Page 2
17completeness, executability, and consistency, ChatDev showed the value of 0.3953.This value is higher than in MetaGPT (0.1523) which will be reviewed later in theparagraph. The authors believes that the reason is in using the iterative dialogs be-tween pairs of agents of instructor – assistant.However, this multi-agent system has its own limitations. The authors high-light that the sequential nature of operations can lead to unsuccessful results if theearly results and decisions on previous stages were not best. Also, some phases couldbe done in parallel which could increase the efficiency of the system.1.3.2 MetaGPTMetaGPT, a GPT-based Meta-Programming framework, is a new approach inmulti-agent system [9]. This framework is based on simulating a virtual IT company.There are five roles from IT company for agents: product manager, architect, projectmanager, engineer and QA engineer [9]. Each agent has a system prompt where ithas a description of its role, instructions on how to act, and which input/output datait gets and gives to other agents, respectively.There is the huge difference between MetaGPT and ChatDev. In MetaGPT,there is a common pool of massages where each agent is able to send a message. Thekey idea here is that the agent can subscribe to messages from the particular agent,so he would get only these messages, not all messages from the pool.The second key idea in MetaGPT is using standard operating procedures(SOP) [9]. That is why the generation process corresponds to the real stages of thedevelopment process. The system has the five main agent roles from the actual ITprocess:1) the product manager,His role is analyzing the user requirements or description of the task and cre-ating the requirement document with project description, use cases and functionaland non-functional requirements.2) the architect,



### Page 3
18His role is analyzing the requirement document from the product manager andcreating the system design including data formats, its structure, API interfaces, andsequence diagrams.3) the project manager,His role is analyzing and dividing the system design from the architect intotasks and sending them to the engineers.4) the engineer,His role is coding according to the task from the project manager, require-ments and system design.5) the QA engineer,His role is testing the code from engineers and checking compliance with therequirements.The MetaGPT workflow can be seen in Figure 2.Figure 2 – The MetaGPT workflowHowever, there are some limitations of this system. The authors highlight thatthe strict binding to the SOP may not be suitable for the task that are not aimed atgeneration the software system. There can be errors, so it is needed to prescribe theprompts very clearly.



### Page 4
191.3.3 CrotoCroto, Cross-Team Orchestration, introduces the new idea of organization ofagent’s work [10]. In this system, several groups of agents are launched in parallel.Then, all their results are aggerated into the final answer or solution.The aggregation process consists of two following steps:1) hierarchy partitioning;2) greedy aggregation.In hierarchy partitioning, the set of answers from all agent groups is dividedinto several groups (for 2-4 solutions per group). In the second step, greedy aggre-gation, the special aggregation agent analyzes the solutions from all groups, fromthe previous step, highlights the advantages and disadvantages of each solution, andthen, generates one improved solution. The authors indicate that this process is iter-ative, from several solutions to one combined. The aggregation process in Croto canbe seen in Figure 3.Figure 3 – The aggregation process of different solutions in Croto [10]This idea is useful in practice because it expands the search space, as manyteams of agents are working on the same task. That is why it increases the chancesof finding the best solution for the task.However, there are some limitations in this approach too. The increasing num-ber of teams reduces the quality of decision aggregation. The authors say that it isbetter to use the number of teams less than 8. Moreover, Croto does not havelong-term memory like MetaGPT, for example. It is a disadvantage because manytasks require saving dialog context between operations.



### Page 5
201.3.4 LPWLPW, a large language model programming workflow, is not a multi-agentsystem. It is a two-phased model with only one LLM [11]. This method is a goodexample of how to orchestrate the iterations between two stages: planning and cod-ing. The LPW pipeline is shown in Figure 4.Figure 4 – The LPW pipeline with two stages [11]As shown in Figure 4, there are two phases in the pipeline:1) solution generation;2) code implementation.In the first phase, LLM writes a solution plan. Then, the model verifies theplan on tests which are presented in the task description from user (visible tests).Here, the model derives the step-by-step outputs of intermediate values and the finaloutput. The solution plan needs corrections if one of the tests fails.In the second phase, the initial code is written based on the solution plan. Afterthat, code goes through the code execution where it is tested on visible tests. If itfails, it is given to the executional trace where the model looks on intermediate val-ues and compares them with the expected values. Then, the error analysis is per-formed, and this analysis goes to the code refinement. This is the cycle process whichrepeated until the execution code was passed or iteration limit would reach.However, this workflow has limitations too. The authors indicate that the sys-tem is sensitive to the quality of the verification plan: if it is wrong, the whole com-pleted task would be wrong too. In addition, this method does not have paralleledprocesses which can optimize time.

</file>

<file name="thesis__p0021-0025.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
211.3.5 Common components of LLM agentsThere are three universal components in considered systems: decomposition,memory sharing and using special tools. Thus, planning the next steps of works isimplemented by task decomposition (for example, using chain of thoughts, tree ofthoughts) and self-reflection (for example, ReAct, reflection). The memory is di-vided into short-term (in-context learning) and long-term (external vector storagewith fast maximum product search (MIPS)). Using the tools includes calling externalAPIs, executing code, searching the Internet, and accessing the file system. For ex-ample, ChatDev and MetaGPT use the tools more often; LPW uses only print trac-ing; while Croto uses only internal aggregation. The comparison of these systems isshown in Table 1.Table 1 – Comparison of multi-agent frameworks for design and code generationCharacteristic ChatDev MetaGPT Croto LPWType of or-chestrationSequential chain(chat chain) withinstructor - assis-tant pairsRole-based pipe-line, simulatingan IT companyParallel execu-tion of severalcommands; hier-archical aggre-gationTwo-phase (so-lution genera-tion; code imple-mentation)Agent rolesInstructor, assis-tant (change oneach subtask)Product man-ager, architect,project manager,engineer, QAMultiple inde-pendent teams;aggregatorsPlanning phaseand codingphase (oneLLM)Communica-tion betweenagentsSequential dia-logue in pairs(multi-turn)Publish-sub-scribe via ashared messagepoolSharing insightsbetween teams,then aggregationMissing (singleagent)MemoryShort-term (withinthe phase);long-term (solu-tions only)Message pool(history for sub-scribed agents)Not provided Not providedFeedbackmechanismExecutable feed-back; communica-tive de-hallucina-tionExecutable feed-back (code run,up to 3 itera-tions)Pruninglow-quality solu-tionsPlan verificationbased on visibletests; executiontrace comparisonAgents’ toolsWeb search, codeexecution, file sys-temSimilar toChatDev No NoFrom Table 1, the key factor separating the approaches is the workflow or-chestration method. Thus, ChatDev and MetaGPT are based on sequential orthreaded execution. Croto, in its turn, is based on instruction-level parallelism, andLPW is based on phase-level parallelism. The role model is well done in MetaGPT,



### Page 2
22while ChatDev is limited with the only pairs of instructor – assistant. Communica-tion is most developed in MetaGPT where agents subscribe on structed artifacts fromspecial agents.Memory is present only in MetaGPT and ChatDev. The feedback mechanismsare also different: from executable code launch feedback to decision pruning andformal verification of plans. The use of tools is present in ChatDev and MetaGPT,whereas Croto and LPW are focused on internal processing.In conclusion, multi-agent systems are developed from simple sequential dia-logs, like in ChatDev, to agent roles, like in MetaGPT. Then, multi-agent systemsare developed to parallel commands with aggregation (Croto) and to two-phase ver-ification processes (LPW). In is needed to be highlighted that Each approach has itsown areas of application, and it is important to choose the suitable method. The gen-eral trend is the integration of executable feedback and the improvement of memory.1.4 Contract-first API specifications and architecture descriptions forcode generationNowadays, in generation of software development, OpenAPI specificationsbecame the standard for describing RESTful interfaces. The reason is that this formattakes into account all endpoints, HTTP methods, requests and responses, parameters,data schemas etc. Today, having a well-structed specification with all artifacts helpsto generate a good code. However, writing a really good and accurate OpenAPIspecification is time-consuming: it can be compared with writing the text require-ments for the task. That is why some methods for OpenAPI specification generationhave become popular. In this paragraph, the architectural traceability, the OpenAPIrole and the use of Mermaid diagrams are investigated.1.4.1 OpenAPI as an invariant contract between development stagesThe contract-first development means that the API specification is created be-fore the implementation. This approach is good for all development stages as it guar-antees that the code, server stubs and tests are generated from the same contract.However, the practical implementation of the contract-first approach needs to gen-erate a specification automatically from the existing artifacts like the requirements.



### Page 3
23There are some approaches for the contract-first development. The LRASGenframework uses LLMs for static analysis of Java, Python, and C# RESTful APIcode [19]. This framework has six steps which can be seen in Figure 5.Figure 5 – The LRASGen framework [19]These six steps are the following: identifying endpoint entry files by annota-tions or configurations, extracting and cleaning the code, identifying methods, pa-rameter constraints, and responses, and then assembling the final OpenAPI docu-ment. The authors conducted the experiments and tested this approach on 20 realAPIs. The results are promising, as it showed with the 99.46% precision and99.99% recall. Also, the authors highlighted that the method find many entities thatreal human developers missed.There is one similar approach to LRASGen, AutoOAS [20]. This method isfocused on Java Spring Boot. AutoOAS takes into account spring profiles, correctlyhandling exceptions and saving the hierarchy in data models. The authors conductedexperiments too which showed 100% accuracy for endpoint methods and 73% pre-cision, 69% recall for parameters [20].The most precise OpenAPI specification can violate the principles of RESTfuldesign. It leads to errors during the code generation. RESTRuler can prevent thisproblem [18]. This approach uses static analysis of OpenAPI documents and verifiescompliance with 14 rules from the Masse catalog. It includes different rules such asURI naming, HTTP methods, status codes, etc. This approach was tested on 2 300specifications and showed 91% precision and 68% recall [18]. That is why



### Page 4
24RESTRuler ensures that the generated code will comply with all architectural stand-ards and requirements.1.4.2 Architectural modules, caller-provider interfaces, dependencies andtraceability to requirementsThe architectural contract describes syntax of the calls and the logical struc-ture of the system. Thus, it shows which modules provide exact interfaces, theirbonds, how these dependences are correlated with the initial requirements. That iswhy the key idea for managed and critical systems is traceability.Traces are stored in external tools such as Jira or DOORS, and they are notinvolved in the project generation. It leads to the fact that the tracks can becomesilently, and also it becomes time-consuming too. The idea of the ReqToCode ap-proach [25] is generating of traceable-language-native artifacts that the developeradds to the code. When a requirement is changed, Traceable is marked as deprecatedand then it is deleted. It leads to errors in all dependent locations. This method helpsto look through the structural property of the generated code.There is another method, an adaptive clustering (ACM) method. This methodhelps to build a seamless architecture, where business architecture elements are con-nected to functional and data architecture through explicit decompositions. In thismethod, each business operation is turned into an operation service which sets re-quirements for automated functions. After that, sequence diagrams refine servicescenarios. Then, view functions are divided into modules and classes.The last idea is related to the R2ABench benchmark. Here, architectural dia-grams are generated according to the requirements of the task. The assessment ofthese diagrams is multilevel hybrid. The authors conducted some experiments andshowed that LLMs distinguish entities well but poorly restore relationships betweenthem. This can lead to architecture fragmentation.1.4.3 Mermaid diagrams as an accompanying artifactMermaid is the text markup language for creating diagrams. It is becomingthe standard for showing the architectural modules.



### Page 5
25Some work is related to the investigation of generating diagrams. Thus, in thework of Ferrari et al. [26] the quality of generated UML sequence diagrams usingChatGPT was investigated. The authors conducted experiments for the evaluationof quality generation. Thus, on 28 documents with requirements they evaluated com-pleteness, correctness, adherence to standard, understandability, and terminologicalalignment. The results were promising as the models coped well with syntax andterminology. However, they had some problems with completeness and correctness.The authors solved this problem by providing iterative refinement.There is another method. MermaidSeqBench is a benchmark for evaluatingthe generated Mermaid sequence diagrams [27]. This benchmark includes 132 sam-ples hybrid method which consists of human verification, synthetic extension andrule-based variations. The evaluation of Mermaid diagrams is performed by LLMwhich looks thorough the following dimensions: syntax, “Mermaid only”, logic,completeness, activation processing and error tracking.The R2ABench, unlike MermaidSeqBench, uses PlantUML diagrams as ref-erence architecture. The input data is presented by huge requirements documentwhich includes the description of the task, goals, functional and non-functional re-quirements, and the description of architecture. The LLM generates a PlantUMLcode for each diagram. Then, this code is compared with the expert markup. Theauthors indicate that even the best models (GPT-5, Gemini-2.5 Pro, Qwen-Coder)demonstrate a gap between completeness (4.36/5) and accuracy (3.76/5), and agent-based frameworks (MetaGPT, OpenHands) often worsen the result due to instability.In conclusion, nowadays there is the whole picture of the contract-first devel-opment using LLM. There are three forms:1) the contract creation – from the code (LRASGen, AutoOAS) or formthe documentation (SpeCrawler, OASBuilder);2) architectural modeling – component diagrams in Mermaid language aregenerated from the task requirements;3) requirements tracing – the bidirectional connections are established be-tween all task requirements, architectural modules and code.

</file>

<file name="thesis__p0026-0030.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
26The automation of the whole lifecycle from analyzing task requirements tocode generation is able to increase the confidence in LLM-generated architecturalartifacts.1.5 Evaluation methods for generating specification and architectureartifactsCurrently, with the increasing popularity of the use of LLMs for software ar-chitecture, the multi-agent systems need to have a reproducible assessment of allgenerated artifacts. There are some methods for artifacts evaluation: coverage, con-sistency, structural quality of contracts and LLM assignment. This paragraph intro-duces the main principles of these methods.1.5.1 Assessment of completeness and coverageThe coverage of architecture artifacts means which generated artifacts coverthe critical elements which are specified in reference specification. In software en-gineering, the coverage may be the assessment for many artifacts: from requirementsto minimum OpenAPI contracts.In case of assessment of architectural artifacts in software engineering usingLLMs, the usage of LLMs to evaluate coverage is a must have. In TraceLLM, theauthors suggest using prompt engineering and demonstration selection for traceabil-ity: data partitioning for train, validation and test sets, iterative refinement ofprompts, usage an expert and domain context in prompts [32]. The authors testedtheir methos on four datasets related to different spheres. As a result, they concludethat quality depends on the prompting strategy and selection of demonstrations, noton the specific LLM. This also means that the assessment of coverage may be auto-mated by LLM. However, the important note is that this process should be imple-mented as a semi-automatic with analyst check.As for the OpenAPI contract, the authors of the APIstic tool suggest the usageof a set of pre-calculated metrics from 1.2 million valid OpenAPI specifica-tions [34]. These metrics are divided into four groups: structure, data model, naturallanguage description and security. These metrics are used for evaluating the



### Page 2
27completeness of generated OpenAPI in terms of paths, operations, parameters andschemas.In this work, the coverage is checked by using the manually created standardby the user. This standard includes the critical domain and system entities and min-imum OpenAPI intentions. The principle of choosing these entities and intentions issimple – the system would not work without them. Completeness is calculated asthe ratio of the number of standard elements in generated artifacts to the total numberof generated artifacts.1.5.2 Consistency assessmentConsistency is the absence of contradictions between architecture artifacts de-scribing the same system. For example, domain entities should be consistent withsystem entities, all these entities should be consistent with commands and queries,which should be consistent with OpenAPI paths, and OpenAPI should be consistentwith modules and diagrams.There are some methods for consistency evaluation. The first work, by Ma-soudifard et al. (2024), propose the Graph-RAG over regulatory texts and promptingwith Chain-of-Thoughts or Tree-of-Thoughts to check compliance with the frag-ments from thematic requirements [36]. The authors compared this method withRAG, the Graph-RAG improves coverage of relevant links at the similar threshold.As for other software applications, this method is similar to reconciliation with ex-ternal API design rules.The second approach is R2Code [35]. This method checks the require-ments-to-code traceability through four things which are the following:1) hierarchical semantic decomposition of requirements and code into lay-ers;2) bidirectional alignment network (BAN) for end-to-end and reversealignment;3) self-reflective consistency verification (SRCV) which helps to generatethe explanation of the relationship and verification of its consistency with the re-quirement for calibration of the speed;



### Page 3
284) dynamic context-adaptive retrieval (DCAR) to save tokens.The authors conducted experiments on five datasets. The results are promis-ing. R2Code reduces the number of tokens by 42%. Also, this approach outperformsstring baselines.The third method is the RESTRuler [18]. This tool provides a statistic analysisto identify violations in OpenAPI descriptions. The tool includes 14 rules which arerelated to simple syntax. The experiment results on more than 2 thousand OpenAPIspecifications showed that this tool archives 91% accuracy and 68% completeness.This tool helps to check how generated OpenAPI specification adheres to namingconventions and other design principles.In this work, the check of consistency is implemented by end-to-end checksfrom entities to architecture diagrams. Each transition from artifact to another arti-fact defines the expected results.1.5.3 OpenAPI structural qualityIt is necessary to evaluate the OpenAPI specification for its compliance withthe requirements of the application as well as for the coverage of all entities. Also,the OpenAPI assessment is needed to check the lack of absence of duplicates withinmodules.One of the methods for OpenAPI structural quality is RESTRuler too [18]. Inthis method, the rule-based static analysis is used which is based on set of rules. Thisanalysis meets the requirements of the detection of naming violations, duplicationsin paths, incorrect usage of HTTP methods and missing request-response definitions.Also, there two methods, OASQuali and validating API design requirements frame-work, which extend this rule-based static analysis like in RESTRuler to semanticdesign constraints.In this work, the OpenAPI specification is evaluated before and after addingsemantic decomposition with entities, commands and queries. This evaluation isbased on rule-based and structural analysis, like in RESTRuler. Two OpenAPI spec-ifications are evaluated: with direct OpenAPI generation using business require-ments as input, and generation with semantic decomposition of business



### Page 4
29requirements into entities, commands and queries. This approach helps to removethe contribution of the semantic and look at its impact on API contract quality.1.5.4 LLM-as-a-Judge and rubricated assessmentThe usage of LLMs for assessment is helpful. It can be added to human eval-uation so it would increase the quality of evaluation. It is performed as giving LLMinstructions to evaluate the quality of architectural artifacts. It is really helpful whenthere is a lack of suitable benchmarks.There are several approaches for using LLMs as a judge for evaluation. Thefirst approach is SWE-Judge [29]. This method includes five assessment steps:1) direct assess;2) rethink;3) equivalence to reference;4) generate tests then assess;5) analyze reference properties.SWE-Judge also has the dynamic selection of a team of judges on a smallsample and specific scores. The authors conducted several experiments whichshowed that the correlation with human evaluation and test outcomes is higher thanmatch-based and embedding metrics for code generation and summarization tasks.The second approach is JudgeBench [30]. The base of this method is factualand logical correctness based on complex pairs of answers. However, the experi-ments showed that many LLMs are slightly higher than random. That is why it isimportant to choose the right method for evaluation.The third approach is named CodeJudgeBench [31]. This approach was cre-ated for coding tasks. The experiments showed that strong thinking models likeGemini-2.5-Pro or Claude-4, achieved 80% accuracy. The judges, on the other hand,achieved 60% accuracy.LLMs as a judge should be used only in subgraphs for quick checking. It isbetter to use them in this case when LLM just gives acceptance after agreeing withchecklist. Also, there could be subjectivity that includes preference for the answerstyle, positional bias in a pair-wise comparison. It is necessary to adjust a good LLM



### Page 5
30judge using prompts because a weak judge cannot save a strong artifacts and codegenerator – it would not understand the errors.In conclusion, the presented approaches for assessing the quality of generatedarchitectural artifacts help to check the whole correctness of the system. The com-pleteness and coverage of artifacts are used with a ready specific standard which ismade by the user, and they are compared. Consistency is checked by end-to-endchecks along the entire artifact chain from entities to architectural diagrams. Thecombination of these methods allows for a reproducible and consistent assessmentof the generated architectural artifacts, combining the reference comparison with theflexibility of automated analysis.Conclusions on the first chapter:The goal of this chapter was to investigate the theoretical foundations of au-tomated software specifications and architecture generation. This investigation in-cluded review of different approaches to automated generation of software architec-ture and design artifacts, comparison of different similar multi-agent systems, re-view of architectural artifacts and evaluation methods for generated artifacts.The initial data for this investigation were scientific articles in the relatedsphere in English language.The study found the following conclusions:1. The system quality depends on architecture, so it requires much atten-tion from developers. However, developing a system architecture could be costly,error-prone and time-consuming. The solution is the automation of architecture ar-tifacts generation with human control.2. Large language models became a must-have in software engineering.However, there is not much attention in checking the quality of generated architec-tural artifacts and requirements – the whole attention is paid on coding part. Theseresults without checking the quality may often have semantic and syntactic errors.That is why the solution is using multi-step scenarios with RAG, feedback and val-idation of intermediate results.

</file>

<file name="thesis__p0031-0035.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
313. Multi-agent systems are the solution as they use agent roles, decompo-sition, and intermediate validation between agents. For example, ChatDev is basedon sequential dialogues between many instructor/assistant pairs and memory.MetaGPT ia based on divided agent roles in a typical IT company and special oper-ations.Croto is based on parallel commands to many groups of agents which do thesame task in parallel, and then, the aggregation of the solution. LPW is based on twophases of the same model with code checking. So, it can be concluded that it is nec-essary to use feedback and memory sharing.4. OpenAPI is the basis for code generation. It is better to automate theprocess of creating a contract. For example, LRASGen and AutoOAS restore a con-tract from the code. RESTRuler aimed to check compliance with REST rules. Weakcommunication between artifacts leads to architecture fragmentation. That is whytraceability between all artifacts, especially with OpenAPI, is important.5. The evaluation of architectural artifacts should be reproducible. Theevaluation includes coverage of entities and minimum OpenAPI specifications, con-sistency between layers. The important idea is that methodology and prompts havean impact on artifacts quality. Consistency between layers is checked by end-to-endrules. Also, LLMs as judges are useful only with good calibration to avoid subjec-tivity.The next chapter will describe the multi-agent pipeline.



### Page 2
322 DESIGN AND IMPLEMENTATION OF THE ARCHITECT AGENTSUBSYSTEM IN THE PIPELINEIn this chapter, the general pipeline for generating architectural artifacts is re-viewed. In addition, each of the four graphs from the pipeline is considered in detail(generation of specifications, OpenAPI contract, architectural modules and dia-grams).2.1 Source requirements, project context, and overview of the multi-agentpipeline up to specification structuringThe generation of architectural artifacts is not a first stage in any pipeline be-cause these artifacts should be based on task requirements and task description. Thatis why the first stage is collecting task requirements in a structed form. However,this structed form cannot be done by the user because it takes a lot of time, and thereare a lot of questions which should be filled.In addition, Architect agent does not prepare this structural input from the userby himself. The task description should be accurate and cover all points in applica-tion generation. All system architecture depends on the accurate task requirements,because OpenAPI contracts and architecture modules depend on it. If the task re-quirements are incomplete the user will get not desired applications with errors. So,the pipeline needs another agent, Analyst agent, who prepares the structed task re-quirements from the user input. In this chapter, the task requirements preparationstage is reviewed in an overview, and attention is focused on Architect agent.In the case of this pipeline, the first stage is given to Analyst agent. The prep-aration for architectural artifacts generation is presented in Figure 6.Figure 6 – Entry point and context preparation



### Page 3
33It can be seen in Figure 6 that the pipeline begins when a user sends a textmessage to Analyst agent. This message describes the desired application in freeform. This input contains the project_task text field. This aggregation of en-trance means that the user gives a command to create a specific application and givesminimum necessary guidance. After that, other work is given to orchestrated LLMprocedures.As can be seen in Figure 6, the result of the first step of Analyst agent is theSpecificationsV1 type generated by the Analyst agent. This specification con-tains the following five obligatory elements:1) project name;2) project goal;3) project description;4) functional requirements (FRs);5) non-functional requirements (NFRs).The example of SpecificationsV1 is presented in Figure 7.Figure 7 – The example of SpecificationsV1The user input is structured in a special form which contains all necessaryinformation about the desired application. Analyst agent analyses the text input andtakes the necessary information from in a structured form. Functional requirementsare linked to the use case scenarios: how the user will use this application. Non-func-tional requirements are linked to the architectural modules.



### Page 4
34The next step at this stage of context preparation is preparation the use caseswhich are stored in list of project_use_cases. This list includes the followingparts:1) name of the use case;2) description of this use case scenario;3) indexes of covered functional requirements because they are connected.The example of project use cases is presented in Figure 8.Figure 8 – The example of use cases in UseCasesOutputAs can be seen in Figure 6, the combination of SpecificationsV1 andUseCasesOutput gives SpecificationsV2. This is a complete output fromAnalyst agent which will be used in the next steps of the pipeline.This fully completed specification is important for two reasons. Firstly, thenext generated entities, commands, queries, and OpenAPI paths and operations areconnected to these requirements and use cases. That is why it is necessary for con-sistency verification. Secondly, it means the uniform textural representation of allproduced artifacts: all artifacts will have the same semantic and syntax formulations.There will be no discrepancies.As can be seen in Figure 6, the context preparation is prepared with iterations:1) generation;



### Page 5
352) user editing;3) critique and repair.The number of iterations can be fixed (for example, 5 iterations). After thisnumber Analyst will take the last edited and approved variant of application descrip-tion. Then, all prepared artifacts go to the next stage.Next, the work is parallel in two directions:1) domain entities generation;2) system entities generationThis parallelism is necessary because all task requirements, use cases, busi-ness objects and system entities should be refined independently of each other. How-ever, after refinement, they must coverage each other before generation OpenAPIcontracts. After domain entities generation is completed, the generation of commandand queries begins. After that, command and queries, and system entities are syn-chronized before OpenAPI generation.It is important to mention that the pipeline is implemented using orientedgraph of states (LangGraph). Here, there are nodes and edges. Nodes are presentedlike computational steps. Edges, in their turn, set the allowed order. The state schemeis described through TypedDict and Pydantic.In conclusion, it is important to mention that this stage on context preparationby Analyst agent implements the preparation step of contract design. The idea is thatArchitect agent does not work with user text input: he does not prepare the structedinformation about the project and its requirements and limitations. It is implementedby Analyst agent. The next paragraphs are related to working process of Architectagent.2.2 Specification structuring: domain and system models, commands andqueriesIn this paragraph, graph number 5 is reviewed which generated the wholespecification. The working process is reviewed by artifact roles, prompts and cri-tique loops. The stage of specification structuring is presented in Figure 9.

</file>

<file name="thesis__p0036-0040.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
36Figure 9 – Full Analyst specification generationIn previous paragraph the SpecificationsV2 were reviewed. It includesSpecificationsV1 and UseCasesOutput:1) project name;2) project goal;3) project description;4) functional requirements;5) non-functional requirements;6) use cases.SpecificationsV2 is the input for graph 5 which is the start of Architectagent. Here, the full Analyst specification generation is introduced. Graph 5 decom-poses the specification into three structured architectural design artifacts with se-mantic decomposition:1) domain entities;2) system entities;3) atomic commands and queries.In general, domain entities are business objects, and they answer to a questionwhat objects exist in the domain (for example, user, chat request, vacancy or candi-date). System entities, on the other hand, are runtime or control objects which high-light what system support objects are needed (for example, tool call, user authenti-cation or vacancy publication service). Atomic commands are presented asstate-changing actions (for example, publish vacancy draft). Queries, unlike com-mands, are read-only actions (for example, get chat context).Graphs 5 output in the SpecificationsAnalyst which consists of fourelements:



### Page 2
371) SpecificationsV2;2) DomainEntitiesOutput;3) SystemEntitiesOutput;4) CommandsQueriesOutput.2.2.1 Domain entitiesDomainEntitiesOutput consists of the names of domain entities, their attrib-utes, relations, and invariants. The example of domain entities is presented in Fig-ure 10.Figure 10 – The example of domain entitiesFirst, the model creates the shortlist of domain entities where all candidatesare saved after initial selection. Second, this shortlist is criticized. Last, the chosenlist of domain entities is checked on consistency of the model: there cannot be anyduplicates, name collisions or hierarchy violations.This scheme was created for producing a suitable domain model by LLM incomplex cases for the first time. The additional mini critic agent is useful becausehe finds week places in model.In addition to this, it is important to note that the domain model is connectedto the requirements from SpecificationsV2 where each functional



### Page 3
38requirement is numbered. It helps to combine requirements, use cases and entitiesfor the OpenAPI generation.2.2.2 System entitiesThe second element produced in graph 5 are system entities which are runtimeor control objects highlighted what system support objects are needed Sys-temEntitiesOutput, like domain entities, includes names of system entities,purpose, the reason of selection, relations, and invariants. Like domain entities, theshortlist of potential system entities is created. Then, this shortlist is criticized too.The example of system entities is presented in Figure 11.Figure 11 – The example of system entitiesIn this pipeline, the classic distinction between domain model and system con-text was repeated. That is why the domain model describes the rules and entities; thesystem entities describe implementation components.2.2.3 Commands and queriesAtomic commands and queries are extracted from specifications using seman-tic decomposition. The difference between them is that commands are state-chang-ing actions, and queries, on the other hand, are read-only actions.It is seen in Figure 9 that graph 5 prepares CommandsQueriesOutputwhich consists of two lists: commands and queries. They are typed as



### Page 4
39CommandQueryOperationSpec. These lists include information about thenames of commands and queries, description, related entities, and operation type.The examples of commands and queries are presented in Figures 12 and 13 respec-tively.Figure 12 – The example of atomic commandsFigure 13 – The example of queriesIt is important to note that commands and queries are extracted from specifi-cations after domain entities. The reason is that operations should be based on typesand relationships and not created from text requirements. Also, in the process of



### Page 5
40OpenAPI generation each HTTP operation should be ideally related to commandsand queries.In Figure 9, after extracting all entities, commands and queries, the Speci-ficationsAnalyst specification is created which includes Specifica-tionsV2 with project descriptions, requirements and use cases, domain and systementities, and atomic commands and queries. This new specification goes as input tothe next graph 6 which generates OpenAPI specification.2.3 Derivation of the REST contract in OpenAPI notationThe task of graph 6 is to generate OpenAPI specification using Specifi-cationsAnalyst with requirements, use cases, domain/system entities andatomic commands and queries. This part of the pipeline is shown in Figure 14.Figure 14 – OpenAPI specification generationThis graph, first, builds an API surface forest by creating the hierarchy ofnodes related to path elements, node types and HTTP methods on endpoints. Second,it matches operations to atomic commands and requests, justifications and links in-puts and outputs to components schemas. Third, the graph generates the OpenAPIcomponents dictionary as JSON schema objects. Finally, the graph creates the finalOpenAPI document with all elements.It is important to look at APISurfaceForest because it helps to encodepaths without linking to the OpenAPI text template. The nodes carry URI segment,HTTP methods, classification of nodes, relationships between commands and que-ries, and a text explanation of the existence of exact branch.The usage of separate state graphs for forest, contract and component schemahelps to fix errors locally without rewriting the entire document. Thus, operationschemas are created for each method and include summary, description, request and

</file>

<file name="thesis__p0041-0045.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
41response names, and lists of commands and queries, and justification. The genera-tion of component schemas is centralized because it helps to avoid duplications inpaths and to ensure the consistency in operation names. The example of generatedOpenAPI specification is presented in Figures 15.Figure 15 – The first example of generated OpenAPI specificationThe example of OpenAPI path is presented in Figure 16.Figure 16 – The example of generated OpenAPI path



### Page 2
42Graph 6 transforms forest into paths objects. Each end node has get, post,patch, put and delete entries in the paths with elements which can be seen in Fig-ure 16.1) operation id;2) summary and description;3) parameters for paths;4) request body for post, put and patch paths;5) responses.Also, in each OpenAPI path, there are three fields which can be seen in Fig-ure 16:1) x-covered-commands – it is a list of atomic commands covered by theoperation;2) x-covered-queries – it is a list of queries covered by the operation;3) x-justification – it is the text justification of the operation.The example of generated OpenAPI specification in JSON format is presentedin Figure 17.Figure 17 – The example of generated OpenAPI specification in JSONThere is a maximum number of OpenAPI refinement, like in Analyst agent,in critique and repair part. It saves responses from degradation and, in addition,



### Page 3
43reduces the unlimited LLM API calls. In case of provider failures or failures in JSONparsing, a repeat request is added. It is important to provide a reliable pipeline.As can be seen in Figure 14, the result of graph 6 is Specification-sOpenAPI which consists of two specifications: SpecificationsAnalystand OpenAPIOutput. This new specification goes to the next graph for architec-ture modules generation and diagrams. The next graphs should consider perfomedOpenAPI specification an invariant of the interface of external system.2.4 Modular architecture and inter-module interfacesThe SpecificationsOpenAPI from graph 6 goes to the input forgraph 7 which generated architectural modules. This part of the pipeline can be seenin Figure 18.Figure 18 – Architecture module generationThis subsystem takes an API description and decomposes it to the set of Ar-chitecturalModule which includes justifications, requirements coverage, de-pendences, caller/provider interfaces etc. To decompose API description, LLM withprompt is called, and it gets a project description, indexed requirements and YAMLrepresentation of generated OpenAPI specification from the previous graph. Thus,generated modules have information about which part of API is implemented byspecific module, and which requirements are enclosed. As a result, the graph givesthe ArchitectureOutput which is presented as a dictionary of modules byidentifier and their implementation order. It includes the following information:1) module number;2) module id;3) module name;4) justification;5) covered functional requirement indices;6) covered non-functional requirement indices;



### Page 4
447) purpose;8) technical stack;9) composition;10) interfaces;11) functionality;12) description.The example of generated architectural modules is presented in Figure 19.Figure 19 – The example of generated architectural modulesThe initial stages of module generation in graph 7 enrich the Architectural-Module by purposes of each module, technical stack, embedded components andcomposition. In addition, there are several not obligatory to fill details like function-ality, parts and modules description.There is the topological sorting of modules to prevent cyclical dependenciesof architectural modules as they make some problems with planning assembly andtesting. The final order of generated modules is used in the next step.The next step is final. Here, as can be seen in Figure 18, the Architec-tureOutput is used for creation SpecificationsV3 which consists of twoelements: SpecificationsV2 and ArchitectureOutput. This new speci-fication goes to the final graph which is related to the Architect Agent.



### Page 5
452.5 Design documentation as Mermaid diagramsThe last graph in this pipeline stage is related to the Architect Agent generatesdiagrams. The graph number 8 generates component diagram, use cases and activitydiagrams. This stage is presented in Figure 20.Figure 20 – Design diagram generationThe graph takes as input SpecificationsV3 which consists of Speci-ficationsV2 and ArchitectureOutput. The graph generates three types ofdiagrams:1) component diagram;2) use cases diagram;3) activity diagram.These diagrams are generated in Mermaid code and stored in Diagram-Model where each diagram has name, type, Mermaid code and use case indexes.After that, the final design package of all diagrams is presented as DiagramsOut-put which is part of new SpecificationsV4 consisting of Specifica-tionsV3 and DiagramsOutput.Diagrams are different from API specifications, entities, commands, queriesand modules. They are focused on human perception, and they are responsible forvisuality of system. Their goal is to be understandable, so the user would not losethe meaning of the generated system.As it was presented, there are three types of generated diagrams. A componentdiagram is the main diagram in this list. It describes the structure of the system byshowing logical components and dependences between them. So, the user should beable to understand which module depends on whom. The component diagram showsthe main parts of application and their connections. In this pipeline, the Architect

</file>

<file name="thesis__p0046-0050.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
46Agent generates a component diagram based on architectural modules, their pur-pose, their relationships and functional/non-functional requirements. The compo-nent diagram is one in the design.The use cases diagrams show the external behavior of generated systems.These diagrams show scenarios of system usage and who interacts with it. Thesediagrams are generated based on use cases: their description, user and system stories.The activity diagrams describe the flow of work within one use case. It showsin what exact order the actions are performed. They are based on use cases and sys-tem stories, and they should cover the whole use cases, like the use cases diagrams.That is why there is one number of use cases and activity diagrams: one use case hasa pair of diagrams.The example of generated diagrams is presented in Figure 21.Figure 21 – The example of generated diagramsThere are two independent branches which then form the final list of generateddiagrams: the component branch and use cases branch. Each branch has a critic/re-finement loop. They are separated because the component diagram does not mixwith several scenarios.For generation use cases diagrams, the specific information about use cases isused: project name, its goal, the actor’s name and serialized script text. They go



### Page 2
47through critique/repair loop. After successful critique, the generated use case dia-gram with related type and index of the use case goes to the current use case indiagrams list. The example of use case diagram is presented in Figure 22.Figure 22 – The example of use case diagram (displaying publication errors)The generation of activity diagrams is analogous to use cases diagrams. Theexample of activity diagram is presented in Figures 23.Figure 23 – The example of activity diagram (displaying publication errors)



### Page 3
48The component diagram is generated based on ArchitecturalModulewith information about names of modules, their purposes, dependences, interfaces,and context requirements which are mentioned in LLM prompt. Like ingenerationof use cases and activity diagrams, there is a similar critique/refinement loop. Theexample of a component diagram is presented in Figure 24.Figure 24 – The example of a component diagramThe indexes are used to build connections between the specific use case andits use case and activity diagrams. The component diagram is traced to architecturalmodules and OpenAPI.The final output of graph 8, SpecificationsV4, has the whole infor-mation about generated system: text requirements and use cases/user stories, do-main/system entities, commands and queries, OpenAPI specification, architecturalmodules and Mermaid diagrams. This completed new specification then goes to theCoder Agent, which is the next step in the pipeline which would not be reviewed inthis work.In conclusion, it is important to note that the graph generates a project docu-mentation in Mermaid code: one component diagram and use case and activity



### Page 4
49diagrams for each usage scenario. The final output goes to code generation of thesystem.Conclusions on the second chapter:The goal of this chapter was to describe the pipeline with Architect Agent whogenerated architectural artifacts: OpenAPI, architectural modules and diagrams.The initial data was the implemented system pipeline with Architect Agent.The study found the following conclusions:1. The Architect Agent does not prepare the requirements of the task; heworks with these prepared requirements. The context of the task should be preparedby Analyst Agent who works with user textural input. Without this stage ArchitectAgent could not understand clearly all requirements and cannot generate true Open-API specifications and modules.2. The specification is prepared using semantic decomposition. The agentgenerated domain/system entities, and atomic commands and queries. They are val-idated by LLM to reduce duplicates. This structured specification is used for Open-API contracts generation.3. The OpenAPI specification is generated based on domain/system enti-ties, commands and queries and project requirements.4. The architectural modules are generated based on OpenAPI specifica-tions and requirements. These modules are consistent with the contract.5. For the system visualization, there are component diagram and usecases/activity diagrams: one component diagram describing the system and two foreach use case scenario use case and activity diagrams.The next chapter covers the experiments with special HR case.



### Page 5
503 EXPERIMENTAL EVALUATIONIn this chapter, the description of experiment case is reviewed. The standardof domain entities, system entities and minimum OpenAPI operations are defined.The results of comparing the coverage of the domain/system entities standard andthe coverage of the minimum number of API operations are presented. The OpenAPIspecification is also compared before and after the implementation of the semanticdecomposition graph into domain/system entities, atomic commands and queries.The results of a comparison of work with the universal agent of the Cursor systemwith a pipeline on an identical case are also presented here.3.1 Case studyThe experimental evaluation helps to understand are the results of the pre-sented pipeline high-quality and verifiable. Also, it is important to compare the pipe-line performance with a universal LLM agent to understand the usefulness of thepipeline with Architect Agent.The evaluation of experiments includes several checks:1) coverage of the approved benchmark;2) identifying consistency;3) measurement of OpenAPI specification quality;4) comparison of the pipeline results with one-shot baseline of Cursor.The initial data for the experiment conducted to check the system pipelinewith Architect Agent is the HR case. This is a detailed text document with descrip-tion of a web application for HR searching and screening candidates for vacancies.This task description goes as user input in the system to Analyst Agent, where agentgenerates project name, goal, description, functional and non-functional require-ments, and use cases. After that, a prepared SpecificationsV2 goes to the ArchitectAgent as input to graph 5 which generates domain/system entities, commands andqueries.According to HR case description, it is a multi-user web application to searchcandidates for vacancies. This application has some mandatory requirements:

</file>

<file name="thesis__p0051-0055.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
511) isolation of personal user data;2) the main entity is a chat request;3) resume search and publication of a vacancy draft are the two main sce-narios in application;4) WebSocket for interactive dialog;5) tool calls to external search and publishing services;6) screening candidates;7) error handling of external services.This web application should be with personal accounts for each user (HRs).In this case, each user works under their own account, and all next operations are inaccounts: chat requests, chat history, search results etc.The example of HR case description is presented in Figure 25. The whole de-scription is in Appendix A.Figure 25 – The example of HR case descriptionThe working process is the following. The user logins in his own account orregistered first. In his own account, the user can create a search query for candidates.There is a chat query which aggregates the name, message history, context of eachvacancy specification, candidates search results. A message history should be savedin each session, so the user can go back to the specific chat history and find search



### Page 2
52results or other information. So, the user cannot lose chat history after finishing onesession.How the application looks like. After the user logs in the system, he can seethe menu on the left side of the screen the two items “Create request” and “Chats”.In chats, the user can see his saved chats. In chat request, the user sees the windowwhere he can start searching resumes. After the chat request is completed, the systemsaves cards with candidates in chats.As for the chats, this window consists of two areas. On the left side of thewindow, the user can see the dialog with the LLM agent. On the right side, he cansee the results of candidates’ search. The LLM agent has two functions. The firstfunction is preparation of a resume search specification. The second function is prep-aration of a vacancy specification with publication of its draft.As for the resume search case, it includes collecting specification fields, send-ing a final JSON to the user in chat, editing resume search specification accordingto the user edits, and starting a search after editing a specification. The vacancy pub-lication case is similar to resume search case.After searching for candidates for a vacancy, the user can look at the candi-dates’ cards more closely. There are two tabs: resume and screening tab. In the re-sume tab, the full information of each resume. The screening tab presents the servicestatus of CVs.There are some limitations for the application. First of all, it should be a Py-thon web application. Secondly, it is mandatory to use WebSocket for interactivechat logic. That is why many architectural artifacts which should be included in theapplication like external candidate search, vacancy publication and screening ser-vices.As for testing another benchmark, there were problems in choosing a testbenchmark because they have mismatch formats, tasks and reproducibility. That iswhy a manually approved test benchmark is based on the same case. Thus, all mis-takes and errors, completeness of coverage and logic will be identified.



### Page 3
53For example, benchmarks of the R2ABench class generate architectural dia-grams in PlantUML, and they check the completeness and accuracy only on relationsin diagrams. However, in our case, the whole completeness is reviewed across allartifacts: diagrams, modules, entities, OpenAPI specification. MermaidSeqBench isfocused on checking sequence diagrams, not on architectural modules, entities andOpenAPI contracts. As for APIstic and RESTRuler, they do not look at the con-sistency with domain model.That is why testing the pipeline on this HR case where all necessary use casesare expected, all entities are expected too, is possible to analyze and explain in detailwhy each entity or module is generated and should be included to standard of entitiesand minimum number of necessary OpenAPI specifications. In that case, it is easierto test each layer of the pipeline for traceability.3.2 Gold-standard annotation: contents, criteria for critical elements, andrationaleThe gold standard of domain and system entities and minimum number ofcritical OpenAPI operations is used for results evaluation in this work. The reasonis that there is no single objectively correct result of entities and OpenAPI operationsas different LLMs give different results with explanation why these entities or Open-API contracts are crucial.This golden standard is the set of minimum critical domain and system enti-ties, and minimum number of OpenAPI intentions. They were chosen by the princi-ple that without them the system would not work how it should be in case of HRapplication. This standard was manually created by human.3.2.1 Critical domain entitiesDomain entities are business objects, and they answer to a question what ob-jects exist in the domain (for example, user, chat request, vacancy or candidate). ForHR case, nine critical domain entities were identified. They are presented in Table 2.



### Page 4
54Table 2 – Critical domain entitiesName of entity Description Why is it critical?User The user of the HR applica-tionWithout it, there is no isola-tion of chats, history, searchand screening by each appli-cation userChat_request Chat request for selection ofcandidates for vacancyAll actions are performedonly inside the user chatChat_message The element of the chat be-tween user and LLM agentLLM agent should take intoaccount all chat context andhistoryResume_search_specification JSON specification for the re-sume searchWithout it, it is impossible todistinguish a candidate searchprocess from a vacancy draftpublicationVacancy_specification JSON specification for thevacancy draft publicationWithout it, it is impossible todistinguish a candidate searchprocess from a vacancy draftpublication.In addition, this is the secondof the two only business sce-narios of the HR applicationResume_search_result The last current resumesearch result in the user chatThis is the business searchoutput.In addition, it is the basis ofcandidate cards in the userchatCandidate Candidate for the vacancy It is the entry point to resumereview and screening processVacancy_draft The draft of the vacancyIt is the final outcome of thevacancy publishing scenarioin application descriptionScreening Launch and result of screen-ing candidates resumesAccording to task description,is should be an asynchronousassessment of candidate forthe vacancy in Screening tabin the user chatThis standard of critical domain entities defines a set of HR case businessobjects. The user, chat request and chat message present the head of the system, chatsession and saved history in user chat respectively. It is important to divide twoJSON contexts into two different scenarios: resume search specification and vacancyspecification.3.2.2 Critical system entitiesSystem entities, on the other hand, are runtime or control objects which high-light what system support objects are needed (for example, tool call, user



### Page 5
55authentication or vacancy publication service). For HR case, six system entities wereidentified. They are presented in Table 3.Table 3 – Critical system entitiesName of entity Description Why is it critical?LLM_agentThe LLM agent which de-fines a script, dialog, collectsand edits JSON specifica-tions, invokes toolsThe main part of businessscenarios.The entire chat logic is itssphere of responsibilityWebcocket_connection Real-time interactive dia-logue channelA technological limitationprecisely described in the ap-plication requirements: chatsand related logic are viaWeb-SocketTool_callThe mechanism for launchingexternal candidates searchand vacancy draft publishingafter confirmation in the chatIt is the only way described inapplication requirements toswitch from dialogue to ac-tionAuthentication User authenticationThe application requirementsclearly state that access topersonal accounts and chats isonly after authorization.It is the basis for data isola-tionResume_search_service The external candidate searchservice called by LLM agentThe application requirementsinclude this implementationof the search scenarioVacancy_publication_serviceThe external vacancy draftpublication service called byLLM agentThe application requirementsinclude the implementation ofthe publication scenarioThe standard of critical system entities shows how exactly the domain modelis presented. The LLM agent helps user to search thought candidates and call differ-ent tools. The user’s authentication is crucial because the application requirementstates the isolation between all users. External services have to be implemented, ac-cording to the application requirements, because two main scenarios cannot be com-pleted without them.3.2.3 Minimum OpenAPI intentionsThe standard list, in addition to domain and system entities, includes mini-mum number of OpenAPI intentions which are mandatory for the system. They werechosen by the principle that without them the system would not work how it shouldbe in case of HR application. In experiments, these intentions are used for checkingcoverage and consistency with atomic commands and queries and archichecture

</file>

<file name="thesis__p0056-0060.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
56modules. For HR case, six minimum OpenAPI intentions were identified. They arepresented in Table 4.Table 4 – Minimum OpenAPI intentionsName of intentions Description Why is it critical?Authenticate user User authenticationWithout it, there is no per-sonal account and no isola-tion of chats by users - theapplication loses its meaningCreate chat requestCreation of a new chat re-quest for searching candidatesfor vacancyThe two main applicationscenarios are executed onlyinside the chat.Without it, there is no dialog,and actionsLoad chat request state Chat loading with all historyand contextThe history and contextshould be preserved betweensessionsExchange chat message Dialog with the LLM agent The main channel for clarifi-cationsExecute resume search Starting a resume searchThe first of the two mainbusiness scenarios of the ap-plicationPublish vacancy draftPublication of a vacancy draftaccording to an agreed speci-fication with the userThe second main scenario.Without it, there is no busi-ness outcome of the publica-tionThe minimum set of OpenAPI intentions are created using the business op-portunities. Execute resume search and publish vacancy draft are the two main sce-narios in the HR case application. Without them, the system does not make sense.In conclusion, nine critical domain and six system entities were extracted fromHR case as gold standard for future evaluation. Also, this standard includes six min-imum API intentions. All these artifacts are mandatory to be in the system. Theseentities and API intentions were chosen by the principle that without them the systemwould not work how it should be in case of HR application. Further evaluation ispresented in the next paragraph.3.3 Results: metric-based assessment and OpenAPI quality analysisThis paragraph is about experimental evaluation. All checks were done on oneHR case which was presented in the first paragraph. Three experiments were con-ducted. The first experiment was the basic run of Architect Agent part in the pipe-line, where all architectural modules are generated. The second experiment was the



### Page 2
57comparison of OpenAPI specifications before and after semantic decompositionwhich is performed in graph 5. The third experiment was the comparison with theresults after running universal Cursor agent in one-shot request.To compare all results and to test system consistency, a standard with fixedcritical nine domain entities and six system entities, and six minimum OpenAPI in-tentions was created manually. This comparison was based on several metrics whichare suitable for this case:1) coverage – how all domain/system entities, and OpenAPI intentions arecovered in comparison with gold standard;2) consistency of layers – all artifacts should be connected to each other(use cases, atomic commands and queries, diagrams, OpenAPI specification, mod-ules);3) the structural quality of OpenAPI intentions – they cannot have any du-plications, naming and grouping around chat request;4) end-to-end consistency of architecture – all modules and interfaces areconsistent with same OpenAPI specification, all generated diagrams should coverall generated use cases.3.3.1 Coverage and consistencyThe first experiment was conducted. The Architect Agent generated all arti-facts from entities to diagrams. The results are promising: the pipeline showed fullcoverage of all gold standard entities and OpenAPI intentions. The results are pre-sented in Table 5.Table 5 – The results of the Architect Agent pipeline assessmentLevel or criterion Result NotesGraph 5: domain entities 9 / 9 All the critical domain enti-ties are coveredGraph 5: system entities 6 / 6 All the critical system entitiesare coveredGraph 5: commands and re-quesrts connected to usecasesFull coverageAll atomic commands and re-quests are consistent with theapproved use casesGraph 6: minimal API intents 6 / 6 All the OpenAPI intentionsare presented in the contract



### Page 3
58The continuation of Table 5Graph 6: command and re-quests connected to OpenAPI Full tracingCommands and requests areconnected to all OpenAPI in-tentionsGraph 7: modules connectedto OpenAPI Full tracingModules and dependenciesare consistent with the sameOpenAPIGraph 8: diagrams connectedto modules and use cases Full tracingDiagrams are consistent witharchitectural modules and usecasesIn conclusion, the pipeline shows the full coverage of standard entities andminimum OpenAPI intentions. This is the advantage of this pipeline.3.3.2 OpenAPI specification comparisonThe second experiment was aimed at OpenAPI specification comparison be-fore and after integrating the semantic decomposition graph 5 into the pipeline. Theresults are presented in Table 6.Table 6 – OpenAPI specification comparison before and after semantic decomposi-tionIndicator Before AfterHTTP operations 27 15Structure Parallel /chat and /vacations,repeatsGrouping around chat re-quests and scenarios; no par-allelsNaming Inconsistent publication op-tionsA single dictionary fromcommands and queriesTracing to commands andqueries Weak Full on operationsWithout semantic decomposition the OpenAPI contract has the same businessstory which is described in different ways. There are parallel branches of the chatand job searching lifecycle. There are repeated actions, and the names of similaroperations diverge. In addition, the OpenAPI specification before integration of se-mantic decomposition had 27 HTTP operations. After integration, the new specifi-cation has 15 operations.The examples of OpenAPI specification problems before integration of se-mantic decomposition are presented in Figure 26.



### Page 4
59Figure 26 – The example of OpenAPI problems before graph 5 integrationAfter integration semantic decomposition, the OpenAPI structure has 15 op-erations, so operations were reduced by 1.8 times. The example of OpenAPI speci-fication after using semantic decomposition is presented in Figure 27.Figure 27 – The example of OpenAPI specification after integration graph 5As seen in Figure 27, visually, the chat request block dominates. There are notany duplicates and similar names in different paths.3.3.3 Comparing a pipeline with a CursorThe third experiment was conducted to compare pipeline results and Cursorresults. The universal Cursor agent with one-shot request was done. The request in-cluded a detailed prompt describing which architectural artifacts needed to be



### Page 5
60created based on the case. A description of the HR case was also attached. The re-sults are presented in Table 7.Table 7 – Comparing a pipeline and a cursorCriteria Architect Agent Cursor (one-shot)Domain entities gold cover-age (9 entities) FullIncomplete: there are no ex-plicit roles for the search, va-cancy and draft specificationsSystem entities gold coverage(6 entities) Full IncompleteAPI coverage (6 intents) Full Incomplete: search and publi-cation are not in the OpenAPICommands and queries con-nected to OpenAPI ConsistentThere are commands, butthere is no REST for key ac-tionsUse cases, diagrams and con-tract are connectedOne chain (specificica-tionsV2 and use cases in-dexes)Its own cases scenarios, weakend-to-end tracingOpenAPI: volume and quality Reduced operations aftergraph 5, full referenceMore paths, but without clos-ing the main outcomes of thecaseReproducibility Graph and the deterministicassembly Variable one-shotAs a result, Cursor agent presered more entities and HTTP operations. Interms of consistency and completeness, Cursor results are worse than the ArchitectAgent results. The reason is that the critical business actions such as starting searchor publishing a vacancy draft remain out of contract. This is the main disadvantageof using one-shot Cursor agent.Conclusions on the third chapter:The goal of this chapter was to test Architect Agent on a business case and toanalyze the coverage and completeness of generated artifacts.The initial data is the prepared HR case application description.The study found the following conclusions:1. A gold standard for domain and system entities, and OpenAPI specifi-cation was manually created. This standard was used for evaluation of generatedartifacts to check the coverage, consistency, and OpenAPI quality.2. The experiment showed that the Architect Agent part of the pipelineprovided the full coverage of domain and system entities, minimum OpenAPI inten-tions. The atomic commands and queries are consistent with use cases.

</file>

<file name="thesis__p0061-0065.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
613. The integration of graph 5 with semantic decomposition into entities,commands and queries improved OpenAPI structure. It reduced the number ofHTTP operations from 27 to 15. There are no duplications of parallel branches. Inaddition, business scenarios in chat request and publication vacancy draft were im-proved.4. The Cursor one-shot request with the same HR case showed lower com-pleteness and consistency than the Architect Agent pipeline. The critical roles ofspecifications were not highlighted. Also, the intentions of searching and publishingvacancy were not reflected in OpenAPI specification.5. The Architect Agent pipeline with graph orchestration is better than theuniversal one-shot agent.



### Page 2
62CONCLUSIONThe goal of this work was to design, implement and conduct experiments onArchitect Agent part of the multi-agent system based on LLMs. This part of thepipeline generates all architectural artifacts from domain and system entities, atomiccommands and queries, OpenAPI specification to architectural modules and dia-grams.The first chapter involves information about problems of producing formaland well-structured requirements for applications generation. The analysis ofmulti-agent systems (ChatDev, MetaGPT, AutoGen, etc.) is produced. The compar-ison of these approaches was conducted identifying their limitations. These methodshave some weaknesses in ensuring the OpenAPI contract quality. The architecturalmodules were identified which are needed for architecture description: domain en-tities, system entities, atomic commands and queries, architectural modules, Open-API contracts and diagrams.The second chapter describes the design and implementation of the ArchitectAgent in the whole pipeline of application generation. The Architect Agent gener-ated all required architectural artifacts from project description, functional andnon-functional requirements and use cases. This part of the pipeline consists of fourgraphs. Graph 5 extracts by semantic decomposition domain and system entities,atomic commands and queries. Graph 6 generates OpenAPI specification based onprevious generated information. Graph 7 generated all architectural modules.Graph 8 generates component diagram and use cases and activity diagrams.The third chapter presents experiments and their results. The HR case whichwas used for experimental validation is a detailed text document with description ofa web application for HR searching and screening candidates for vacancies. Themanual gold standard of domain and system entities and minimum OpenAPI inten-tions was fixed. They were chosen by the principle that without them the systemwould not work how it should be in case of HR application. As a result, the Architectagent showed full coverage of the gold standard. The second experiment showedthat the integration of semantic decomposition by graph 5 in the pipeline improved



### Page 3
63the OpenAPI structure. The third experiment showed that the Cursor one-shot re-quest with the same HR case showed lower completeness and consistency than theArchitect Agent pipeline.The further work is related to expanding the set of cases and benchmarks totest the system. The second future work will be related to conduct experiments ongenerating backend code based on produced contracts.



### Page 4
64LIST OF REFERENCES AND SOURCES1. From Requirements to Architecture: An AI-Based Journey to Semi-Au-tomatically Generate Software Architectures - https://arxiv.org/abs/2401.140792. ARLO: A Tailorable Approach for Transforming Natural LanguageSoftware Requirements into Architecture using LLMs -https://arxiv.org/abs/2504.061433. A Functional Software Reference Architecture for LLM-IntegratedSystems - https://arxiv.org/abs/2501.129044. Software Development Life Cycle Perspective: A Survey of Bench-marks for Code Large Language Models and Agents -https://arxiv.org/abs/2505.052835. Large Language Models for Code Generation: A Comprehensive Sur-vey of Challenges, Techniques, Evaluation, and Applications -https://arxiv.org/abs/2503.012456. Comprehensive Evaluation of Large Language Models on Software En-gineering Tasks: A Multi-Task Benchmark - https://arxiv.org/abs/2602.070797. Using Large Language Models for Natural Language Processing Tasksin Requirements Engineering: A Systematic Guideline -https://arxiv.org/abs/2402.138238. ChatDev: Communicative Agents for Software Development -https://aclanthology.org/2024.acl-long.810/9. MetaGPT: Meta Programming for A Multi-Agent Collaborative Frame-work - https://arxiv.org/abs/2308.0035210. Multi-Agent Collaboration via Cross-Team Orchestration -https://arxiv.org/abs/2406.0897911. Planning-Driven Programming: A Large Language Model Program-ming Workflow - https://arxiv.org/abs/2411.1450312. Agent AI with LangGraph: A Modular Framework for Enhancing Ma-chine Translation Using Large Language Models - https://arxiv.org/abs/2412.03801



### Page 5
6513. LLM Powered Autonomous Agents - https://lili-anweng.github.io/posts/2023-06-23-agent/14. SpeCrawler: Generating OpenAPI Specifications from API Documen-tation Using Large Language Models - https://arxiv.org/abs/2402.1162515. Generating OpenAPI Specifications from Online API Documentationwith Large Language Models - https://aclanthology.org/2025.acl-industry.18/16. SpeCrawler: Generating OpenAPI Specifications from API Documen-tation Using Large Language Models - https://arxiv.org/abs/2402.1162517. You Can REST Now: Automated REST API Documentation and Test-ing via LLM-Assisted Request Mutations - https://arxiv.org/abs/2402.0510218. RESTRuler: Towards Automatically Identifying Violations of RESTfulDesign Rules in Web APIs - https://arxiv.org/abs/2402.1371019. LRASGen: LLM-based RESTful API Specification Generation -https://arxiv.org/abs/2504.1683320. Generating Accurate OpenAPI Descriptions from Java Source Code -https://arxiv.org/abs/2410.2387321. A Layered Architecture for Developing and Enhancing Capabilities inLarge Language Model-based Software Systems - https://arxiv.org/abs/2411.1235722. NOMAD: A Multi-Agent LLM System for UML Class Diagram Gen-eration from Natural Language Requirements - https://arxiv.org/abs/2511.2240923. Natural Language Processing for Requirements Traceability -https://arxiv.org/abs/2405.1084524. Formation of requirements traceability in the process of informationsystems design - https://arxiv.org/abs/2506.1101825. ReqToCode: Embedding Requirements Traceability as a StructuralProperty of the Codebase - https://arxiv.org/abs/2603.1399926. Model Generation with LLMs: From Requirements to UML SequenceDiagrams - https://arxiv.org/abs/2404.0637127. MermaidSeqBench: An Evaluation Benchmark for NL-to-Mermaid Se-quence Diagram Generation - https://arxiv.org/abs/2511.14967

</file>

<file name="thesis__p0066-0070.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
6628. Benchmarking Requirement-to-Architecture Generation with HybridEvaluation - https://arxiv.org/abs/2604.0668329. An LLM-as-Judge Metric for Bridging the Gap with Human Evaluationin SE Tasks - https://arxiv.org/html/2505.20854v130. JudgeBench: A Benchmark for Evaluating LLM-based Judges -https://arxiv.org/abs/2410.1278431. CodeJudgeBench: Benchmarking LLM-as-a-Judge for Coding Tasks -https://arxiv.org/abs/2507.1053532. TraceLLM: Leveraging Large Language Models with Prompt Engi-neering for Enhanced Requirements Traceability -https://arxiv.org/html/2602.01253v133. Synergistic Enhancement of Requirement-to-Code Traceability: AFramework Combining Large Language Model based Data Augmentation and anAdvanced Encoder - https://arxiv.org/html/2509.20149v234. APIstic: A Large Collection of OpenAPI Metrics -https://dl.acm.org/doi/10.1145/3643991.3644932?__cf_chl_rt_tk=aiENtj1pm0nKN9ME8T34_MPWRTC_bGZp4bQcKQdTSsE-1778840599-1.0.1.1-leZj699yyQC-tet2jf5clxNJKoRyDj3RqjONsxfd5BXE35. R2Code: A Self-Reflective LLM Framework for Requirements-to-Code Traceability - https://arxiv.org/abs/2604.2243236. Leveraging Graph-RAG and Prompt Engineering to Enhance LLM-Based Automated Requirement Traceability and Compliance Checks -https://arxiv.org/abs/2412.0859337. LLM-Based Multi-Artifact Consistency Verification forProgrammingExercise Quality Assurance -https://dl.acm.org/doi/epdf/10.1145/3769994.3770042



### Page 2
67APPENDIX A – HR CASE# Подробное описание кейса веб-приложения для HR-поиска## 1. Назначение приложенияПриложение предназначено для поддержки процесса подбора специалистов. Это **много-
пользовательское web-приложение** с личными кабинетами пользователей. Каждый
пользователь работает под своей учетной записью и имеет доступ только к своим данным:
своим чатам-запросам, своей истории сообщений, своим результатам поиска и своим ре-
зультатам скрининга.Пользователь создает отдельный запрос на подбор, ведет диалог с системой в рамках этого
запроса, а встроенный LLM-агент определяет сценарий работы по смыслу запроса пользо-
вателя. Поддерживаются только два сценария:- подготовка **спецификации поиска резюме** и запуск поиска;- подготовка **спецификации вакансии** для публикации черновика вакансии и запуск
публикации.Приложение должно быть реализовано как **web-приложение**. Отдельная desktop-вер-
сия не требуется.## 2. Технологические ограниченияДля реализации приложения необходимо учитывать следующие ограничения:- приложение разрабатывается как web-приложение;- основной язык разработки — **Python**;- для работы с чатами и всей связанной с ними интерактивной логикой должны использо-
ваться **WebSocket-соединения**.## 3. Общая структура приложенияПосле авторизации пользователь попадает в свой личный кабинет. Основной интерфейс
включает левое боковое меню и рабочую область.В левом боковом меню доступны два пункта:- **Создать запрос**;- **Чаты**.Дополнительно в приложении присутствует блок аутентификации, включающий:- вход;- регистрацию.Раздел **«Чаты»** является стартовым экраном после авторизации.



### Page 3
68Разделения по ролям не предусмотрено, но приложение должно поддерживать работу не-
скольких пользователей с разными аккаунтами и изолированными данными.## 4. Основная сущность приложенияОсновной рабочей сущностью приложения является **чат-запрос на подбор специали-
ста**.Каждый чат-запрос содержит:- название запроса;- историю сообщений пользователя и системы;- текущий контекст подготовки спецификации поиска резюме, если сценарий связан с по-
иском резюме;- текущий контекст подготовки спецификации вакансии, если сценарий связан с публика-
цией черновика вакансии;- последний актуальный результат поиска кандидатов, если в рамках данного чата запус-
кался поиск;- результаты скрининга по кандидатам, если скрининг запускался.История сообщений должна сохраняться между сессиями пользователя. Если пользователь
закрыл приложение или вышел из него до завершения сценария, при повторном открытии
он должен иметь возможность вернуться к существующему чату и продолжить работу.Все данные чат-запроса принадлежат только тому пользователю, в чьем личном кабинете
был создан этот чат.Подготовленные в чате спецификации не являются самостоятельными сущностями прило-
жения. Они не имеют отдельного жизненного цикла и не сохраняются как отдельные объ-
екты. Агент удерживает их в контексте диалога, показывает пользователю в виде JSON и
после согласования сразу использует для поиска или публикации без дополнительного под-
тверждения.## 5. Экран аутентификацииВ приложении должны быть предусмотрены отдельные экраны для:- входа;- регистрации.После успешной авторизации пользователь получает доступ к своему личному кабинету и
ко всей функциональности приложения без разделения по ролям.## 6. Пункт меню «Создать запрос»При нажатии на пункт меню **«Создать запрос»** открывается модальное окно создания
нового чата-запроса.



### Page 4
69Модальное окно содержит:- поле ввода названия нового чата;- кнопку **«Создать»**;- кнопку **«Отмена»**;- кнопку закрытия окна.Поведение модального окна:- при нажатии **«Отмена»** или кнопки закрытия окно просто закрывается без создания
нового чата;- при нажатии **«Создать»** система создает новый чат-запрос с указанным названием в
личном кабинете текущего пользователя и отображает его в разделе **«Чаты»**.## 7. Раздел «Чаты»Раздел **«Чаты»** содержит список сохраненных чат-запросов текущего пользователя.Каждый элемент списка представляет собой кликабельную карточку. На карточке отобра-
жаются:- название чата-запроса;- иконка удаления.При нажатии на карточку пользователь открывает соответствующий чат-запрос. При нажа-
тии на иконку удаления удаляется весь связанный с данным чатом контекст, включая:- сам чат-запрос;- историю сообщений;- результаты поиска;- результаты скрининга.Все действия, связанные с уточнением запроса, подготовкой спецификаций, редактирова-
нием, запуском поиска и запуском публикации, выполняются **только внутри конкрет-
ного чат-запроса в разделе «Чаты»**.## 8. Экран чата-запросаЭкран конкретного чат-запроса состоит из двух основных областей:- **левая область** — чат пользователя и системы;- **правая область** — результаты поиска кандидатов.В верхней части экрана отображается название текущего запроса.



### Page 5
70### 8.1. Левая область: чатЛевая область предназначена для последовательного диалога пользователя и отдельногоLLM-агента.Пользователь вводит текстовый запрос в свободной форме. LLM-агент анализирует смысл
сообщения и самостоятельно определяет, к какому из двух сценариев относится запрос:- сценарий подготовки **спецификации поиска резюме** для поиска резюме;- сценарий подготовки **спецификации вакансии** для публикации черновика вакансии.Других сценариев в приложении не предусмотрено.Если информации недостаточно, агент задает уточняющие вопросы в том же чате. Агент
должен учитывать не только последнее сообщение, но и всю доступную историю диалога
данного чата.### 8.2. Сценарий поиска резюмеЕсли пользователь пишет сообщения вида:- «Нужно найти специалиста…»- «Сейчас ищем…»- «Поиск…»или любые другие формулировки того же смысла, агент должен интерпретировать это как
сценарий поиска резюме.В этом случае агент:1. собирает из диалога данные для **спецификации поиска резюме**;2. задает уточняющие вопросы, если обязательных или важных данных не хватает;3. после готовности показывает пользователю итоговую спецификацию поиска резюме в
виде **JSON** в чате;4. поддерживает редактирование спецификации по сообщениям пользователя;5. после подтверждающего сообщения пользователя запускает поиск резюме с использова-
нием tool-calling.### 8.3. Сценарий публикации черновика вакансииЕсли пользователь пишет сообщения вида:- «Подготовь черновик вакансии…»- «Опубликуй вакансию…»- «Опубликуй черновик…»

</file>

<file name="thesis__p0071-0073.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.7
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
71или любые другие формулировки того же смысла, агент должен интерпретировать это как
сценарий публикации черновика вакансии.В этом случае агент:1. собирает из диалога данные для **спецификации вакансии**;2. задает уточняющие вопросы, если обязательных или важных данных не хватает;3. после готовности показывает пользователю итоговую спецификацию вакансии в виде**JSON** в чате;4. поддерживает редактирование спецификации по сообщениям пользователя;5. после подтверждающего сообщения пользователя отправляет спецификацию на публи-
кацию черновика вакансии с использованием tool-calling.### 8.4. Ответственность LLM-агентаВся логика, связанная с чатом, находится в зоне ответственности LLM-агента. Это вклю-
чает:- определение сценария по смыслу пользовательского запроса;- сбор и уточнение данных до получения полной информации по требуемым полям специ-
фикации;- подготовку **спецификации поиска резюме**;- подготовку **спецификации вакансии**;- вывод подготовленных JSON-спецификаций в чат;- редактирование спецификаций по сообщениям пользователя;- запуск поиска;- запуск публикации.Для этой логики **не создаются отдельные пользовательские формы, отдельные поль-
зовательские экраны, отдельные специальные компоненты интерфейса или отдель-
ные эндпоинты, дублирующие поведение агента**. Основное взаимодействие происхо-
дит через диалог в чате и tool-calling агента.### 8.5. Действия после подготовки спецификацииПосле того как агент показал пользователю итоговую JSON-спецификацию, пользователь
может:- внести правки текстом в том же чате;- инициировать запуск поиска или публикации подтверждающим сообщением.



### Page 2
72Отдельные фиксированные кнопки бизнес-действий не предусматриваются. Ключевым яв-
ляется то, что редактирование спецификаций и запуск команд поиска/публикации выпол-
няются через логику LLM-агента внутри чата.### 8.6. Обработка ошибок поиска и публикацииЕсли во время поиска или публикации возникла ошибка или внешний сервис недоступен,
система должна возвращать в чат краткое сообщение с понятной пользователю информа-
цией о причине сбоя или типе ошибки, если такая информация доступна. Сообщение
должно помогать понять, что именно не удалось выполнить, не раскрывая внутренних тех-
нических деталей системы.Дополнительные сложные сценарии обработки ошибок на текущем этапе не требуются.## 9. Правая область экрана чата: результаты поискаПравая область экрана чата используется для отображения результатов поиска кандидатов
по текущему запросу, если в рамках этого чата был выполнен сценарий поиска резюме.После успешного запуска поиска здесь отображается список кликабельных карточек кан-
дидатов. Если поиск еще не запускался, по нему нет результата или текущий чат относится
к сценарию публикации вакансии, правая область может оставаться пустой.Каждая карточка кандидата представляет краткое представление найденного резюме и ис-
пользуется как точка входа в более подробный просмотр информации по кандидату.## 10. Модальное окно кандидата из результатов поискаПри нажатии на карточку кандидата, отображаемую в результатах поиска, открывается мо-
дальное окно кандидата.Модальное окно содержит две вкладки:- **Резюме**;- **Скрининг**.### 10.1. Вкладка «Резюме»Вкладка **«Резюме»** открывается первой по умолчанию. На ней отображается полная
информация о кандидате, доступная из его резюме.На этой же вкладке в нижней части доступна кнопка **«Запустить скрининг»**.При нажатии на эту кнопку система инициирует скрининг по выбранному кандидату. После
запуска пользователь может закрыть модальное окно и вернуться к нему позже.### 10.2. Вкладка «Скрининг»Если скрининг не был запущен, на вкладке **«Скрининг»** отображается простое слу-
жебное сообщение о том, что скрининг не был запущен. Если скрининг был запущен, но



### Page 3
73результаты еще не получены - на вкладке отображается простое служебное сообщение о
том, что скрининг был запущен, данные появятся позже.После завершения скрининга и получения результатов, на вкладке **«Скрининг»**должны отображаться:- история диалога скрининга;- итоговая сводка по результатам скрининга.## 11. Навигационная модельНавигационная модель web-приложения должна быть простой и постоянной.Основные переходы:- после авторизации пользователь попадает в свой личный кабинет и в раздел **«Чаты»**;- из левого меню может открыть **«Создать запрос»** или **«Чаты»**;- из раздела **«Чаты»** открывает конкретный чат-запрос;- весь основной сценарий работы выполняется внутри этого чата;- из экрана чата пользователь открывает модальные окна кандидатов, попадает на вкладку**Резюме**, также внутри этого же модального окна он может переключиться на вкладку**Скрининг**.Основной рабочий сценарий сосредоточен внутри конкретного чат-запроса в разделе**«Чаты»**.## 12. Границы текущей версииВ текущую версию не входят:- отдельный каталог спецификаций вне контекста чатов;- дополнительные пользовательские сценарии работы с чатом, кроме двух поддерживаемых
агентом сценариев;- отдельные формы или отдельные экраны для запуска поиска;- отдельные формы или отдельные экраны для публикации черновика вакансии;- отдельные пользовательские формы для редактирования спецификаций вне чата;- каталог резюме как отдельный раздел приложения;- действия подбора вне чата;- отдельная desktop-версия приложения.

</file>
