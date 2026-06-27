# 00. 기준 출력과 RAW 이해

## 완료 조건

- 기본 테스트가 통과한다.
- ColorChecker, 실내, 실외 장면의 기준 출력을 생성한다.
- RAW가 `2592×1536`, `uint16`, 실제 유효 범위 10-bit(`0..1023`)임을 확인한다.
- GRBG Bayer 배열에서 각 위치가 어떤 색 샘플인지 설명한다.

## 실험

1. `config/configs.yml`로 ColorChecker 기준 출력을 만든다.
2. Indoor1과 Outdoor1의 동봉 설정으로 각각 기준 출력을 만든다.
3. `sensor_info.bayer_pattern`만 `rggb`로 바꾸어 색 이상을 관찰한다.
4. `sensor_info.bit_depth`는 RAW 로딩 dtype에도 영향을 주므로, 틀린 값에서
   단순 화질 열화가 아니라 reshape/범위 오류가 생길 수 있음을 확인한다.

기준 결과는 `study/results/`에 두고, 재현 명령과 관찰만 Git에 기록한다.
