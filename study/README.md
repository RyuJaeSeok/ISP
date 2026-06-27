# Infinite-ISP 화질 튜닝 실습

이 디렉터리는 원본 ISP 알고리즘을 수정하기 전에 설정값만 바꾸며 결과를
관찰하기 위한 학습 공간이다. 실험은 항상 **한 번에 하나의 변수만** 바꾼다.

## 시작하기

저장소 루트에서 다음 명령을 실행한다.

```bash
conda activate ISP
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
pytest
python tools/run_experiment.py \
  --name baseline-colorchecker \
  --config config/configs.yml
```

현재 로컬의 `ISP` 환경은 Python 3.12이며 런타임 의존성이 설치되어 있다.
원본 README의 기준 버전은 Python 3.9.12이므로, 호환성 문제가 발견되면
알고리즘을 수정하기 전에 Python 버전 차이인지 먼저 확인한다.

결과 이미지, 실행에 사용한 설정, RGB 히스토그램, 변경값은
`study/results/<실험 이름>/`에 생성된다. 이 폴더는 Git에 커밋하지 않는다.
대신 `study/notes/experiment-template.md`를 복사하여 관찰과 결론을 기록한다.

다른 제공 RAW를 사용할 때는 RAW와 설정이 함께 들어 있는 `in_frames/normal/data`
폴더를 사용한다.

```bash
python tools/run_experiment.py \
  --name indoor-baseline \
  --config in_frames/normal/data/Indoor1_2592x1536_10bit_GRBG-configs.yml \
  --raw-dir in_frames/normal/data
```

## 한 변수 변경하기

`--set 섹션.키=값` 형식으로 YAML 값을 덮어쓴다. 값은 YAML 문법으로 해석된다.

```bash
# BLC의 Red offset만 30으로 변경
python tools/run_experiment.py \
  --name blc-r-offset-30 \
  --config config/configs.yml \
  --set black_level_correction.r_offset=30

# 수동 White Balance
python tools/run_experiment.py \
  --name wb-red-1-8 \
  --config config/configs.yml \
  --set white_balance.is_auto=false \
  --set white_balance.r_gain=1.8
```

잘못된 Bayer pattern이나 bit depth 실험은 의도적으로 비정상 결과 또는 실행
오류를 만들 수 있다. 원본 설정을 수정하지 말고 반드시 이 실행 도구의
`--set`을 사용한다.

## 권장 순서

1. `00-baseline-and-raw.md`: 기준 출력, Bayer/bit depth
2. `01-brightness-and-color.md`: BLC, Digital Gain, WB/AWB, CCM, Gamma/OECF
3. `02-noise-and-detail.md`: BNR, 2DNR, Sharpen
4. `03-3a-and-final-tuning.md`: AE/AWB 피드백과 장면별 프리셋

각 주제는 `study/<topic>` 브랜치에서 진행하고, 설정 또는 노트 단위로 작게
커밋한다. 생성된 결과 대신 재현 명령과 해석을 커밋한다.
