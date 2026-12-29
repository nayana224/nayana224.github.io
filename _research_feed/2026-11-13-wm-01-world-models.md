---
layout: feed_note
title: "World Models (2018): 눈(V)·기억상상(M)·제어기(C) 3조각으로 '꿈속에서 연습하는 AI'를 처음 만들다"
date: 2026-11-13 08:00:00 +0900
channel: foundations-wm
channel_label: "World Model 기초"
step: "Step 01"
order: 1
tags: ["World Model", "RL"]
image: "/images/foundations/wm-01-worldmodels-vmc.png"
deck: world-models
source_url: "https://arxiv.org/abs/1803.10122"
pdf_url: "https://arxiv.org/pdf/1803.10122.pdf"
prev_url: "/research-feed/2026-11-12-vla-03-pi0/"
prev_title: "VLA Track Step 04 · π0 (Pi-Zero)"
next_url: "/research-feed/2026-11-13-wm-02-dreamerv3/"
next_title: "Step 02 · DreamerV3: 디코더 없는 잠재 상상 + symlog"
summary: "복잡한 화면을 잠재 벡터 z로 압축하는 VAE(V), 미래의 z를 확률 분포로 예측하는 MDN-RNN(M), 행동을 고르는 초경량 제어기(C)를 분리해 '머릿속 꿈(Dream) 시뮬레이션'만으로 정책을 학습시키는 월드 모델 패러다임의 원조 논문입니다."
---

야구 타자가 시속 150km 공을 칠 때, 공이 눈앞에 다 온 뒤에야 반응하면 이미 늦습니다. 사람의 뇌는 공의 궤적을 미리 머릿속에서 예측하는 **내부 정신 모델(Mental Model)**을 굴려 방망이를 휘두릅니다.

2018년 David Ha와 Jürgen Schmidhuber가 발표한 **World Models**(*Recurrent World Models Facilitate Policy Evolution*, NeurIPS 2018)는 AI에게도 똑같은 **'머릿속 가상 시뮬레이터'**를 만들어 주자는 발상으로, 오늘날 Dreamer·Cosmos·WAM으로 이어지는 월드 모델 설계도를 최초로 정립했습니다.

## 읽기 전 1분 배경지식

| 용어 | 쉬운 비유 · 한 줄 정의 |
| :--- | :--- |
| **월드 모델 (World Model)** | 현재 상태와 내 행동을 보고 **"다음 순간 세상이 어떻게 바뀔지"** 예측하는 AI 머릿속 물리 시뮬레이터 |
| **VAE (변분 오토인코더)** | 고화질 그림(픽셀 수만 개)을 핵심 특징 몇십 개(**잠재 벡터 $$z$$**)로 압축했다가 다시 복원하는 압축기 |
| **MDN-RNN** | RNN(시간 기억) + Mixture Density Network(혼합 가우시안). 미래가 불확실하므로 단일 값이 아닌 **확률 분포**로 예측 |
| **잠재 공간 (Latent Space)** | 픽셀 하나하나 대신 "공 위치, 속도, 벽 거리" 같은 핵심 요약 숫자만 사는 저차원 압축 공간 |
| **진화 전략 (CMA-ES)** | 역전파(미분) 대신 파라미터 후보 여러 개를 굴려 점수가 높은 개체만 살아남기는 최적화 기법 (소형 제어기 C에 적합) |

## 핵심 원리: V · M · C 세 모듈과 '꿈속 훈련' (Agent Model Diagram)

![World Models V-M-C 아키텍처: VAE(V), MDN-RNN(M), Controller(C)의 상호작용](/images/foundations/wm-01-worldmodels-vmc.png)

> **Diagram 읽는 법**: 파란 점선 박스(`world model`) 안의 **V(눈)**와 **M(기억·상상)**이 세상을 이해하고, 바깥의 초경량 **C(반사신경)**가 그 요약 정보를 받아 행동 $$a_t$$를 고릅니다.

1. **V (`VAE`, 공간 압축기 — 눈)**:
   - `64×64×3`(= 12,288개 픽셀) 화면을 그대로 다루면 너무 무겁습니다. VAE가 현재 장면을 **딱 32개의 숫자로 요약된 잠재 벡터 $$z_t$$**로 압축합니다.
2. **M (`MDN-RNN`, 시간 예측기 — 기억과 상상)**:
   - 현재 요약 화면 $$z_t$$, 과거 기억 $$h_t$$, 선택한 행동 $$a_t$$를 보고 **다음 순간의 요약 화면 $$z_{t+1}$$을 확률 분포 $$P(z_{t+1} \mid a_t, z_t, h_t)$$로 예측**합니다.
   - **왜 확률 분포인가?**: 세상은 결정적이지 않습니다(예: 게임 속 괴물이 갑자기 불덩이를 쏠지 말지). 단일 평균값을 예측하면 화면이 흐려지지만, 확률 분포에서 샘플링하면 매번 생생하고 다양한 미래를 상상할 수 있습니다.
3. **C (`Controller`, 초경량 제어기 — 반사신경)**:
   - 복잡한 세상 이해는 V와 M이 다 끝냈으므로, C는 **단 한 줄의 단순 선형 방정식**만으로 행동을 결정합니다!

$$a_t = W_c [z_t, h_t] + b_c$$

4. **꿈속에서 훈련하기 (Training Inside a Dream)**:
   - V와 M이 물리 법칙을 배우고 나면 **실제 환경(VizDoom)을 꺼버리고**, M이 만들어내는 가상 꿈속에서만 C를 수만 번 훈련시킨 뒤 실제 환경에 투입해 단번에 고득점을 냈습니다.

{% include anim_video.html src="/assets/animations/world-models-dream.mp4" title="World Models (2018): V·M·C 구조와 실제 환경 OFF 후 꿈속 훈련 루프" caption="직접 만든 애니메이션 (toy 예시): V(VAE)가 화면을 32차원 z로 압축하고 M(MDN-RNN)이 다음 상태 분포를 배운 뒤, 실제 환경을 끄고 M↔C 꿈속 루프만으로 제어기 C를 고속 훈련합니다." %}

## 작은 숫자로 파라미터 압축 효과 확인하기 (Toy Example)

CarRacing 환경에서 입력을 비교해 보면 V·M·C 분리의 위력이 단번에 보입니다.
- **원본 이미지**: `64 × 64 × 3 = 12,288`개 숫자
- **V 압축 후 ($$z_t$$)**: **32개** 숫자 (**384배 압축!**)
- **M 기억 ($$h_t$$)**: **256개** 숫자
- **제어기 C 파라미터 수**: 입력 `32 + 256 = 288` × 행동 `3`(핸들·가속·브레이크) + 편향 `3` = **겨우 867개!** (수백만 파라미터짜리 신경망 대신 867개 숫자만 CMA-ES로 최적화하면 끝납니다.)

## 한눈에 보는 입출력 치트시트

| 모듈 | 입력 | 출력 | 학습 방법 |
| :--- | :--- | :--- | :--- |
| **V (VAE)** | 실제 RGB 프레임 `[64, 64, 3]` | 잠재 벡터 $$z_t \in \mathbb{R}^{32}$$ | 무작위 주행 데이터로 재구성 손실 학습 |
| **M (MDN-RNN)** | $$(z_t, a_t, h_t)$$ | 다음 잠재 분포 $$P(z_{t+1})$$, 새 기억 $$h_{t+1}$$ | 실제 다음 장면이 나올 확률을 높이는 학습 |
| **C (Controller)** | $$[z_t, h_t]$$ | 행동 $$a_t$$ | **꿈속(M)에서 여러 후보 중 고득점만 남기는 진화 방식(CMA-ES)** |

## 이 논문의 한계(Caveat)와 다음 단계

- **꿈속 치팅(Exploiting Dream Flaws)**: C가 너무 똑똑해지면 실제 물리 법칙이 아니라 **월드 모델 M의 버그(허점)**를 악용해 꿈속에서만 점수를 따고 실제 환경에서는 실패할 수 있습니다(저자들은 온도 $$\tau$$를 높여 꿈을 더 어렵고 불확실하게 만들어 완화).
- **분리 학습의 한계**: V·M·C를 따로따로 1회성으로 학습해서, 복잡한 장기 작업(예: 마인크래프트)에서는 새로운 영역을 탐험하며 월드 모델을 계속 업데이트할 수 없었습니다.
- V·M과 Actor-Critic을 **엔드투엔드 온라인 루프로 통합하고, 하이퍼파라미터 튜닝 0번으로 150개 환경을 정복한** 진화판이 바로 다음 Step인 **DreamerV3**입니다!
