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

<br><br>
## Installation
### Manual
- HA 설치 경로 아래 custom_components 에 파일을 넣어줍니다.<br>
  `<config directory>/custom_components/kweather/__init__.py`<br>
  `<config directory>/custom_components/kweather/manifest.json`<br>
  `<config directory>/custom_components/kweather/sensor.py`<br>
- configuration.yaml 파일에 설정을 추가합니다.<br>
- Home-Assistant 를 재시작합니다<br>
### HACS
- HACS > SETTINGS 메뉴 선택
- ADD CUSTOM REPOSITORY에 'https://github.com/miumida/kweather' 입력하고 Category에 'integration' 선택 후, 저장
- HACS > INTEGRATIONS 메뉴 선택 후, 검색하여 설치

<br><br>
## Usage
### Custom Integration
- 구성 > 통합구성요소 > 통합구성요소 추가하기 > K-Weather 생활지수 선택 > 지역(area) 입력후, 확인.
<br><br>
### 지역코드(area)
- 아래 표를 참고하여 지역코드를 적습니다.

|코드|지역|
|--|-------|
|01|서울/경기|
|02|강원영서 |
|03|강원영동 |
|04|충청북도 |
|05|충청남도 |
|06|경상북도 |
|07|경상남도 |
|08|전라북도 |
|09|전라남도 |
|10|제주도|

<br><br>
### 생활지수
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

#### Thanks your support!
<a href="https://www.buymeacoffee.com/miumida" target="_blank"><img src="https://www.buymeacoffee.com/assets/img/custom_images/white_img.png" alt="Buy Me A Coffee"></a>

[hacs-shield]: https://img.shields.io/badge/HACS-CUSTOM-blue.svg
