<file name="thesis__p0001-0005.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.4
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
М.А. Колчин, А. Фенцель, Д.И. Муромцев...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2 285НАУЧНО-ТЕХНИЧЕСКИЙ ВЕСТНИК ИНФОРМАЦИОННЫХ ТЕХНОЛОГИЙ, МЕХАНИКИ И ОПТИКИмарт–апрель 2015 Том 15 № 2 ISSN 2226-1494 http://ntv.ifmo.ru/SCIENTIFIC AND TECHNICAL JOURNAL OF INFORMATION TECHNOLOGIES, MECHANICS AND OPTICSMarch–April 2015 Vol. 15 No 2 ISSN 2226-1494 http://ntv.ifmo.ru/enУДК 004.042МОНИТОРИНГ ПОТРЕБЛЕНИЯ ЭНЕРГИИ В УМНЫХ СЕТЯХЭЛЕКТРОСНАБЖЕНИЯ (SMART GRID) НА ОСНОВЕ СЕМАНТИЧЕСКОГОАНАЛИЗА ПОТОКОВЫХ ДАННЫХМ.А Колчинa, А. Фенцельb, Д.И. Муромцевa, С.О. Поповa, Д.С. Павловa, Н.В. Климовa,А.А. Андреевa, Д.С. Гарайзуевaa Университет ИТМО, Санкт-Петербург, 197101, Российская Федерацияb Семантический технологический институт, Университет Инсбрука, Инсбрук, 6020, АвстрияАдрес для переписки: kolchinmax@gmail.comИнформация о статьеПоступила в редакцию 11.02.15, принята к печати 24.02.15
doi:10.17586/2226-1494-2015-15-2-285-292Язык статьи – русскийСсылка для цитирования: Колчин М.А., Фенцель А., Муромцев Д.И., Попов С.О., Павлов Д.С., Климов Н.В., Андреев А.А., Гарайзу-ев Д.С. Мониторинг потребления энергии в умных сетях электроснабжения (Smart grid) на основе семантического анализа потоковыхданных // Научно-технический вестник информационных технологий, механики и оптики. 2015. Том 15. № 2. С. 285–292.АннотацияПостановка проблемы. В настоящий момент задачи повышения энергоэффективности решаются, главным образом,за счет создания более экономичных устройств и приборов, использования нетрадиционных источников энергии,применением специального дополнительного оборудования для контроля над энергопотреблением и другими техно-логическими способами. Все эти решения достаточно дорогостоящи и зачастую экономически трудноокупаемы. В тоже время вопросы автоматизированного интегрального анализа существующих данных контрольно-измерительногооборудования изучены мало. Но именно эти данные содержат всю необходимую информацию для поиска узких мести сбоев в работе оборудования, приводящих к росту энергопотребления.Методы. Рассмотрены методы построения веб-сервисов для мониторинга текущего состояния электрической сети,используя CQELS для интеграции статических и потоковых данных интеллектуальных счетчиков. В качестве основ-ного способа представления данных используется модель данных RDF.Результаты. Предложена архитектура системы мониторинга энергопотребления на основе семантического анализапотоковых данных Smart grid. Для построения информационной модели предметной области разработана онтология,описывающая данные измерений и возможные ситуации для отслеживания системой с помощью семантических за-просов. Показан пример работы системы и описание интерфейсов визуализации потоковых данных и журнала сооб-щений.Практическая значимость. Промышленное внедрение предложенного подхода позволит добиться значимого повы-шения энергоэффективности за счет интегрального анализа данных умных счетчиков на существующей инфраструк-туре контрольно-измерительного оборудования. Дополнительным эффектом является возможность построения гиб-кой системы мониторинга интеллектуальных электрических сетей и визуализации их состояний за счет примененияонтологического подхода к моделированию предметной области.Ключевые слова: онтологии, RDF, семантический анализ потоковых данных, интеллектуальный счетчик, интегра-ция данных, визуализация, Smart grid.Благодарности. Работа выполнена при государственной финансовой поддержке ведущих университетов РоссийскойФедерации (субсидия 074-U01).ENERGY CONSUMPTION MONITORING OF SMART GRID
BASED ON SEMANTIC STREAM DATA ANALYSIS
M.A. Kolchina, A. Fenselb, D.I. Mouromtseva, S.O. Popova, D.S. Pavlova, N.V. Klimova,
A.A. Andreeva, D.S. Garayzueva
a ITMO University, Saint Petersburg, 197101, Russian Federationb Semantic Technology Institute, University of Innsbruck, Innsbruck, 6020, Austria
Corresponding author: kolchinmax@gmail.comArticle infoReceived 11.02.15, accepted 24.02.15
doi:10.17586/2226-1494-2015-15-2-285-292Article in RussianFor citation: Kolchin M.A., Fensel A., Mouromtsev D.I., Popov S.O., Pavlov D.S., Klimov N.V., Andreev A.A., Garayzuev D.S. Energy
consumption monitoring of Smart grid based on semantic stream data analysis. Scientific and Technical Journal of Information
Technologies, Mechanics and Optics, 2015, vol.15, no. 2, pp. 285–292. (in Russian)



### Page 2
МОНИТОРИНГ ПОТРЕБЛЕНИЯ ЭНЕРГИИ В УМНЫХ СЕТЯХ...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2286Abstract.
Problem statement. Currently, the task of improving energy efficiency are addressed mainly through the creation of more
efficient devices and appliances, the use of alternative energy sources, application of special additional equipment for power
consumption control and other technological methods. All these solutions are quite expensive and often economically
difficult to payback. At the same time, the issues of automated integrated analysis of existing data measuring equipment have
been poorly known. But just these data contain all the necessary information for finding bottlenecks and failures in the
equipment, leading to increased energy consumption.Methods. Methods of web services creation are considered for current state monitoring of electrical networks using CQELS
for static and streaming data integration of smart meters. RDF data model is used as the main way of data representation.Results. The architecture of the energy monitoring system (Smart grid) based on semantic analysis of the streaming data is
proposed. Ontology has been worked out, aimed at information domain model creation, which describes the measurement
data and the possible situations for tracking by the system using semantic queries. An example of system operation is shown,
and description of the visualization interfaces for streaming data and log of messages is given.Practical relevance. Industrial application of the proposed approach will give the possibility to achieve significant energy
efficiency through integrated analysis of smart meters data based on existing infrastructure of test and measurement
equipment. An additional effect lies in the ability to create flexible Smart grid monitoring system and visualization of their
states by an ontological approach to the domain modeling.Keywords: ontologies, RDF, stream data semantic analysis, smart meter, data integration, visualization, Smart grid.Acknowledgements. This work was partially financially supported by the Government of the Russian Federation (Grant 074-
U01).ВведениеЭнергоэффективность к настоящему времени превратилась в актуальную и требующую незамед-лительного решения проблему. Согласно отчету1, подготовленному Всемирным банком в сотрудничествес Центром по эффективному использованию энергии (ЦЭНЭФ), Россия может сэкономить до 45% своегополного потребления первичной энергии и уменьшить эмиссию CO2 до 20% к 2030 г. по сравнению куровню 1990 г. С ростом интереса к энергоэффективности растут и соответствующие рынки по автомати-зации зданий, умные дома и т.п. Эти факторы ведут к появлению огромного количества данных и сле-дующей за ними необходимости в их управлении и анализе.С технической стороны, так как интеграция Интернета и «физической реальности» (например, какв Интернете вещей) растет, аналитические и сенсорные системы и сервисы проявляют тенденцию к ис-пользованию моделей представления знаний с общими и широко известными структурами для улучше-ния интероперабельности. Эти данные могут служить основой для разработки различных новых серви-сов и услуг. На данный момент эти данные, как правило, собираются, обрабатываются и анализируютсявручную и по отдельности каждой компанией, в то время как автоматизация, оптимизация и обмен нетолько могли бы иметь место, но также имели бы огромное значение для такого большого и важногорынка, как рынок энергоэффективности. Будущее умных сетей электроснабжения (Smart grid) – в посте-пенном переходе от централизованной модели сети к новой децентрализованной модели с огромным ко-личеством распределенного оборудования [1]. В этом случае потребители и предприятия будут использо-вать генерирующее оборудование небольшой мощности. Системы управления такими сетями будут по-лучать доступ к данным по энергоснабжению и энергопотреблению в реальном времени посредствомпубличной, взаимосвязанной и взаимодействующей инфраструктуры, а затем унифицированным спосо-бом распределять электроэнергию из различных источников в предприятия и дома. В связи с этим осно-вой Smart grid будет значительное количество интеллектуальных счетчиков (Smart meters) и сенсоров дляболее точного определения текущего и необходимого энергопотребления и последующего рациональногоперераспределения потребления и хранения энергии. Таким образом, упростится подключение новыхвозобновляемых источников энергии, появится возможность снижать негативное влияние пиковых нагру-зок на сеть.В настоящей работе описано применение семантического анализа потоковых данных для органи-зации мониторинга энергопотребления распределенных интеллектуальных систем унифицированногосбора и анализа данных из гетерогенных источников, как статических (например, базы данных) так идинамических (например, сенсоры). Ранее данный подход был использован в таких областях, как управ-ление инфраструктурой облачных вычислений [2], анализ социальных сетей [3, 4], мониторинг состоянияокружающей среды [5–7], мониторинг движения транспорта [8], обнаружение событий в контексте умно-го города [9, 10] и др.Дано описание архитектуры программной системы, приведено описание использованных верхне-уровневых онтологий, а также описана онтология интеллектуальных электрических счетчиков. Пред-ставлены примеры событий предметной области, которые система должна обнаруживать, показан поль-зовательский интерфейс системы.1 Энергоэффективность в России: скрытый резерв, http://www.cenef.ru/file/FINAL_EE_report_rus.pdf



### Page 3
М.А. Колчин, А. Фенцель, Д.И. Муромцев...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2 287Архитектура системы мониторинга энергопотребленияСемантические веб-технологии уже доказали [11, 12], что они могут стать инструментом для ре-шения проблем синтаксической и семантической интеграции данных в гетерогенных средах и в различ-ных форматах. Resource Description Framework (RDF) и Ontology Web Language (OWL) обеспечиваютобщую модель и словарь для такого типа данных, а язык SPARQL и механизмы логического вывода по-зволяют динамически формировать специфическую и полностью новую информацию на основе интегри-рованного массива данных. Более того, технологии обработки потоковых данных RDF [13] позволяютобъединять формализованные знания (онтологии) и анализ потоковых данных вместе.Этот подход может быть применен и к данным так называемых интеллектуальных счетчиков, осу-ществляющих первичную обработку результатов измерений и передачу информации на сервер по стан-дартным протоколам. Это делает возможным построение системы мониторинга на существующей ин-фраструктуре без существенных изменений в конфигурации оборудования за счет интеграции статиче-ских и потоковых данных счетчиков, объединенных в сеть, для автоматического реагирования на аварий-ные ситуации и нештатные события.Архитектура системы показана на рис. 1. Потоковые данные (текущие показания), поступающиеот интеллектуальных счетчиков, преобразуются в модель данных RDF и образуют массив упорядоченныхво времени RDF-триплов, который называется RDF-потоком. Для публикации RDF-потоков используетсяшина сообщений, работающая по протоколу Advanced Messaging Queuing Protocol (AMQP)1. КаждыйRDF-поток имеет уникальный идентификатор в виде Uniform Resource Identifier (URI), по которому с по-мощью протокола AMQP можно получать данные в режиме реального времени. Пример уникальногоидентификатора RDF-потока:
amqp://example.com:10000/vhost?exchangeName=exchange&routingKey=mercury230_13534128.Рис. 1. Архитектура системы: приложение, интеллектуальные счетчики, SPARQL-точки доступаи RDF-потокиСтатические RDF-данные, получаемые от SPARQL-точки доступа, представляют такую информа-цию об интеллектуальном счетчике, как тип, серийный номер, место установки, точность, дальность дей-ствия и т.д. Интеграция статических и потоковых источников RDF-данных осуществляется модулем Con-
tinuous Query Evaluation over Linked Stream (CQELS) с помощью SPARQL-подобного языка запросов.Описание системы CQELS и языка запросов к статическим и потоковым RDF-данным представлено вработе [14].В системе используются две SPARQL-точки доступа для хранения информации об интеллектуаль-ных счетчиках и хранения исторических показаний, которые позже используются для визуализации. Не-обходимость в наличии двух отдельных хранилищ связана с различием требований. Например, новыеисторические показания добавляются в хранилище регулярно с определенной частотой, что увеличиваетвремя доступа к данным на чтение, а данные о счетчиках меняются редко, но к ним осуществляется регу-лярный доступ на чтение.Разработанное авторами веб-приложение [15] позволяет визуализировать текущие и историческиепоказания интеллектуальных счетчиков в виде графиков в режиме реального времени и регистрировать1 Advanced Messaging Queuing Protocol, http://en.wikipedia.org/wiki/Advanced_Message_Queuing_ProtocolМодульпубликацииRDFпотоковШина сообщений(AMQP)
CQELS
SPARQLточкадоступаSPARQLточкадоступаRDFпотокиRDFпотокиCQELSзапросыSPARQL запросыИсторические показания
Статистические
данныеИнтеллектуальныесчетчикиВеб приложение



### Page 4
МОНИТОРИНГ ПОТРЕБЛЕНИЯ ЭНЕРГИИ В УМНЫХ СЕТЯХ...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2288CQELS-запросы, которые необходимы для идентификации нештатных или аварийных ситуации. Напри-мер, простейшей формой такой ситуации может быть появление данных о слишком высоких значенияхнапряжения, измеренного, по крайней мере, в одном из подключенных к системе мониторинга интеллек-туальных счетчиков.Результатом запроса является набор RDF-триплов, описывающих сообщение о нештатной или ава-рийной ситуации с помощью верхнеуровневых и предметных онтологий. Пример запроса и сообщенияприводятся в следующих разделах.Описание онтологической моделиДля представления показаний интеллектуальных счетчиков и сообщений о нештатных или аварий-ных ситуациях используются несколько верхнеуровневых и предметных онтологий: верхнеуровневая онтология сети семантических сенсоров SSN (Semantic Sensor Networks Ontology)1; предметная онтология электрических счетчиков EM (ElectricMeter Ontology)2, являющаяся расшире-нием SSN; верхнеуровневая онтология событий DUL (DOLCE+DnS Ultralite ontology)3.На рис. 2 показан фрагмент данных об интеллектуальном счетчике и его показаниях, аннотирован-ных с помощью перечисленных выше онтологий.Рис. 2. Онтология интеллектуального счетчика и его показанийОнтология EM расширяет несколько классов и свойств онтологии SSN, например: em:ElectricityFeature является подклассом ssn:FeatureOfInterest для описания свойства, которое дан-ный сенсор наблюдает. В данном случае это электричество; em:PolyphaseVoltageObservation является подклассом ssn:Observation для описания показания сенсора; em:hasStream – объектное свойство для представления уникального идентификатора RDF-потока; em:hasPhaseNumber – строковое свойство для представления номера электрической фазы.В общей сложности онтология EM включает в себя 2 объектных свойства, 6 строковых свойств,
22 класса и 3 экземпляра.Пример семантического запроса обработки нештатных ситуацийСемантические запросы на основе языка запросов CQELS, описанные в работе [14], влияют как нааспекты онтологического моделирования данных, так и на обработку потоковых данных и связанных ста-тических данных в рамках одной теоретической основы, которая соответственно определяет два типаисточников данных – RDF-потоки и RDF-триплы, а также классы операторов для обработки этих типовисточников данных. Операторы, используемые в запросе, организованы в потоке данных в соответствии сопределенной семантикой запросов, определение которой задано в онтологической модели. Основным1 Semantic Sensor Network Ontology, http://purl.oclc.org/NET/ssnx/ssn#
2 ElectricMeter Ontology, http://purl.org/NET/ssnext/electricmeters#
3 DOLCE+DnS Ultralite ontology, http://www.loa-cnr.it/ontologies/DUL.owl#



### Page 5
М.А. Колчин, А. Фенцель, Д.И. Муромцев...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2 289классом операторов обработки потоковых данных являются оконные операторы. Эти операторы извлека-ют RDF-триплы из RDF-потока или набора RDF-данных, которые соответствуют заданному шаблону, идействительны в течение определенного временного интервала (окна). Также в запросах могут быть ис-пользованы такие операторы, как реляционный оператор, который схож с реляционным оператором вреляционных базах данных, а также потоковый оператор, который позволяет создавать новые RDF-триплы на основе набора результатов запроса.Ниже показан пример запроса, формирующего сообщение каждый раз, когда значение напряженияв любой из фаз электрической сети, измеренных одним из интеллектуальных счетчиков, превышает220В+10%. Все оповещения отправляются в предопределенных RDF-форматах и используются веб-приложением для визуализации.CONSTRUCT {
?alert a :TooHighVoltage ;
dul:hasEventDate ?time ;
dul:involvesAgent ?meter .
}
FROM NAMED <http://ex.com/sparql> WHERE {
GRAPH <http://ex.com/SmartMeters/> {
?meter em:hasStream ?stream
}
STREAM ?stream [NOW] {
?observation a em:PolyphaseVoltageObservation ;
ssn:observationResultTime ?time .
?output a em:PolyphaseVoltageSensorOutput ;
ssn:isProducedBy ?meter ;
ssn:hasValue ?value .
?value em:hasQuantityValue ?qvalue .
}
FILTER(?qvalue >= (220 + 220*0.1))
BIND (URI(CONCAT("http://ex.com/alerts/", ?time)) AS
?alert)
}Представленный выше запрос состоит из пяти частей. Выражение CONSTRUCT является реализа-цией потокового оператора, который создает новые RDF-триплы. В данном случае при появлении новыхрезультатов запроса создаются три новых RDF-трипла, которые описывают событие предметной области.CONSTRUCT {
?alert a :TooHighVoltage ;
dul:hasEventDate ?time ;
dul:involvesAgent ?meter .
}Выражения FROM NAMED и GRAPH являются подзапросом, который отправляется в удаленную ба-зу данных для извлечения соответствующих RDF-триплов.FROM NAMED <http://ex.com/sparql> WHERE {
GRAPH <http://ex.com/SmartMeters/> {
?meter em:hasStream ?stream
}
…
}В данном случае запрашивается список уникальных идентификаторов потока для каждого умногосчетчика.Далее выражение STREAM <…> [NOW] является реализацией оконного оператора, который из-влекает описанный RDF-шаблон из текущего временного окна в рамках RDF-потока умного счетчика.STREAM ?stream [NOW] {
?observation a em:PolyphaseVoltageObservation ;
ssn:observationResultTime ?time .
?output a em:PolyphaseVoltageSensorOutput ;
ssn:isProducedBy ?meter ;
ssn:hasValue ?value .
?value em:hasQuantityValue ?qvalue .
}Следующая часть отвечает за фильтрацию результатов запроса по определенному значению, вданном случае по уровню напряжения в сети.

</file>

<file name="thesis__p0006-0008.pdf">

# document.pdf
## Metadata
- PDFFormatVersion=1.4
- IsLinearized=false
- IsAcroFormPresent=false
- IsXFAPresent=false
- IsCollectionPresent=false
- IsSignaturesPresent=false
- Producer=pypdf



## Contents
### Page 1
МОНИТОРИНГ ПОТРЕБЛЕНИЯ ЭНЕРГИИ В УМНЫХ СЕТЯХ...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2290FILTER(?qvalue >= (220 + 220*0.1))Последняя часть запроса реализует механизм создания уникального идентификатора для событияпредметной области:BIND (URI(CONCAT("http://ex.com/alerts/", ?time)) AS
?alert)В более сложном случае максимально возможная величина напряжения для различных интеллек-туальных счетчиков может изменяться непосредственно в онтологической модели, и вместо созданияотдельного оповещения для каждого типа счетчиков эта величина может быть получена из SPARQL-точки доступа отдельным дополнительным запросом, что делает данный подход адаптивным к изменени-ям параметров мониторинга сети.Пример работы веб-приложенияКак уже было отмечено выше, для визуализации семантической обработки данных разработано веб-приложение. Исходный код опубликован под открытой лицензией: https://github.com/ailabitmo/DAAFSE.На рис. 3 приведен интерфейс вывода текущих и исторических потоковых данных показаний ин-теллектуальных счетчиков в заданный промежуток времени. Информация о счетчике предоставляетсяSPARQL-точкой доступа из RDF-хранилища статических данных.Рис. 3. Интерфейс вывода текущих и исторических показаний: слева расположен график напряжения, асправа – график мощностиПо мере формирования сообщений при обработке SPARQL-запросов, аналогичных приведенным вследующем разделе, выполняется их запись в системный журнал (рис. 4). Каждое сообщение содержит всебе информацию о событии и ссылках на интеллектуальный счетчик. При необходимости эта информа-ция может быть использована для выполнения дополнительного SPARQL для получения детальной ин-формации о событии.ЗаключениеВ настоящей работе приведена архитектура и примеры работы системы мониторинга потребленияэнергии в умных сетях электроснабжения (Smart grid) на основе семантического анализа потоковых дан-ных. Архитектура позволяет работать как со статическими данными о параметрах оборудования (интел-лектуальных счетчиках), так и с потоковыми данными показаний. Для построения информационной мо-дели предметной области разработана онтология, описывающая данные измерений и возможные ситуа-ции для отслеживания системой с помощью семантических запросов. Приведены примеры семантиче-ских запросов для определения нештатных ситуаций. Наконец, показан пример работы системы и описа-ние интерфейсов визуализации потоковых данных и журнала сообщений. Система проходила опытнуюэксплуатацию на предприятии «Ленполиграфмаш», где показала высокую эффективность при минималь-ных затратах на ее внедрение.



### Page 2
М.А. Колчин, А. Фенцель, Д.И. Муромцев...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 2 291Рис. 4. Журнал сообщений о нештатных и аварийных ситуацияхЛитература1. Brown R.E. Impact of smart grid on distribution system design // Proc. IEEE Power and Energy Society
General Meeting: Conversion and Delivery of Electrical Energy in 21th Century. Pittsburgh, USA, 2008. Art.
4596843. doi: 10.1109/PES.2008.4596843
2. Dautov R., Paraskakis I., Stannett M. Towards a framework for monitoring cloud application platforms as
sensor networks // Cluster Computing. 2014. V. 17. P. 1203–1213. doi: 10.1007/s10586-014-0389-5
3. Barbieri D., Braga D., Ceri S., Della Valle E., Huang Y., Tresp V., Rettinger A., Wermser H. Deductive and
inductive stream reasoning for semantic social media analytics // IEEE Intelligent Systems. 2010. V. 25. N 6.
P. 32–41. doi: 10.1109/MIS.2010.142
4. Celino I., Dell`Agilo D., Della Valle E., Huang Y., Lee T., Kim S., Tresp V. Towards BOTTARI: using
stream reasoning to make sense of location-based micro-posts // Lecture Notes in Computer Science. 2012.
V. 7117. P. 80–87. doi: 10.1007/978-3-642-25953-1_7
5. Wetz P., Trinh T.D., Do B.L., Anjomshoaa A., Kiesling E., Tjoa A.M. Towards an environmental infor-
mation system for semantic stream data // Proc. 28th Conf. on Environmental Informatics – Informatics for
Environmental Protection, Sustainable Development and Risk Management. Oldenburg, Germany, 2014. P.
637–644.
6. Taylor K., Leidinger L. Ontology-driven complex event processing in heterogeneous sensor networks // Lec-
ture Notes in Computer Science. 2011. V. 6643. P. 285–299. doi: 10.1007/978-3-642-21064-8_20
7. Gray A., Sadler J., Kit O., Kyzirakos K., Karpathiotakis M., Calbimonte J.-P., Page K. et. al. A semantic sen-
sor web for environmental decision support applications // Sensors. 2011. V. 11. N 9. P. 8855–8887. doi:
10.3390/s110908855
8. Heintz F., Kvarnstrom J., Doherty P. Bridging the sense-reasoning gap: DyKnow – stream-based middleware
for knowledge processing // Advanced Engineering Informatics. 2010. V. 24. N 1. P. 14–26. doi:
10.1016/j.aei.2009.08.007
9. Banerjee S., Mukherjee D., Misra P. ‘What affects me?’ A smart public alert system based on stream reason-
ing // Proc. 7th Int. Conf. on Ubiquitous Information Management and Communication (ICUIMC 2013). Kota
Kinabalu, Malaysia, 2013. Art. 22. doi: 10.1145/2448556.2448578
10. Ruta M., Scioscia F., Di Sciascio E., Rotondi D., Piccione S. Semantic-based knowledge dissemination and
extraction in smart environments // Proc. 27th Int. Conf. on Advanced Information Networking and Applica-
tions Workshops (WAINA 2013). Barcelona, Spain, 2013. P. 1289–1294. doi: 10.1109/WAINA.2013.249
11. Tallevi-Diotallevi S., Kotoulas S., Foschini L., Lecue F., Corradi A. Real-time urban monitoring in Dublin
using semantic and stream technologies // Lecture Notes in Computer Science. 2013. V. 8219. P. 178–194.
doi: 10.1007/978-3-642-41338-4_12
12. Balduini M., Della Valle E., Dell`Aglio D., Tsytsarau M., Palpanas T., Confalonieri C. Social listening of
city scale events using the streaming linked data framework // Lecture Notes in Computer Science. 2013. V.
8219. P. 1–16. doi: 10.1007/978-3-642-41338-4_1
13. Calbimonte J., Corcho O., Gray A. Enabling ontology-based access to streaming data sources // Lecture
Notes in Computer Science. 2010. V. 6496. P. 96–111. doi: 10.1007/978-3-642-17746-0_7



### Page 3
МОНИТОРИНГ ПОТРЕБЛЕНИЯ ЭНЕРГИИ В УМНЫХ СЕТЯХ...Научно-технический вестник информационных технологий, механики и оптики,
2015, том 15, № 229214. Le-Phuoc D., Dao-Tran M., Xavier Parreira J., Hauswirth M. A native and adaptive approach for unified pro-
cessing of linked streams and linked data // Lecture Notes in Computer Science. 2011. V. 7031. P. 370–388.
15. Kolchin M., Mouromtsev D., Arustamov S. Demonstration: web-based visualisation and monitoring of smart
meters using CQELS // Proc. 7th Int. Workshop on Semantic Sensor Network. Trentino, Italy, 2014. P. 1–4.Колчин Максим Александрович – аспирант, Университет ИТМО, Санкт-Петербург, 197101, РоссийскаяФедерация, kolchinmax@gmail.comФенцель Анна – PhD, старший научный сотрудник, Семантический технологическийинститут, Университет Инсбрука, Инсбрук, 6020, Австрия,
anna.fensel@sti2.atМуромцев Дмитрий Ильич – кандидат технических наук, доцент, доцент, Университет ИТМО, Санкт-Петербург, 197101, Российская Федерация, mouromtsev@mail.ifmo.ruПопов Сергей Олегович – инженер, Университет ИТМО, Санкт-Петербург, 197101, РоссийскаяФедерация, sp@winghouse.ruПавлов Дмитрий Сергеевич – лаборант-исследователь, Университет ИТМО, Санкт-Петербург, 197101,Российская Федерация, dmitry.pavlov@vismart.bizКлимов Николай Васильевич – студент, Университет ИТМО, Санкт-Петербург, 197101, РоссийскаяФедерация, hocico16@gmail.comАндреев Алексей Андреевич – студент, Университет ИТМО, Санкт-Петербург, 197101, РоссийскаяФедерация, aandreyev13@gmail.comГарайзуев Даниил Сергеевич – студент, Университет ИТМО, Санкт-Петербург, 197101, РоссийскаяФедерация, garayzuev@gmail.comMaxim A. Kolchin – postgraduate, ITMO University, Saint Petersburg, 197101, Russian Federation,
kolchinmax@gmail.comAnna Fensel – PhD, senior researcher and lecturer, senior researcher and lecturer, Semantic
Technology Institute, University of Innsbruck, Innsbruck, 6020, Austria,
anna.fensel@sti2.atDmitry I. Mouromtsev – PhD, Associate professor, Associate professor, ITMO University, Saint
Petersburg, 197101, Russian Federation, mouromtsev@mail.ifmo.ruSergei O. Popov – engineer, ITMO University, Saint Petersburg, 197101, Russian Federation,
sp@winghouse.ruDmitry S. Pavlov – laboratory researcher, ITMO University, Saint Petersburg, 197101, Russian
Federation, dmitry.pavlov@vismart.bizNikolai V. Klimov – student, ITMO University, Saint Petersburg, 197101, Russian Federation,
hocico16@gmail.comAlexei A. Andreev – student, ITMO University, Saint Petersburg, 197101, Russian Federation,
aandreyev13@gmail.comDaniil S. Garayzuev – student, ITMO University, Saint Petersburg, 197101, Russian Federation,
garayzuev@gmail.com

</file>
