---
layout: note
title: "Depth 카메라는 거리를 어떻게 재는가 — Stereo, Structured Light, ToF로 이해하기"
date: 2026-12-21
library_type: concept
blog_category: "Research"
deck: depth-camera
category: Concepts & Theory
category_ko: 개념 & 이론
category_en: Concepts & Theory
topic: 3D Vision
topic_ko: 3D Vision
topic_en: 3D Vision
summary: "로봇을 위한 3D Vision 시리즈 1편. Depth 카메라를 삼각측량(Passive·Active Stereo, Structured Light)과 비행시간(iToF, dToF) 두 계열로 나누고, 각 방식이 거리를 계산하는 원리와 오차가 생기는 이유를 2개의 애니메이션과 함께 정리합니다."
source_language: ko
---

<div class="note-callout note-callout-primary">
  <strong>핵심 요약</strong>
  <p>Depth 카메라는 크게 두 가지 방법으로 거리를 잰다. <b>삼각측량</b>은 "같은 점이 두 시점에서 얼마나 어긋나 보이는가"로, <b>ToF(Time-of-Flight)</b>는 "빛이 다녀오는 데 얼마나 걸렸는가"로 거리를 계산한다. 이 차이 때문에 삼각측량은 거리가 멀어질수록 오차가 <b>거리의 제곱</b>으로 커지고, ToF는 <b>다중 반사·위상 모호성</b> 같은 다른 종류의 오차를 가진다.</p>
</div>

이 글은 **로봇을 위한 3D Vision** 시리즈의 첫 편이다.

Depth 카메라를 쓰다 보면 "depth도 캘리브레이션해야 한다"는 말을 듣게 된다. 그런데 무엇을, 왜 맞춰야 하는지는 **그 카메라가 거리를 어떻게 재는지**를 알아야 이해된다. 그래서 시리즈는 측정 원리부터 시작한다.

<div class="hierarchy-block">
  <div class="hierarchy-level"><span class="hierarchy-label">PART 1 · 지금 글</span><strong>Depth 카메라는 거리를 어떻게 재는가</strong><p>Stereo, Structured Light, ToF의 원리와 오차 특성</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 2</span><strong>카메라 모델과 Intrinsic 캘리브레이션</strong><p>픽셀이 3D 광선이 되기까지</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 3</span><strong>좌표계와 변환</strong><p>동차변환 행렬과 프레임 표기법</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 4</span><strong>Depth 캘리브레이션</strong><p>공장 보정과 현장 보정, depth 오차 모델</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 5</span><strong>Depth–RGB 정합</strong><p>depth와 컬러가 어긋나는 이유</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 6</span><strong>Eye-in-Hand와 Eye-to-Hand</strong><p>Hand-eye 캘리브레이션과 AX = XB</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">PART 7</span><strong>오차는 어떻게 쌓이는가</strong><p>픽셀에서 그리퍼 끝까지의 오차 사슬</p></div>
</div>

---

## 1. Depth 카메라가 답하는 질문

일반 카메라는 픽셀마다 **"이 방향에서 어떤 색의 빛이 왔는가"**를 기록한다. 방향은 알지만 그 방향으로 **얼마나 멀리** 있는지는 모른다.

Depth 카메라는 여기에 한 가지를 더한다. 픽셀마다 **"그 방향으로 얼마나 떨어져 있는가"**를 함께 준다.

거리를 알아내는 방법은 크게 두 가지다.

<!-- paper-figure:depth-taxonomy -->
<figure class="paper-figure">
 <div class="paper-figure-frame"><div class="paper-figure-canvas">
 <svg viewBox="0 0 760 330" role="img" aria-label="Depth sensing taxonomy: triangulation and time of flight">
  <defs><marker id="dtA" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#7d858c"/></marker></defs>
  <text x="24" y="28" class="fig-kicker">DEPTH SENSING</text>
  <rect x="290" y="44" width="180" height="50" rx="3" class="fig-box-accent"/>
  <text x="380" y="75" class="fig-label">Depth 측정</text>
  <path d="M340 94 L190 140" class="fig-arrow" marker-end="url(#dtA)"/>
  <path d="M420 94 L570 140" class="fig-arrow" marker-end="url(#dtA)"/>
  <rect x="90" y="146" width="200" height="56" rx="3" class="fig-box"/>
  <text x="190" y="172" class="fig-label">삼각측량</text>
  <text x="190" y="192" class="fig-small">"얼마나 어긋나 보이나"</text>
  <rect x="470" y="146" width="200" height="56" rx="3" class="fig-box"/>
  <text x="570" y="172" class="fig-label">Time-of-Flight</text>
  <text x="570" y="192" class="fig-small">"얼마나 걸렸나"</text>
  <path d="M150 202 L70 248" class="fig-arrow" marker-end="url(#dtA)"/>
  <path d="M190 202 L190 248" class="fig-arrow" marker-end="url(#dtA)"/>
  <path d="M230 202 L310 248" class="fig-arrow" marker-end="url(#dtA)"/>
  <rect x="14" y="254" width="116" height="52" rx="3" class="fig-box-soft"/>
  <text x="72" y="277" class="fig-small">Passive Stereo</text>
  <text x="72" y="295" class="fig-small">카메라 2대</text>
  <rect x="134" y="254" width="116" height="52" rx="3" class="fig-box-soft"/>
  <text x="192" y="277" class="fig-small">Active Stereo</text>
  <text x="192" y="295" class="fig-small">+ 무늬 투사</text>
  <rect x="254" y="254" width="116" height="52" rx="3" class="fig-box-soft"/>
  <text x="312" y="277" class="fig-small">Structured Light</text>
  <text x="312" y="295" class="fig-small">카메라 + 프로젝터</text>
  <path d="M540 202 L500 248" class="fig-arrow" marker-end="url(#dtA)"/>
  <path d="M600 202 L640 248" class="fig-arrow" marker-end="url(#dtA)"/>
  <rect x="430" y="254" width="140" height="52" rx="3" class="fig-box-soft"/>
  <text x="500" y="277" class="fig-small">Indirect ToF</text>
  <text x="500" y="295" class="fig-small">위상차로 계산</text>
  <rect x="580" y="254" width="140" height="52" rx="3" class="fig-box-soft"/>
  <text x="650" y="277" class="fig-small">Direct ToF · LiDAR</text>
  <text x="650" y="295" class="fig-small">시간을 직접 측정</text>
 </svg></div></div>
 <figcaption><strong>Figure 1.</strong> Depth 카메라는 기하학으로 거리를 푸는 삼각측량 계열과, 빛의 왕복 시간으로 거리를 푸는 Time-of-Flight 계열로 나눌 수 있다.</figcaption>
</figure>

<div class="compare-grid">
  <div class="compare-card">
    <span class="concept-kicker">GEOMETRY</span>
    <h3>삼각측량</h3>
    <p>떨어진 두 시점에서 같은 점을 보면, 가까운 점일수록 두 시점 사이에서 위치가 많이 어긋나 보인다. 이 어긋남으로 거리를 계산한다. 손가락을 눈앞에 두고 한쪽 눈씩 감아 보면 손가락이 크게 움직이는 것과 같은 원리다.</p>
  </div>
  <div class="compare-card">
    <span class="concept-kicker">TIME</span>
    <h3>Time-of-Flight</h3>
    <p>빛을 쏘고 반사되어 돌아오기까지의 시간을 잰다. 빛의 속도는 알고 있으므로 시간만 알면 거리가 나온다. 박쥐나 초음파 센서와 같은 발상을 빛으로 하는 것이다.</p>
  </div>
</div>

---

## 2. 삼각측량의 공통 원리: Z = f·b / d

Passive Stereo, Active Stereo, Structured Light는 장비 구성은 다르지만 **같은 식**으로 거리를 계산한다.

두 시점(카메라 두 대, 또는 카메라와 프로젝터)이 **baseline** \\( b \\)만큼 떨어져 있다고 하자. 한 점이 두 시점에서 보이는 위치 차이를 **disparity** \\( d \\)(픽셀 단위), 카메라의 초점거리를 \\( f \\)(픽셀 단위)라고 하면 깊이 \\( Z \\)는 다음과 같다.

\\[
Z = \frac{f \cdot b}{d}
\\]

식이 말하는 것은 단순하다.

- 가까운 점은 두 시점에서 많이 어긋나 보인다 → \\( d \\)가 크다 → \\( Z \\)가 작다.
- 먼 점은 거의 같은 위치에 보인다 → \\( d \\)가 작다 → \\( Z \\)가 크다.

{% include anim_video.html src="/assets/animations/depth-triangulation.mp4" title="삼각측량: 표면이 멀어질수록 disparity가 줄고, 같은 측정 오차가 더 큰 깊이 오차가 된다" caption="프로젝터가 쏜 점이 표면에 닿으면 카메라 센서의 한 위치(d)에 맺힌다. 표면이 멀어질수록 d가 작아지고, Z = f·b/d 곡선은 오른쪽 아래로 갈수록 완만해진다. 그래서 d를 같은 양만큼 잘못 읽어도 멀리 있는 점에서 깊이 오차가 훨씬 크게 나타난다." %}

### 왜 멀수록 부정확해지는가

센서가 disparity를 아무리 잘 찾아도 **서브픽셀 수준의 오차** \\( \delta d \\)는 남는다. 위 식을 \\( d \\)로 미분하면 이 오차가 깊이 오차로 어떻게 번지는지 알 수 있다.

\\[
\delta Z \approx \frac{Z^2}{f \cdot b}\,\delta d
\\]

<div class="note-callout">
  <strong>거리 2배 → 깊이 오차 약 4배</strong>
  <p>깊이 오차는 거리의 <b>제곱</b>에 비례한다. 그래서 삼각측량 방식 카메라는 가까운 거리에서 정밀하고, 멀어지면 빠르게 거칠어진다. 같은 거리라면 baseline \( b \)가 길수록, 초점거리 \( f \)(해상도)가 클수록 오차가 줄어든다.</p>
</div>

Intel RealSense의 튜닝 문서도 depth RMS 오차를 바로 이 관계로 설명한다. 평평한 벽을 찍어 평면 fitting 오차를 재면, 그 값이 거리의 제곱 × 서브픽셀 오차 / (초점거리 × baseline)에 맞게 커진다.

이 식은 시리즈 4편(Depth 캘리브레이션)에서 다시 쓴다. **\\( f \\)와 \\( b \\)가 조금만 틀어져도 모든 깊이 값이 같이 틀어지기 때문이다.**

---

## 3. Passive Stereo: 카메라 두 대로 보기

가장 기본적인 형태는 사람의 두 눈처럼 **카메라 두 대**를 나란히 두는 것이다.

<div class="flow-diagram">
  <div class="flow-step">왼쪽 · 오른쪽 이미지 촬영</div>
  <div class="flow-arrow">↓</div>
  <div class="flow-step">Rectification<small>두 이미지의 같은 행이 같은 높이를 보도록 정렬</small></div>
  <div class="flow-arrow">↓</div>
  <div class="flow-step">Stereo Matching<small>왼쪽 픽셀과 같은 점을 오른쪽 같은 행에서 찾기</small></div>
  <div class="flow-arrow">↓</div>
  <div class="flow-step">Disparity → Depth<small>Z = f·b / d</small></div>
</div>

핵심 작업은 **"왼쪽 이미지의 이 점이 오른쪽 이미지의 어디인가"**를 찾는 매칭이다. 매칭은 주변 무늬(텍스처)를 비교해서 한다.

<div class="compare-grid">
  <div class="compare-card"><h3>강점</h3><p>빛을 쏘지 않으므로 햇빛 아래 야외에서도 동작한다. 거리 제한이 비교적 적다.</p></div>
  <div class="compare-card"><h3>약점</h3><p>흰 벽, 단색 테이블처럼 <b>무늬가 없는 면</b>에서는 매칭할 단서가 없어 깊이가 비거나 틀린다. 반복 무늬에서도 잘못 매칭되기 쉽다.</p></div>
</div>

---

## 4. Active Stereo: 무늬를 직접 뿌려 주기

Passive Stereo의 약점은 "무늬가 없으면 매칭이 안 된다"는 것이다. 그렇다면 **무늬를 직접 뿌려 주면** 된다.

Active Stereo는 카메라 두 대에 **적외선(IR) 패턴 프로젝터**를 더한다. 프로젝터가 장면 전체에 점무늬를 뿌리면, 흰 벽에도 매칭할 단서가 생긴다. Intel RealSense D400 시리즈가 대표적인 예다.

<div class="note-callout">
  <strong>Active Stereo와 Structured Light는 다르다</strong>
  <p>둘 다 프로젝터가 무늬를 뿌리지만 프로젝터의 역할이 다르다. Active Stereo에서 프로젝터는 <b>텍스처를 더해 주는 조명</b>일 뿐이고, 거리는 여전히 <b>카메라 두 대</b>의 disparity로 계산한다. 그래서 무늬의 정확한 모양을 몰라도 되고, 프로젝터가 꺼져도(텍스처만 충분하면) 동작한다.</p>
</div>

햇빛이 강하면 IR 무늬가 묻히지만, 그때는 Passive Stereo처럼 장면 자체의 텍스처로 동작할 수 있다. 실내외를 오가는 로봇에 자주 쓰이는 이유다.

---

## 5. Structured Light: 프로젝터는 거꾸로 된 카메라

Structured Light는 카메라 한 대와 **프로젝터** 한 대로 삼각측량을 한다.

핵심 아이디어는 이렇다. 카메라는 "3D 점 → 픽셀"로 빛을 **받고**, 프로젝터는 "픽셀 → 3D 방향"으로 빛을 **보낸다**. 방향만 반대일 뿐 기하학적으로는 같은 구조다. 그래서 프로젝터를 **거꾸로 된 카메라**로 보고, 카메라–프로젝터 쌍을 스테레오 카메라처럼 다룰 수 있다.

<div class="concept-grid">
  <div class="concept-card"><span class="concept-kicker">STEP 1</span><h3>알고 있는 패턴 투사</h3><p>프로젝터는 어떤 패턴을 어느 방향으로 쐈는지 정확히 안다</p></div>
  <div class="concept-card"><span class="concept-kicker">STEP 2</span><h3>카메라로 관측</h3><p>표면의 모양에 따라 패턴이 휘거나 밀려 보인다</p></div>
  <div class="concept-card"><span class="concept-kicker">STEP 3</span><h3>대응점 찾기(디코딩)</h3><p>카메라 픽셀마다 "프로젝터의 몇 번째 열에서 온 빛인가"를 알아낸다</p></div>
  <div class="concept-card"><span class="concept-kicker">STEP 4</span><h3>삼각측량</h3><p>카메라 광선과 프로젝터 광선의 교점 = 3D 점</p></div>
</div>

Active Stereo와 달리 여기서는 **패턴 자체가 측정의 일부**다. 그래서 프로젝터의 내부 파라미터와 카메라–프로젝터 사이의 위치·자세를 정확히 알아야 한다. 이것이 구조광 카메라에서 "depth 캘리브레이션"이 빠질 수 없는 이유다.

### 패턴을 어떻게 설계하는가

<div class="compare-grid">
  <div class="compare-card">
    <span class="concept-kicker">SPATIAL CODING</span>
    <h3>한 장으로 끝내기</h3>
    <p>점무늬(speckle) 같은 패턴 한 장을 쏘고, 작은 영역의 무늬 배치로 위치를 알아낸다. 한 번에 찍으므로 <b>움직이는 물체</b>에 강하지만, 해상도와 정밀도는 낮은 편이다. 1세대 Kinect, 스마트폰 얼굴 인식용 dot projector가 이런 방식이다.</p>
  </div>
  <div class="compare-card">
    <span class="concept-kicker">TEMPORAL CODING</span>
    <h3>여러 장으로 정밀하게</h3>
    <p>Gray code 줄무늬나 위상이 조금씩 밀린 사인파 무늬(phase shifting)를 <b>여러 장</b> 연달아 쏜다. 픽셀마다 시간에 따른 밝기 변화로 위치를 정밀하게 디코딩한다. 정밀도가 높아 산업용 3D 스캐너에서 많이 쓰지만, 촬영 중 물체가 움직이면 결과가 깨진다.</p>
  </div>
</div>

### 구조광이 약한 상황

- **강한 햇빛**: 투사한 패턴보다 주변광이 훨씬 밝으면 패턴이 보이지 않는다.
- **거울 같은 광택면**: 빛이 한 방향으로 튕겨 나가 카메라에 패턴이 맺히지 않거나 엉뚱한 곳에 맺힌다.
- **반투명한 표면**: 빛이 표면 안으로 들어가 퍼진 뒤 나온다(subsurface scattering). 패턴이 흐려지고 중심이 밀려서, 깊이가 실제보다 **안쪽으로** 측정되는 경향이 생긴다. 피부, 왁스, 많은 식품이 이런 재질이다.
- **가려짐**: 카메라와 프로젝터가 떨어져 있으므로, 프로젝터 빛은 닿지만 카메라에서는 안 보이는 영역(또는 그 반대)이 생긴다. 이런 곳은 깊이가 빈다.

---

## 6. Time-of-Flight: 빛이 다녀온 시간을 잰다

ToF 카메라는 거리를 **시간**으로 잰다. 빛이 거리 \\( d \\)를 왕복하는 데 걸리는 시간이 \\( t \\)라면 다음과 같다.

\\[
d = \frac{c \cdot t}{2}
\\]

문제는 빛이 너무 빠르다는 것이다. 1 m를 왕복하는 데 약 6.7 ns가 걸린다. 1 mm 차이는 약 6.7 ps다. 이 시간을 재는 방법에 따라 ToF는 두 가지로 나뉜다.

### 6-1. Indirect ToF: 위상차로 시간을 간접 측정

Indirect ToF(iToF)는 시간을 직접 재지 않는다. 대신 밝기를 주파수 \\( f \\)로 빠르게 깜빡이는(**변조된**) 빛을 쏘고, 돌아온 빛의 파형이 보낸 파형보다 얼마나 **밀렸는지(위상차 \\( \Delta\varphi \\))**를 잰다. 이런 방식을 AMCW(Amplitude Modulated Continuous Wave)라고 하며, Azure Kinect의 depth 카메라도 이 원리를 쓴다.

왕복 시간이 길수록 위상이 더 밀리므로 거리는 위상차에 비례한다.

\\[
d = \frac{c}{4\pi f}\,\Delta\varphi
\\]

{% include anim_video.html src="/assets/animations/depth-tof-phase.mp4" title="Indirect ToF: 위상차로 거리를 읽고, 두 주파수로 모호성을 푼다" caption="벽이 멀어질수록 받은 빛의 위상이 더 밀려 다이얼 바늘이 돈다. 100 MHz 변조에서는 1.5 m(= c/2f)마다 바늘이 한 바퀴 돌아 0.40 m와 1.90 m를 구분할 수 없다. 75 MHz 주파수를 하나 더 쓰면 두 바늘의 조합이 달라져 두 거리를 구분할 수 있다." %}

<div class="note-callout">
  <strong>위상은 한 바퀴(2π)를 넘으면 처음으로 돌아온다</strong>
  <p>위상차는 0~2π 범위로만 측정된다. 그래서 \( d = c/2f \)를 넘으면 거리가 처음부터 다시 시작하는 것처럼 보인다. 이 거리를 <b>모호 거리(unambiguous range)</b>라고 한다. 100 MHz라면 약 1.5 m다. 주파수를 높이면 같은 위상 오차가 더 작은 거리 오차가 되어 정밀해지지만, 모호 거리는 짧아진다. 그래서 실제 iToF 카메라는 <b>여러 주파수</b>로 측정한 뒤 결과를 조합해 모호성을 푼다. 위 예시의 100 MHz와 75 MHz 조합은 6 m까지 겹치지 않는다.</p>
</div>

### 6-2. Direct ToF: 시간을 직접 측정

Direct ToF(dToF)는 아주 짧은 **펄스**를 쏘고, 광자가 돌아오는 순간을 SPAD(Single-Photon Avalanche Diode) 같은 고감도 검출기로 직접 잡는다. 같은 측정을 수없이 반복해 도착 시간의 히스토그램을 만들고, 그 정점을 왕복 시간으로 쓴다.

자율주행용 LiDAR와 스마트폰의 LiDAR 스캐너가 이 계열이다. 위상 모호성 문제가 없어 먼 거리까지 재기 쉽지만, 아주 정밀한 시간 측정 회로가 필요하다.

### ToF가 약한 상황

<div class="hierarchy-block">
  <div class="hierarchy-level"><span class="hierarchy-label">MULTIPATH</span><strong>다중 반사</strong><p>빛이 벽 모서리나 바닥에 한 번 더 튕긴 뒤 돌아오면 경로가 길어져 실제보다 멀게 측정된다. 오목한 구석에서 특히 심하다.</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">FLYING PIXEL</span><strong>경계의 떠 있는 점</strong><p>물체 경계 픽셀에는 앞의 물체와 뒤의 배경에서 온 빛이 섞인다. 결과적으로 둘 사이 허공에 점이 생긴다.</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">REFLECTIVITY</span><strong>반사율과 재질</strong><p>검은 면은 돌아오는 빛이 적어 노이즈가 커지고, 반투명한 면은 빛이 안에서 퍼져 경로가 길어진다.</p></div>
  <div class="hierarchy-level"><span class="hierarchy-label">TEMPERATURE</span><strong>온도와 시간 지연</strong><p>광원과 회로의 지연이 온도에 따라 변해 거리 전체가 조금씩 밀린다. 그래서 켠 직후에는 값이 흔들릴 수 있다.</p></div>
</div>

삼각측량과 비교하면 오차의 성격이 다르다. ToF 오차는 기하학(baseline)이 아니라 **신호의 세기와 노이즈**에 주로 좌우되므로, 거리가 늘어날 때 삼각측량처럼 거리 제곱으로 급격히 커지지는 않는다. 대신 근거리 정밀도는 정교한 구조광 스캐너보다 낮은 경우가 많다.

---

## 7. 한눈에 비교하기

| | Passive Stereo | Active Stereo | Structured Light | Indirect ToF | Direct ToF / LiDAR |
| --- | --- | --- | --- | --- | --- |
| **측정하는 것** | 두 카메라의 disparity | 두 카메라의 disparity | 카메라–프로젝터의 disparity | 변조광의 위상차 | 펄스의 왕복 시간 |
| **거리에 따른 오차** | 거리² 로 증가 | 거리² 로 증가 | 거리² 로 증가 | 상대적으로 완만 | 상대적으로 완만 |
| **무늬 없는 면** | 약함 | 강함 | 강함 | 강함 | 강함 |
| **햇빛 아래** | 강함 | 보통 (텍스처로 버팀) | 약함 | 약~보통 | 보통~강함 |
| **움직이는 물체** | 강함 | 강함 | 한 장 방식은 강함, 여러 장 방식은 약함 | 보통 (여러 장 조합) | 강함 |
| **대표 약점** | 매칭 실패 | 원거리 노이즈 | 광택·반투명면, 주변광 | 다중 반사, flying pixel | 비용, 해상도 |
| **대표 예** | ZED 계열 | RealSense D400 | Kinect v1, 산업용 3D 스캐너 | Kinect v2, Azure Kinect | 자율주행 LiDAR, 스마트폰 LiDAR |

표의 강함·약함은 방식의 일반적인 경향이다. 같은 방식이라도 제품 설계(광원 세기, 필터, 알고리즘)에 따라 달라진다.

---

## 8. 그래서 캘리브레이션은 무엇을 맞추는가 (미리 보기)

거리를 재는 원리가 다르면 **틀어질 수 있는 것**도 다르다. 이것이 시리즈 4편에서 다룰 depth 캘리브레이션의 출발점이다.

<div class="concept-grid">
  <div class="concept-card"><span class="concept-kicker">STEREO</span><h3>카메라 ↔ 카메라</h3><p>두 카메라의 intrinsic과 둘 사이의 위치·자세(baseline 포함). Rectification이 조금만 틀어져도 매칭과 깊이가 같이 틀어진다.</p></div>
  <div class="concept-card"><span class="concept-kicker">STRUCTURED LIGHT</span><h3>카메라 ↔ 프로젝터</h3><p>프로젝터를 "거꾸로 된 카메라"로 보고 intrinsic과 카메라–프로젝터 extrinsic을 구한다.</p></div>
  <div class="concept-card"><span class="concept-kicker">TOF</span><h3>위상 · 시간 오프셋</h3><p>회로 지연에 의한 거리 오프셋, 거리별 주기적 오차, 온도 보정, 픽셀별 편차를 보정한다.</p></div>
  <div class="concept-card"><span class="concept-kicker">ALL</span><h3>Intrinsic과 좌표 연결</h3><p>어떤 방식이든 픽셀을 3D 광선으로 바꾸는 intrinsic(2편)과, 그 점을 로봇 좌표로 옮기는 변환(3·6편)이 필요하다.</p></div>
</div>

---

## 정리

| 개념 | 한 문장으로 |
| --- | --- |
| **삼각측량** | 두 시점에서 같은 점이 어긋나 보이는 정도(disparity)로 거리를 계산한다 |
| **Z = f·b / d** | 삼각측량 계열의 공통 식. 멀수록 disparity가 작아진다 |
| **δZ ∝ Z²** | 같은 disparity 오차라도 거리가 2배면 깊이 오차는 약 4배 |
| **Active Stereo** | 프로젝터는 텍스처를 더하는 조명일 뿐, 거리는 카메라 두 대로 계산 |
| **Structured Light** | 알고 있는 패턴을 쏘고, 프로젝터를 거꾸로 된 카메라로 써서 삼각측량 |
| **Indirect ToF** | 변조된 빛의 위상차로 왕복 시간을 간접 측정. 모호 거리 c/2f가 있다 |
| **Direct ToF** | 펄스의 왕복 시간을 직접 측정. LiDAR가 대표적 |

<div class="note-callout note-callout-primary">
  <strong>핵심 관계</strong>
  <p><b>측정 원리 → 오차가 생기는 방식 → 캘리브레이션해야 하는 대상</b>. Depth 카메라를 고르거나 보정하기 전에, 먼저 그 카메라가 "어긋남"을 재는지 "시간"을 재는지부터 확인하자.</p>
</div>

### 자가점검 질문

<details>
<summary>1. Structured Light에서 "두 번째 카메라" 역할을 하는 것은 무엇인가?</summary>
<p>프로젝터다. 프로젝터는 픽셀에서 3D 방향으로 빛을 보내는 "거꾸로 된 카메라"로 모델링할 수 있어서, 카메라–프로젝터 쌍이 스테레오 카메라처럼 삼각측량을 한다.</p>
</details>

<details>
<summary>2. 삼각측량 방식에서 물체까지 거리가 2배가 되면 깊이 오차는 대략 몇 배가 되는가?</summary>
<p>약 4배다. δZ ≈ Z² / (f·b) · δd 이므로 깊이 오차는 거리의 제곱에 비례한다.</p>
</details>

<details>
<summary>3. Active Stereo의 프로젝터와 Structured Light의 프로젝터는 무엇이 다른가?</summary>
<p>Active Stereo에서는 텍스처를 더해 주는 조명일 뿐이고 거리는 카메라 두 대로 계산한다. Structured Light에서는 패턴과 프로젝터의 기하학이 측정의 일부라서 프로젝터 자체를 캘리브레이션해야 한다.</p>
</details>

<details>
<summary>4. 100 MHz로 변조하는 iToF 카메라 앞 2.0 m에 물체가 있다. 주파수 하나만 쓰면 몇 m로 착각할 수 있는가?</summary>
<p>모호 거리는 c/2f = 1.5 m이므로 2.0 − 1.5 = 0.5 m로 읽힐 수 있다. 그래서 여러 주파수를 조합한다.</p>
</details>

<details>
<summary>5. 반투명한 표면은 구조광과 ToF 각각에서 어떤 오차를 만드는가?</summary>
<p>두 방식 모두 빛이 표면 안으로 들어가 퍼진 뒤 나오는 것이 문제다. 구조광에서는 패턴이 흐려지고 중심이 밀려 대응점이 틀어지고, ToF에서는 빛의 경로가 길어져 실제보다 멀게 측정되는 경향이 생긴다.</p>
</details>

## References

- [J. Geng, "Structured-light 3D surface imaging: a tutorial," Advances in Optics and Photonics 3(2), 128–160 (2011)](https://doi.org/10.1364/AOP.3.000128)
- [B. Li et al., "High-accuracy, high-speed 3D structured light imaging techniques and potential applications to intelligent robotics," Int. J. Intelligent Robotics and Applications (2017)](https://engineering.purdue.edu/ZhangLab/publications/papers/2017-JIRA-tutorial.pdf)
- [L. Keselman et al., "Intel RealSense Stereoscopic Depth Cameras," CVPR Workshops (2017)](https://arxiv.org/abs/1705.05548)
- [Intel RealSense — Subpixel Linearity Improvement for D400 Series (white paper)](https://www.intelrealsense.com/wp-content/uploads/2019/07/White_Paper_on_Subpixel_Linearity_Improvement-1.pdf)
- [Microsoft — Azure Kinect DK depth camera](https://learn.microsoft.com/azure/kinect-dk/depth-camera)
- [Analog Devices — Time of Flight System Design, Part 1: System Overview](https://www.analog.com/en/resources/analog-dialogue/articles/time-of-flight-system-design-part-1-system-overview.html)
