---
layout: feed_note
title: "Transformer (2017): 순차 읽기를 버리고 Attention 하나로 LLM·VLM·VLA 시대를 열다"
date: 2026-11-10 08:03:00 +0900
channel: foundations-dl
channel_label: "딥러닝 기초"
step: "Step 04"
order: 4
tags: ["Deep Learning", "VLA / VLM"]
image: "/images/foundations/dl-02-transformer-fig1.png"
deck: transformer
source_url: "https://arxiv.org/abs/1706.03762"
pdf_url: "https://arxiv.org/pdf/1706.03762.pdf"
prev_url: "/research-feed/2026-11-10-dl-03-deeplabv3plus/"
prev_title: "Step 03 · DeepLabV3+: Atrous Conv와 ASPP"
next_url: "/research-feed/2026-11-10-dl-03-vit/"
next_title: "Step 05 · ViT: 사진을 16×16 패치로 읽다"
summary: "문장을 앞에서부터 한 단어씩 읽던 RNN의 병목을 없애고, 모든 토큰이 서로의 관련도를 동시에 계산하는 Self-Attention(Q·K·V) 구조만으로 GPT·Gemini·ViT·VLA의 표준 백본이 된 논문입니다."
---

긴 문장을 번역할 때 앞에서부터 단어 하나만 보고 이전 내용을 머릿속 작은 메모장 하나에만 압축해 들고 가면, 문장이 길어질수록 앞부분을 까먹고 병렬 처리도 불가능합니다. 이것이 기존 RNN/LSTM의 근본 병목이었습니다.

2017년 구글 리서치(Ashish Vaswani 외)가 발표한 **Transformer**(*Attention Is All You Need*)는 순차 반복(Recurrence)을 완전히 버리고, **"모든 토큰이 다른 모든 토큰과 한 번에 직통 연결되어 중요한 정보에 집중(Attention)한다"**는 구조로 현대 AI 전체의 표준 뼈대가 되었습니다.

## 읽기 전 1분 배경지식

| 용어 | 쉬운 비유 · 한 줄 정의 |
| :--- | :--- |
| **토큰 & 임베딩 (Embedding)** | 문장을 작은 조각(토큰)으로 쪼갠 뒤, 각 토큰을 의미를 담은 숫자 벡터(예: 512차원)로 바꾼 것 |
| **내적 (Dot Product)** | 두 벡터가 얼마나 같은 방향을 보는지(관련도) 재는 곱셈 합. 값이 클수록 관련도가 높음 |
| **Softmax** | 제각각인 점수들을 **합이 1(100%)인 확률 비중**으로 바꿔 주는 함수 |
| **자기회귀 (Autoregressive)** | 정답 문장을 한 번에 만들지 않고, 방금 만든 단어를 다시 입력에 넣어 다음 단어를 하나씩 이어 쓰는 방식 |
| **경로 길이 (Path Length)** | 첫 단어의 정보가 마지막 단어까지 닿기 위해 거쳐야 하는 연산 단계 수 (RNN은 $$O(n)$$, Transformer는 **$$O(1)$$**) |

## 전체 아키텍처 한눈에 보기 (Figure 1)

![Transformer Fig 1: 인코더(왼쪽)-디코더(오른쪽) 전체 아키텍처](/images/foundations/dl-02-transformer-fig1.png)

> **Figure 1 읽는 법**: 왼쪽이 입력 문장을 이해하는 **Encoder($$N=6$$층)**, 오른쪽이 출력 문장을 한 토큰씩 생성하는 **Decoder($$N=6$$층)**입니다. 모든 서브층마다 Step 01에서 배운 ResNet의 지름길 연결(`Add & Norm`: $$\mathrm{LayerNorm}(x + \mathrm{Sublayer}(x))$$)이 감싸고 있습니다.

1. **Positional Encoding (위치 표식)**: 순차 읽기를 없앴기 때문에 `"개 → 물다 → 사람"`과 `"사람 → 물다 → 개"`를 구분할 순서 정보가 사라집니다. 그래서 각 토큰 임베딩에 사인·코사인 파형으로 만든 **위치 번호표**를 더해줍니다.
2. **Encoder (2개 서브층)**: `Multi-Head Self-Attention` → `Add & Norm` → `Feed-Forward(FFN)` → `Add & Norm`. 입력 토큰 모두가 서로를 자유롭게 참조합니다.
3. **Decoder (3개 서브층)**:
   - **Masked Self-Attention**: 학습 시 미래 정답 단어를 미리 컨닝하지 못하도록 뒤쪽 점수를 $$-\infty$$로 덮어 가립니다(Causal Mask).
   - **Cross-Attention (Encoder-Decoder Attention)**: Decoder의 질문($$Q$$)으로 Encoder가 정리해 둔 입력 문맥($$K, V$$)을 찾아옵니다.
   - **Feed-Forward(FFN)**: 각 위치의 표현을 비선형으로 다듬습니다.

## 핵심 엔진: Scaled Dot-Product & Multi-Head Attention (Figure 2)

![Transformer Fig 2: Scaled Dot-Product Attention과 Multi-Head Attention](/images/foundations/dl-02-transformer-fig2.png)

**Figure 2**의 `Q, K, V`는 **도서관 책 찾기**로 비유하면 단번에 이해됩니다.

- **Query ($$Q$$)**: 내가 지금 찾고 싶은 질문 (예: *"그것(it)이 가리키는 명사가 뭐지?"*)
- **Key ($$K$$)**: 문장 속 각 단어에 붙은 책 제목·키워드 라벨
- **Value ($$V$$)**: 실제 책 안에 담긴 내용 정보

$$\operatorname{Attention}(Q, K, V) = \operatorname{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right) V$$

{% include anim_video.html src="/assets/animations/transformer-attention.mp4" title="Scaled Dot-Product Attention: Q·K 내적 → Softmax → V 가중합" caption="직접 만든 애니메이션 (toy 예시): Query가 모든 Key와 내적해 관련도 점수를 매기고, Softmax 확률 비중으로 Value들을 섞어 문맥이 담긴 새 벡터를 만듭니다." %}

### 1) Multi-Head Attention: 왜 전문가 여러 명이 동시에 볼까?

하나의 Attention만 쓰면 한 단어가 문법적 관계와 의미적 관계를 한꺼번에 평균 내어 뭉개버립니다. Transformer는 512차원 벡터를 64차원씩 **8개 전문가(Head)**로 쪼개어 각자 다른 관점으로 관계를 찾은 뒤 결과를 합칩니다.

{% include anim_video.html src="/assets/animations/transformer-multihead.mp4" title="Multi-Head Attention: 여러 관점(부분공간)에서 관계를 병렬 포착" caption="직접 만든 애니메이션 (toy 예시): 단일 Attention 하나로는 여러 관계가 평균으로 뭉개지지만, Multi-Head는 각 Head가 서로 다른 관계에 집중한 뒤 결과를 이어 붙입니다." %}

### 2) Positional Encoding: 순차 읽기를 없앴는데 어순은 어떻게 알까?

RNN을 없애고 모든 단어를 한꺼번에 넣으면 `"개가 사람을 물었다"`와 `"사람이 개를 물었다"`를 구분하지 못합니다. 그래서 각 단어 벡터에 **자리마다 고유한 파형(사인·코사인)으로 만든 위치 번호표**를 더해줍니다.

{% include anim_video.html src="/assets/animations/transformer-positional.mp4" title="Positional Encoding: 사인·코사인 파형으로 토큰 순서를 기록" caption="직접 만든 애니메이션 (toy 예시): 서로 다른 주파수의 사인·코사인 파형을 조합해 각 자리마다 고유한 위치 지문(fingerprint)을 부여합니다." %}

### 3) Causal Masking: 번역할 때 미래 정답을 컨닝하지 않는 법

디코더가 정답 문장을 배울 때는 전체 문장을 한 번에 넣어 병렬 학습하지만, 실제 추론처럼 **앞 단어만 보고 다음 단어를 맞히도록** 뒤쪽 단어와의 연결 점수를 $$-\infty$$로 덮어 가립니다(Softmax 후 비중 `0`).

{% include anim_video.html src="/assets/animations/transformer-causal.mp4" title="Causal Masking: 미래 토큰을 -∞로 가려 자기회귀 생성을 보장" caption="직접 만든 애니메이션 (toy 예시): Decoder가 t번째 단어를 예측할 때 t+1 이후 미래 토큰과의 연결을 -∞로 막아(Softmax 후 0) 컨닝을 원천 차단합니다." %}

## 작은 숫자로 직접 따라가 보기 (Toy Example)

1. **왜 $$\sqrt{d_k}$$로 나눌까?**: $$d_k = 64$$일 때 $$q \cdot k$$의 분산은 `64`배 커집니다.
   - 나누지 않으면 점수가 `[16.0, 8.0, 0.0]`처럼 극단적으로 커져 Softmax 결과가 `[0.9997, 0.0003, 0.0]`으로 한쪽에 쏠리고 **학습 기울기가 거의 0**이 됩니다.
   - $$\sqrt{64} = 8$$로 나누면 `[2.0, 1.0, 0.0]`이 되어 Softmax가 `[0.67, 0.24, 0.09]`로 부드럽게 분포하고 학습이 안정됩니다.
2. **가중합 직관**: `"I study math hard"`에서 `"math"`의 Attention 가중치가 `[0.1, 0.6, 0.2, 0.1]`이라면, `"math"`의 새 표현은 $$0.1V_{\text{I}} + 0.6V_{\text{study}} + 0.2V_{\text{math}} + 0.1V_{\text{hard}}$$가 되어 `"study"` 문맥이 강하게 스며듭니다.

## 코드로 10초 만에 이해하기 (PyTorch)

현대 LLM과 VLA의 심장인 Scaled Dot-Product Attention은 실제로 **단 6줄의 PyTorch 코드**로 끝납니다.

```python
import math, torch

def scaled_dot_product_attention(Q, K, V, mask=None):
    d_k = Q.size(-1)
    # 1) 모든 검색어(Q)와 책 제목(K)의 유사도 점수 계산 후 √d_k로 스케일링
    scores = (Q @ K.transpose(-2, -1)) / math.sqrt(d_k)
    # 2) 디코더라면 미래 단어를 -∞로 가려 컨닝 차단
    if mask is not None:
        scores = scores.masked_fill(mask == 0, float("-inf"))
    # 3) 점수를 합이 1인 확률 비중으로 바꾸고, 책 내용(V)을 가중합!
    weights = torch.softmax(scores, dim=-1)
    return weights @ V
```

## 한눈에 보는 입출력 치트시트 & 3가지 Attention 비교

| Attention 종류 | $$Q$$ 출처 | $$K, V$$ 출처 | 목적 |
| :--- | :--- | :--- | :--- |
| **Encoder Self-Attention** | Encoder | Encoder | 입력 토큰끼리 양방향 문맥 파악 |
| **Decoder Masked Self-Attention** | Decoder | Decoder | 지금까지 생성한 과거 토큰끼리만 참조 |
| **Cross-Attention** | Decoder | Encoder | 출력을 만들 때 입력의 어느 부분을 볼지 결정 |

- **기본 스펙 (원 논문 Base)**: $$N=6$$층, $$d_{\text{model}}=512$$, $$h=8$$ heads ($$d_k=d_v=64$$), 입력 `[B, L, 512]` → 출력 `[B, L, 512]`
- 더 깊은 수식 유도는 [/blog/scaled-dot-product-vs-multi-head-attention/](/blog/scaled-dot-product-vs-multi-head-attention/) 개념 노트를 함께 참고할 수 있습니다.

## 이 논문의 한계(Caveat)와 다음 단계

- 모든 토큰 쌍을 비교하므로 시퀀스 길이 $$L$$이 길어질수록 메모리와 연산량이 **$$O(L^2)$$**로 커집니다(예: 224×224 이미지의 모든 픽셀 50,176개를 그대로 넣으면 연산 불가).
- 그럼에도 **"사진을 픽셀 하나씩이 아니라 16×16 조각(패치) 196개로 자르면 Transformer에 그대로 넣을 수 있지 않을까?"**라는 발상으로 비전 세계까지 통합한 논문이 바로 다음 Step인 **ViT**입니다.
