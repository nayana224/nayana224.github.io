---
layout: note
title: "딥러닝 핵심 이론 총정리 — DNN·CNN·RNN·VAE·GAN·NLP·GNN·성능 지표"
date: 2026-09-26
library_type: concept
blog_category: "Research"
deck: deep-learning
category: Concepts & Theory
category_ko: 개념 & 이론
category_en: Concepts & Theory
topic: Deep Learning
topic_ko: Deep Learning
topic_en: Deep Learning
summary: "고려대학교 오승상 교수님 딥러닝 강의 필기(1~37강)와 원본 교재(OhDeepLearning.pdf, 279슬라이드) 전 범위를 DNN·최적화·CNN·RNN/LSTM·Attention·AE/VAE·GAN·NLP/BERT·GNN·성능 평가 지표까지 9개 파트, 23개 도표, 7개 애니메이션, 8개 PyTorch 코드로 한 편에 완결 정리합니다."
source_language: ko
---

<div class="note-callout note-callout-primary">
  <strong>글의 범위와 출처 (교재 279슬라이드 전 범위 통합본)</strong>
  <p>고려대학교 수학과·데이터과학과 오승상 교수님의 <b>딥러닝 강의(OhDeepLearning.pdf, p.1~279)</b> 전체와 직접 작성한 1~37강 삼성노트 필기(68쪽)를 한 편으로 정제·통합했습니다. 아래 목차에서 원하는 파트나 소주제를 클릭하면 해당 위치로 바로 이동합니다.</p>
</div>

<nav class="study-toc" id="toc" aria-label="목차">
  <div class="study-toc-head">
    <span class="study-toc-eyebrow">TABLE OF CONTENTS · PART 1 – PART 9</span>
    <span class="study-toc-hint">항목을 클릭하면 해당 섹션으로 바로 이동합니다</span>
  </div>
  <div class="study-toc-grid">
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-1"><span>Part 1</span>딥러닝 기초와 신경망의 학습 원리</a>
      <ul class="study-toc-list">
        <li><a href="#sec-1-1">1.1 AI · ML · DL과 학습의 세 갈래</a></li>
        <li><a href="#sec-1-2">1.2 Perceptron, XOR 문제, MLP → DNN</a></li>
        <li><a href="#sec-1-3">1.3 순전파(Forward Pass)와 행렬 표기</a></li>
        <li><a href="#sec-1-4">1.4 손실 함수와 경사하강법(GD/SGD/Mini-batch)</a></li>
        <li><a href="#sec-1-5">1.5 역전파(Backprop)와 기울기 소실</a></li>
        <li><a href="#sec-1-6">1.6 회귀 vs 이진 분류 vs 다중 분류</a></li>
        <li><a href="#sec-1-7">1.7 보편 근사 정리와 Deep의 힘</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-2"><span>Part 2</span>학습 최적화와 일반화 기법</a>
      <ul class="study-toc-list">
        <li><a href="#sec-2-1">2.1 활성화 함수 7종 총정리</a></li>
        <li><a href="#sec-2-2">2.2 Learning Rate와 Optimizer (SGD~Adam)</a></li>
        <li><a href="#sec-2-3">2.3 Bias–Variance, Dropout, L1/L2, 전처리</a></li>
        <li><a href="#sec-2-4">2.4 Batch Normalization (BN)</a></li>
        <li><a href="#sec-2-5">2.5 가중치 초기화 (LeCun · Xavier · He)</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-3"><span>Part 3</span>컴퓨터 비전의 핵심, CNN과 아키텍처</a>
      <ul class="study-toc-list">
        <li><a href="#sec-3-1">3.1 왜 이미지에 MLP 대신 CNN을 쓰는가?</a></li>
        <li><a href="#sec-3-2">3.2 Convolution, Kernel vs Filter, Max Pooling</a></li>
        <li><a href="#sec-3-3">3.3 VGG → GoogLeNet → ResNet → SENet</a></li>
        <li><a href="#sec-3-4">3.4 Dilated·Depthwise Conv, Conv Dropout, U-Net</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-4"><span>Part 4</span>시퀀스 모델링: RNN · LSTM · Attention</a>
      <ul class="study-toc-list">
        <li><a href="#sec-4-1">4.1 FFNN · TDNN의 한계와 RNN</a></li>
        <li><a href="#sec-4-2">4.2 BPTT, Truncated BPTT, Stateful vs Stateless</a></li>
        <li><a href="#sec-4-3">4.3 LSTM · GRU와 LSTM Dropout 6종</a></li>
        <li><a href="#sec-4-4">4.4 Visual Attention과 Attention LSTM → Transformer</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-5"><span>Part 5</span>표현 학습과 생성 모델: AE &amp; VAE</a>
      <ul class="study-toc-list">
        <li><a href="#sec-5-1">5.1 Auto-Encoder와 차원 축소 (PCA vs AE)</a></li>
        <li><a href="#sec-5-2">5.2 VAE, KL Divergence, Reparameterization Trick</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-6"><span>Part 6</span>Generative Adversarial Network (GAN)</a>
      <ul class="study-toc-list">
        <li><a href="#sec-6-1">6.1 생성자(G) vs 판별자(D) Minimax 게임</a></li>
        <li><a href="#sec-6-2">6.2 GAN 학습의 3대 난제 (Mode Collapse 등)</a></li>
        <li><a href="#sec-6-3">6.3 DCGAN · CycleGAN · WGAN · InfoGAN</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-7"><span>Part 7</span>자연어 처리: Word2Vec · Transformer · BERT</a>
      <ul class="study-toc-list">
        <li><a href="#sec-7-1">7.1 통계 언어모델(n-gram)에서 Word Embedding으로</a></li>
        <li><a href="#sec-7-2">7.2 Word2Vec (CBOW · Skip-gram · Negative Sampling)</a></li>
        <li><a href="#sec-7-3">7.3 Text CNN · Transformer · BERT (MLM · NSP)</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-8"><span>Part 8</span>Graph Neural Network (GNN)</a>
      <ul class="study-toc-list">
        <li><a href="#sec-8-1">8.1 그래프 데이터와 Node Embedding (DeepWalk)</a></li>
        <li><a href="#sec-8-2">8.2 GCN (Graph Convolutional Network)</a></li>
        <li><a href="#sec-8-3">8.3 GraphSAGE · Gated GNN · GAT</a></li>
      </ul>
    </div>
    <div class="study-toc-card">
      <a class="study-toc-part" href="#part-9"><span>Part 9</span>모델 성능 평가 지표 (Performance Measures)</a>
      <ul class="study-toc-list">
        <li><a href="#sec-9-1">9.1 Confusion Matrix와 Accuracy의 함정</a></li>
        <li><a href="#sec-9-2">9.2 Precision · Recall · F1 · ROC/AUC · PR Tradeoff</a></li>
      </ul>
    </div>
  </div>
</nav>

---

## Part 1. 딥러닝 기초와 신경망의 학습 원리
{: #part-1 }

### 1.1 AI · ML · DL과 학습의 세 갈래
{: #sec-1-1 }

- **AI (Artificial Intelligence)**: 사람 수준의 지능적 작업을 수행하는 기계를 만드는 분야(1956년 다트머스 회의에서 출발).
- **ML (Machine Learning)**: 규칙을 사람이 직접 코딩하지 않고, 데이터와 알고리즘을 통해 기계가 패턴을 학습하게 하는 접근.
- **DL (Deep Learning)**: 깊은 인공신경망(Deep Neural Network)을 이용해 원시 데이터에서 저수준 → 고수준 특징(feature)을 계층적으로 자동 추출하는 ML 기법.

| 학습 유형 | 데이터 형태 | 핵심 목표 | 대표 과제 |
| :--- | :--- | :--- | :--- |
| **지도학습 (Supervised)** | 입력 $$x$$ + 정답(label) $$y$$ | 입력과 정답 사이의 함수 $$f$$ 학습 | 회귀(Regression), 분류(Classification) |
| **비지도학습 (Unsupervised)** | label 없는 입력 $$x$$ | 데이터의 숨은 구조·패턴 파악 | 군집화(Clustering), 차원 축소(AE) |
| **강화학습 (Reinforcement)** | 환경과의 상호작용 | 상태(state)별 행동(action)으로 누적 보상(reward)을 극대화하는 정책(policy) 학습 | 게임, 로봇 제어 |

---

### 1.2 Perceptron, XOR 문제, 그리고 MLP → DNN
{: #sec-1-2 }

**Perceptron**(Frank Rosenblatt, 1957)은 입력 벡터 $$x = (x_1, \dots, x_K)^T$$에 가중치 $$w$$를 곱해 더한 뒤(선형 결합), 비선형 활성화 함수 $$\sigma$$를 통과시켜 출력 $$\hat{y}$$를 만드는 가장 작은 뉴런 단위입니다.

$$\hat{y} = \sigma(z) = \sigma\!\left(\sum_{i=1}^{K} w_i x_i + b\right) = \sigma(w^T x + b)$$

- **XOR 문제 (1차 AI 겨울)**: 단일 Perceptron은 공간을 **직선 하나**로만 나눌 수 있어 XOR처럼 선형 분리가 불가능한 데이터를 풀지 못했습니다(Minsky & Papert, 1969).
- **MLP (Multilayer Perceptron)**: 입력층과 출력층 사이에 여러 은닉층(hidden layer)을 두고 각 노드에 **비선형 활성화 함수**를 적용하면 비선형 경계를 만들어 XOR 문제를 해결할 수 있습니다.
- **DNN (Deep Neural Network)**: 은닉층을 깊게 쌓은 신경망입니다. 앞쪽 층의 단순한 특징(선·모서리)을 뒤쪽 층에서 조합해 복잡한 개념을 표현할 수 있어, 같은 파라미터 수라도 넓고 얕은 망(Shallow)보다 **깊은 망(Deep)**이 훨씬 강력합니다.

---

### 1.3 순전파(Forward Pass)와 행렬 표기 규칙
{: #sec-1-3 }

층이 $$L$$개인 DNN에서 $$l$$번째 층의 출력 벡터 $$a^{(l)}$$는 이전 층 출력에 가중치 행렬 $$W^{(l)}$$을 곱하고 편향 $$b^{(l)}$$을 더한 뒤 비선형 활성화 함수 $$\sigma$$를 거쳐 계산됩니다.

$$z^{(l)} = W^{(l)} a^{(l-1)} + b^{(l)}, \qquad a^{(l)} = \sigma\!\left(z^{(l)}\right)$$

$$\hat{y} = f(x) = \sigma\!\left(W^{(L)} \cdots \sigma\!\left(W^{(2)} \sigma\!\left(W^{(1)} x + b^{(1)}\right) + b^{(2)}\right) \cdots + b^{(L)}\right)$$

> **가중치 첨자 규칙 $$w_{jk}^{(l)}$$**: 위첨자 $$(l)$$은 몇 번째 층인지, 아래첨자 $$j$$는 **도착 노드(destination)**, $$k$$는 **출발 노드(source)** 인덱스입니다. 덕분에 $$z^{(l)} = W^{(l)} a^{(l-1)} + b^{(l)}$$ 행렬 곱이 깔끔하게 맞아떨어집니다. (예: 입력 3개 → 1번째 은닉층 노드 2개라면 $$W^{(1)} \in \mathbb{R}^{2 \times 3}$$)

다중 분류의 출력층에서는 보통 **Softmax**를 사용해 각 클래스의 원시 점수(logit) $$z_i$$를 총합이 1인 확률 분포로 바꿉니다.

$$\hat{y}_i = \operatorname{softmax}(z)_i = \frac{e^{z_i}}{\sum_j e^{z_j}}$$

일반 Sigmoid는 각 노드가 독립적으로 0~1 값을 내므로 여러 클래스가 동시에 높은 값을 가질 수 있지만, Softmax는 상대적인 크기를 경쟁시켜 **“어느 클래스일 확률이 가장 높은가”**를 확률 분포로 표현합니다.

---

### 1.4 손실 함수(Cost)와 경사하강법(Gradient Descent)
{: #sec-1-4 }

신경망의 모든 학습 가능한 파라미터를 $$\theta = \{W^1, b^1, \dots, W^L, b^L\}$$이라 할 때, 전체 데이터 $$N$$개에 대한 오차 합을 **Total Cost** $$C(\theta) = \sum_{n=1}^{N} L^n(\theta)$$로 정의하고 이를 최소화하는 최적 파라미터 $$\theta^*$$를 찾습니다.

- **Derivative vs Gradient**: Derivative는 변수 **하나**에 대한 순간 변화율(스칼라)이고, Gradient $$\nabla_\theta C(\theta)$$는 모든 파라미터 각각에 대한 편미분을 모아 놓은 **벡터**로, 함수값이 가장 가파르게 증가하는 방향을 가리킵니다.
- 따라서 음의 기울기 방향 $$- \nabla_\theta C(\theta^t)$$에 학습률(learning rate) $$\eta$$를 곱해 반복 이동합니다.

$$\theta^{t+1} = \theta^t - \eta \nabla_\theta C(\theta^t)$$

#### 경사하강법 3가지 변형 비교

| 방식 | 1회 업데이트에 쓰는 데이터 | 장점 | 단점 |
| :--- | :--- | :--- | :--- |
| **Batch GD** | 전체 훈련 데이터 $$N$$개 | 기울기가 정확하고 안정적 수렴 | 메모리 소모 크고 1 step이 매우 느림 |
| **SGD (Stochastic GD)** | 무작위 샘플 1개 | 업데이트가 매우 빠름, 온라인 학습 가능 | 샘플 1개 노이즈에 가중치가 심하게 진동 |
| **Mini-batch GD** | 무작위 묶음(batch size $$m$$개) | 빠른 GPU 병렬 연산 + 노이즈 완화(실무 표준) | Batch size가 추가 하이퍼파라미터 |

- **용어 정리**: `Batch size`(1회 기울기 계산에 쓰는 샘플 수), `Iteration`(파라미터 1회 업데이트), `Epoch`(전체 훈련 데이터를 1바퀴 모두 사용한 단위). 예: 데이터 10,000개, batch size 100 → 1 epoch = 100 iterations.

---

### 1.5 역전파(Backpropagation)와 기울기 소실(Vanishing Gradient)
{: #sec-1-5 }

수백만 개의 파라미터에 대한 편미분 $$\frac{\partial C}{\partial w}$$를 효율적으로 구하는 알고리즘이 **역전파(Backpropagation)**이며, 수학적 핵심은 **연쇄 법칙(Chain Rule)**입니다.

![단일 층 역전파 계산 그래프와 Chain Rule 유도](/images/blog/oh-dl-backprop.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.29)*

단일 층(Sigmoid + MSE $$C = \frac{1}{2}\sum_n (\hat{y}^n - y^n)^2$$)에서 가중치 $$w_i$$의 기울기는 결국 입력·출력·정답의 **단순한 사칙연산**으로 정리됩니다.

$$\frac{\partial C}{\partial w_i} = \sum_{n=1}^{N} \frac{\partial z^n}{\partial w_i} \frac{d\hat{y}^n}{dz^n} \frac{\partial C}{\partial \hat{y}^n} = \sum_{n=1}^{N} x_i^n \, \hat{y}^n (1 - \hat{y}^n)(\hat{y}^n - y^n)$$

다층 신경망($$w_{ij} \to z_j \to \hat{y}_j \to z_k \to \hat{y}_k \to C$$)으로 확장하면 뒷층에서 넘어온 오차 신호를 받아 각 층의 국소 미분을 연쇄적으로 곱합니다.

$$\frac{\partial C}{\partial w_{ij}} = \sum_n x_i^n \, \frac{d\hat{y}_j^n}{dz_j^n} \sum_k w_{jk} \frac{d\hat{y}_k^n}{dz_k^n} \frac{\partial C}{\partial \hat{y}_k^n}$$

#### 왜 Sigmoid 깊은 망에서 기울기 소실이 발생하는가?

- Sigmoid의 출력은 $$0 < \sigma(z) < 1$$이므로 도함수 $$\sigma'(z) = \sigma(z)(1-\sigma(z))$$는 아무리 커도 최댓값이 **$$0.25$$**($$\sigma(z)=0.5$$일 때)를 넘지 못합니다.
- 예컨대 층마다 $$\sigma'(z) \approx 0.2$$라면 5층만 거슬러 올라가도 $$0.2^5 = 0.00032$$, 10층이면 $$0.2^{10} \approx 10^{-7}$$로 기울기가 사라집니다.
- **치명적인 이유**: 앞쪽 층이 먼저 엣지·모양 같은 기초 특징을 잘 뽑아야 뒤쪽 층이 의미 있는 조합을 학습할 수 있는데, 정작 앞쪽 층일수록 역전파 경로가 길어 기울기가 0에 가까워져 거의 랜덤 상태로 멈춰 버립니다(2차 AI 겨울).

![깊은 신경망에서 순전파와 달리 역전파 신호가 입력층으로 갈수록 희미해지는 기울기 소실 현상](/images/blog/oh-dl-vanishing-grad.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.33)*

- **2가지 돌파구**: ① 양수 영역 미분값이 항상 **1**인 **ReLU** 활성화 함수(Hinton, 2010), ② 곱셈 사슬에 **덧셈 지름길($$+1$$)**을 열어주는 **ResNet Skip Connection**(2015).

---

### 1.6 회귀 vs 이진 분류 vs 다중 분류
{: #sec-1-6 }

| 문제 유형 | 출력층 활성화 | 손실 함수 (Loss) | 핵심 수식 |
| :--- | :--- | :--- | :--- |
| **선형 회귀 (Linear Regression)** | 없음 (항등) | MSE | $$C = \frac{1}{2N}\sum_{n=1}^N (W^T x^n - y^n)^2$$ |
| **이진 분류 (Logistic Regression)** | Sigmoid $$\sigma(z)$$ | Binary Cross-Entropy (BCE) | $$CE = -\frac{1}{N}\sum_{n=1}^N \bigl[y^n \log \hat{y}^n + (1-y^n)\log(1-\hat{y}^n)\bigr]$$ |
| **다중 분류 (Softmax Classification)** | Softmax | Categorical Cross-Entropy (CCE) | $$CCE = -\frac{1}{N}\sum_{n=1}^N \sum_{j=1}^K y_j^n \log \hat{y}_j^n$$ |

> **Q. 이진 분류도 확률인데 왜 Softmax 대신 Sigmoid를 쓰나?**
> 클래스가 2개($$\{0, 1\}$$)일 때는 양성 확률 $$p = \sigma(z)$$ 하나만 알면 음성 확률은 자동으로 $$1-p$$이므로 Sigmoid 하나로 충분합니다. 클래스가 3개 이상일 때만 Softmax와 One-hot label을 사용합니다.

---

### 1.7 보편 근사 정리(Universal Approximation Theorem)와 Deep의 힘
{: #sec-1-7 }

**Cybenko–Hornik–Funahashi 정리**에 따르면, **단 하나의 은닉층**과 비선형 활성화 함수만 있어도 은닉 노드 수가 충분히 많다면 $$[0, 1]^n$$ 위의 임의의 연속 함수 $$F(x)$$를 원하는 정밀도로 근사할 수 있습니다.

$$F(x) = \sum_k c_k \, \sigma\!\left(\sum_{i=1}^n w_{ik} x_i + b_k\right)$$

- **직관적 이해**: Sigmoid에서 가중치 $$w$$를 매우 크게 키우면(예: $$\sigma(100(x - 0.4))$$) 특정 위치 $$s = -b/w$$에서 뚝 끊기는 **계단 함수(step function)**가 되고, 계단 함수 두 개를 빼면 원하는 구간·높이의 **사각 기둥(bump function)**을 만들 수 있습니다. 이런 기둥을 촘촘히 합치면 어떤 연속 곡선도 근사할 수 있습니다.

{% include anim_video.html src="/assets/animations/dl-uat-bump.mp4" title="보편 근사 정리: Sigmoid → Step → Bump 기둥으로 연속 곡선 근사하기" caption="가중치 w를 키워 Sigmoid를 계단(Step)으로 만들고, 두 계단의 차로 기둥(Bump)을 만든 뒤 기둥 개수를 늘려 임의의 목표 곡선 f(x)에 정밀하게 근사하는 과정입니다." %}

- **그럼 왜 Shallow 대신 Deep을 쓰나?**: 이론상 1층으로 가능해도 현실에서는 기하급수적으로 많은 노드가 필요합니다. 같은 **75개 가중치**를 쓰더라도 `4→15→1`(Shallow)은 경로 15개·비선형성 2회인 반면, `4→5→5→5→1`(Deep)은 경로 **125개·비선형성 4회**로 표현력이 압도적으로 높습니다.
- **Hinton의 핵심 결론**: 깊은 망을 실제로 학습시키려면 ① 무작정 랜덤 초기화하지 말고 적절한 **가중치 초기화**(Xavier/He)를 쓰고, ② Sigmoid 대신 **ReLU** 계열 비선형 함수를 써야 합니다.

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 2. 학습 최적화와 일반화 기법
{: #part-2 }

### 2.1 활성화 함수(Activation Functions) 총정리
{: #sec-2-1 }

| 활성화 함수 | 출력 범위 | 핵심 성질 및 수식 | 주로 쓰는 이유 / 주의점 |
| :--- | :--- | :--- | :--- |
| **Sigmoid** | $$(0, 1)$$ | $$\sigma(z)=\frac{1}{1+e^{-z}}$$, $$\sigma'=\sigma(1-\sigma)$$ | 이진 분류 출력·LSTM Gate / 깊은 은닉층에서는 기울기 소실 |
| **tanh** | $$(-1, 1)$$ | $$2\sigma(2z)-1$$, 0 중심 대칭 | 음수·양수 부호 표현이 필요한 RNN/LSTM state·candidate |
| **ReLU** | $$[0, \infty)$$ | $$\max(0, z)$$, 양수 기울기 $$=1$$ | 은닉층 표준 / 음수 영역이 0으로 굳는 **Dying ReLU**(일종의 thinner network 효과) |
| **Leaky ReLU** | $$(-\infty, \infty)$$ | 음수에도 작은 기울기(예: $$0.01z$$) 유지 | Dying ReLU 완화 |
| **GELU** | $$(-\infty, \infty)$$ | 입력 크기에 따라 부드럽게 통과 | Transformer 계열 표준 활성화 |
| **Maxout** | $$(-\infty, \infty)$$ | $$\max_{j=1..k}(w_{ij}^T x + b_{ij})$$ | ReLU의 일반화, 파라미터가 $$k$$배 증가 |
| **Softmax** | 각 $$(0,1)$$, 합 $$=1$$ | $$e^{z_i} / \sum_j e^{z_j}$$ | 다중 분류 출력, Attention weight 계산 |

---

### 2.2 Learning Rate와 Gradient Descent Optimizer 진화
{: #sec-2-2 }

학습률 $$\eta$$가 너무 작으면 수렴이 한없이 느리고, 너무 크면 최솟값을 뛰어넘어 발산합니다. 단순 SGD는 좁고 긴 골짜기(ravine)에서 경사면 사이를 좌우로 진동하며 느리게 내려가므로, 이를 해결하기 위해 Optimizer가 발전했습니다.

| Optimizer | 핵심 아이디어 | 업데이트 규칙 | 장단점 |
| :--- | :--- | :--- | :--- |
| **Momentum** | 이전 이동 방향(관성 $$v^t$$)을 $$\gamma \approx 0.9$$만큼 유지 | $$v^{t+1} = \gamma v^t - \eta \nabla C$$<br>$$\theta^{t+1} = \theta^t + v^{t+1}$$ | 진동 억제 + 중요 방향 가속, 작은 local minimum 탈출 |
| **NAG** | 관성으로 **한 발 미리 가 본 위치**($$\theta^t + \gamma v^t$$)에서 기울기 계산 | $$v^{t+1} = \gamma v^t - \eta \nabla C(\theta^t + \gamma v^t)$$ | Momentum의 오버슈팅(지나침)을 미리 제동 |
| **AdaGrad** | 파라미터별 과거 기울기 제곱합 $$G^t$$로 학습률 자동 조절 | $$\theta^{t+1} = \theta^t - \frac{\eta}{\sqrt{G^t + \epsilon}}\nabla C$$ | 희소(sparse) 피처에 강함 / $$G^t$$가 계속 누적돼 후반 학습 정체 |
| **RMSProp / AdaDelta** | 누적 합 대신 최근 기울기 제곱의 **지수 이동 평균** 사용 | $$G^t = \gamma G^{t-1} + (1-\gamma)(\nabla C)^2$$ | AdaGrad의 학습률 0 수렴 해결 (AdaDelta는 $$\eta$$ 설정까지 제거) |
| **Adam** | **Momentum(1차 모멘트) + RMSProp(2차 모멘트) + 초기 편향 보정** | $$\hat{m} = \frac{m^{t+1}}{1-\beta_1^{t+1}}, \; \hat{G} = \frac{G^{t+1}}{1-\beta_2^{t+1}}$$<br>$$\theta^{t+1} = \theta^t - \eta \frac{\hat{m}}{\sqrt{\hat{G} + \epsilon}}$$ | 대부분 딥러닝 과제의 기본 선택($$\beta_1=0.9, \beta_2=0.999, \epsilon=10^{-8}$$) |

{% include anim_video.html src="/assets/animations/dl-optimizer-ravine.mp4" title="Optimizer 3종 비교: 좁은 손실 골짜기(Ravine)에서의 수렴 경로" caption="세로 방향 경사가 가파른 타원형 손실 지형에서 SGD는 벽면 사이를 심하게 진동하지만, Momentum은 진동을 상쇄하고, Adam은 축별 보폭까지 조절해 최솟값에 가장 빠르게 도달합니다." %}

---

### 2.3 데이터 분할, Bias–Variance Tradeoff, 그리고 과적합 방지
{: #sec-2-3 }

- **데이터 분할**: 무작위 셔플 후 **Training set**(가중치 학습), **Validation set**(학습률·층 수·구조 등 하이퍼파라미터 선택), **Test set**(최종 일반화 성능 평가)으로 나눕니다. 데이터가 적으면 **$$k$$-fold Cross-Validation**으로 $$k$$개 분할을 번갈아 검증에 활용합니다.
- **Bias vs Variance**:
  - **High Bias (Underfitting)**: 모델이 너무 단순해 평균 예측 자체가 정답과 멀어짐.
  - **High Variance (Overfitting)**: 모델이 너무 복잡해 훈련 데이터의 **노이즈**까지 외워버려 데이터가 조금만 바뀌어도 예측이 요동침.

#### 1) Dropout (Hinton, 2012)
- 훈련 시 매 미니배치마다 각 은닉 노드를 확률 $$p$$로 무작위 제거해 노드끼리 지나치게 의존하는 **공동 적응(Co-adaptation)**을 막습니다.
- 노드가 $$N$$개면 이론상 $$2^N$$개의 부분 네트워크를 하나의 가중치로 공유 학습하는 **암묵적 앙상블** 효과가 생깁니다.
- **테스트 시**: Dropout을 끄고 모든 노드를 쓰되, 훈련 시와 기댓값 스케일을 맞추기 위해 가중치에 유지 확률 $$(1 - p)$$를 곱합니다(현대 프레임워크는 훈련 시 $$1/(1-p)$$로 미리 나누는 Inverted Dropout을 사용).
- **Gaussian Dropout** *(교재 p.64)*: 노드를 0/1(Bernoulli)로 끄는 대신, 훈련 시 각 노드에 연속 노이즈 $$m_i \sim \mathcal{N}\!\left(1, \frac{p}{1-p}\right)$$를 곱합니다. 기댓값이 1이라 테스트 시 별도 가중치 스케일링이 필요 없습니다.
- **Monte Carlo (MC) Dropout** *(교재 p.65)*: 테스트 시에도 일부러 Dropout을 켠 채 같은 입력을 여러 번 통과시켜 예측 분포(평균과 **분산**)를 얻습니다. 모델의 **예측 불확실성(Uncertainty)**을 베이지안 근사로 추정할 때 쓰입니다.

#### 2) L1 vs L2 Regularization (가중치 벌점)
가중치가 커질수록 입력의 작은 변화에도 출력이 민감하게 흔들리므로, 손실 함수에 가중치 크기 벌점($$\lambda$$)을 더합니다.

- **L1 Regularization (Lasso)**: $$C_{L1} = C + \frac{\lambda}{N}\sum_i \lvert w_i \rvert$$ → 불필요한 작은 가중치를 **정확히 0**으로 만들어 희소성(feature selection)을 유도.
- **L2 Regularization (Ridge / Weight Decay)**: $$C_{L2} = C + \frac{\lambda}{2N}\sum_i w_i^2$$ → 업데이트 식이 $$w_i(t+1) = \left(1 - \frac{\eta\lambda}{N}\right)w_i(t) - \eta\frac{\partial C}{\partial w_i}$$가 되어 매 스텝 가중치를 일정 비율로 부드럽게 감쇠.

#### 3) 입력 전처리: Normalization vs Standardization
나이(20~60)와 연봉(수천만 원)처럼 피처 스케일이 다르면 손실 등고선이 납작한 타원이 되어 경사하강법이 심하게 지그재그로 움직입니다.
- **Normalization (Min-Max)**: $$x' = \frac{x - \min(x)}{\max(x) - \min(x)} \in [0, 1]$$
- **Standardization (Z-score)**: $$x' = \frac{x - \mu}{\sigma}$$ (평균 0, 표준편차 1) → 분포 형태를 유지하며 **이상치(outlier)에 더 강인**합니다.

![Normalization으로 손실 등고선이 원형에 가까워지는 효과와 Standardization z-score 분포 변환](/images/blog/oh-dl-norm-std.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.67)*

---

### 2.4 Batch Normalization (BN)
{: #sec-2-4 }

앞쪽 층의 가중치가 업데이트되면 뒤쪽 층으로 들어오는 입력 분포가 매 스텝 흔들립니다(**Internal Covariate Shift**). 특히 Sigmoid 같은 포화(saturating) 활성화 함수는 입력 스케일이 커지면 곧장 평평한 포화 구간에 빠져 기울기가 죽어버립니다.

![Batch Normalization 변환 알고리즘과 노드 적용 위치](/images/blog/oh-dl-bn.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.69)*

BN은 미니배치 단위로 활성화 값을 정규화한 뒤, 각 노드마다 학습 가능한 **scale $$\gamma$$와 shift $$\beta$$**를 적용해 네트워크가 작업에 가장 유리한 분포를 스스로 복원하게 합니다.

1. 미니배치 통계량: $$\mu_B = \frac{1}{m}\sum_{i=1}^m x_i, \quad \sigma_B^2 = \frac{1}{m}\sum_{i=1}^m (x_i - \mu_B)^2$$
2. 정규화: $$\hat{x}_i = \frac{x_i - \mu_B}{\sqrt{\sigma_B^2 + \epsilon}}$$
3. Scale & Shift: $$y_i = \gamma \hat{x}_i + \beta$$ (초기값 보통 $$\gamma=1, \beta=0$$)

- **학습 vs 추론의 핵심 차이**: 추론 시에는 샘플 1개가 들어올 수도 있으므로 현재 배치 통계량을 쓰지 않고, 훈련 중 **지수 이동 평균(EMA, 보통 $$\delta = 0.99$$)**으로 누적해 둔 `running mean`과 `running variance`를 고정 사용해 단순한 1차 선형(Affine) 변환으로 계산합니다.
- 즉, BN은 노드당 **학습 파라미터 2개($$\gamma, \beta$$)**와 **비학습 통계량 2개($$E[x], \operatorname{Var}[x]$$)**를 가집니다. 큰 학습률을 쓸 수 있게 해주고, 초기화 민감도를 낮추며 자체적인 정규화 효과도 제공합니다.

```python
import torch
import torch.nn as nn

class SimpleBatchNorm1d(nn.Module):
    def __init__(self, dim, momentum=0.01, eps=1e-5):
        super().__init__()
        self.gamma = nn.Parameter(torch.ones(dim))      # 학습 파라미터: scale
        self.beta = nn.Parameter(torch.zeros(dim))      # 학습 파라미터: shift
        self.register_buffer("run_mean", torch.zeros(dim))
        self.register_buffer("run_var", torch.ones(dim))
        self.momentum, self.eps = momentum, eps

    def forward(self, x):
        if self.training:
            mean = x.mean(dim=0)
            var = x.var(dim=0, unbiased=False)
            self.run_mean = (1 - self.momentum) * self.run_mean + self.momentum * mean
            self.run_var = (1 - self.momentum) * self.run_var + self.momentum * var
        else:
            mean, var = self.run_mean, self.run_var     # 추론 시 고정 통계량 사용
        x_hat = (x - mean) / torch.sqrt(var + self.eps)
        return self.gamma * x_hat + self.beta
```

---

### 2.5 가중치 초기화 (Weight Initialization)
{: #sec-2-5 }

- **Zero / Same 초기화 금지**: 모든 노드가 똑같은 출력과 기울기를 갖게 되어(대칭성) 층을 아무리 넓혀도 노드 1개짜리와 다를 바 없이 학습이 실패합니다.
- **핵심 아이디어**: 한 노드로 들어오는 입력 연결 수 $$n_{\text{in}}$$이 많을수록 각 가중치의 분산을 줄여, 층을 거쳐도 활성화 값의 분산이 폭발하거나 0으로 죽지 않게 맞춥니다.

| 초기화 방식 | 권장 활성화 함수 | 정규분포 $$N(0, \sigma^2)$$ | 균등분포 $$U[-a, a]$$ |
| :--- | :--- | :--- | :--- |
| **LeCun** | SELU 계열 | $$\sigma = \sqrt{\frac{1}{n_{\text{in}}}}$$ | $$a = \sqrt{\frac{1}{n_{\text{in}}}}$$ *(표준은 $$\sqrt{\frac{3}{n_{\text{in}}}}$$)* |
| **Xavier (Glorot)** | Sigmoid, tanh | $$\sigma = \sqrt{\frac{2}{n_{\text{in}} + n_{\text{out}}}}$$ | $$a = \sqrt{\frac{6}{n_{\text{in}} + n_{\text{out}}}}$$ |
| **He (Kaiming)** | ReLU 계열 | $$\sigma = \sqrt{\frac{2}{n_{\text{in}}}}$$ | $$a = \sqrt{\frac{6}{n_{\text{in}}}}$$ |

> **왜 Xavier는 $$\frac{2}{n_{\text{in}} + n_{\text{out}}}$$, He는 $$\frac{2}{n_{\text{in}}}$$인가?** *(교재 p.75 유도)*
> - 순전파에서 출력 분산이 유지되려면($$\operatorname{Var}(h^{l+1}) = \operatorname{Var}(h^l)$$), $$h_j^{l+1} = \sum_{i=1}^{n_{\text{in}}} w_{ij} h_i^l$$에서 $$n_{\text{in}} \operatorname{Var}(W) = 1$$이 필요합니다.
> - 역전파에서 기울기 분산이 유지되려면 반대로 $$n_{\text{out}} \operatorname{Var}(W) = 1$$이 필요합니다. 두 조건의 조화 절충이 바로 **Xavier** $$\operatorname{Var}(W) = \frac{2}{n_{\text{in}} + n_{\text{out}}}$$입니다.
> - **ReLU**는 음수 절반을 0으로 잘라 분산이 반토막 나므로, 분산을 유지하기 위해 초기 가중치 분산에 2배를 보상한 것이 **He** $$\operatorname{Var}(W) = \frac{2}{n_{\text{in}}}$$입니다.

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 3. 컴퓨터 비전의 핵심, CNN과 현대 아키텍처
{: #part-3 }

### 3.1 왜 이미지에 MLP 대신 CNN을 쓰는가?
{: #sec-3-1 }

이미지를 1차원으로 펼쳐 MLP에 넣으면 ① 파라미터가 폭증하고($$1000\times 1000$$ 이미지 + 은닉노드 $$10{,}000$$개 = **$$10^{10}$$개**), ② 픽셀 간 공간적 인접성(locality)이 깨지며, ③ 물체가 몇 픽셀만 이동해도 완전히 다른 입력으로 취급됩니다.

CNN은 두 가지 핵심 성질로 이를 해결합니다.
1. **Weight Sharing (가중치 공유)**: 작은 필터(예: $$3\times 3$$) 하나를 이미지 전체에 슬라이딩하며 재사용해, 이미지 해상도와 무관하게 파라미터 수를 극적으로 줄입니다(위 예시에서 $$10^{10} \to 10^4$$개).
2. **Translation Invariance (평행이동 불변성)**: Convolution과 Max Pooling을 거치면 물체가 위치·크기·왜곡이 조금 변해도 비슷한 특징을 안정적으로 검출합니다.

---

### 3.2 Convolution 연산, Kernel vs Filter, 출력 크기 공식
{: #sec-3-2 }

> **가장 자주 헷갈리는 구분**:
> - **Kernel**: 공간적 창의 2D 크기(예: $$3\times 3$$).
> - **Filter**: 입력 채널 전체를 감싸는 하나의 완전한 3D 가중치 묶음(예: 입력이 RGB 3채널이면 필터 1개의 실제 shape은 $$3\times 3\times 3$$).
> - **★ 핵심 법칙**: **Filter의 깊이(depth)는 입력 채널 수를 자동으로 따라가며, Filter의 개수가 곧 출력 feature map의 채널 수가 됩니다.**

예시: 입력 $$32\times 32\times 3$$에 $$3\times 3\times 3$$ 필터 6개를 적용(padding=0, stride=1)하면 출력은 $$30\times 30\times 6$$이 됩니다. (총 학습 파라미터 = $$(3\times 3\times 3 + 1)\times 6 = 168$$개)

#### Convolution 4대 하이퍼파라미터 & 출력 크기 공식
1. **Filter 개수**(= 출력 채널 수), 2. **Kernel size** $$K$$, 3. **Stride** $$S$$, 4. **Padding** $$P$$ (`valid`: no-padding, `same`: 입출력 spatial size 유지)

$$H_{\text{out}} = \left\lfloor \frac{H_{\text{in}} + 2P - K_H}{S_H} \right\rfloor + 1, \qquad W_{\text{out}} = \left\lfloor \frac{W_{\text{in}} + 2P - K_W}{S_W} \right\rfloor + 1$$

- **왜 큰 커널($$7\times 7$$) 1층 대신 작은 커널($$3\times 3$$) 3층을 쌓는가?**
  - **Receptive Field**(한 출력 픽셀이 원본 이미지에서 참조하는 영역)는 둘 다 $$7\times 7$$로 같지만, 파라미터 수는 $$49F^2$$ vs **$$27F^2$$**로 크게 줄고, 비선형 활성화(ReLU)를 1번이 아닌 **3번** 통과해 표현력이 더 높습니다.
- **Max Pooling**: 보통 $$2\times 2$$ 영역에서 최댓값만 취해 해상도를 절반으로 줄입니다(각 채널마다 독립 적용). 계산량·FC 파라미터를 줄이고 작은 이동에 둔감하게 만듭니다.
- **CNN 계층적 표현**: 낮은 층은 엣지·선 → 중간 층은 눈·코·입 같은 부품 → 높은 층은 객체 전체 의미(high-level semantic feature)를 학습합니다.

{% include anim_video.html src="/assets/animations/dl-conv-pooling.mp4" title="CNN 핵심 연산: 3×3 Convolution 슬라이딩과 2×2 Max Pooling" caption="동일한 3×3 필터(가중치 공유)가 4×4 입력 위를 이동하며 원소별 곱의 합으로 2×2 Feature Map을 만들고, 2×2 Max Pooling이 최댓값(6)만 남겨 해상도를 압축합니다." %}

---

### 3.3 대표 CNN 아키텍처 계보: VGG → GoogLeNet → ResNet → SENet
{: #sec-3-3 }

- **VGG-16**: $$3\times 3$$ Conv를 규칙적으로 쌓고 $$2\times 2$$ Max Pooling으로 해상도를 줄인 단순·명확한 구조(학습 가능한 Conv 13층 + FC 3층 = 16층).
- **GoogLeNet (Inception-v1 ~ v4)**: 한 가지 커널 크기만 고집하지 않고, **$$1\times 1$$, $$3\times 3$$, $$5\times 5$$, Pooling 경로를 병렬로 실행한 뒤 채널 방향으로 이어 붙이는(Filter Concatenation) Inception Module**을 도입했습니다.
  - 이때 병렬 연산으로 폭증하는 계산량을 막는 비결이 바로 **$$1\times 1$$ Bottleneck**입니다. 채널을 먼저 절반으로 압축한 뒤 $$3\times 3$$을 적용하고 다시 복원하면 파라미터가 **$$9F^2 \to 3.25F^2$$**로 급감하고 비선형성까지 늘어납니다.

![1x1 Bottleneck을 이용한 Convolution 파라미터 절감 비교](/images/blog/oh-dl-1x1-bottleneck.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.100)*

- **ResNet (152층, ILSVRC 2015 우승 · Top-5 error 3.57%)**:
  - 블록 출력을 $$y = F(x) + x$$로 설계해, 입력 $$x$$에서 고쳐야 할 변화량(잔차, Residual)만 학습합니다.
  - 층을 여러 개 쌓으면 $$x_K = x_k + \sum_{i=k}^{K-1} F(x_i)$$가 되어 역전파 시 다음과 같이 **`+ 1` 항**이 항상 살아남아 기울기 소실을 막습니다.

$$\frac{\partial C}{\partial x_k} = \frac{\partial C}{\partial x_K}\left(1 + \frac{\partial}{\partial x_k}\sum_{i=k}^{K-1} F(x_i)\right)$$

- **SENet (Squeeze-and-Excitation Network)**: 채널마다 중요도가 다르다는 점에 착안한 채널 어텐션 모듈.
  1. **Squeeze**: 각 채널을 Global Average Pooling으로 숫자 1개로 요약($$z_c = \frac{1}{HW}\sum_{i,j} u_c(i,j)$$).
  2. **Excitation**: 병목 MLP($$C \to C/r \to C$$)와 Sigmoid로 채널별 중요도 $$s = \sigma(W_2 \operatorname{ReLU}(W_1 z)) \in (0, 1)$$ 계산.
  3. **Recalibration**: 원래 채널에 중요도 스칼라를 곱해 강조/억제($$\tilde{u}_c = s_c u_c$$).

![SENet의 Squeeze-Excitation-Recalibration 흐름과 SE-ResNet 블록 결합 구조](/images/blog/oh-dl-senet.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.105)*

---

### 3.4 특수 Convolution, Conv Dropout, 그리고 Up-sampling · U-Net
{: #sec-3-4 }

#### 1) Dilated Convolution (확장 합성곱)
커널 내부 샘플링 간격(dilation rate)을 벌려 파라미터나 해상도 손실 없이 **Receptive Field를 지수적으로 확장**합니다(1-dilated $$3\times 3 \to$$ 2-dilated $$7\times 7 \to$$ 4-dilated $$15\times 15$$). 넓은 문맥과 정밀한 해상도가 모두 필요한 **Semantic Segmentation**의 핵심입니다.

![Dilated Convolution 1·2·4단계에서 Receptive Field가 3×3에서 15×15로 지수 확장되는 과정](/images/blog/oh-dl-dilated-conv.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.106)*

#### 2) Depthwise Separable Convolution (경량화 핵심)
표준 Convolution을 ① 채널별 독립 공간 필터(**Depthwise**, $$K^2 C$$)와 ② 채널 간 결합(**Pointwise $$1\times 1$$**, $$CF$$)으로 분리해 파라미터를 $$K^2 C F \longrightarrow K^2 C + C F$$로 대폭 줄입니다(모바일/온디바이스 CNN 핵심).

![Standard Convolution vs Depthwise + Pointwise Separable Convolution 파라미터·연산량 비교](/images/blog/oh-dl-depthwise.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.107)*

```python
import torch.nn as nn

class DepthwiseSeparableConv(nn.Module):
    def __init__(self, in_ch, out_ch, k=3, pad=1):
        super().__init__()
        # 1) 채널별 독립 공간 연산 (groups=in_ch) -> K*K*C
        self.depthwise = nn.Conv2d(
            in_ch, in_ch, k, padding=pad, groups=in_ch, bias=False
        )
        # 2) 1x1 Conv로 채널 간 정보 혼합 -> C*F
        self.pointwise = nn.Conv2d(in_ch, out_ch, kernel_size=1, bias=False)

    def forward(self, x):
        return self.pointwise(self.depthwise(x))
```

#### 3) CNN에서의 Dropout 변형
CNN feature map은 인접 픽셀끼리 강한 상관관계가 있어 일반 픽셀 단위 Dropout은 효과가 떨어집니다.
- **Spatial Dropout**: feature map **채널 한 장 전체**를 통째로 0으로 제거해 특정 채널 의존 방지.
- **Cutout**: 입력 이미지의 넓은 사각 영역을 가려 일부가 가려져도 추론하도록 정규화.
- **Max-pooling Dropout**: pooling 시 항상 최댓값만 선택되지 않도록 확률적으로 마스킹.

![CNN에서의 4가지 Dropout 기법 비교: Standard, Spatial, Cutout, Max-pooling Dropout](/images/blog/oh-dl-conv-dropout.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.108)*

#### 4) Up-sampling과 U-Net
Segmentation은 줄어든 해상도를 원본 크기로 복원해야 합니다.
- **Transposed Convolution**: 일반 Conv가 `many-to-one`($$y = Ax$$)이라면, 전치된 형태 행렬로 `one-to-many`($$y = A^T x$$)를 수행하되 **새로운 학습 가중치**로 업샘플링합니다.
- **Fractionally-strided Convolution**: 입력 픽셀 사이사이에 0을 삽입해 늘린 뒤 stride 1 Conv를 적용(원본 기준 $$\frac{1}{2}$$-stride 효과).
- **U-Net**: 왼쪽 **Contracting Path**(문맥 압축)와 오른쪽 **Expanding Path**(해상도 복원)를 대칭 배치하고, 핵심인 **Copy and Crop**으로 인코더의 고해상도 경계 특징을 디코더에 채널 방향으로 이어 붙여(concatenate) 정밀한 픽셀 경계를 복원합니다.

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 4. 시퀀스 모델링: RNN, BPTT, LSTM/GRU와 Attention
{: #part-4 }

### 4.1 FFNN · TDNN의 한계와 RNN의 등장
{: #sec-4-1 }

- **FFNN**: 현재 출력이 현재 입력에만 의존해 순서 정보를 담지 못합니다.
- **TDNN (Time Delay NN)**: 고정 길이 sliding window $$[x_t, x_{t-1}, x_{t-2}, x_{t-3}]$$를 FFNN(또는 1D Conv)에 넣지만, ① window 크기가 하이퍼파라미터이고, ② 가변 길이 시퀀스와 장기 기억에 취약합니다.
- **RNN (Recurrent Neural Network)**: 과거 정보를 압축한 **hidden state** $$h_{t-1}$$를 현재 입력 $$x_t$$와 함께 받아 다음 상태 $$h_t$$를 갱신하며, **모든 시점에서 동일한 가중치($$W_{xh}, W_{hh}, W_{hy}$$)**를 공유합니다.

$$h_t = \tanh\!\left(W_{xh} x_t + W_{hh} h_{t-1} + b_h\right), \qquad y_t = W_{hy} h_t + b_y$$

입출력 형태에 따라 **One-to-Many**(이미지 캡셔닝), **Many-to-One**(감성 분석), **Many-to-Many**(기계 번역)에 유연하게 적용됩니다.

![RNN의 순환 구조를 시간축으로 펼친(Unrolled through time) 계산 흐름](/images/blog/oh-dl-rnn-unroll.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.118)*

---

### 4.2 BPTT, Truncated BPTT, 그리고 Stateful vs Stateless
{: #sec-4-2 }

- **BPTT (Backpropagation Through Time)**: 시간축으로 펼친 RNN을 하나의 깊은 FFNN으로 보고 각 시점의 기울기를 구해 공유 가중치별로 합산($$\frac{\partial C}{\partial U} = \sum_i \frac{\partial C}{\partial U_i}$$)해 업데이트합니다.
- **Truncated BPTT**: 시퀀스가 매우 길면 메모리·연산량 폭증과 기울기 소실이 생기므로, 일정 구간(**lookback**)만큼만 잘라 근사 기울기로 역전파합니다. 입력 텐서 형태는 보통 `(batch_size, timesteps, input_dim)`입니다.
- **Stateless vs Stateful**:
  - **Stateless (기본)**: 각 subsequence가 끝나면 hidden state를 끊고 다음 샘플은 새 초기 상태에서 시작.
  - **Stateful**: 이전 배치의 $$i$$번째 샘플 마지막 hidden state를 다음 배치 $$i$$번째 샘플의 초기 상태로 그대로 이어 받아 하나의 긴 시퀀스처럼 처리(**셔플 금지·배치 크기 고정 필수**).

#### 왜 Simple RNN은 장기 기억(Long-term Dependency)을 잃는가?
역전파를 한 스텝 거슬러 올라갈 때마다 다음과 같이 $$\tanh'(a_t) \cdot W_{hh}$$가 반복해서 곱해집니다.

$$\frac{\partial L}{\partial h_{t-1}} = \frac{\partial L}{\partial h_t} \cdot \tanh'(a_t) \cdot W_{hh}$$

시점 간격 $$k$$가 길어지면 같은 행렬 거듭제곱이 누적되어 기울기가 **0으로 소실(Vanishing)**되거나 **무한대로 폭발(Exploding)**합니다.

---

### 4.3 LSTM과 GRU: 기억의 고속도로
{: #sec-4-3 }

**LSTM (Long Short-Term Memory)**은 단기 계산용 **hidden state $$h_t$$**와 별개로, 장기 기억을 실어 나르는 **cell state $$c_t$$**를 분리하고 3개의 Sigmoid Gate(0=차단, 1=통과)로 기억의 출입을 정밀 제어합니다.

![LSTM 셀 내부 구조와 6개 핵심 방정식](/images/blog/oh-dl-lstm-cell.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.127)*

- **★ 핵심 포인트**: **Forget gate($$f_t$$), Input gate($$i_t$$), Output gate($$o_t$$), Candidate($$g_t$$)는 같은 입력 $$(x_t, h_{t-1})$$을 받지만 각각 독립된 가중치 행렬을 따로 학습**합니다.
- **왜 LSTM은 기울기가 멀리까지 살아남나?**: Cell state 업데이트 식 $$c_t = f_t \odot c_{t-1} + i_t \odot g_t$$에서 핵심 편미분이 행렬 곱이 아닌 원소별 곱 **$$\frac{\partial c_t}{\partial c_{t-1}} = f_t$$**입니다. 따라서 중요한 기억에 대해 Forget gate가 $$f_t \approx 1$$로 학습되면 기울기가 먼 과거까지 거의 감쇠 없이 직통 전달됩니다.

```python
import torch
import torch.nn as nn

class SimpleLSTMCell(nn.Module):
    def __init__(self, in_dim, hid_dim):
        super().__init__()
        # 4개 경로(i, f, o, g)의 독립 가중치를 한 번의 행렬 곱으로 병렬 계산
        self.gates = nn.Linear(in_dim + hid_dim, 4 * hid_dim)

    def forward(self, x_t, h_prev, c_prev):
        i, f, o, g = self.gates(torch.cat([x_t, h_prev], dim=-1)).chunk(4, dim=-1)
        i, f, o = torch.sigmoid(i), torch.sigmoid(f), torch.sigmoid(o)
        g = torch.tanh(g)
        c_t = f * c_prev + i * g                 # Cell state: 기억 유지 + 새 기억 추가
        h_t = o * torch.tanh(c_t)                # Hidden state: 필요한 부분만 출력
        return h_t, c_t
```

- **GRU (Gated Recurrent Unit)**: LSTM의 $$c_t, h_t$$를 하나의 $$h_t$$로 통합하고, Forget/Input을 하나의 **Update gate $$z_t$$**로 합치며 **Reset gate $$r_t$$**만 둔 경량 변형입니다.

$$z_t = \sigma(W_z x_t + U_z h_{t-1} + b_z), \qquad r_t = \sigma(W_r x_t + U_r h_{t-1} + b_r)$$

$$\tilde{h}_t = \tanh\!\left(W_h x_t + U_h(r_t \odot h_{t-1}) + b_h\right), \qquad h_t = (1 - z_t) \odot h_{t-1} + z_t \odot \tilde{h}_t$$

- **확장 구조**: 앞·뒤 문맥을 모두 보는 **Bidirectional LSTM**($$y_t = \sigma(\overrightarrow{W}_{hy}\overrightarrow{h}_t + \overleftarrow{W}_{hy}\overleftarrow{h}_t + b_y)$$, 정방향/역방향 별도 파라미터)과, 시간축과 층축을 동시에 쌓아 추상도를 높이는 **Stacked LSTM**.

#### LSTM에서의 Dropout 6종 비교
RNN/LSTM의 시간축 연결에 매 스텝 다른 일반 Dropout을 걸면 장기 기억이 깨집니다.

| 방법 | Dropout 적용 위치 | 핵심 아이디어 |
| :--- | :--- | :--- |
| **Non-recurrent Dropout** | 층간 입력 연결 $$h_t^{l-1} \odot m_t$$ | 시간축 recurrent 경로 보호 |
| **RNN Drop** | 완성된 cell state $$c_t \odot m$$ | 시퀀스 전체에서 **동일 마스크 $$m$$** 유지 |
| **Variational Dropout** | 입력 $$x_t \odot m^x$$ + 은닉 $$h_{t-1} \odot m^h$$ | 시퀀스 전체에 고정된 동일 마스크 적용 |
| **Weight-dropped LSTM** | 순환 가중치 $$(W_{hh} \odot M)h_{t-1}$$ | Activation이 아닌 가중치 자체를 DropConnect |
| **Recurrent Dropout** | 후보 업데이트 $$i_t \odot g_t \odot m$$ | 기존 장기 기억 경로 $$f_t \odot c_{t-1}$$ 보호 |
| **Zoneout** | $$c_t, h_t$$ 업데이트 자체 | 0으로 지우는 대신 확률적으로 **이전 state 그대로 유지** |

---

### 4.4 Visual Attention과 Attention LSTM (그리고 Transformer로)
{: #sec-4-4 }

#### 1) CNN–LSTM Image Captioning & Visual Attention
- **기본 CNN–LSTM**: 사전학습 CNN(분류 softmax 제거)으로 이미지를 하나의 벡터로 인코딩한 뒤, LSTM 디코더가 `<start>`부터 단어 임베딩($$E \in \mathbb{R}^{V \times d}$$)을 되먹이며 문장을 생성합니다(첫 셀에만 이미지 주입 vs 긴 캡션을 위해 매 셀에 주입).
- **왜 Visual Attention은 마지막 FC(4096) 벡터를 못 쓰나?**: 1차원 벡터로 압축하면 **공간 위치 정보**가 사라집니다. 따라서 중간 Convolution feature map(예: $$7\times 7\times 512 \to 49$$개 위치 벡터 $$x_i$$)을 유지하고, 현재 디코더 상태 $$h_{t-1}$$와 각 위치를 비교해 매 단어마다 다른 영역에 집중합니다.
  - **Soft Attention (미분 가능·역전파 학습)**: $$\alpha_{ti} = \operatorname{softmax}(a_{ti})$$로 가중합 $$z_t = \sum_i \alpha_{ti} x_i$$ 계산.
  - **Hard Attention (강화학습)**: 이산 위치 1곳만 샘플링($$s_{ti} \in \{0, 1\}$$).

#### 2) Seq2Seq 병목과 Attention LSTM
기계 번역용 Seq2Seq는 긴 입력 문장 전체를 인코더의 **마지막 벡터 하나($$h_T$$)**에 모두 구겨 넣어야 해서 정보 손실이 큽니다. **Attention LSTM**은 디코더가 단어를 만들 때마다 인코더의 모든 중간 상태 $$h_i$$를 직접 참조합니다.

1. **Query** $$Q = s_{t-1}$$ (디코더 직전 상태), **Key / Value** $$K_i = V_i = h_i$$ (인코더 각 시점 상태)
2. **Score 계산 방식**: Dot-product($$s_{t-1}^T h_i$$), General($$s_{t-1}^T W h_i$$), Concat($$v^T \tanh(W[s_{t-1}; h_i])$$)
3. **가중합 컨텍스트**: $$\alpha_{ti} = \operatorname{softmax}(e_{ti}) \;\Rightarrow\; a_t = \sum_j \alpha_{tj} h_j \;\Rightarrow\; s_t = f(s_{t-1}, a_t, y_{t-1})$$

![Attention LSTM 번역 예시: Decoder 상태 s_{t-1}로 Encoder hidden state들의 가중합 a_t를 계산해 결합](/images/blog/oh-dl-attention-lstm.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.142)*

- **남은 한계와 Transformer**: Attention으로 병목은 해소됐지만 여전히 LSTM 기반이라 $$t-1$$이 끝나야 $$t$$를 계산하는 **순차 계산(병렬화 불가)** 문제가 남았습니다. 이를 해결하기 위해 순환 구조를 완전히 걷어내고 Self-Attention만으로 모든 토큰을 한 번에 병렬 처리하는 **Transformer**로 진화하게 됩니다.

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 5. 표현 학습과 생성 모델의 출발: Auto-Encoder & VAE
{: #part-5 }

### 5.1 Auto-Encoder (AE)와 차원 축소 (PCA vs AE)
{: #sec-5-1 }

**Auto-Encoder**는 입력 $$x$$를 인코더로 저차원 **latent vector $$z$$**(병목, bottleneck)에 압축한 뒤, 디코더로 다시 원본 $$x$$와 비슷하게 복원($$\hat{x} \approx x$$)하도록 학습하는 **비지도 학습** 모델입니다.

- **손실 함수**: 실수 데이터는 **MSE**($$\frac{1}{2}\sum_i (\hat{y}_i - x_i)^2$$), 이진 데이터는 **Cross-Entropy**를 사용합니다.
- **3가지 성질**: 차원 축소(Dimensionality reduction), 학습 데이터 분포에 특화(Data-specific), 손실 압축(Lossy).
- **PCA vs Auto-Encoder**: PCA는 데이터를 가장 잘 설명하는 **선형 부분공간**만 찾지만, AE는 비선형 활성화를 통해 S자 곡면 같은 **비선형 다양체(manifold)** 구조까지 학습해 훨씬 선명한 표현과 군집 분리를 만듭니다.

![선형 차원 축소(PCA)와 비선형 차원 축소(Auto-Encoder)의 곡선 근사·복원·2D 군집 분리 비교](/images/blog/oh-dl-pca-vs-ae.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.148)*

#### AE의 주요 변형과 실전 활용
- **Tied Weight AE**: 디코더 가중치를 인코더 가중치의 전치($$W_{\text{dec}} = W_{\text{enc}}^T$$)로 공유해 파라미터를 절반으로 줄이고 과적합을 방지.
- **Denoising AE**: 입력에 의도적으로 노이즈(예: Gaussian noise)를 섞은 $$\tilde{x}$$를 넣고 **깨끗한 원본 $$x$$**를 복원하게 해 강건한 특징을 학습.
- **Stacked AE (Deep AE)**: 얕은 AE를 층별로 순차 사전학습($$1000\to 300 \to 100$$)한 뒤 쌓아 전체를 Fine-tuning.
- **활용 3가지**: ① **분류기 사전학습**(인코더 재사용 + FC/Softmax 지도학습), ② **준지도 학습**(라벨 없는 대량 데이터로 인코더 학습 후 소량 라벨로 Fine-tuning), ③ **이상 탐지(Anomaly Detection)**(정상 데이터로만 학습해 복원 오차가 크면 이상치로 판별).

---

### 5.2 Variational Auto-Encoder (VAE)와 Reparameterization Trick
{: #sec-5-2 }

일반 AE는 입력 $$x$$를 잠재 공간의 **단일 점 $$z$$**로 매핑해 잠재 공간이 불규칙하게 흩어져 있어, 임의의 점을 뽑아 새 데이터를 생성하기 어렵습니다. **VAE**는 인코더가 입력 $$x$$를 **확률 분포의 평균 $$\mu_x$$와 표준편차 $$\sigma_x$$**로 출력해 근사 사후분포 $$q_\phi(z \mid x) = \mathcal{N}(\mu_x, \sigma_x^2)$$를 학습하는 **생성 모델**입니다.

#### VAE의 두 가지 목표와 손실 함수
1. **원본 복원 (Reconstruction)**: 디코더가 샘플링된 $$z$$로부터 원본 $$x$$를 잘 복원하도록 유도.
2. **잠재 공간 정돈 (Regularization)**: 사후분포 $$q_\phi(z \mid x)$$가 기준 분포 $$\mathcal{N}(0, I)$$에서 너무 벗어나지 않도록 **KL Divergence**로 규제해 매끄럽게 샘플링 가능한 공간을 만듭니다.

$$D_{KL}(P \,\parallel\, Q) = \int p(x)\log\frac{p(x)}{q(x)}\,dx$$

$$L_{\text{VAE}} = L_{\text{recon}}(\hat{y}, x) + \beta \, D_{KL}\!\left(\mathcal{N}(\mu_x, \sigma_x^2) \,\parallel\, \mathcal{N}(0, I)\right)$$

- $$\beta$$가 작으면 복원 품질에 집중하고, $$\beta$$가 크면 잠재 분포 정돈(정규화)에 더 집중합니다.
- **생성 모델 잠재 공간의 2가지 필수 성질** *(교재 p.158~159)*:
  - **Continuity (연속성)**: 잠재 공간에서 서로 가까운 두 점은 디코딩했을 때도 비슷한 출력을 내야 합니다.
  - **Completeness (완전성)**: 기준 분포에서 임의로 샘플링한 어느 점도 깨지지 않고 의미 있는 데이터를 생성해야 합니다. 일반 AE는 두 성질이 모두 깨지지만, VAE는 KL 규제로 둘을 동시에 확보합니다.

{% include anim_video.html src="/assets/animations/dl-ae-vs-vae.mp4" title="AE vs VAE 잠재 공간 비교: 왜 VAE는 새로운 데이터를 자연스럽게 생성할까?" caption="AE는 입력을 고립된 점으로 압축해 빈 공간을 샘플링하면 깨진 출력이 나오지만, VAE는 KL Divergence로 잠재 분포를 N(0, I) 안에 겹치도록 정돈해 어디서 샘플링해도 매끄러운 새 데이터를 생성합니다." %}

#### 핵심 해결책: Reparameterization Trick
잠재 벡터를 확률 노드 $$z \sim \mathcal{N}(\mu, \sigma^2)$$에서 직접 샘플링하면 미분이 불가능해 역전파 기울기가 인코더($$\mu, \sigma$$)로 흐르지 못합니다.

![VAE Reparameterization Trick 역전파 경로 분리](/images/blog/oh-dl-vae-reparam.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.157)*

이를 해결하기 위해 무작위성만 외부 상수 노이즈 $$\epsilon \sim \mathcal{N}(0, I)$$로 빼내고, $$z$$는 결정적(deterministic) 수식으로 계산합니다.

$$z = \mu + \sigma \odot \epsilon \qquad (\epsilon \sim \mathcal{N}(0, I))$$

이제 $$\epsilon$$은 상수 취급되므로 $$\frac{\partial z}{\partial \mu} = 1$$, $$\frac{\partial z}{\partial \sigma} = \epsilon$$으로 미분이 깔끔하게 정의되어 디코더에서 인코더 끝까지 역전파가 완벽히 이어집니다.

```python
import torch
import torch.nn.functional as F

def vae_step(mu, logvar, x_recon, x, beta=1.0):
    std = torch.exp(0.5 * logvar)
    eps = torch.randn_like(std)                  # 외부 무작위 노이즈 ~ N(0, I)
    z = mu + std * eps                           # Reparameterization Trick!
    recon_loss = F.mse_loss(x_recon, x, reduction="sum")
    # N(mu, sigma^2) 와 N(0, I) 사이의 닫힌 형태 KL Divergence
    kl_loss = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp())
    return z, recon_loss + beta * kl_loss
```

---

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 6. Generative Adversarial Network (GAN)
{: #part-6 }

### 6.1 적대적 생성 신경망의 구조와 Minimax 게임
{: #sec-6-1 }

**GAN**(Ian Goodfellow, 2014)은 **위조지폐범(Generator $$G$$)**과 **감별사(Discriminator $$D$$)** 두 신경망이 서로 경쟁하며 동시에 실력을 키우는 생성 모델입니다.

- **Generator $$G(z)$$**: 무작위 노이즈 벡터 $$z \sim p_z(z)$$를 입력받아 진짜 같은 가짜 샘플을 만들어 $$D$$를 속이려 합니다.
- **Discriminator $$D(x)$$**: 샘플 $$x$$가 진짜 데이터인지(1), $$G$$가 만든 가짜인지(0) 확률로 판별합니다.
- 학습이 끝나면 보통 $$D$$는 버리고, 진짜 분포를 완벽히 익힌 $$G$$만 생성기로 사용합니다.

![GAN의 생성자(G)와 판별자(D) 적대적 학습 구조](/images/blog/oh-dl-gan-arch.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.163)*

#### Minimax 목적함수와 Nash Equilibrium (내시 균형)

$$\min_{G} \max_{D} V(D, G) = \mathbb{E}_{x \sim p_{\text{data}}(x)}[\log D(x)] + \mathbb{E}_{z \sim p_z(z)}[\log(1 - D(G(z)))]$$

- **$$D$$의 입장(최대화)**: 진짜 샘플에는 $$D(x) \to 1$$, 가짜 샘플에는 $$D(G(z)) \to 0$$을 출력해 $$V(D, G)$$를 키웁니다. 고정된 $$G$$에 대한 이론적 최적 판별자는 다음과 같습니다.

$$D^*_G(x) = \frac{p_{\text{data}}(x)}{p_{\text{data}}(x) + p_g(x)}$$

- **$$G$$의 입장(최소화)**: $$D(G(z)) \to 1$$이 되도록 $$p_g$$를 $$p_{\text{data}}$$에 밀착시킵니다.
- **전역 최적점 (Nash Equilibrium)**: 결국 **$$p_g = p_{\text{data}}$$**에 도달하면 최적 판별자도 모든 샘플에 대해 **$$D^*(x) = \frac{1}{2}$$**(동전 던지기 수준)밖에 낼 수 없게 되며, 이때 $$V(D^*, G^*) = -\log 4$$입니다.

{% include anim_video.html src="/assets/animations/dl-gan-minimax.mp4" title="GAN 적대적 학습: 생성 분포 p_g가 진짜 분포 p_data를 따라잡아 내시 균형(D=0.5)에 도달하는 과정" caption="초기에는 p_g와 p_data가 떨어져 있어 D가 완벽히 구별하지만, G가 분포를 점차 일치시키면 결국 D(x)=0.5 평형에 도달합니다." %}

```python
import torch
import torch.nn.functional as F

def gan_step(G, D, opt_G, opt_D, real_x, z_dim):
    B = real_x.size(0)
    # 1) Discriminator 업데이트: 진짜 -> 1, 가짜 -> 0
    z = torch.randn(B, z_dim, device=real_x.device)
    fake_x = G(z).detach()                       # D 학습 시 G로 역전파 차단
    loss_D = (
        F.binary_cross_entropy(D(real_x), torch.ones(B, 1, device=real_x.device))
        + F.binary_cross_entropy(D(fake_x), torch.zeros(B, 1, device=real_x.device))
    )
    opt_D.zero_grad(); loss_D.backward(); opt_D.step()

    # 2) Generator 업데이트: 가짜를 D가 진짜(1)로 착각하도록 유도
    z = torch.randn(B, z_dim, device=real_x.device)
    loss_G = F.binary_cross_entropy(D(G(z)), torch.ones(B, 1, device=real_x.device))
    opt_G.zero_grad(); loss_G.backward(); opt_G.step()
    return loss_D.item(), loss_G.item()
```

---

### 6.2 GAN 학습의 3대 난제
{: #sec-6-2 }

1. **Diminished Gradient (초기 기울기 소실)**: 학습 초반에 $$D$$가 너무 빨리 완벽해지면 $$D(G(z)) \approx 0$$이 되어 $$\log(1 - D(G(z)))$$의 기울기가 거의 0으로 죽습니다. 실무에서는 $$G$$가 $$\log(1 - D(G(z)))$$를 최소화하는 대신 **$$-\log D(G(z))$$를 최소화**(Non-saturating loss)합니다.
2. **Mode Collapse (모드 붕괴)**: $$G$$가 데이터 전체의 다양성을 배우지 않고, $$D$$를 가장 쉽게 속이는 **특정 몇 가지 패턴만 반복 생성**하는 현상입니다(예: MNIST 0~9 중 `1`만 계속 생성).
3. **Non-convergence (불안정한 진동)**: 두 플레이어가 동시에 파라미터를 바꾸므로 경사하강법이 균형점에 수렴하지 못하고 빙빙 돌기 쉽습니다.

---

### 6.3 핵심 GAN 패밀리 총정리 (DCGAN ~ InfoGAN)
{: #sec-6-3 }

| 모델 | 핵심 아이디어 | 주요 성과 · 활용 |
| :--- | :--- | :--- |
| **DCGAN** | MLP 대신 **Transposed Conv($$G$$) + Strided Conv($$D$$) + BatchNorm** 결합 | 안정적 이미지 생성, 잠재 공간 벡터 연산(안경 낀 남자 − 남자 + 여자 = 안경 낀 여자) |
| **PGGAN** | $$4\times 4$$ 저해상도에서 시작해 층을 점진적으로 쌓아 **$$1024\times 1024$$**까지 성장 | 초고해상도 얼굴 생성 안정화 |
| **cGAN (Conditional)** | $$G(z, y)$$와 $$D(x, y)$$에 **클래스 라벨 $$y$$**를 조건으로 함께 주입 | 원하는 클래스(예: 숫자 `7`) 지정 생성 |
| **Pix2Pix** | cGAN + **L1 복원 손실**로 **쌍(Paired)** 이미지 변환 | 스케치 → 사진, 흑백 → 컬러, 위성 → 지도 |
| **CycleGAN** | 쌍이 없는(**Unpaired**) 두 도메인 $$X \leftrightarrow Y$$에 **Cycle Consistency Loss** 도입 | 말 ↔ 얼룩말, 여름 ↔ 겨울, 사진 ↔ 모네 화풍 |
| **SGAN (Semi-supervised)** | $$D$$를 $$K$$개 실제 클래스 + 1개 가짜 클래스(총 $$K+1$$) 분류기로 확장 | 라벨이 극소수인 데이터에서도 높은 분류 성능 |
| **WGAN** | JS 발산 대신 **Wasserstein(Earth-Mover) 거리** 도입 + Critic 가중치 클리핑 | 겹치지 않는 분포에서도 기울기 유지, **Loss 크기가 생성 품질과 비례** |
| **InfoGAN** | 잠재 코드 $$c$$와 생성 이미지 $$G(z, c)$$의 **상호정보량 $$I(c; G(z, c))$$** 극대화 | 비지도 방식으로 회전 각도·굵기 등 **해석 가능한 잠재 변수** 분리 학습 |

![Pix2Pix(Paired) vs CycleGAN(Unpaired) 구조와 Cycle Consistency Loss](/images/blog/oh-dl-cyclegan.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.185)*

#### 왜 WGAN(Wasserstein GAN)이 혁신적인가?
기존 GAN은 사실상 $$p_{\text{data}}$$와 $$p_g$$ 사이의 **Jensen–Shannon(JS) Divergence**를 최소화합니다. 그런데 고차원 공간에서 두 분포가 전혀 겹치지 않으면 JS 발산은 거리가 얼마나 멀든 **항상 상수 $$\log 2$$**가 되어 미분(기울기)이 `0`이 됩니다.

반면 **Wasserstein (Earth-Mover) Distance**는 한 분포의 흙더미를 다른 분포 모양으로 옮기는 **최소 운반 비용**으로 거리를 재므로, 두 분포가 떨어져 있어도 거리에 비례하는 매끄러운 기울기를 제공합니다.

$$W(P, Q) = \inf_{\gamma \in \Pi(P, Q)} \mathbb{E}_{(x, y) \sim \gamma}\bigl[\lVert x - y \rVert\bigr] = \int_0^1 \lvert F_P^{-1}(y) - F_Q^{-1}(y) \rvert \, dy$$

![Wasserstein(Earth-Mover) 거리의 최적 수송 직관과 CDF 면적 표현](/images/blog/oh-dl-wgan.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.193)*

실제 WGAN 구현에서는 판별자(Critic $$f_w$$) 마지막의 Sigmoid를 제거하고 1-Lipschitz 제약을 위해 가중치를 $$[-c, c]$$로 클리핑하며, $$G$$ 1회당 Critic을 $$n_{\text{critic}}=5$$회 학습합니다.

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 7. 자연어 처리(NLP): Word2Vec · Transformer · BERT
{: #part-7 }

### 7.1 통계 언어모델(n-gram)에서 분산 의미 표현(Word Embedding)으로
{: #sec-7-1 }

- **통계 언어모델 (SLM / $$n$$-gram)**: 직전 $$n-1$$개 단어만 보고 다음 단어 확률을 빈도수로 추정합니다. 문맥 길이가 커지면 조합이 기하급수적으로 늘어나 **데이터 희소성(Sparsity)** 문제가 심각합니다.
- **One-hot Vector의 한계**: 어휘 수 $$V$$가 10만 개면 10만 차원 희소 벡터가 되고, `cat`과 `dog`의 내적이 0이라 단어 간 **의미적 유사도**를 전혀 표현하지 못합니다.
- **분포 가설 (Distributional Hypothesis)**: *“비슷한 문맥에 함께 등장하는 단어는 비슷한 의미를 가진다.”* 이를 저차원 실수 벡터로 압축한 것이 **Word Embedding**입니다.

---

### 7.2 Word2Vec: CBOW vs Skip-gram & Negative Sampling
{: #sec-7-2 }

**Word2Vec**(Mikolov, 2013)은 은닉층 1개짜리 얕은 신경망으로 주변 단어 예측 과제를 풀면서, 그 부산물인 **입력-은닉 가중치 행렬 $$W$$**를 단어 임베딩으로 얻습니다.

![Word2Vec의 두 가지 구조 비교: CBOW vs Skip-gram](/images/blog/oh-dl-word2vec.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.213)*

| 구조 | 입력 → 출력 | 특징 | 권장 Window 크기 |
| :--- | :--- | :--- | :--- |
| **CBOW** (Continuous Bag-of-Words) | 주변 문맥 단어들의 합/평균 → **중심 단어 $$w(t)$$** 예측 | 학습 속도가 빠름, 자주 나오는 단어 표현에 유리 | 보통 `5` |
| **Skip-gram** | **중심 단어 $$w(t)$$** → 주변 문맥 단어들 예측 | 느리지만 **드문 단어(희귀어)**와 세밀한 의미 포착에 우수 | 보통 `10` |

{% include anim_video.html src="/assets/animations/dl-word2vec-skipgram.mp4" title="Word2Vec: Skip-gram 학습 쌍 추출과 임베딩 벡터 연산 (King − Man + Woman ≈ Queen)" caption="중심 단어로 주변 문맥을 예측하도록 학습하면, 비슷한 문맥의 단어들이 가까이 모이며 벡터의 방향 자체가 '성별·수도·시제' 같은 의미를 담게 됩니다." %}

#### 거대 Softmax 병목 해결책: Hierarchical Softmax & Negative Sampling
어휘 크기 $$V$$가 수십만 개이면 매 스텝마다 전체 어휘에 대해 Softmax 분모를 계산하는 비용 $$O(V)$$가 너무 큽니다.
1. **Hierarchical Softmax**: 어휘를 이진 트리(Huffman tree)의 리프 노드에 배치해 계산량을 $$O(V) \to O(\log_2 V)$$로 줄입니다.
2. **Negative Sampling (실무 핵심)**: 전체 어휘 대신 **진짜 문맥 단어 1개(양성)**와 무작위로 뽑은 **가짜 단어 $$k$$개(음성, 보통 5~20개)**만 이진 분류(Sigmoid)로 구별해 계산을 극적으로 가속합니다.

```python
import torch
import torch.nn.functional as F

def skipgram_neg_sampling_loss(center_vec, pos_vec, neg_vecs):
    # center_vec, pos_vec: [B, D], neg_vecs: [B, K, D]
    # 1) 진짜 주변 단어 쌍의 내적 -> 1에 가깝게 (log sigmoid(u^T v))
    pos_score = (center_vec * pos_vec).sum(dim=-1)
    pos_loss = -F.logsigmoid(pos_score)
    # 2) 무작위 가짜 단어 K개와의 내적 -> 0에 가깝게 (log sigmoid(-u^T v_neg))
    neg_score = torch.bmm(neg_vecs, center_vec.unsqueeze(-1)).squeeze(-1)
    neg_loss = -F.logsigmoid(-neg_score).sum(dim=-1)
    return (pos_loss + neg_loss).mean()
```

---

### 7.3 Text CNN · Transformer · BERT
{: #sec-7-3 }

- **Text CNN**: 사전학습된 단어 임베딩 행렬 위에 높이 2·3·4짜리 1D/2D 커널을 슬라이딩해 n-gram 구문 특징을 병렬 추출하고 Max-over-time Pooling으로 문장 분류를 수행합니다.
- **Transformer (2017)**: RNN의 순차 계산 병목을 완전히 없애고 **Self-Attention**과 **Multi-Head Attention**, 그리고 순서 정보를 주입하는 **Positional Encoding**만으로 시퀀스 전체를 병렬 처리합니다. *(상세 수식과 원리는 [Attention vs Multi-Head Attention](/blog/scaled-dot-product-vs-multi-head-attention/) 및 [Transformer 기초 가이드](/research-feed/2026-11-10-dl-02-transformer/) 참조)*
- **BERT (Bidirectional Encoder Representations from Transformers, Google 2018)**:
  - **구조**: Transformer **Encoder**만 깊게 쌓은 양방향 모델(`BERT-base`: 12층·110M, `BERT-large`: 24층·340M). GPT가 왼쪽 문맥만 보는 단방향(Causal)인 반면, BERT는 **좌우 양쪽 문맥**을 동시에 참조합니다.
  - **입력 표현**: WordPiece 토큰(3만 어휘)에 **`Token Embedding + Segment Embedding(문장 A/B 구분) + Position Embedding`**을 더해 입력하며, 문장 맨 앞에 분류용 `[CLS]`, 문장 구분용 `[SEP]` 토큰을 붙입니다.
  - **2가지 비지도 사전학습 과제** (BooksCorpus + Wikipedia):
    1. **MLM (Masked Language Model)**: 입력 토큰의 15%를 `[MASK]` 등으로 가리고 양방향 문맥을 보고 원래 단어를 맞히는 빈칸 추론.
    2. **NSP (Next Sentence Prediction)**: 두 문장 A, B가 실제로 이어지는 문장인지(`IsNext` / `NotNext`) 판별.
  - **강점**: 한 번 대규모 사전학습을 해두면 출력층만 살짝 바꿔 감성 분석·질의응답(Q&A)·개체명 인식 등 다양한 하위 과제에 소량 데이터로 빠르게 **Fine-tuning**할 수 있습니다.

![BERT 입력 임베딩 구조: Token + Segment + Position Embeddings](/images/blog/oh-dl-bert.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.233)*

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 8. Graph Neural Network (GNN)
{: #part-8 }

### 8.1 왜 그래프에는 CNN과 RNN을 그대로 쓰지 못하는가?
{: #sec-8-1 }

이미지는 격자(Grid), 텍스트는 1차원 사슬(Sequence)처럼 구조가 규칙적이지만, 소셜 네트워크·분자 구조·추천 시스템 같은 **그래프 $$G = (V, E)$$**는 다음 특징을 가집니다.
- 노드마다 연결된 이웃 개수가 제각각이고,
- **노드 순서가 고정되어 있지 않으며(Permutation Invariant)**,
- 크기와 위상(Topology)이 고정되어 있지 않습니다.

#### 초기 Node Embedding (Shallow Encoder)
- **Encoder–Decoder 프레임워크**: 각 노드 $$v$$를 저차원 벡터 $$z_v$$로 매핑해 그래프에서 가까운 노드끼리 내적 $$z_u^T z_v$$가 커지도록 학습합니다.
- **Matrix Factorization** 및 **DeepWalk (Random Walk)**: 그래프 위에서 무작위 보행(Random Walk)을 수행해 얻은 노드 방문 시퀀스를 문장처럼 보고 Word2Vec(Skip-gram + Hierarchical Softmax)으로 노드 임베딩을 학습합니다.
- **한계**: ① 노드마다 고유 임베딩을 따로 외워야 해 파라미터가 $$O(\lvert V \rvert)$$로 크고, ② **학습 때 보지 못한 새 노드에는 적용 불가(Transductive)**하며, ③ 노드 자체의 속성 특징(feature)을 활용하지 못합니다.

---

### 8.2 GCN (Graph Convolutional Network, Kipf & Welling 2016)
{: #sec-8-2 }

**GCN**은 노드 특징 행렬 $$X$$와 그래프 연결 구조를 담은 인접 행렬 $$A$$를 함께 입력받아, 각 노드가 **자신과 이웃 노드들의 특징을 모아(Aggregate) 갱신**하는 신경망입니다.

1. 기본 식 $$H^{(l+1)} = \sigma(A H^{(l)} W^{(l)})$$의 두 가지 문제: ① 자기 자신 특징이 빠짐 → **자기 루프 추가($$\tilde{A} = A + I$$)**, ② 이웃이 많은 허브 노드는 값이 폭발함 → **차수 행렬 $$\tilde{D}$$로 대칭 정규화**.
2. 완성된 **GCN 레이어 전파 공식**:

$$H^{(l+1)} = \sigma\!\left(\tilde{D}^{-1/2} \tilde{A} \tilde{D}^{-1/2} H^{(l)} W^{(l)}\right)$$

- 단 **2층 GCN**만 쌓아도 각 노드가 2-hop 이웃의 구조와 특징까지 흡수하므로, Zachary's Karate Club(34명)처럼 소수 노드에만 라벨이 주어진 **반지도 노드 분류(Semi-supervised Node Classification)**에서 탁월한 성능을 보입니다(Weisfeiler–Lehman 그래프 동형 검사와 밀접).

```python
import torch
import torch.nn as nn

class SimpleGCNLayer(nn.Module):
    def __init__(self, in_dim, out_dim):
        super().__init__()
        self.linear = nn.Linear(in_dim, out_dim, bias=False)

    def forward(self, X, A):
        # 1) 자기 연결 추가: A_tilde = A + I
        A_tilde = A + torch.eye(A.size(0), device=A.device)
        # 2) 대칭 차수 정규화: D^{-1/2} A_tilde D^{-1/2}
        deg_inv_sqrt = A_tilde.sum(dim=1).pow(-0.5)
        A_norm = deg_inv_sqrt.unsqueeze(1) * A_tilde * deg_inv_sqrt.unsqueeze(0)
        # 3) 이웃 메시지 집계 + 선형 변환 + 비선형 활성화
        return torch.relu(A_norm @ self.linear(X))
```

---

### 8.3 GraphSAGE · Gated GNN · GAT (Graph Attention Network)
{: #sec-8-3 }

- **Transductive vs Inductive**:
  - **Transductive (예: 기본 GCN)**: 전체 고정 그래프의 인접 행렬 $$A$$를 미리 알아야 하며, 새로운 노드가 추가되면 다시 학습해야 합니다.
  - **Inductive (예: GraphSAGE, GAT)**: 특정 노드 ID가 아니라 **“이웃 특징을 집계하는 함수 자체”**를 학습하므로, 처음 보는 새로운 노드나 완전히 다른 그래프에도 즉시 일반화됩니다.

![GraphSAGE의 계층적 이웃 특징 집계(Neighborhood Aggregation) 계산 트리](/images/blog/oh-dl-gnn-agg.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.259)*

- **GraphSAGE**: 각 층에서 노드 $$v$$의 이웃 특징을 순서에 무관한(Permutation-invariant) **Aggregator**(Mean / Max-Pool / LSTM)로 요약한 뒤, 자기 자신의 이전 벡터와 이어 붙여 갱신합니다. 모든 노드가 같은 집계 가중치를 공유합니다.
- **Gated GNN (GGNN)**: 이웃 메시지 집계 후 업데이트 단계에 **GRU 게이트**를 도입해 여러 스텝 전파 시 장기 의존성을 안정화합니다.
- **GAT (Graph Attention Network, 2017)**: GCN은 연결 차수만으로 이웃 가중치를 고정하지만, **GAT는 이웃 노드 $$u$$가 중심 노드 $$v$$에 얼마나 중요한지 어텐션 가중치 $$\alpha_{vu}$$를 동적으로 학습**합니다.

$$\alpha_{vu} = \frac{\exp\!\left(\operatorname{LeakyReLU}\!\left(a^T [W h_v \parallel W h_u]\right)\right)}{\sum_{k \in \mathcal{N}(v) \cup \{v\}} \exp\!\left(\operatorname{LeakyReLU}\!\left(a^T [W h_v \parallel W h_k]\right)\right)}, \qquad h'_v = \sigma\!\left(\sum_{u \in \mathcal{N}(v) \cup \{v\}} \alpha_{vu} W h_u\right)$$

- Transformer처럼 $$M$$개의 독립 헤드를 병렬 계산해 이어 붙이는 **Multi-Head Graph Attention**으로 학습 안정성과 해석 가능성(어떤 이웃 엣지가 결정적이었는지 시각화)을 함께 높입니다.

{% include anim_video.html src="/assets/animations/dl-gnn-message-passing.mp4" title="GNN Message Passing 비교: GCN(차수 기반 균등 집계) vs GAT(이웃별 어텐션 가중치 동적 학습)" caption="이웃 노드 B·C·D·E의 특징이 중심 노드 A로 모여 표현이 갱신될 때, GCN은 구조 기반 고정 가중치를 쓰지만 GAT는 중요한 이웃(B: 0.55)에 더 큰 가중치를 부여합니다." %}

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

## Part 9. 모델 성능 평가 지표 (Performance Measures)
{: #part-9 }

### 9.1 Confusion Matrix와 정확도(Accuracy)의 함정
{: #sec-9-1 }

이진 분류 모델의 예측 결과는 실제 정답과 예측값의 조합으로 4칸 표(**Confusion Matrix**)에 정리됩니다.

![Confusion Matrix와 주요 분류 성능 평가 지표 총정리](/images/blog/oh-dl-confusion.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.272)*

- **TP (True Positive)**: 양성을 양성으로 맞춤 / **TN (True Negative)**: 음성을 음성으로 맞춤
- **FP (False Positive, Type I Error / 오탐)**: 실제 음성인데 양성으로 잘못 경보
- **FN (False Negative, Type II Error / 미탐)**: 실제 양성인데 놓침

> **왜 Accuracy만 보면 위험한가?**
> 전체 10,000명 중 희귀 질환 환자가 10명(0.1%)뿐인 불균형 데이터에서, 무조건 “전부 정상(Negative)”만 찍는 엉터리 모델도 **Accuracy가 99.9%**나 나옵니다. 따라서 불균형 문제에서는 Precision, Recall, F1, ROC–AUC를 반드시 함께 봐야 합니다.

---

### 9.2 Precision · Recall · F1 Score · ROC Curve & AUC
{: #sec-9-2 }

| 지표 | 수식 | 직관적 의미 |
| :--- | :--- | :--- |
| **Accuracy (정확도)** | $$\frac{TP + TN}{TP + TN + FP + FN}$$ | 전체 중 맞춘 비율 (클래스 균형일 때 유효) |
| **Precision (정밀도, PPV)** | $$\frac{TP}{TP + FP}$$ | 모델이 **양성이라 예측한 것 중** 진짜 양성 비율 (오탐 줄이기) |
| **Recall (재현율, TPR / Sensitivity)** | $$\frac{TP}{TP + FN}$$ | **실제 양성 중** 모델이 놓치지 않고 잡아낸 비율 (미탐 줄이기) |
| **Specificity (특이도, TNR)** | $$\frac{TN}{TN + FP}$$ | 실제 음성 중 음성으로 올바르게 걸러낸 비율 ($$FPR = 1 - \text{Specificity}$$) |
| **F1 Score** | $$\frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$ | Precision과 Recall의 **조화평균** (둘 중 하나라도 낮으면 크게 하락) |

#### ROC Curve & AUC (Area Under Curve)
분류 임계값(Threshold $$T$$)을 0에서 1까지 연속으로 바꾸며 **가로축 FPR(오탐률)** 대비 **세로축 TPR(재현율)**을 그린 곡선이 **ROC Curve**입니다. 곡선이 왼쪽 위 모서리($$(0, 1)$$)에 가까울수록 우수하며, 곡선 아래 면적 **AUC**가 `1.0`이면 완벽한 분류기, `0.5`(대각 점선)면 무작위 추측과 같습니다.

![다중 클래스 ROC Curve와 AUC(Area Under Curve) 비교](/images/blog/oh-dl-roc.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.275)*

#### Precision–Recall Tradeoff: 실전 임계값 선택
임계값을 높이면 확실한 것만 양성으로 찍어 **Precision은 오르지만 Recall은 떨어지고**, 임계값을 낮추면 반대가 됩니다. 과제 성격에 따라 우선순위를 정해야 합니다.
- **Precision 중시 예 (어린이 안전 영상 필터)**: 괜찮은 영상을 좀 걸러내더라도(낮은 Recall) 유해 영상이 절대 통과하지 않게 확실히 안전한 영상만 노출(높은 Precision).
- **Recall 중시 예 (매장 도난 감시·암 검진)**: 오경보가 조금 울리더라도(낮은 Precision) 실제 도둑이나 암 환자를 절대 놓치지 않는 것이 최우선(높은 Recall).

![임계값(Threshold) 변화에 따른 Precision–Recall Tradeoff 직관](/images/blog/oh-dl-pr-tradeoff.png)

> *출처: 고려대학교 오승상 교수님 딥러닝 강의 (OhDeepLearning.pdf, p.279)*

```python
import torch

def classification_metrics(y_true, y_prob, threshold=0.5, eps=1e-8):
    y_pred = (y_prob >= threshold).long()
    tp = ((y_pred == 1) & (y_true == 1)).sum().float()
    fp = ((y_pred == 1) & (y_true == 0)).sum().float()
    fn = ((y_pred == 0) & (y_true == 1)).sum().float()
    tn = ((y_pred == 0) & (y_true == 0)).sum().float()

    precision = tp / (tp + fp + eps)
    recall = tp / (tp + fn + eps)                # TPR (Sensitivity)
    fpr = fp / (fp + tn + eps)                   # 1 - Specificity
    f1 = 2 * precision * recall / (precision + recall + eps)
    return {
        "precision": precision.item(),
        "recall": recall.item(),
        "fpr": fpr.item(),
        "f1": f1.item(),
    }
```

---

<div class="back-to-toc"><a href="#toc">↑ 목차로</a></div>

---

<div class="related-notes">
  <h3>함께 읽으면 좋은 심화 정리 &amp; 기초 논문 로드맵</h3>
  <ul>
    <li><a href="/blog/scaled-dot-product-vs-multi-head-attention/">Scaled Dot-Product Attention과 Multi-Head Attention은 무엇이 다른가</a></li>
    <li><a href="/research-feed/2026-11-10-dl-01-resnet/">ResNet (2015): 지름길 화살표 하나(Skip Connection)로 152층 딥러닝의 길을 열다</a> — 애니메이션 &amp; PyTorch 코드</li>
    <li><a href="/research-feed/2026-11-10-dl-02-unet/">U-Net (2015): Encoder-Decoder와 Skip Connection으로 픽셀 경계를 되살리다</a> — 애니메이션 &amp; PyTorch 코드</li>
    <li><a href="/research-feed/2026-11-10-dl-03-deeplabv3plus/">DeepLabV3+ (2018): Dilated Convolution(ASPP)과 Depthwise Separable Conv의 완성</a></li>
    <li><a href="/research-feed/2026-11-10-dl-02-transformer/">Attention Is All You Need (2017): RNN을 버리고 Self-Attention으로 시퀀스를 정복한 Transformer</a></li>
    <li><a href="/research-feed/2026-11-10-dl-06-clip/">CLIP (2021): 대조학습으로 이미지와 텍스트를 하나의 임베딩 공간에 정렬하다</a></li>
  </ul>
</div>
