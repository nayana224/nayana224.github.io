---
layout: feed_note
title: "Diffusion Policy (2023): 노이즈에서 로봇 궤적을 조각해 '여러 정답 경로'를 자연스럽게 다루다"
date: 2026-11-12 08:01:00 +0900
channel: foundations-vla
channel_label: "VLA / VLM 기초"
step: "Step 02"
order: 2
tags: ["VLA / VLM", "Manipulation"]
image: "/images/foundations/vla-01-diffusion-fig2.png"
source_url: "https://arxiv.org/abs/2303.04137"
pdf_url: "https://arxiv.org/pdf/2303.04137.pdf"
prev_url: "/research-feed/2026-11-12-vla-00-act/"
prev_title: "Step 01 · ACT: Action Chunking과 시간 앙상블"
next_url: "/research-feed/2026-11-12-vla-02-openvla/"
next_title: "Step 03 · OpenVLA: 7B 오픈소스 VLA 표준"
summary: "장애물을 왼쪽으로 피해도, 오른쪽으로 피해도 정답인 다중 모드(Multimodal) 로봇 조작 문제에서 일반 회귀 신경망이 평균(충돌)을 출력하던 한계를, Diffusion 모델의 단계적 노이즈 제거(Denoising)로 돌파한 핵심 논문입니다."
---

책상 한가운데 놓인 T자 블록을 밀어 목표 위치에 맞추는 작업을 생각해 봅시다. 시연자 A는 **블록의 왼쪽**으로 돌아서 밀었고, 시연자 B는 **오른쪽**으로 돌아서 밀었습니다. 둘 다 완벽한 정답입니다.

그런데 일반 신경망(MSE 손실 함수)으로 이 두 시연을 함께 학습시키면 어떻게 될까요? 왼쪽 정답과 오른쪽 정답의 **정중앙 평균값**을 계산해서, 블록을 옆으로 피하지 않고 **정면으로 들이받아 버립니다.** 2023년 컬럼비아대·TRI·MIT 공동 연구진(Cheng Chi 외)이 발표한 **Diffusion Policy**(*Visuomotor Policy Learning via Action Diffusion*, RSS 2023)는 이미지 생성 AI(Stable Diffusion)의 확산 원리를 로봇 행동 생성에 가져와 이 문제를 완벽하게 해결했습니다.

## 읽기 전 1분 배경지식

| 용어 | 쉬운 비유 · 한 줄 정의 |
| :--- | :--- |
| **다중 모드 분포 (Multimodal Distribution)** | 같은 상황에서도 정답이 1개가 아니라 **2개 이상(왼쪽 우회 / 오른쪽 우회)** 존재하는 확률 분포 |
| **MSE 손실 (평균 제곱 오차)** | 정답들과의 거리 제곱을 최소화하는 손실. 정답이 여러 개면 수학적으로 **정중앙 평균값**을 출력하게 만듦 |
| **확산 모델 (Diffusion / DDPM)** | 학습 때는 정답에 노이즈를 섞어 **'얼마나 노이즈가 섞였나'를 맞히고**, 추론 때는 순수 노이즈에서 조금씩 깎아 정답을 조각하는 생성 모델 |
| **Receding Horizon Control ($$T_p, T_a$$)** | 앞으로 $$T_p$$스텝 궤적을 통째로 예측한 뒤 앞쪽 $$T_a$$스텝만 실행하고 다시 카메라를 보고 재계획하는 폐루프 방식 |
| **FiLM 조건부 주입** | 카메라 관측 특징을 이용해 1D CNN(U-Net) 각 층의 스케일·이동($$\gamma x + \beta$$)을 조절하는 조건 주입 기법 |

## 핵심 원리: 무작위 노이즈에서 매끄러운 궤적 1개 조각하기 (Figure 2)

![Diffusion Policy Fig 2: 관측 시퀀스 입력, Action Sequence Denoising 과정, CNN 및 Transformer 백본 구조](/images/foundations/vla-01-diffusion-fig2.png)

> **Figure 2 읽는 법**: 왼쪽 아래가 순수 노이즈 $$A_t^K$$에서 매끄러운 궤적 $$A_t^0$$로 조각되는 과정, 가운데 `(a)`가 관측 시퀀스($$T_o$$) → 행동 예측($$T_p$$) → 일부 실행($$T_a$$) 루프, 오른쪽 `(b)-(c)`가 노이즈 예측 엔진인 **1D U-Net(CNN)**과 **Transformer** 버전입니다.

1. **학습 단계 (노이즈 맞히기)**:
   - 사람 시연 행동 덩어리 $$A^0$$에 무작위 노이즈(종 모양 정규분포) $$\varepsilon^k$$를 더합니다.
   - 신경망 $$\varepsilon_\theta(O_t, A^0 + \varepsilon^k, k)$$가 카메라 화면 $$O_t$$와 오염된 궤적을 보고 **섞인 노이즈 $$\varepsilon^k$$를 정확히 예측**하도록 훈련합니다.
2. **추론 단계 ($$K \to 0$$ 단계적 노이즈 제거)**:
   - 완전히 무작위인 노이즈 점 구름 $$A_t^K$$에서 출발합니다.
   - $$K$$번 반복하며 신경망이 예측한 노이즈를 조금씩 빼주면($$A_t^K \to A_t^{K-1} \to \dots \to A_t^0$$), 시작 노이즈에 따라 왼쪽 혹은 오른쪽 중 **딱 하나의 일관되고 충돌 없는 경로**로 수렴합니다!
3. **Action Horizon과 U-Net/Transformer 백본**:
   - Step 01(ACT)과 마찬가지로 1스텝이 아닌 미래 **$$T_p$$스텝 궤적(예: 16스텝)**을 한꺼번에 생성하고 앞 **$$T_a$$스텝(예: 8스텝)**만 실행합니다.
   - 노이즈 제거 엔진으로 앞서 딥러닝 트랙에서 배운 **1D U-Net(CNN + FiLM)** 또는 **Transformer(Cross-Attention)** 두 버전을 제시했습니다.

{% include anim_video.html src="/assets/animations/diffusion-policy.mp4" title="Diffusion Policy: MSE 평균 충돌 vs 노이즈 제거(K→0) 우회 궤적 조각" caption="직접 만든 애니메이션 (toy 예시): 왼쪽 일반 MSE 회귀는 (-1 + +1)/2 = 0으로 장애물에 정면 충돌하지만, 오른쪽 Diffusion Policy는 K→0 노이즈 제거를 통해 충돌 없는 우회 경로 1개로 선명하게 수렴합니다." %}

## 작은 숫자로 직접 따라가 보기 (Toy Example)

장애물 바로 앞에서 왼쪽 우회 시연이 $$a_{\text{left}} = -1.0$$, 오른쪽 우회 시연이 $$a_{\text{right}} = +1.0$$이라고 합시다.
1. **MSE 손실이 내는 최적 예측 $$\hat{a}$$**:
   $$\mathcal{L}(\hat{a}) = (\hat{a} - (-1))^2 + (\hat{a} - 1)^2 = 2\hat{a}^2 + 2$$
   이 식의 최솟값은 **$$\hat{a} = 0.0$$** → 장애물 한가운데로 정면 충돌!
2. **Diffusion Policy**: 정답이 모여 있는 '계곡 방향'을 배우므로, 초기 노이즈가 `+0.2` 쪽에 떨어지면 오른쪽 골짜기(`+1.0`)로 굴러가고, `-0.2` 쪽에 떨어지면 왼쪽 골짜기(`-1.0`)로 굴러가 **절대 중간(0.0)에 멈추지 않습니다.**

## 코드로 10초 만에 이해하기 (PyTorch)

Diffusion Policy의 **학습(노이즈 맞히기)**과 **추론(노이즈 깎아내기)**은 아래처럼 깔끔하게 대칭을 이룹니다.

```python
import torch
import torch.nn.functional as F

def diffusion_train_loss(noise_net, obs, clean_actions, alpha_bar):
    # 1) 정답 행동 덩어리에 무작위 노이즈를 섞음
    noise = torch.randn_like(clean_actions)
    k = torch.randint(0, len(alpha_bar), (obs.size(0),))
    a_bar = alpha_bar[k].view(-1, 1, 1)
    noisy_actions = a_bar.sqrt() * clean_actions + (1 - a_bar).sqrt() * noise
    # 2) 카메라 화면(obs)과 오염된 행동을 보고 "얼마나 노이즈가 섞였는지" 맞히기!
    pred_noise = noise_net(obs, noisy_actions, k)
    return F.mse_loss(pred_noise, noise)

@torch.no_grad()
def diffusion_sample(noise_net, obs, shape, K=20, step_size=0.15):
    actions = torch.randn(shape)                  # 완전한 무작위 노이즈에서 출발
    for k in reversed(range(K)):                  # K -> 0 반복하며 노이즈를 조금씩 깎아냄
        actions = actions - step_size * noise_net(obs, actions, k)
    return actions                                # 충돌 없는 깔끔한 궤적 1개 완성!
```

## 한눈에 보는 입출력 치트시트

| 항목 | 내용 |
| :--- | :--- |
| **입력** | 최근 $$T_o$$스텝 카메라 이미지 + 로봇 상태 $$O_t$$, 현재 노이즈 궤적 $$A_t^k$$, 디노이징 스텝 $$k$$ |
| **핵심 구조** | 조건부 1D U-Net (FiLM) 또는 Transformer 기반 노이즈 예측망 $$\varepsilon_\theta$$ |
| **출력** | 깨끗한 미래 $$T_p$$스텝 연속 행동 시퀀스 $$A_t^0$$ (이 중 $$T_a$$스텝 실행) |
| **대표 성과** | 12개 시뮬레이션·실물 벤치마크에서 기존 모방학습 대비 **평균 +46.9% 성공률 향상** |

## 이 논문의 한계(Caveat)와 다음 단계

- Diffusion Policy는 특정 작업의 손기술은 탁월하지만, **언어 지시나 처음 보는 물체에 대한 상식(일반화 능력)**이 없습니다. *"보라색 가지를 그릇에 담아줘"* 같은 지시를 이해하려면 거대 언어·비전 모델(VLM)의 두뇌가 필요합니다.
- 사전학습된 시각 눈(**DINOv2 + SigLIP**)과 거대 언어 모델(**Llama 2 7B**)을 결합해 **언어로 지시하는 범용 오픈소스 VLA** 시대를 연 논문이 바로 다음 Step인 **OpenVLA**입니다.
