# Silence-Taxi
Device for InnoBase Silence-Taxi 

## Python 라이브러리 & mp3 플레이어 설치
```bash
sudo apt update
pip install keyboard
sudo apt install mpg123 -y
```

## 오디오 출력 장치 확인
외부 스피커 사용을 위해 장치 번호 확인
```bash
aplay -l
```

라즈베리파이에서 스피커 하나를 추가한 경우 ↓
```bash
**** List of PLAYBACK Hardware Devices ****
card 0: vc4hdmi0 [vc4-hdmi-0], device 0: MAI PCM i2s-hifi-0 [MAI PCM i2s-hifi-0]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
card 1: vc4hdmi1 [vc4-hdmi-1], device 0: MAI PCM i2s-hifi-0 [MAI PCM i2s-hifi-0]
  Subdevices: 1/1
  Subdevice #0: subdevice #0
card 2: Headphones [bcm2835 Headphones], device 0: bcm2835 Headphones [bcm2835 Headphones]
  Subdevices: 8/8
  Subdevice #0: subdevice #0
  Subdevice #1: subdevice #1
  Subdevice #2: subdevice #2
  Subdevice #3: subdevice #3
  Subdevice #4: subdevice #4
  Subdevice #5: subdevice #5
  Subdevice #6: subdevice #6
  Subdevice #7: subdevice #7
```

외부 스피커(bcm2835 Headphones) 사용을위해 스피커 출력 명령에서 장치명 hw:2,0로 지정
- hw:2,0 = card2, device 0

--> 추후 동일한 스피커로 배포된다면 장치명을 알기 때문에 수정없이 가능해보임

## 실행

실행 시 **root 권한**으로 실행
```bash
sudo python sound_key_test.py
```

## 동작
- 1 → key1.mp3 재생
- 2 → key2.mp3 재생
- 3 → key3.mp3 재생
- ESC → 종료
