#!/usr/bin/env python3
import keyboard
import os
import time
import shutil
import subprocess
from pathlib import Path

# 설정
AUDIO_DEVICE = "hw:2,0"
USB_MOUNT_PATHS = ["/media/sih-sch", "/mnt", "/media"]
REQUIRED_FILES = ["key1.mp3", "key2.mp3", "key3.mp3"]
WORK_DIR = os.path.dirname(os.path.abspath(__file__))
USB_CHECK_INTERVAL = 1.0  # USB 체크 간격 (초)

# USB 상태 추적 변수
current_usb_paths = set()  # 현재 연결된 USB 경로들
processed_usb_paths = set()  # 현재 세션에서 이미 처리한 USB 경로들

# 키와 mp3 파일 매핑
SOUND_MAP = {
    "1": "key1.mp3",
    "2": "key2.mp3",
    "3": "key3.mp3"
}

def play_sound(mp3_file):
    """mp3 파일을 재생하는 함수"""
    try:
        file_path = os.path.join(WORK_DIR, mp3_file) if not os.path.isabs(mp3_file) else mp3_file
        if os.path.exists(file_path):
            print(f"Playing: {file_path}")
            subprocess.Popen([
                "mpg123", "-a", AUDIO_DEVICE, file_path
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            print(f"File not found: {file_path}")
    except Exception as e:
        print(f"Error playing {mp3_file}: {e}")

def find_usb_devices():
    """연결된 USB 디바이스 경로들을 찾는 함수"""
    usb_paths = []
    
    for mount_base in USB_MOUNT_PATHS:
        if os.path.exists(mount_base):
            try:
                for item in os.listdir(mount_base):
                    item_path = os.path.join(mount_base, item)
                    if os.path.isdir(item_path):
                        usb_paths.append(item_path)
            except PermissionError:
                continue
    
    return usb_paths

def check_files_on_usb():
    """USB에서 필요한 파일들을 찾는 함수 (새로 삽입되거나 재삽입된 USB만)"""
    global current_usb_paths, processed_usb_paths
    
    new_usb_paths = set(find_usb_devices())
    
    # 새로 삽입된 USB 찾기 (이전에 없었던 경로)
    newly_inserted = new_usb_paths - current_usb_paths
    
    # 재삽입된 USB 찾기 (뽑혔다가 다시 꽂힌 것들)
    # 현재 연결된 USB 중에서 이전에 처리했던 것들을 재처리 대상에서 제외
    reinserted = new_usb_paths & (processed_usb_paths - current_usb_paths)
    
    # USB 상태 업데이트
    current_usb_paths = new_usb_paths
    
    # 처리할 USB 목록 (새로 삽입 + 재삽입)
    usb_to_check = newly_inserted | reinserted
    
    for usb_path in usb_to_check:
        print(f"Checking USB: {usb_path}")
        found_files = {}
        
        for required_file in REQUIRED_FILES:
            file_path = os.path.join(usb_path, required_file)
            if os.path.exists(file_path):
                found_files[required_file] = file_path
        
        # 모든 필요한 파일이 발견되면
        if len(found_files) == len(REQUIRED_FILES):
            print(f"Found all files on USB: {usb_path}")
            processed_usb_paths.add(usb_path)  # 처리됨으로 표시
            return found_files
        else:
            print(f"Required files not found on USB: {usb_path}")
    
    return None

def copy_files_from_usb(file_paths):
    """USB에서 작업 디렉토리로 파일들을 복사하는 함수"""
    try:
        print("Copying files from USB...")
        for filename, source_path in file_paths.items():
            dest_path = os.path.join(WORK_DIR, filename)
            shutil.copy2(source_path, dest_path)
            print(f"Copied: {source_path} -> {dest_path}")
        return True
    except Exception as e:
        print(f"Error copying files: {e}")
        return False

def check_local_files():
    """work-dir에 필요한 파일들이 있는지 확인"""
    for required_file in REQUIRED_FILES:
        file_path = os.path.join(WORK_DIR, required_file)
        if not os.path.exists(file_path):
            return False
    return True

def wait_for_initial_files():
    """초기 파일들을 확보하는 함수 (로컬 우선, 없으면 USB 대기)"""
    global current_usb_paths, processed_usb_paths
    
    print("Checking for sound files...")
    
    # 1. 로컬에 파일이 있는지 확인
    if check_local_files():
        print("Found all files locally. Ready to start!")
        # 현재 연결된 USB들을 상태에 반영 (초기화)
        current_usb_paths = set(find_usb_devices())
        processed_usb_paths.clear()  # 초기에는 처리된 USB 없음
        return True
    
    # 2. 로컬에 없으면 USB에서 찾기
    print("Local files not found. Checking USB...")
    
    # 초기 상태 설정
    current_usb_paths.clear()
    processed_usb_paths.clear()
    
    usb_files = check_files_on_usb()
    if usb_files:
        if copy_files_from_usb(usb_files):
            play_sound("update_done.mp3")
            return True
    
    # 3. USB에도 없으면 대기
    print("Files not found. Waiting for USB...")
    while True:
        usb_files = check_files_on_usb()
        if usb_files:
            print("USB files detected!")
            if copy_files_from_usb(usb_files):
                play_sound("update_done.mp3")
                return True
            else:
                print("Failed to copy files. Retrying...")
        
        print("Waiting for USB... (checking every 3 seconds)")
        time.sleep(3)

def run_push_and_speak():
    """Push & Speak 메인 루프 실행"""
    print("\n=== Push & Speak Mode ===")
    print("Press 1, 2, 3 to play sounds. Press ESC to exit.")
    
    last_key_time = {}
    last_usb_check = 0
    
    try:
        while True:
            current_time = time.time()
            
            # 키보드 입력 확인
            for key, filename in SOUND_MAP.items():
                if keyboard.is_pressed(key):
                    # 키 반복 입력 방지 (0.3초 간격)
                    if key not in last_key_time or current_time - last_key_time[key] > 0.3:
                        last_key_time[key] = current_time
                        play_sound(filename)
            
            # ESC 키로 종료
            if keyboard.is_pressed("esc"):
                print("Exit requested by user.")
                return "exit"
            
            # 주기적으로 USB 확인 (1초마다) - 새로 삽입/재삽입된 USB만
            if current_time - last_usb_check > USB_CHECK_INTERVAL:
                last_usb_check = current_time
                usb_files = check_files_on_usb()
                if usb_files:
                    print("\n🔄 USB with files detected! Updating...")
                    return "restart_with_new_files", usb_files
            
            time.sleep(0.05)  # CPU 부하 감소
            
    except KeyboardInterrupt:
        print("\nProgram interrupted.")
        return "exit"
    except Exception as e:
        print(f"Error in Push & Speak mode: {e}")
        return "exit"

def main():
    """메인 함수"""
    print("=== Auto Sound Player Started ===")
    
    # 부팅 사운드 재생
    play_sound("start_prog.mp3")
    time.sleep(2)
    
    # 초기 파일 확보
    if not wait_for_initial_files():
        print("Failed to get initial files. Exiting.")
        return
    
    # Push & Speak 모드 실행 (재시작 가능한 루프)
    while True:
        result = run_push_and_speak()
        
        if isinstance(result, tuple) and result[0] == "restart_with_new_files":
            # USB에서 새 파일 복사
            usb_files = result[1]
            if copy_files_from_usb(usb_files):
                play_sound("update_done.mp3")
                time.sleep(1)  # copied.mp3 재생 시간 확보
                print("Files updated! Restarting Push & Speak mode...")
                continue  # 새 파일로 다시 시작
            else:
                print("Failed to update files. Continuing with current files...")
                continue
        
        elif result == "exit":
            print("Program terminated.")
            break
        
        else:
            print("Unexpected result. Restarting...")
            time.sleep(1)
            continue

if __name__ == "__main__":
    main()
