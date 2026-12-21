bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## 1 Introduction

## The Soft Vertex Classification for Active Module
Identification Problem

Nikita Alexeev¹, Javlon Isomurodov¹,², Gennady Korotkevich¹,
and Alexey Sergushichev¹,²

¹Computer Technologies Department, ITMO University,
Saint-Petersburg, Russia
²JetBrains Research, Saint-Petersburg, Russia

September 3, 2018

## Abstract

Motivation: Integrative network methods are commonly used for interpretation of high-throughput experimental biological data: transcriptomics, proteomics, metabolomics and others. One of the common approaches consists in finding a connected subnetwork of a global interaction network that best encompasses significant individual changes in the data and represents a so-called active module. Usually methods implementing this approach find a single subnetwork and thus solve a hard classification problem for vertices. This subnetwork inherently contains erroneous vertices, while no instrument is provided to estimate the confidence level of any particular vertex inclusion. To address this issue, in the current study we consider the active module problem as a soft classification problem. We propose a method to estimate probabilities of each vertex to belong to the active module based on Markov chain Monte Carlo subnetwork sampling.
Results: The proposed method allows to estimate the probability that an individual vertex belongs to the active module as well as the false discovery rate (FDR) for a given set of vertices. Given the estimated probabilities, it becomes possible to provide a connected subgraph in a consistent manner for any given FDR level: no vertex can disappear when the FDR level is relaxed. We show on simulated dataset that the proposed method has good computational performance and high classification accuracy. As an example of the performance of our method on real data, we run it on a protein-protein interaction network together with a gene expression DLBCL dataset. The results are consistent with the previous studies while, at the same time, the proposed approach is more flexible. Source code is available at https://github.com/ctlab/mcmcRanking under MIT licence.

Integrative network approaches are commonly used for interpretation of high-throughput data [13]. Such methods are applied in many different contexts: in

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

genome-wide association studies [15], for elucidating mechanisms of metabolic regulation [10], for analysis of somatic mutations in cancer [12], etc. The main idea of these methods is that considering internal connections (for example, between proteins, metabolites or other entities) can lead to deeper understanding of the data and the corresponding biological processes.

The connectivity information could be used in multiple ways. The simplest analysis could involve manual exploring of connections between the input signals [11]. More sophisticated methods include using connections for gene set enrichment analysis [1], comparing networks [7] and many others.

One of the most well-developed and used approaches consists in selecting a connected subnetwork that best represents an active or functional module. This concept was initially suggested by Ideker et al [8]. The authors proposed a metric to score subnetworks based on gene expression data with a heuristic method to find top-scoring networks. Since then, multiple methods for solving this active module identification problem were developed. One of the most notable methods, called BioNet, was proposed by Dittrich et al. [4]. They suggested to use a maximum-likelihood-inspired subnetwork scoring scheme such that finding the best scoring subnetwork corresponds to solving the Maximum-Weight Connected Subgraph (MWCS) problem. While the problem is NP-hard, in the same paper a practical exact solver was proposed. Maximum-likelihood inspired formulation combined with an exact solver for the corresponding problem allowed to achieve great performance on both simulated and real data.

A question that is not usually addressed in the existing methods for solving the active module identification problem is the level of confidence of individual vertex inclusion. By design, in the resulting networks vertices with high individual significance are connected via less significant vertices. This raises the question whether vertices included in the module are more important compared to vertices with similar individual significance that are not included in the module. This is particularly important when an individually non-significant vertex is included in the module. Uncertainty in this aspect can lead to misinterpretation of the data either by attributing importance to false vertices or missing key vertices.

Previously Beisser et al [2] suggested a jackknife resampling approach where the active module problem is solved multiple times for resampled input data. It allows to introduce support values: how many times a particular vertex or edge was a part of the solution for the resampled data. The calculated support values can be then used to distinguish robust signals from noise in the resulting module. However, this method is limited to experiments with a large number of replicates and can not be applied for small-scale experiments.

The way different module confidence thresholds are handled is another problem of binary methods like BioNet. For example, a module of higher confidence could contain vertices not present in a module of lower confidence. Since in a real-case scenario several confidence thresholds are considered, such inconsistencies impede the interpretation of the results. To address this issue, previously [9] we considered a problem of connectivity-preserving vertex ranking - a ranking with the constraints that: 1) each prefix of the ranking should induce a connected subgraph, and 2) smaller induced subgraphs correspond to more confident modules. In that paper we proposed a semi-heuristic ranking method that was better (as measured by the area under the ROC curve, AUC ROC) compared to both baseline vertex ranking by individual input significance and

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

ranking from multiple BioNet runs with different thresholds.
In the current study we consider the active module identification problem
as a soft vertex classification problem. In this case, instead of providing a hard
classification of vertices into either being in the module or not, we estimate
probabilities of each vertex to belong to the active module. To estimate these
probabilities we propose a method that is based on Markov chain Monte Carlo
(MCMC) module sampling from a posteriori distribution. First, by producing
the vertex probabilities, this approach directly resolves the question of individual
vertices confidence. Moreover, we show that the estimated probabilities can be
used to calculate expected AUC ROC of any ranking and thus the problem of
finding the best connectivity-preserving ranking can be defined constructively.
We prove that this problem is NP-complete, but show that in practice it can be
solved accurately and efficiently using a heuristic algorithm. Finally, we show
that the method can achieve high classification accuracy on simulated data and
works well on real data.

## 2 Approach

While the active module problem appears in many different contexts, for the sake of clarity we focus here on the example of protein-protein interaction networks together with gene expression data. We formalize the protein-protein interaction network as a graph G, where vertices correspond to protein-encoding genes, and two vertices are linked by an edge if the corresponding proteins interact. Gene expression data are given for sets of samples for two biological conditions of interest (e.g. control and treatment), so that differential expression p-values can be calculated for each gene. While for some genes the null hypothesis of having zero expression change between conditions is true, and so the corresponding p-values are uniformly distributed on [0, 1], p-values for "interesting" genes that exhibit a difference in expression would tend to be closer to zero. According to [8], those interesting genes form a connected subgraph in G, which is called an active (or functional) module.

## 2.1 Beta-uniform mixture model

As shown in [14, 4], the distribution of all p-values can be approximated by the so-called beta-uniform mixture (BUM) distribution, where the beta component corresponds to a signal in the data, and the uniform component corresponds to noise. Let us recall that the beta distribution has support [0, 1] and is defined by its density

[Formula] A mathematical equation defining the beta probability density function, presented as a displayed formula. The equation shows beta(a, b)(x) equals the reciprocal of B(a, b) multiplied by x to the power of (a minus 1) and (1 minus x) to the power of (b minus 1). The formula includes a comma at the end, indicating it is part of a larger sentence or list.

where $B(a,b)$ is the Beta function. The BUM distribution is a mixture of uniform and beta $\beta(a,1)$ distributions and is defined by its density

[Formula] This image displays a mathematical expression, specifically a formula component involving Greek letters and variables. The expression is: λ + (1 - λ)ax^{a-1},. It appears to be part of a larger equation, likely from a scientific or mathematical paper, given the context of the surrounding text which discusses 'Reinforcement learning model' and 'the mixture density of the two distributions'. The formula represents a weighted sum or a derivative-like term, where λ is a weighting parameter, and ax^{a-1} is a term with variable x raised to the power of (a-1).

where λ is the mixture weight of the uniform component and a is the shape parameter of the beta distribution. We assign a weight w(v) to each vertex v of the graph G equal to the p-value assigned to the corresponding gene. Thus, in our model we have: a connected

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

graph G on n = |G| vertices, its connected subgraph M, a family of independent random variables W_v, v ∈ V(G)\V(M) with uniform distribution on [0, 1], and a family of independent random variables W_v, v ∈ V(M) with β(a, 1) distribution.

## 2.2 MCMC approach

Our goal is to find out which vertices are likely to belong to the active module M:

Problem 1. Given a connected graph $G$ and vertex weights $w_v \in [0,1]$ find the probability $P(v \in M \mid W = w)$ for each vertex $v$ to belong to the module $M$.

We solve this problem in the following way. We generate a large sample $\mathbb{S}$ of random subgraphs $S$ from conditional distribution $P(S = M \mid W = w)$ using the Metropolis-Hastings algorithm (see Section 3). While all the probabilities $P(S = M \mid W = w)$ are small and the multiplicity of each subgraph in $\mathbb{S}$ is small, the probabilities of each vertex to belong to the module are cumulative statistics and show robust behavior. The same holds for the probabilities $P(V \subset M \mid W = w)$, where $V$ are relatively small sets of vertices.
The benefits of the soft classification approach are:
1. it allows to estimate the level of confidence that a particular gene is expressed differently, which is the probability that a corresponding vertex belongs to the active module;
2. it allows to analyze alternative complement pathways by studying probabilities of the form $P((V_1 \subset M) \vee (V_2 \subset M) \mid W = w)$;
3. for any set of genes $V$ reported as differently expressed, our method allows to compute the false discovery rate (FDR) as $\frac{1}{|V|} \sum_{v \in V} P(v \notin M \mid W = w)$;
4. it provides a vertex ranking that maximizes the area under the ROC curve (AUC ROC) (see Section 3.3);
5. it allows to heuristically find a vertex connectivity preserving ranking that maximizes the AUC ROC (see Section 3.4).

## 3 Methods

## 3.1 Markov chain Monte Carlo based method

We solve Problem 1 in the following way: we sample a set S of random subgraphs S from conditional distribution P(S = M | W = w) using the Markov chain Monte Carlo (MCMC) approach, and estimate P(v ∈ M | W = w) as

[Formula] The fragment is a displayed mathematical equation from Section 3.1 ("Markov chain Monte Carlo based method") of a paper on MCMC approaches for causal/Bayesian networks. It presents the Monte Carlo estimator used to approximate the posterior probability that a variable v belongs to the Markov blanket M given the evidence W = w. The left-hand side P(v ∈ M | W = w) is approximated (≈) by a ratio: the cardinality of the subset of samples S drawn from the sample set 𝕊 (denoted {S ∈ 𝕊 : v ∈ S}) in which the variable v appears, divided by the total number of samples |𝕊|. In other words, the probability is estimated empirically as the proportion of MCMC samples that contain v, which is the standard frequency-based Monte Carlo estimate introduced by the surrounding paragraph.

First, we estimate the beta-uniform mixture parameters a and λ = 1 − |M|/|G| with a maximum-likelihood estimator [3]. For MCMC sampling we implement the Metropolis-Hastings algorithm [6]. It starts at a random subgraph S0 of order k = |M| = (1 − λ)|G|. On each

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

So,

so, we have:

step i we choose a candidate subgraph S' by removing a vertex v_ from S_i and adding another vertex v_ from the neighborhood of S_i (by neighborhood of a subgraph S

[Formula] The fragment displays a mathematical definition for the neighborhood of a set S, denoted as nei(S), within a graph G. The formula specifies that the neighborhood consists of all vertices v in G for which the minimum distance to any vertex u in the set S is exactly 1.

we mean the set of all vertices of G at distance 1 from S). We note that the subgraph S' always has the same number of vertices k as S_0. The proposal probability Q(S'|S_i) is

[Formula] This fragment presents a specific mathematical formula for a conditional probability, denoted as Q(S'|S_i), which is defined as the reciprocal of the product of the cardinality of the neighborhood of S_i and the cardinality of S_i itself. Following the equation, the text states that this probability is used to set the acceptance probability in the Metropolis-Hastings algorithm, indicating the context of a Markov chain Monte Carlo method or similar stochastic simulation.

[Formula] This fragment defines the acceptance probability formula for the Metropolis-Hastings algorithm, a key component of the Markov Chain Monte Carlo (MCMC) method discussed on the page. The formula, denoted as ρ(S_i, S'), determines the probability of accepting a proposed new state S' given the current state S_i. It is calculated as the minimum of 1 and a ratio of two terms: the posterior probabilities of the new and current states given the data (P(S'=M|W=w) / P(S_i=M|W=w)), and the proposal probabilities of moving between the states (Q(S_i|S') / Q(S'|S_i)). This mechanism ensures the Markov chain converges to the desired stationary distribution.

where P(S' = M | W = w) = 0 as soon as S' is not connected.
For any connected subgraph S of G the value P(S' = M | W = w) can be
expressed in terms of probability density p of an absolutely continuous random
vector variable W:

[Formula] This fragment displays two vertically aligned equation numbers, (2) and (3), followed by a mathematical formula. The formula represents Bayes' theorem for calculating the posterior probability P(S = M | W = w). It is expressed as the product of the likelihood p(w | S = M) and the prior probability P(S = M), divided by the marginal probability p(w). Within the context of the page, which discusses the Bayes-Burr algorithm, these equations are part of a series of derivations used to define the algorithm's steps.

[Formula] The fragment displays a mathematical equation for a ratio of conditional probabilities, followed by a sentence introducing the next step in the derivation.

[Formula] This fragment presents a mathematical equation defining the ratio of two conditional probabilities, $p(w|S'=M)$ and $p(w|S_i=M)$, as being equal to the ratio of their respective likelihoods, $L(S')$ and $L(S_i)$. It also provides the definition of $L(S)$ as the likelihood of a subgraph $S$.

[Formula] A fragment from a mathematical or statistical paper defining the likelihood of a subgraph. It provides the text 'where L(S) is the likelihood of the subgraph S. In our case' followed by an equation that defines L(S) as the product over all vertices v in the set S of the term a times w_v raised to the power of (a minus 1). This follows earlier equations discussing posterior distributions and subgraph priors.

[Formula] The image displays a mathematical equation presented in LaTeX format, which is a fragment from a larger document discussing Bayesian statistics or probabilistic modeling. The equation calculates the ratio of two posterior probability distributions, `p(w | S' = M)` and `p(w | S_i = M)`. This ratio is expressed as a fraction of products of terms `a * w_v^(a-1)`. The numerator's product is over a set `S'`, while the denominator's product is over a set `S_i`. The equation then simplifies this expression significantly to a final term: `w_(v+)^(a-1) / w_(v-)^(a-1)`. This suggests a scenario where the sets `S'` and `S_i` differ by only two elements, leading to the cancellation of all other terms in the product.

Assuming that the prior distribution of choosing the module P(S = M) is uniform1 on the set of connected subgraphs S of the same order |M|, we get

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Formula] The image displays a mathematical equation defining a function rho(S_i, S'), which calculates a value based on the minimum of 1 and a ratio. The ratio involves terms w_{v+}^{a-1}, w_{v-}^{a-1}, |nei(S_i)|, and |nei(S')|.

The proposed MCMC algorithm can visit all possible subgraphs $S$, and so it converges to the distribution $P(S = M \\mid W = w)$.
Algorithm 1: Metropolis-Hastings algorithm
Input: a connected graph $G$ and vertex weights $w_v \\in \\mathbb{R}_+; k$ - the number of vertices in the module $M$
Output: A random subgraph $S_N$ sampled from conditional distribution $P(S = M \\mid W = w)$
$S_0 \\leftarrow$ a random connected subgraph on $k = |M|$ vertices;
for $i = 0, 1, 2, \\ldots, N$ do
    Choose $v_-$ from $V(S_i)$ and $v_+$ from $nei(S_i)$ uniformly;
    $S' \\leftarrow$ induced subgraph on $V(S_i) \\setminus \\{v_-\\} \\cup \\{v_+\\}$;
    if $S'$ is connected then
        Acceptance Probability: $\\rho(S_i, S') = \\min \\left\\{1, \\frac{w_{v_+}^{a-1}}{w_{v_-}^{a-1}} \\frac{|\\operatorname{nei}(S_i)|}{|\\operatorname{nei}(S')|}\\right\\}$;
        $S_{i+1} \\leftarrow \\begin{cases} S' \\text{ with probability } \\rho(S_i, S') \\ S_i \\text{ with probability } 1 - \\rho(S_i, S') \\end{cases}$;
    else
        $S_{i+1} \\leftarrow S_i$
    end
end
return $S_N$

[Table] The fragment shows an algorithm pseudocode block (Algorithm 1) from a paper on sampling random subgraphs or modules from a connected graph. It defines the inputs (a connected graph G, vertex weights w_v, and the number of vertices k in the module M) and the output (a random subgraph S_N sampled from a conditional distribution). The algorithm initializes a random connected subgraph S_0, then iterates N times: it proposes a new subgraph S' by swapping a vertex removed from the current subgraph with a vertex added from its neighborhood, computes an acceptance probability rho if S' is connected, and accepts or rejects the proposal to form S_{i+1}; otherwise it keeps S_i. After the loop it returns S_N. Below the algorithm, the fragment includes the start of section heading '3.2 Heuristic approach to arbitrary module order'.

Since on the real data the estimated order of an active module has a tendency to be too large (1 - a is up to 0.5), we adjust our method in order to allow to change the number of vertices in the subgraph during the MCMC process. In this approach on each step of the process one can either add one vertex to the subgraph or remove one vertex from it. In order to provide subgraphs of biologically relevant size, we penalize each additional vertex by a factor $a\tau^{a-1}$, where $\tau$ is some confidence threshold as described in [4]. More formally, it means that we consider such a prior distribution on subgraphs that $\frac{P(S=M)}{P(S_+=M)} = a\tau^{a-1}$, where $S_+$ is an induced subgraph on the vertices $V(S) \cup \{v_+\}$ . Thus our heuristic approach is very similar to Algorithm 1, but

[Formula] The image displays a mathematical equation defining the acceptance probability, denoted by the Greek letter rho (ρ), as a function of a current state (S_i) and a proposed new state (S'). The equation states that this probability is equal to the minimum of 1 and another function, f(S_i, S'). This formula is a core component of the Metropolis-Hastings algorithm, a Markov chain Monte Carlo (MCMC) method used for sampling from complex probability distributions. The surrounding text and pseudocode on the page describe the application of this algorithm.

[Formula] This fragment is a mathematical definition from an academic paper on Markov Chain Monte Carlo (MCMC) algorithms for module/community order selection (Section 3.2, 'Heuristic approach to arbitrary module order'). Following the probability formula p(S_i, S') given at the bottom of the previous page, this fragment introduces the auxiliary piecewise function f(S_i, S') that appears in that formula. The function depends on whether the candidate state S' is obtained by adding a vertex v_+ to the vertex set V(S_i) or by removing a vertex v_- from it. In the first case it is weighted by the ratio w_v^{a-1} / tau^{a-1}, and in the second case by the inverse ratio tau^{a-1} / w_v^{a-1}; in both cases it is multiplied by a ratio of the cardinalities of unions of the neighborhoods and vertex sets of S_i and S'. The notation matches the MCMC acceptance/transition discussion on the surrounding page.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Table] This fragment presents Algorithm 2, a pseudocode block detailing a Metropolis-Hastings algorithm. The algorithm's purpose is to sample a random connected subgraph from a given graph. The pseudocode specifies the inputs (a connected graph, vertex weights, and a threshold), the output (a sampled subgraph), and the iterative steps of the algorithm, including how to propose a new subgraph by adding or removing a vertex and how to accept or reject the proposal based on a calculated probability.

For estimating probabilities P(v ∈ M | W = w) we need to choose a set of subgraph samples S. Here we consider two ways of doing this. For both ways we need to estimate the mixing time T of the algorithm: the number of Markov chain iterations such that the distribution of S_T approximates the target distribution well. We note that theoretically the Markov chain converges to the desired distribution since it is ergodic: it is recurrent (since the number of states is finite), it is aperiodic (since there is a positive probability that the process stays at the same state), and it is irreducible since by construction it can reach any subgraph from any other subgraph. In practice, the mixing time depends on multiple parameters including the graph G order. The first way to choose S is to do a number of independent MCMC runs of T iterations and add each S_T to S. Here, all samples in S are independent, which can be used to calculate the accuracy of the vertex probabilities estimation. Another way consists in doing one long run of MCMC and putting all S_i for i > T into S. Although consecutive samples are not independent, the probabilities that are estimated this way converge to the true probabilities given sufficiently long series (see Section 4.1 for discussion of the converging time on the simulated data).

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## 3.3 Features of soft classification solution

Having the set S of subgraphs sampled from the conditional distribution P(S = M | W = w), one can easily answer the following questions. First, one can estimate for each vertex v_i the probability p_i that it belongs to the active module. In the case when the module size is not fixed, we can also estimate the conditional probabilities

[Formula] A mathematical equation defining the probability p_i^(m) that a specific vertex v_i is included in a set M, given a fixed condition W=w and a fixed size of the set |M|=m.

Second, for any boolean-valued function A(M) (for example, A(M) = (v_1 ∈ M)∨(v_2 ∈ M)∧¬(v_3 ∈ M)) one can estimate the probability P(A(M) | W = w). 
Note, that if each S from S was generated with an independent MCMC run, then each A(S) can be considered to be a result of a Bernoulli trial. Thus, all such probabilities can be estimated with a mean square error of the order p(1-p)/|S|, where p = P(A(M)|W = w). 
We also show how the probabilities of each vertex to belong to the active module are related to the expected AUC ROC for some vertex ranking. For a vertex ranking v_1, v_2, . . . , v_n, where n = |G|, and a module M of order m the ROC curve is a step-curve in a square [0, 1] × [0, 1], which starts at (0, 0), and on the i-th step it goes either up (1/m, 0) (if v_i ∈ M) or right (0, 1/(n-m)) (if v_i ∉ M). The AUC ROC shows how accurate the classification is. 
We prove the following lemma: 
Lemma 1. Let n be the number of vertices in G, m be the number of vertices in the module M, v_1, v_2, . . . , v_n be some vertex ranking and p_i be the probabilities p_i = P(v_i ∈ M | W = w). Then the expected value of the AUC ROC is equal to

[Formula] This fragment is a displayed mathematical equation followed by a proof reference, completing the statement of Lemma 1 on page 8 of the document. The surrounding section is '3.3 Features of soft classification solution,' which analyzes the statistical properties (expected value and variance) of a soft-classification score in an 'm out of n' model, using the ABC model and the ordered ranks S1, S2, ..., Sn of variables in the full model. Lemma 1 states that, if m is the number of variables in the m-of-n model, n is the number in the full model, and the S_i are the ordered ranks of the ABC model, then the expected value of the ABC model equals the expression shown here: 1 minus the fraction 1/(m(n-m)) multiplied by the quantity (sum from i=1 to n of i*p_i, minus m(m+1)/2). The formula is then closed with a period, and the line 'Proof. See Section S1 in Supplementary Materials.' indicates that the derivation is deferred to the supplementary appendix (consistent with the paper's earlier note that derivations of statistical properties are provided in the supplement). Thus the fragment presents the closed-form expected value of the score statistic and points the reader to the supplementary proof.

Lemma 3 implies that the vertex ranking with the largest expected value of the AUC ROC is the ranking according to a descending order on p_i (for any particular module order m). If the number m of the vertices in the module is not known, the expected AUC ROC is equal to

[Formula] A displayed mathematical equation appearing in the proof of a lemma about the expected size of a soft classification solution. The expression begins with 1 minus a reciprocal term (1 over the expected value of |M| times |G \ M|), multiplied by a parenthesized group containing the summation from i=1 to n of i p'_i minus a fraction of E|M|(|M|+1) over 2, and ends with a comma indicating the equation continues.

[Formula] The fragment is a mathematical definition following the term 'where'. It defines the quantity p'_i as the product of an expectation term ℕ(|M| · |G \ M|) and a summation over m from 1 to n. The summation multiplies the conditional probability P(|M| = m | W = w) by the fraction p_i^{(m)} / (m(n - m)). This is part of the analysis of the soft classification solution in Section 3.3, relating to Lemma 1 and the expectation of the ARCS score.

and \mathbb{E} stands for the expected value. We note that the probabilities $p_i'$ can be estimated based on the sample $\mathbb{S}$ or approximated by $p_i$.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## 3.4 Connectivity preserving ranking

While we provide the best solution for the soft classification problem in terms
of the expected AUC ROC, one can be interested in getting the solution for the
hard classification problem as well. Our method is easily transformable into a
hard classification method. Namely, our goal is to define a module M(q) for
any FDR level q in a consistent manner. That is, we don't allow the situation
when a vertex is included in a module with a small FDR level, but excluded
from a module with a larger FDR (formally speaking, we demand that M(q₁) ⊂
M(q₂) as soon as q₁ < q₂). Any such family of modules M(q) corresponds to a
connectivity preserving ranking.

Definition 1. For a graph G with vertices vᵢ the connectivity preserving rank-
ing is such a ranking of vᵢ that for any k-prefix v₁, v₂, ..., vₖ the induced graph
on this set of vertices is connected.

We want to choose the best connectivity preserving ranking in terms of the
expected value of the AUC ROC. Since the expected AUC ROC depends only
on pᵢ (or their modified versions p'ᵢ), we can formulate the following problem:

Problem 2 (Optimal Connectivity Preserving Ranking, OCPR). Given a graph
G and the list of its vertices vᵢ, each equipped with the probability pᵢ, find the
connectivity preserving ranking maximizing the expected AUC ROC.

Lemma 2. OCPR problem is NP-hard.

Proof. See Section S2 in Supplementary Materials.

As Problem 2 is NP-hard, here we provide a heuristic algorithm to solve it. On the k-th step of the algorithm we have an integer number r_k and G_k - a connected subgraph of G (where r_1 = n and G_1 = G), and we define a connected subgraph G_{k+1} in the following way. For each vertex v we define a subgraph G_{k+1}^{(v)} as the largest connected component of G_k \ {v} and H_{k+1}^{(v)} as G_k \ G_{k+1}^{(v)}. Then we choose such a vertex v that maximizes average FDR in H = H_{k+1}^{(v)}, which is equal to \frac{1}{|H|} \sum_{u \in H} P(u \not\in M | W = w). Then we assign to all vertices in the subgraph H the rank r_k and assign to r_{k+1} = r_k - |H|. Each step requires time O(n^2), so the performance time is O(n^3). On our real data example, the running time was 13 seconds on Intel(R) Core(TM) i5-7200U CPU @ 2.50GHz (implemented in C++).

## 3.5 Baseline ranking methods

We compared our approach with three other ranking methods on simulated data in Section 4.1. The first method ranks vertices by the ascending order of their input weights $w_v$. In the second method vertices are ranked by the descending order of the number of occurrences in the modules as found by running the BioNet method with 20 different significance thresholds. The thresholds are selected to be distributed at equal intervals between maximum and minimum vertex log-likelihoods. The third method is a semi-heuristic ranking method from [9] developed for finding a good connectivity preserving ranking. To describe it briefly, it first finds the maximum-likelihood connected subgraph and

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

recursively ranks a set of vertices inside and outside of the subgraph. The recursion step also involves finding a maximum-likelihood connected subgraph but with constraint on consistent connectivity with already defined ranking.
Note that we do not compare our method with the jackknife resampling method [2] on simulated data as it requires simulating gene expression data, which can induce artificial biases in the evaluation. Instead, we compare our results with the results of this method on real data (see Section 4.2).

## 4 Discussion

## 4.1 Experiments on simulated data

First, we consider a toy example. We generated a random graph G on 30 vertices
and 65 edges. Then we chose the active module M on 9 vertices randomly and
generated the weights from the beta distribution β(0.2,1) for the vertices in
M and from the uniform distribution for all other vertices. For such a toy
example we can both compute the probabilities P(v∈M|W=w) directly
from (1) and estimate them as ˆP(v∈M|W=w) using our MCMC approach.
We run 10⁶ iterations of the Metropolis-Hastings algorithm. The estimations
approximated the actual probabilities very accurately with root-mean-square
error equal to 2·10⁻³. We also note that the ranking of vertices based on
estimations ˆP(v∈M|W=w) was the same as the ranking based on true
probabilities. For both actual and estimated probabilities the AUC ROC is
equal to 0.92.
Second, we compared our MCMC-based connectivity preserving ranking
method with three other ranking methods (see Section 3.5) on simulated data.
Here we considered 50 random instances. For each instance a random scale-
free graph on 100 vertices was generated. Then we generated active modules
in two steps: 1) the number of the vertices in a module was uniformly selected
from 5 to 25 and 2) a module was chosen uniformly at random from all con-
nected subgraphs with the selected order. Vertex weights were generated from
the beta-uniform mixture distribution with values of the a parameter selected
from the [0.01,0.5] interval. The AUC measures for rankings produced by four
tested methods are shown on Fig. 2. For all values of a our approach shows
significantly better performance compared to all three baseline methods.
Next we considered MCMC performance on a real-world protein-protein in-
teraction graph. We used a graph with 2,034 vertices and 8,399 edges as con-
structed in [4] for a diffuse large B-cell lymphoma dataset. We chose an active
module uniformly at random from connected subgraphs on 200 vertices. Weights
of the vertices in the active module were generated from the beta distribution
β(0.25,1).
First, we considered the behavior of log-likelihood values for samples dur-
ing one MCMC run (Fig. 1, green line). This plot shows that the log-likelihood
value stabilizes after about 25,000 iterations. Thus, we can estimate the MCMC
mixing time T as 25,000 for this case. Then we checked that 25,000 iterations
is sufficient for estimating vertex probabilities. For different values of T′ we
calculated AUC values for rankings based on 1,000 independent runs of MCMC
for T′ iterations (Fig. 1, red line). The results show that indeed 25,000 itera-
tions is enough to achieve high AUC values, and the saturation phase begins

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Figure] The image displays Figure 1 from a scientific paper, which is a line graph titled 'Behavior of subgraph log-likelihood values and ranking AUCs depending on the number of MCMC iterations.' The graph plots three data series against the 'Iteration number' on the x-axis. The left y-axis represents 'AUC ROC' (Area Under the Receiver Operating Characteristic curve), while the right y-axis represents 'log-likelihood'. The legend identifies the three lines: a green line for 'log-likelihood', a red line for '1000 sample AUC ROC', and a blue line for 'one long run AUC ROC'. The green log-likelihood line fluctuates around a value of approximately 300-350 after an initial rise. The red AUC line starts at a lower value, rises sharply, and then plateaus around 0.85. The blue AUC line appears after 25,000 iterations and converges with the red line, also plateauing around 0.85. The caption explains that the graph uses a real protein-protein interaction graph of 2,034 vertices, with a module of 200 vertices chosen uniformly at random. It specifies that the green line shows log-likelihood values for subgraphs generated during one MCMC run, the red line shows AUC values for rankings based on 1,000 independent MCMC samples, and the blue line shows AUC values for rankings based on one MCMC run calculated on all samples for iterations greater than 25,000.

even earlier. Finally, we compared ranking for one long MCMC run and for 1,000 independent samples (Fig. 1, blue line). For one long run we estimated probabilities using all generated MCMC samples except the first 25,000. It can be seen that AUC values saturate after about 50,000 total MCMC iterations which justifies the usage of one long MCMC run. Practically, this means that good probability estimates can be achieved very fast, given that 100,000 MCMC iterations took about one minute on a laptop.

## 4.2 Experimental results on real data

We apply our method to the diffuse large B-cell lymphoma dataset and the protein-protein interaction graph constructed in [4]. The p-values in the DLBCL dataset are the result of a differential expression t-test between the two tumor subgroups: germinal center B-cell-like (GCB) DLBCL and activated B-cell-like (ABC) DLBCL. The estimated BUM distribution parameters are λ = 0.48 and a = 0.18. As described in Section 3.2, we penalized the addition of a new vertex to the module using the confidence threshold τ = 10⁻⁷.

The obtained module is shown on Fig. 3. The module shows the prefix of the ranking with FDR = 0.25. Additionally, we highlighted submodules of more strict FDR values: 0.15 and 0.05. Note that, by construction, a more strict module is a subgraph of a less strict one. The genes in the modules are mostly known to be associated with cancer. For example, genes BCL2, BMF, CASP3, PTK2 and WEE1 are involved in the cell apoptosis pathway. Some other genes, like LYN or KCNA3, are associated with proliferation and signalling in hematopoietic cells.

Additionally, we compared our result to one obtained by the jackknife resampling procedure as described in [2] with 100 resamples and the same threshold of τ = 10⁻⁷. Resampling support values are consistent with MCMC-based probabilities (see Supplementary material). However, compared to the resampling method [2] our approach has two major advantages. First, out method starts

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## 5 Conclusion

[Figure] This fragment is 'Figure 2' from a bioRxiv preprint (doi 10.1101/407460, posted September 4, 2018, CC-BY 4.0 license header visible at top). It consists of a caption paragraph followed by three side-by-side scatter plots comparing Ranking AUC values for simulated graph instances on 100 vertices, contrasting the proposed MCMC method against three alternatives: ranking by input weights (left plot, labeled 'a'), BioNet-based ranking (middle plot), and semi-heuristic ranking from reference [9] (right plot). Each plot has a vertical axis labeled 'AUC ROC' ranging from 0.00 to 1.00 (gridlines at 0.25 intervals) and a horizontal axis labeled 'a' ranging from 0.0 to 0.5 (ticks at 0.1 intervals). Within each plot, many short vertical arrows are drawn; the head of each arrow points to the AUC score of the MCMC method and the tail to the alternative method's AUC, so upward arrows mean MCMC scored higher. Dots mark instances where results are equal. Color encodes the winner, per the embedded legend in each panel: left legend reads 'winner / coincides / MCMC (teal up-arrow) / weight (red down-arrow)'; middle legend reads 'winner / coincides / MCMC / BioNet'; right legend reads 'winner / coincides / MCMC / semi-heuristic'. Most arrows point upward in teal, indicating MCMC generally outperforms the alternatives, with a few red downward arrows and gray/white dots for ties/coincidences. The visual style is a ggplot-like theme with white background and gray gridlines.

with p-values and can be used even for experiments with a small number of replicates, where resampling is not feasible. Second, calculating individual vertex probabilities does not involve solving NP-hard problems and can be easily done in practice without dependency on external solver libraries like IBM ILOG CPLEX. Even the NP-hard problem of finding the AUC ROC optimal connectivity preserving ranking can be solved well on real data with the heuristic algorithm.

While the active module identification problem was intensively studied in recent
years, most of the approaches solve it as a hard classification problem. Here we
study the question of assigning confidence values for individual vertices and thus
consider a soft classification problem. All the hard classification methods could
only provide a blackbox which tells us whether a particular gene belongs to the
active module or not, and so, by design, they all have a flaw: they don't provide
any way to distinguish between more and less confident inclusions. The soft
classification approach addresses this issue.
We propose a method to estimate probabilities of each vertex to belong to
the active module based on Markov chain Monte Carlo sampling. Based on
these probabilities, for any given FDR level we can provide a solution to the
hard classification problem in a consistent manner: a module for a more strict
FDR level is a subgraph of any module for a more relaxed FDR level. Overall,
the proposed approach is very flexible: it starts with p-values, and thus can be
used in many different contexts, and does not depend on external libraries for
solving NP-hard problems.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Figure] This fragment contains Figure 3 from a scientific preprint, consisting of a network graph visualization accompanied by its caption. The figure is a molecular interaction network (graph) where nodes (vertices) represent genes and edges represent interactions. Vertices are color-coded: red nodes indicate genes up-regulated in the ABC type of diffuse large B-cell lymphoma, while green nodes indicate genes up-regulated in the GCB type. Two nested subgraphs are shaded with blue contours: a darker blue region enclosing vertices belonging to the active module with high confidence (FDR 0.05) and a lighter blue region enclosing vertices very likely part of the module (FDR 0.15). Each vertex is labeled with a gene symbol (e.g., RAC2, SLA, LMO2, NEIL1, MYBL1, HDAC1, BCL6, IRF4, KCNA3, IL16, BCL2, MAPK10, PTEN1, ASB13, MME, LYN, PTPN1, VCL, CD44, etc.) followed by a numeric value (e.g., 0.49, 0.85, 0.87, 0.99, 1) denoting the frequency of that vertex's presence in a sampled subgraph. The caption explains these color and shading conventions and the meaning of the vertex numbers.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## Acknowledgements

The authors thank Artem Vasilyev for fruitful discussions.

## Funding

The work of Javlon Isomurodov and Alexey Sergushichev was supported by the Ministry of Education and Science of the Russian Federation (agreement 2.3300.2017). The work of Nikita Alexeev was financially supported by the Government of the Russian Federation through the ITMO Fellowship and Professorship Program.

## Supplementary Materials

S1

## S1

In this section we prove Lemma 3.

Lemma 3. Let n be the number of vertices in G, m be the number of vertices in the module M, v1, v2, ..., vn be some vertex ranking and pi be the probabilities pi = P(vi ∈ M | W = w). Then the expected value of the AUC ROC is equal to

[Formula] This fragment is part of the supplementary materials section of an academic paper, specifically detailing the proof for Lemma 3. It begins with a mathematical expression that appears to be the result of the lemma, involving a summation and fraction. The text then introduces the proof, starting by defining a 'rotated not-normalized ROC curve' (referencing Figure 4) and explaining its behavior at the i-th step based on whether a variable v_i belongs to a set M.

[Figure] The document fragment contains a paragraph of mathematical text and a corresponding figure. The text begins a proof by introducing a 'rotated not-normalized ROC curve', referencing the subsequent figure (Fig. 4). It specifies the rules for constructing this curve, where each step moves either up or down by a vector involving the term √2/2, depending on whether a value v_i is in a set M. The figure below visualizes this concept on a Cartesian plane. It shows a dashed-line rectangle with vertices labeled A, B, C, and D. A jagged, step-like curve, shaded in gray, originates at point A and terminates at point C. The curve initially rises to form two small peaks labeled h_i and h_{i+1} before descending. The axes are scaled with multiples of √2.

This linear transformation of the ROC curve is a function, so one can find not only the expected value of the area under it, but its pointwise expected value as well. Let its height at the point i\sqrt{2}/2 be h_i. Then the expected value of

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Formula] This fragment is part of a mathematical proof in Section 8.2 ('The relation with pattern Lemma 8.4') of a paper discussing the relation of CEPCF/CEPCP position to XP-position and pattern avoidance. The fragment begins mid-sentence, completing a statement about the term h_{i+1} - h_i being equal to (2p_i - 1)/sqrt(2), then explains how the area under the original ROC curve (up to a factor m(n-m)) decomposes into the area under the rotated ROC curve plus the area of quadrilateral AECD. It further expresses the area of AECD as the area of ABCD (m(n-m)) minus the area of ABF (m^2/2) plus the area of CEF ((n-2m)^2/4). Following this, a long multi-line algebraic simplification is shown, transforming the expression m(n-m) - m^2/2 + (n-2m)^2/4 + sum_{i=1}^{n} ((h_{i-1}+h_i)/2)(1/sqrt(2)) through several intermediate forms into the compact result m(n-m) + m(m+1)/2 - sum_{i=1}^{n} i p_i. The fragment ends with the lead-in phrase 'After normalization we obtain', which connects to the normalized formula on the next page. In the page context, this derivation supports the proof of the theorem stating that the CEPCF position in XP-position is equivalent to pattern avoidance (Lemma 8.4 / Theorem 8.5).

[Formula] This fragment displays a mathematical expression preceded by the text "After normalization we obtain". The formula represents a normalized value, likely a probability or a ratio, derived from the context of a larger proof concerning geometric probability or combinatorics.

S2

## S2

In this section we prove Lemma 4.

Lemma 4. The OCPR problem is NP-hard.

Proof. To prove that OCPR is NP-complete, we will use a modification of the method for proving that the Steiner tree problem in graphs is NP-complete. The referenced method is described in [16].

In decisional form, OCPR is equivalent to:

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

OCPR (decisional). Given a graph G, the list of its vertices v_i, each equipped with the probability p_i, and a real number k, determine if there is a connectivity preserving ranking v_1, v_2, ..., v_n such that sum_{i=1}^{n} i p_i <= k.

First, we need to show that OCPR is in NP. Given an hypothetic positive solution v_1, v_2, ..., v_n, it is trivial to check in polynomial time that this ranking is connectivity preserving and sum_{i=1}^{n} i p_i <= k holds.

The Exact Cover by 3-Sets problem (X3C) is a well-known NP-complete problem mentioned in [5]:

Problem X3C. Given a finite set X with |X| = 3q and a collection C of 3-element subsets of X (C = {C_1, ..., C_n}, C_i subset of X, |C_i| = 3 for 1 <= i <= n), determine if C contains an exact cover for X, that is, a subcollection C' subset of C such that every element of X occurs in exactly one member of C'?

Let us propose a reduction from X3C to OCPR giving a set of rules to build an instance of OCPR starting from a generic instance of X3C. If we prove that this transformation is executable in polynomial time, we will also prove that OCPR is NP-complete.

Given an instance of X3C, defined by the set X = {x_1, ..., x_{3q}} and a collection of 3-element sets C = {C_1, ..., C_n}, we have to build an OCPR instance specifying the graph G = (V, E), the probabilities p_i, and the upper bound on the required sum k.

The vertices of G are defined as:

[Formula] A centered displayed mathematical equation from a complexity-theory proof that reduces the Exact Cover by 3-Sets (X3C) problem to an open packing/OCPP-type graph problem. It defines the vertex set V(G) of the constructed graph G as the disjoint union of three sets: the singleton vertex {v}, the collection of subset-vertices {c_1, ..., c_n} corresponding to the 3-element subsets in C, and the collection of element-vertices {x_1, ..., x_{3q}} corresponding to the elements of the universe X. This equation appears immediately after the sentence beginning 'Let G = (V, E) be the graph we construct...' and sets up the bipartite-style incidence structure used in the NP-completeness reduction.

That is, we add a new node v, a node for each member of C, and a node for each element of X.

The edges of G are defined as:

[Formula] This document fragment is a displayed mathematical equation defining the edge set E(G) of a graph G, appearing within a proof that reduces the X3C (Exact Cover by 3-Sets) problem to a graph-based decision problem. In the surrounding context, the text constructs a bipartite-style graph from an instance of X3C: vertices c_i represent the subsets C_i, a vertex v is adjacent to each c_i, and element vertices x_j are joined to the c_i whose set C_i contains x_j. The equation formalizes this edge set as the union of two parts: (1) the set of edges {vc_1, ..., vc_n} connecting the central vertex v to every subset vertex c_i, and (2) the union over all x_j in C_i of the singleton edge sets {c_i x_j}, encoding membership of elements in subsets. The fragment corresponds to the line beginning 'The edges of G are defined as:' in the full page.

That is, there is an edge from v to each node c_i, and an edge c_i x_j if the element x_j belongs to the set C_i of the X3C instance.
Let \varepsilon = \frac{1}{12q(q+1)}. The probabilities p_i are defined as:

[Formula] The image is a fragment of a mathematical document, specifically a page from a research paper or textbook on computational complexity theory. The document discusses the 'GapCSP' (Gap Constraint Satisfaction Problem) and its relationship to the 'CSP' (Constraint Satisfaction Problem). It introduces concepts like 'promise problems', 'NP-completeness', and 'reductions'. The text defines variables such as 'V', 'C', 'X', and 'E', and describes a '3-uniform hypergraph'. It also mentions 'Håstad's NP-hardness result' and the 'Unique Games Conjecture'. The fragment includes several mathematical equations and definitions, such as the definition of a 'CSP instance' and a 'GapCSP instance'. The page number at the bottom is '38'.

and the upper bound on the required sum is defined as k = 3/2.
The reduction from X3C to OCPR is easy to do in polynomial time.
Proposition 1. There exists a connectivity preserving ranking with ∑(i=1 to n) ip_i ≤ k
if and only if there is an exact cover in the corresponding instance of X3C.
Proof. We split the proof into two parts, one for each implication.

• X3C ⇒ OCPR
Suppose there is an exact cover C' for the X3C problem. Clearly, C' uses exactly q subsets. Without loss of generality suppose they are C₁, ..., C_q (if it is not the case, we just have to relabel them). Then a valid connectivity-preserving ranking looks as follows:

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[Formula] The document fragment contains a series of mathematical expressions defining a sequence of variables and terms. It begins with the variable 'v', followed by a structured list of terms involving 'c' and 'x' with subscripts. The terms are organized in a pattern: 'c_1, x_{t_1}, x_{t_2}, x_{t_3}', 'c_2, x_{t_4}, x_{t_5}, x_{t_6}', continuing with ellipses to indicate a repeating pattern, and concluding with 'c_q, x_{t_{3q-2}}, x_{t_{3q-1}}, x_{t_{3q}}'. The sequence ends with a final line listing 'c_{q+1}, c_{q+2}, \dots, c_n'. The fragment is followed by a sentence that begins to explain the composition of the terms 'C_i'.

[Formula] The fragment is a mathematical equation block embedded in a proof. It begins with a textual clause stating that every set C_i consists of elements x_{t_{3i-2}}, x_{t_{3i-1}}, x_{t_{3i}}, followed by a summation expression. The summation from i=1 to n of i*p_i expands into a series 1 + (3+4+5+7+8+9+...+(4q-1) + 4q + (4q+1)) multiplied by epsilon, which simplifies to 1 + 6q(q+1)epsilon = 3/2 = k. This is part of an argument showing a quantity equals k, consistent with a reduction proof (e.g., from X3C / 3-dimensional matching) where k = 3/2 or similar scaling appears.

• X3C <= OCPR
Suppose there is a connectivity preserving ranking with sum_{i=1}^{n} i p_i <= k. Since k < 2 and p_v = 1, the first vertex in this ranking must be v. Let x_{t_1}, x_{t_2}, ..., x_{t_{3q}} be the order the vertices corresponding to the X3C instance elements appear in this ranking. For every j, vertex v and at least ceil(j/3) vertices corresponding to 3-element sets of the X3C instance must appear before vertex x_{t_j} in the ranking, since every vertex c_i appearing in the ranking opens the way for at most three new vertices x_j to appear afterwards. Hence, the earliest position vertex x_{t_j} might appear at in the ranking is j + 1 + ceil(j/3). But if every x_{t_j} does appear at its earliest possible position, then, like in the former case,

[Formula] A displayed two-line equation block from a mathematical proof, situated in a section that computes the value of k (with k = O(sqrt(n))) by analyzing a sequence of weights. The first line presents the summation Σ_{i=1}^{n} i p_i expanded as 1 plus a parenthesized sequence of consecutive integer terms (3 + 4 + 5 + 7 + 8 + 9 + … + (4q − 1) + 4q + (4q + 1)) multiplied by the error term ε. The second line carries the equals sign forward and evaluates the expression in closed form as 1 + 6q(q + 1)ε, which simplifies to 3/2, identified as k. This fragment concludes the bounding computation that establishes the value of k used earlier in the proof.

If any vertex $x_{t_{j}}$ appears at a later position, its index in the ranking will increase, the sum of $ip_{i}$ will increase and exceed $k$ (since the sum of $ip_{i}$ is already equal to $k$ and $p_{x_{t_{j}}}>0$). Therefore, every vertex $x_{t_{j}}$ must appear at position $j+1+\lceil\frac{j}{3}\rceil$, and the ranking looks like in the former case, too:

[Formula] The image displays a fragment of a mathematical proof, likely related to a reduction from the Exact Cover by 3-Sets (X3C) problem. It shows a sequence of elements, starting with a variable 'v', followed by sets 'C' with associated elements 'x'. The sequence is structured with 'q' sets of three elements each, concluding with remaining elements 'C' to 'Cn'. Below the sequence, text explains that it's easy to prove that specific elements belong to their corresponding sets using induction, which concludes that the set of 'C' is an exact cover for the X3C instance.

This concludes the proof.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## S3

In this section we compare our method and the jackknife resampling method described in [3]. We apply our method and the jackknife resampling method to the diffuse large B-cell lymphoma dataset and the protein-protein interaction graph constructed in [4]. The $p$-values in the DLBCL dataset are the result of a differential expression $t$-test between the two tumor subgroups: germinal center B-cell-like (GCB) DLBCL and activated B-cell-like (ABC) DLBCL. In our method we penalized adding a new vertex to the module using the confidence threshold $\tau=10^{-7}$. For the jackknife method the $p$-values are recalculated for each of 100 data resamples and then for each collection of the $p$-values the active module identification problem is solved with BioNet (with the same threshold $\tau=10^{-7}$). As the result of this procedure, for each vertex the support value (the occurrence frequency of the vertex in the solution) is computed. As one can see (Fig. 5), the results of these two methods are consistent.

[Figure] This fragment shows Figure 5 from a bioRxiv preprint (DOI 10.1101/407460), a scatter plot comparing two computational approaches for inferring active modules in a gene/interactome network: a jackknife method (y-axis) versus an MCMC (Markov Chain Monte Carlo) method (x-axis). The horizontal axis is labeled 'Frequency of gene occurrence in the MCMC solution' and the vertical axis is labeled 'Frequency of gene occurrence in the jackknife solution,' both ranging from 0.00 to 1.00. Each black dot represents a gene vertex, with its position giving how frequently it appears in each solution. The points form a clear positive diagonal trend, with a dense cluster near the origin (genes rarely in either solution) and a tight upper-right cluster near 1.00 on both axes (genes consistently present in both). This visualizes the caption's claim that support values and vertex membership probabilities are highly correlated, supporting the paper's argument that the simpler jackknife sampling yields results comparable to the more involved MCMC method. The fragment also includes the top page header noting the preprint status, copyright holder, and CC-BY 4.0 license.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

## References

[1] A. Alexeyenko, W. Lee, M. Pernemalm, J. Guegan, P. Dessen, V. Lazar, J. Lehtio, and Y. Pawitan. Network enrichment analysis: extension of gene-set enrichment analysis to gene networks. BMC Bioinformatics, 13:226, Sep 2012.
[2] D. Beisser, S. Brunkhorst, T. Danekkar, G. W. Klau, M. T. Dittrich, and T. Muller. Robustness and accuracy of functional modules in integrated network analysis. Bioinformatics, 28(14):1887–1894, Jul 2012.
[3] D. Beisser, G. W. Klau, T. Danekkar, T. Muller, and M. T. Dittrich. BioNet: an R-Package for the functional analysis of biological networks. Bioinformatics, 26(8):1129–1130, Apr 2010.
[4] Marcus T Dittrich, Gunnar W Klau, Andreas Rosenwald, Thomas Danekkar, and Tobias Müller. Identifying functional modules in protein-protein interaction networks: an integrated exact approach. Bioinformatics (Oxford, England), 24(13):i223–31, 2008.
[5] Michael R. Garey and David S. Johnson. Computers and Intractability: A Guide to the Theory of NP-Completeness. W.H. Freeman and Company, New York, 1979.
[6] W Keith Hastings. Monte Carlo sampling methods using Markov chains and their applications. Biometrika, 57(1):97–109, 1970.
[7] T. Ideker and N. J. Krogan. Differential network biology. Mol. Syst. Biol., 8:565, Jan 2012.
[8] Trey Ideker, Owen Ozier, Benno Schwikowski, and Andrew F Siegel. Discovering regulatory and signalling circuits in molecular interaction networks. Bioinformatics (Oxford, England), 18 Suppl 1:S233–S240, 2002.
[9] Javlon E Isomurodov, Alexander A Loboda, and Alexey A Sergushichev. Ranking vertices for active module recovery problem. In International Conference on Algorithms for Computational Biology, pp. 75–84. Springer, 2017.
[10] A. K. Jha, S. C. Huang, A. Sergushichev, V. Lampropoulou, Y. Ivanova, E. Loginicheva, K. Chmielewski, K. M. Stewart, J. Ashall, B. Everts, E. J. Pearce, E. M. Driggers, and M. N. Artyomov. Network integration of parallel metabolic and transcriptional data reveals metabolic modules that regulate macrophage polarization. Immunity, 42(3):419–430, 2015.
[11] A. Karnovsky, T. Weymouth, T. Hull, V. G. Tarcea, G. Scardoni, C. Laudanna, M. A. Sartor, K. A. Stringer, H. V. Jagadish, C. Burant, B. Athey, and G. S. Omenn. Metascape 2 bioinformatics tool for the analysis and visualization of metabolomics and gene expression data. Bioinformatics, 28(3):373–380, Feb 2012.
[12] M.D. Leiserson and others. Pan-cancer network analysis identifies combinations of rare somatic mutations across pathways and protein complexes. Nat. Genet., 47(2):106–114, Feb 2015.

bioRxiv preprint doi: https://doi.org/10.1101/407460; this version posted September 4, 2018. The copyright holder for this preprint (which was not certified by peer review) is the author/funder, who has granted bioRxiv a license to display the preprint in perpetuity. It is made available under a CC-BY 4.0 International license.

[13] K. Mitra, A. R. Carvunis, S. K. Ramesh, and T. Ideker. Integrative approaches for finding modular structure in biological networks. Nat. Rev. Genet., 14(10):719–732, Oct 2013.
[14] S. Pounds and S. W. Morris. Estimating the occurrence of false positives and false negatives in microarray studies by approximating and partitioning the empirical distribution of p-values. Bioinformatics, 19(10):1236–1242, Jul 2003.
[15] E. J. Rossin and others. Proteins encoded in genomic regions associated with immune-mediated disease physically interact and suggest underlying biology. PLoS Genet., 7(1):e1001273, Jan 2011.
[16] Alessandro Santuari. Steiner tree np-completeness proof. Technical report, University of Trento, 2003.