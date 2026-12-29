---
layout: feed_note
title: "DeepLabV3+ (2018): 구멍 뚫린 필터(Atrous Conv)와 ASPP로 넓은 문맥과 날카로운 경계를 동시에 잡다"
date: 2026-11-10 08:02:00 +0900
channel: foundations-dl
channel_label: "딥러닝 기초"
step: "Step 03"
order: 3
tags: ["Deep Learning", "3D Vision"]
image: "/images/foundations/dl-03-deeplabv3plus-fig1.png"
deck: deeplabv3plus
source_url: "https://arxiv.org/abs/1802.02611"
pdf_url: "https://arxiv.org/pdf/1802.02611.pdf"
prev_url: "/research-feed/2026-11-10-dl-02-unet/"
prev_title: "Step 02 · U-Net: Encoder-Decoder와 Skip Connection"
next_url: "/research-feed/2026-11-10-dl-02-transformer/"
next_title: "Step 04 · Transformer: Attention Is All You Need"
summary: "Atrous Convolution(확장 합성곱)과 다중 스케일 ASPP로 강한 의미 문맥을 뽑고, 간결한 Decoder로 저수준 공간 경계를 복원해 CNN 기반 시맨틱 세그멘테이션의 정점을 찍은 논문입니다."
---

거리 사진 한 장에는 화면 절반을 채우는 **넓은 도로**와 몇 픽셀밖에 안 되는 **멀리 있는 보행자**가 함께 들어 있습니다. 하나의 고정된 시야(Receptive Field)만 보면 큰 물체는 부분만 보여서 헷갈리고, 작은 물체는 주변 배경에 묻혀 버립니다.

2018년 구글 리서치(Liang-Chieh Chen 외)가 발표한 **DeepLabV3+**(*Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation*, ECCV 2018)는 **여러 시야를 동시에 보는 ASPP(Encoder)**와 **U-Net의 경계 복원 아이디어(경량 Decoder)**를 결합해 두 마리 토끼를 모두 잡았습니다.

## 읽기 전 1분 배경지식

| 용어 | 쉬운 비유 · 한 줄 정의 |
| :--- | :--- |
| **수용 영역 (Receptive Field)** | 출력 픽셀 1개를 결정할 때 신경망이 원본 이미지에서 한 번에 바라보는 시야 크기 |
| **Atrous Conv (확장 합성곱)** | 3×3 필터의 가중치 9개 사이에 빈칸(구멍, rate)을 띄워 **파라미터 증가 없이** 더 넓게 보는 합성곱 |
| **Output Stride (OS)** | 입력 해상도를 Encoder 출력에서 몇 배 줄였는가 (예: `512 → 32`이면 `OS = 16`). 작을수록 선명하지만 무거움 |
| **ASPP** | 같은 특징 맵에 서로 다른 확장 비율(`rate = 6, 12, 18`) 필터를 병렬로 적용해 다중 스케일 문맥을 합치는 모듈 |
| **Depthwise Separable Conv** | 일반 합성곱을 공간 필터링(채널별 3×3)과 채널 섞기(1×1)로 **분리**해 연산량을 대폭 줄이는 경량 기법 |

## 왜 기존 방식은 한계가 있었을까?

![DeepLabV3+ Fig 1: (a) Spatial Pyramid Pooling, (b) Encoder-Decoder, (c) 제안 구조 비교](/images/foundations/dl-03-deeplabv3plus-fig1.png)

> **Figure 1 읽는 법**: 왼쪽 `(a)`는 기존 DeepLabV3(마지막에 한 번에 16배 확대 → 경계 뭉개짐), 가운데 `(b)`는 U-Net형 Encoder-Decoder(점진적 복원 → 경계 우수), 오른쪽 `(c)`가 둘을 합친 **DeepLabV3+**입니다.

- **해상도 트레이드오프**: 다운샘플링을 많이 하면(`OS=32`) 계산은 빠르고 의미 추상화는 좋아지지만 물체 경계가 뭉개집니다. 반대로 고해상도를 끝까지 유지하면(`OS=8`) 경계는 선명하지만 메모리와 연산량이 폭증합니다.
- 기존 DeepLabV3는 ASPP 덕분에 의미 이해는 강했지만, 마지막 출력을 단순 **16배 확대(부드럽게 늘리기, Bilinear Upsampling)**로만 키워 물체 테두리가 흐렸습니다.

## 핵심 원리: Atrous Conv · ASPP · 경량 Decoder

1. **Atrous Convolution (구멍 뚫린 3×3 필터)**: 해상도를 무리하게 줄이지 않고도 `rate`만 키우면 똑같은 9개 파라미터로 `3×3 → 5×5 → 7×7`까지 시야가 넓어집니다.
2. **ASPP (Atrous Spatial Pyramid Pooling)**: 하나의 특징 맵을 `1×1 Conv`, `rate=6`, `rate=12`, `rate=18`, `Image-level Global Pooling` 5갈래로 동시에 통과시킨 뒤 이어 붙입니다(Concat). 작은 물체부터 넓은 배경까지 한 번에 잡힙니다.
3. **간결한 Decoder (U-Net보다 훨씬 가볍게)**: DeepLabV3 Encoder가 이미 강력한 의미 정보를 만들었으므로, Decoder는 복잡한 다단계 구조 대신 **딱 한 번의 결합**만 수행합니다.
   - Encoder 출력(`OS=16`)을 **×4 업샘플링**
   - Backbone 초반의 **Low-level 경계 특징**을 `1×1 Conv`로 **48채널**로 압축 (너무 많으면 의미 특징을 압도해 버림)
   - 둘을 **Concat** → `3×3 Conv × 2`로 경계 다듬기 → 마지막 **×4 업샘플링**으로 원본 크기 복원!
4. **Modified Aligned Xception 백본**: 모든 Max Pooling을 stride가 있는 Depthwise Separable Conv로 교체해 연산 효율과 `OS` 제어 자유도를 높였습니다.

{% include anim_video.html src="/assets/animations/deeplab-atrous.mp4" title="DeepLabV3+ Atrous Conv 시야 확장과 ASPP 병렬 구조" caption="직접 만든 애니메이션 (toy 예시): 가중치 9개는 그대로 둔 채 rate만 1→2→3으로 벌려 시야를 7×7까지 넓히고, ASPP의 병렬 다중 스케일 문맥과 Low-level 경계를 경량 Decoder에서 결합합니다." %}

## 작은 숫자로 직접 따라가 보기 (Toy Example)

입력이 `512 × 512` 이미지라고 가정해 봅시다.
1. **Output Stride 계산**: Encoder 출력이 `32 × 32`라면 $$\text{OS} = 512 / 32 = 16$$입니다. (만약 `16 × 16`이면 `OS = 32`.)
2. **OS=8 vs OS=16+Decoder 효율 비교 (원 논문 ResNet-101, PASCAL VOC val)**:

| 설정 | mIoU | 연산량 (Multiply-Adds) | 해석 |
| :--- | :--- | :--- | :--- |
| `OS=16` (단순 16배 확대, DeepLabV3) | 77.21% | 81.02B | 기준선 (경계 흐림) |
| `OS=8` (해상도 2배 유지, Decoder 없음) | 78.51% | **276.18B** (3.4배 폭증!) | 연산 비용이 너무 비쌈 |
| **`OS=16 + 경량 Decoder` (DeepLabV3+)** | **78.85%** | **101.28B** (+25%만 증가) | **훨씬 적은 연산으로 더 높은 정확도!** |
| `OS=8 + 경량 Decoder` | 79.35% | 297.92B | 최고 성능 (연산 여유 시) |

## 코드로 10초 만에 이해하기 (PyTorch)

PyTorch에서 Atrous Convolution은 따로 새 함수를 짤 필요 없이 일반 `nn.Conv2d`에 **`dilation=rate` 옵션 하나만 넣으면** 바로 구현됩니다.

```python
import torch
import torch.nn as nn

class SimpleASPP(nn.Module):
    def __init__(self, in_ch, out_ch=256):
        super().__init__()
        # 똑같은 3×3 필터인데 dilation(구멍 간격)만 6, 12, 18로 다르게 병렬 배치!
        self.b1 = nn.Conv2d(in_ch, out_ch, kernel_size=1)
        self.b2 = nn.Conv2d(in_ch, out_ch, kernel_size=3, padding=6,  dilation=6)
        self.b3 = nn.Conv2d(in_ch, out_ch, kernel_size=3, padding=12, dilation=12)
        self.b4 = nn.Conv2d(in_ch, out_ch, kernel_size=3, padding=18, dilation=18)
        self.fuse = nn.Conv2d(out_ch * 4, out_ch, kernel_size=1)

    def forward(self, x):
        multi_scale = torch.cat([self.b1(x), self.b2(x), self.b3(x), self.b4(x)], dim=1)
        return self.fuse(multi_scale)  # 작은 물체~큰 배경 문맥을 하나로 압축
```

## 한눈에 보는 입출력 치트시트 & CNN 세그멘테이션 비교

| 항목 | U-Net (2015) | DeepLabV3+ (2018) |
| :--- | :--- | :--- |
| **핵심 무기** | 대칭 Encoder-Decoder + 다단계 Skip Concat | Atrous Conv + **ASPP(다중 스케일)** + 경량 Decoder |
| **다중 스케일 대응** | 해상도 피라미드에 의존 | 병렬 `rate = 6, 12, 18` + Global Pool로 명시적 포착 |
| **Decoder 비용** | Encoder와 대칭으로 비교적 무거움 | 저수준 48ch + 3×3 Conv 2층으로 매우 가벼움 |
| **대표 활용** | 의료 영상 분할, Diffusion 모델 백본 | 자율주행·로봇 실외/실내 시맨틱 세그멘테이션 |

## 이 논문의 한계(Caveat)와 다음 단계

- Atrous Conv로 시야를 크게 넓혔지만, CNN 계열은 여전히 고정된 격자 모양의 필터 위에서 동작하기 때문에 **이미지 속 임의의 두 물체 사이의 자유로운 관계**나 **언어 명령과 이미지의 직접적인 결합**에는 구조적 한계가 있습니다.
- 공간적 이웃 관계에 묶이지 않고 **모든 토큰이 서로 직통으로 대화하는 완전히 새로운 패러다임**이 바로 다음 Step인 **Transformer**입니다.
