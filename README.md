# 케이웨더 생활지수 for Home Assistant

![HACS](https://img.shields.io/badge/HACS-CUSTOM-blue.svg)
[![Latest release](https://img.shields.io/github/release/miumida/kweather.svg)](https://github.com/miumida/kweather/releases)
[![GitHub stars](https://img.shields.io/github/stars/miumida/kweather.svg?style=flat&label=stars)](https://github.com/miumida/kweather/stargazers)
[![Downloads](https://img.shields.io/github/downloads/miumida/kweather/total.svg)](https://github.com/miumida/kweather/releases)

Home Assistant용 케이웨더 생활지수 커스텀 통합 구성요소입니다.<br>
케이웨더 생활지수 페이지의 권역별 12종 생활지수를 주기적으로 가져와 센서로 제공합니다.<br>
오래전에 검은별31님께서 쓰셨던 카페글(<https://cafe.naver.com/koreassistant/809>)에서부터 시작되었습니다.<br>
케이웨더 생활지수에서 제공되는 나들이, 빨래, 세차, 불조심, 운동, 공해, 부패, 자외선, 난방, 감기, 냉방, 불쾌지수를 센서로 생성합니다.<br>


## Version history
| Version | Date        | 내용            |
| :-----: | :---------: | ------------- |
| v1.0.0    | 2020.03.03  | First version  |
| v1.1.0    | 2020.10.28  | 통합구성요소 적용  |
| v1.2.0    | 2021.04.08  | 통합구성요소 로직 수정 |
| v1.3.0    | 2022.09.24  | Renewal |
| v1.4.1    | 2026.12.31  | Renewal |

---

## 설치 방법

### Home Assistant Marketplace 설치 (권장, HA 2026.11+)
[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=miumida&repository=kweather&category=integration)

위 **Marketplace에서 열기** 배지를 클릭하거나, 아래 순서로 추가합니다.

1. Home Assistant에서 **설정 → Marketplace**로 이동합니다.
2. 사용자 지정 저장소 추가 메뉴에서 `https://github.com/miumida/kweather`를 **통합 구성요소(Integration)** 유형으로 등록합니다.
3. **케이웨더 생활지수**를 찾아 설치합니다.
4. Home Assistant를 재시작합니다.

> **구버전 Home Assistant (2024.12 ~ 2026.10)**: **HACS → 우측 상단 메뉴(⋮) → 사용자 지정 저장소**에 동일한 URL과 유형(통합 구성요소)을 추가해 설치할 수 있습니다.

### 수동 설치

1. [저장소](https://github.com/miumida/kweather)의 `custom_components/kweather` 폴더 전체를 Home Assistant 설정 디렉터리의 `<config>/custom_components/kweather` 경로로 복사합니다.
2. Home Assistant를 재시작합니다.

---

## 설정 및 옵션

### 초기 설정
1. **설정 → 기기 및 서비스 → 통합 구성요소 추가**로 이동합니다.
2. **케이웨더 생활지수**를 검색해 선택합니다.
3. 드롭다운에서 지역(`01`~`10`)을 선택하고 제출하면 API 연결을 확인한 뒤 통합이 추가됩니다.

### 지원 권역 (10개)

| 설정 코드 | API 권역 코드 | 권역명 |
| :---: | :---: | :--- |
| `01` | `11B00000` | 서울/경기 |
| `02` | `11D10000` | 강원영서 |
| `03` | `11D20000` | 강원영동 |
| `04` | `11C10000` | 충청북도 |
| `05` | `11C20000` | 충청남도 |
| `06` | `11H10000` | 경상북도 |
| `07` | `11H20000` | 경상남도 |
| `08` | `11F10000` | 전라북도 |
| `09` | `11F20000` | 전라남도 |
| `10` | `11G00000` | 제주도 |

### 옵션 항목

통합 카드의 **구성(Configure)** 버튼에서 아래 옵션을 변경할 수 있으며, 저장 시 통합이 자동으로 리로드됩니다.

| 옵션 키 | 기본값 | 설명 |
| :--- | :---: | :--- |
| `area` (지역코드) | 초기 설정값 | 조회할 권역 변경 (`01`~`10`). 변경 시 엔티티 ID의 지역코드도 자동 갱신됩니다. |
| `update_interval` (갱신 주기) | `60`분 | 폴링 간격 (10 ~ 1,440분, 5분 단위) |
| `state_mode` (센서 상태 표시 항목) | `factor` | `factor`(숫자 지수, 통계/그래프 지원) 또는 `description`(설명 텍스트) 선택 |
| `ssl_mode` (SSL 인증서 검증 모드) | `fallback` | `fallback`(인증서 오류 시 자동 우회 후 복구), `strict`(항상 엄격 검증), `ignore`(검증 안 함) |

---
## 생활지수
- 아래 표의 항목들이 지수센서로 등록됩니다.

|코드|항목|
|--------|------|
|picnic   |나들이|
|laundry  |빨래| 
|carWash  |세차| 
|fire     |불조심|
|fitness |운동|
|pollution|공해| 
|spoilage|부패| 
|uv       |자외선|
|cold  |냉방| 
|heat  |난방| 
|discomfort     |불쾌| 
|influ     |감기| 

<br><br>
## Lovelace
- button card를 통해서 조금 더 이쁘게 꾸며볼 수 있다.
- 몽쉘좋아님의 "버튼카드 + 케이웨더 생활지수" 카페 게시글(<https://cafe.naver.com/koreassistant/848>)
- 상큼한레몬님의 "케이웨더 생활지수 디자인 고민... (+ 디자인 추가)" 카페 게시글(<https://cafe.naver.com/koreassistant/853>)

<br><br>
## 참조 링크
[1] 검은별31님의 우리나라 환경에 맞는 세차센서 사용하기(<https://cafe.naver.com/koreassistant/809>)<br>
[2] 케이웨더 날씨와 미세먼지(<https://weather.kweather.co.kr/weather/life_weather>)<br>
