# 02. 노이즈와 디테일

Indoor1과 고ISO ColorChecker RAW에서 같은 ROI를 정해 비교한다.

1. BNR을 끈 기준과 켠 기준을 비교한다.
2. BNR의 spatial/range 표준편차를 하나씩 변경한다.
3. 2DNR의 `wts`를 낮음/기준/높음으로 비교한다.
4. Sharpen의 `sharpen_strength`를 낮음/기준/높음으로 비교한다.
5. NR을 강하게 한 뒤 Sharpen을 높였을 때 노이즈 재증폭과 halo를 관찰한다.

평가는 평탄 영역의 노이즈 표준편차, 에지 영역의 선명도, halo 유무를 함께
기록한다. 노이즈 감소만 보고 최적값을 정하지 않는다.
