---
layout: note
title: "딥러닝 핵심 이론 총정리 (2부) — GAN · NLP/Word2Vec/BERT · GNN · 성능 평가 지표"
date: 2026-09-27
library_type: concept
blog_category: "Research"
category: Concepts & Theory
category_ko: 개념 & 이론
category_en: Concepts & Theory
topic: Deep Learning
topic_ko: Deep Learning
topic_en: Deep Learning
summary: "고려대학교 오승상 교수님 딥러닝 교재 후반부(OhDeepLearning.pdf, p.160~279) 전체를 바탕으로 GAN과 주요 변형(DCGAN·CycleGAN·WGAN·InfoGAN), NLP(Word2Vec·Transformer·BERT), Graph Neural Network(GCN·GraphSAGE·GAT), 그리고 분류 성능 평가 지표(Confusion Matrix·ROC/AUC·F1·PR Tradeoff)를 핵심 도표·애니메이션·PyTorch 코드와 함께 정리한 2부입니다."
source_language: ko
---

<div class="note-callout note-callout-primary">
  <strong>시리즈 안내 · 2부 (교재 p.160~279, 후반부 완결)</strong>
  <p>고려대학교 오승상 교수님 딥러닝 교재(<b>OhDeepLearning.pdf</b>)의 후반부 4개 대단원을 직관적인 도표·애니메이션·핵심 수식·PyTorch 코드로 정제한 2부입니다. 전반부(1~37강: <b>DNN·최적화·CNN·RNN/LSTM·Attention·VAE</b>)는 <a href="/blog/oh-deep-learning-notes/" style="color:var(--accent);text-decoration:underline;"><b>← 딥러닝 핵심 이론 총정리 (1부)</b></a>에서 보실 수 있습니다.</p>
</div>

<div class="concept-grid">
  <div class="concept-card"><span class="concept-kicker">PART 6 · p.160~202</span><h3>GAN과 생성 변형</h3><p>Minimax 게임, 내시 균형, Mode Collapse, DCGAN·cGAN·Pix2Pix·CycleGAN·WGAN·InfoGAN</p></div>
  <div class="concept-card"><span class="concept-kicker">PART 7 · p.203~236</span><h3>NLP · Word2Vec · BERT</h3><p>n-gram 한계, CBOW vs Skip-gram, Negative Sampling, Transformer, BERT(MLM·NSP)</p></div>
  <div class="concept-card"><span class="concept-kicker">PART 8 · p.237~269</span><h3>Graph Neural Network</h3><p>DeepWalk, GCN 정규화 인접행렬, GraphSAGE(Inductive), Gated GNN, GAT 어텐션</p></div>
  <div class="concept-card"><span class="concept-kicker">PART 9 · p.270~279</span><h3>모델 성능 평가 지표</h3><p>Confusion Matrix(TP/FP/FN/TN), Precision·Recall, ROC/AUC, F1 Score, PR Tradeoff</p></div>
</div>

---

## Part 6. Generative Adversarial Network (GAN)

### 6.1 적대적 생성 신경망의 구조와 Minimax 게임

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

1. **Diminished Gradient (초기 기울기 소실)**: 학습 초반에 $$D$$가 너무 빨리 완벽해지면 $$D(G(z)) \approx 0$$이 되어 $$\log(1 - D(G(z)))$$의 기울기가 거의 0으로 죽습니다. 실무에서는 $$G$$가 $$\log(1 - D(G(z)))$$를 최소화하는 대신 **$$-\log D(G(z))$$를 최소화**(Non-saturating loss)합니다.
2. **Mode Collapse (모드 붕괴)**: $$G$$가 데이터 전체의 다양성을 배우지 않고, $$D$$를 가장 쉽게 속이는 **특정 몇 가지 패턴만 반복 생성**하는 현상입니다(예: MNIST 0~9 중 `1`만 계속 생성).
3. **Non-convergence (불안정한 진동)**: 두 플레이어가 동시에 파라미터를 바꾸므로 경사하강법이 균형점에 수렴하지 못하고 빙빙 돌기 쉽습니다.

---

### 6.3 핵심 GAN 패밀리 총정리 (DCGAN ~ InfoGAN)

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

## Part 7. 자연어 처리(NLP): Word2Vec · Transformer · BERT

### 7.1 통계 언어모델(n-gram)에서 분산 의미 표현(Word Embedding)으로

- **통계 언어모델 (SLM / $$n$$-gram)**: 직전 $$n-1$$개 단어만 보고 다음 단어 확률을 빈도수로 추정합니다. 문맥 길이가 커지면 조합이 기하급수적으로 늘어나 **데이터 희소성(Sparsity)** 문제가 심각합니다.
- **One-hot Vector의 한계**: 어휘 수 $$V$$가 10만 개면 10만 차원 희소 벡터가 되고, `cat`과 `dog`의 내적이 0이라 단어 간 **의미적 유사도**를 전혀 표현하지 못합니다.
- **분포 가설 (Distributional Hypothesis)**: *“비슷한 문맥에 함께 등장하는 단어는 비슷한 의미를 가진다.”* 이를 저차원 실수 벡터로 압축한 것이 **Word Embedding**입니다.

---

### 7.2 Word2Vec: CBOW vs Skip-gram & Negative Sampling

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

## Part 8. Graph Neural Network (GNN)

### 8.1 왜 그래프에는 CNN과 RNN을 그대로 쓰지 못하는가?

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

## Part 9. 모델 성능 평가 지표 (Performance Measures)

### 9.1 Confusion Matrix와 정확도(Accuracy)의 함정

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

<div class="related-notes">
  <h3>시리즈 및 관련 기초 논문</h3>
  <ul>
    <li><a href="/blog/oh-deep-learning-notes/"><strong>← 딥러닝 핵심 이론 총정리 (1부): DNN · 최적화 · CNN · RNN/LSTM · Attention · VAE (1~37강)</strong></a></li>
    <li><a href="/blog/scaled-dot-product-vs-multi-head-attention/">Scaled Dot-Product Attention과 Multi-Head Attention은 무엇이 다른가</a></li>
    <li><a href="/research-feed/2026-11-10-dl-02-transformer/">Attention Is All You Need (2017): RNN을 버리고 Self-Attention으로 시퀀스를 정복한 Transformer</a></li>
    <li><a href="/research-feed/2026-11-10-dl-06-clip/">CLIP (2021): 대조학습으로 이미지와 텍스트를 하나의 임베딩 공간에 정렬하다</a></li>
  </ul>
</div>
