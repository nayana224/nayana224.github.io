---
source_url: "http://arxiv.org/abs/2612.04051v1"
pdf_url: "https://arxiv.org/pdf/2612.04051.pdf"
image: "/images/research-feed/2026-12-04-2612_04051-fig1.png"
layout: feed_note
title: "내비게이션 없는 로봇에 결승선과 페이스메이커를: VLA의 장기 조작을 혁신한 PACE"
date: 2026-12-04 04:33:33 +0900
channel: research-papers
channel_label: "Research Papers"
tags: ["Manipulation", "VLA / VLM"]
summary: "2026년 12월 2일 공개된 PACE는 VLA 모델 내부에 최종 목표 상태(Foresight Anchor)를 상상하고 작업 진행률(Progress)을 직접 주입하여 장기 조작(Long-horizon Manipulation)을 수행하는 프레임워크입니다. LIBERO 98.7%, 실로봇 74%의 성공률을 기록했으나, 복잡한 비선형 경로에서의 진행률 투영 왜곡 가능성에 대한 추가 검증이 필요합니다."
---

마라톤을 달릴 때 결승선이 어디인지 모르고, 내가 지금 전체 코스의 10%를 왔는지 90%를 왔는지 알지 못한 채 눈앞의 한 걸음만 보고 달린다면 어떻게 될까요? 조금만 장애물을 만나거나 헛발질을 해도 계획이 완전히 무너지고 말 것입니다. 기존의 시각-언어-행동(VLA, Vision-Language-Action) 로봇 파운데이션 모델들이 딱 이런 상태였습니다. 여러 단계를 거쳐야 하는 장기 조작(Long-horizon) 작업을 할 때, 현재 자신이 작업을 얼마나 완료했는지, 앞서 계획한 만큼 전진했는지에 대한 '페이스(Pace) 감각'이 전혀 없었습니다.

2026년 12월 2일 발표된 논문 **"PACE: Progress Actively-internalized Conditioning Execution for Long-horizon Manipulation"**([arXiv:2612.04051v1](http://arxiv.org/abs/2612.04051v1))은 이 문제를 정면으로 해결합니다. 외부 보상 모델에 의존하거나 단순 보조 지표로만 진행률을 예측하던 방식에서 벗어나, 로봇 내부에서 직접 '상상한 최종 목표(Foresight)'를 앵커로 삼고 과거-현재-미래의 진행률을 행동 디코더에 능동적으로 주입(Conditioning)하는 새로운 아키텍처를 제안했습니다.

![PACE 전체 개요: 최종 목표 상상(Foresight), 진행률 조건화, 시뮬레이션 및 실로봇 성능 검증](/images/research-feed/2026-12-04-2612_04051-fig1.png)

---

## 블록 ① 핵심 컨셉: 결승선을 상상하고 진행률을 주입하다

![PACE 논문 메타데이터 및 핵심 연구 방향](/images/research-feed/2026-12-04-2612_04051-fig1-block1.png)

기존 VLA 모델들은 긴 작업을 수행할 때 "지금 작업이 잘 진행 중인가?", "중간에 멈췄는가?", "어딘가에서 실패했는가?"를 인지하지 못했습니다. 기존 연구들이 진행률을 예측하려 시도했으나, 이는 행동 생성과 별개로 겉도는 '방관자 지표'에 불과했습니다. 게다가 "작업이 끝난 상태"가 무엇인지 명확한 기준이 없으니 진행률 추정 자체가 흔들릴 수밖에 없었습니다.

PACE는 이를 세 가지 유기적 단계로 해결합니다:

1. **Foresight-anchored Progress (목표 앵커 기반 진행률)**: 
   - VLM 백본이 시작 이미지($$O_0$$)와 자연어 지시문을 보고, 작업이 끝났을 때의 '상상된 목표(Imagined Goal, $$O_{goal}$$)' 임베딩을 먼저 예측합니다.
   - 잠재 공간(Latent Space)에서 시작점($$O_0$$)부터 목표점($$O_{goal}$$)으로 이어지는 방향 벡터를 기준으로 삼고, 현재 관측값($$O_t$$)을 기하학적으로 정사영(Projection)하여 현재 진행률($$p_{cur}$$)을 도출합니다.
2. **Perceive History, Commit to Future (과거 인지 및 미래 확약)**:
   - 로봇은 단순히 현재 상태만 보지 않습니다. 직전 스텝에서 얼마나 전진했는지 나타내는 '과거 진행률(History progress)', '현재 진행률(Current progress)', 그리고 다음 스텝에서 얼만큼 나아가겠다고 약속하는 '미래 확약 진행률(Committed Progress)'을 묶어 상태를 정의합니다.
3. **Action Decoder 직접 주입**:
   - 예측된 진행률 정보가 단순한 모니터링용이 아니라 Action Decoder의 입력 조건으로 직접 들어가 로봇의 다음 행동(Trajectory) 생성을 직접 가이드합니다.

---

## 블록 ② 세부 구조 및 실험 결과: 오차 감지와 압도적 성능

![PACE의 3단계 파이프라인과 벤치마크 및 실로봇 성능 비교](/images/research-feed/2026-12-04-2612_04051-fig1-block2.png)

PACE의 또 다른 영리한 메커니즘은 **일관성 자가 감사(Consistency Self-auditing)** 기능입니다. 로봇이 "다음 스텝에 이만큼 진행하겠다"고 약속한 확약 진행률($$\text{Committed}$$)과 실제 행동 후 관측된 진행률($$\text{Actual}$$)의 차이를 비교합니다. 만약 물체를 놓치거나 헛손질을 했다면 두 값 사이에 갭이 발생하므로, 별도의 무거운 외부 검사 모델 없이도 가벼운 연산만으로 실패를 즉각 감지하고 재시도할 수 있습니다.

### 정량적 검증 결과
논문은 시뮬레이션(LIBERO, SimplerEnv)과 실제 로봇 환경(단일 팔 및 듀얼 암) 전반에서 PACE를 검증했습니다:
- **LIBERO 벤치마크**: **98.7%**의 성공률을 기록하며 OpenVLA(76.5%), $$\pi_0$$(93.9%), GR00T N1(94.2%) 등 최신 SOTA 모델들을 큰 격차로 제쳤습니다.
- **SimplerEnv**: 49%를 달성하여 OpenVLA(4%), $$\pi_0$$(47%) 대비 높은 제어 성능을 입증했습니다.
- **실세계 로봇 조작(Real-world Manipulation)**: 테이블 정리(Table Sorting), 컵 쌓기(Cup Stacking), 수건 접기(Towel Folding), 블록 분해(Block Disassembly) 등 고난도 과제에서 **단일 암 82%**(베이스라인 17~61%), **듀얼 암 66%**(베이스라인 5~37%), **전체 평균 74%**의 작업 성공률을 달성했습니다.

### 확인된 한계점 (Caveat)
- 잠재 공간 상에서 시작점과 상상된 목표점 사이의 선형 투영(Geometric Projection)을 통해 진행률을 계산하므로, 중간 과정에서 큰 우회나 복잡한 역동작이 필요한 비선형 궤적(Non-linear Trajectory) 작업의 경우 진행률 수치가 일시적으로 왜곡될 가능성이 존재합니다.
- 초기 지시문으로부터 최종 목표 이미지 임베딩을 상상(Foresight Prediction)하는 VLM의 환각(Hallucination) 위험에 대한 강인성은 작업 환경의 시각적 복잡성에 따라 영향을 받을 수 있습니다.

---

## 내 로봇 시스템에 적용할 포인트

1. **내부 진행률 피드백 루프 구축**:
   - VLA 정책을 배포할 때 단순 관측값-액션 매핑 대신, 모델이 스스로 예측한 진행률(Progress Token 또는 Scalar)을 디코더의 입력 프롬프트나 Cross-Attention 조건으로 결합해 장기 태스크의 이탈을 방지할 수 있습니다.
2. **경량 실패 감지기(Failure Detector) 설계**:
   - 복잡한 비전 기반 성공 판별기를 따로 띄우지 않고, PACE의 '약속된 전진량(Committed)'과 '실제 전진량(Actual)'의 델타값을 임계치 기반으로 모니터링하여 즉각적인 롤백 및 재시도 트리거로 활용할 수 있습니다.
3. **목표 지향적 프리트레이닝 데이터 파이프라인**:
   - DROID, Bridge, BC-Z 등의 오픈 데이터셋 구축 시, 에피소드의 시작-현재-종료 프레임을 기하학적으로 정렬하여 VLM 백본이 태스크 종료 시점을 미리 상상(Foresight Pretraining)하도록 파인튜닝 구조를 차용할 수 있습니다.
