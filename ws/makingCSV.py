import cv2
import mediapipe as mp
import numpy as np
import pandas as pd

def makingDataSetCSV(title):
    # 1. MediaPipe Hands 모델 초기화
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.5
    )

    # 2. 웹캠 및 데이터 저장을 위한 변수 설정
    cap = cv2.VideoCapture(0)
    data_to_save = []
    current_label = ''
    is_collecting = False

    print("데이터 수집을 시작합니다. 'A', 'B', 'C' 등을 입력하고 's'를 눌러 저장하세요.")
    print("'q'를 누르면 종료됩니다.")

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # 3. 이미지 좌우 반전 및 색상 변환
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 4. MediaPipe로 랜드마크 추출
        results = hands.process(rgb_frame)
        
        landmark_features = []
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # 5. 랜드마크 정규화
                # 손목(landmark 0)을 기준점으로 사용
                base_x = hand_landmarks.landmark[0].x
                base_y = hand_landmarks.landmark[0].y
                base_z = hand_landmarks.landmark[0].z
                
                # 모든 랜드마크를 손목을 기준으로 상대화
                for landmark in hand_landmarks.landmark:
                    landmark_features.append(landmark.x - base_x)
                    landmark_features.append(landmark.y - base_y)
                    landmark_features.append(landmark.z - base_z)

                # 랜드마크 시각화 (선택 사항)
                mp.solutions.drawing_utils.draw_landmarks(
                    frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                    
                # 6. 데이터 수집 중일 때만 저장
                if is_collecting:
                    data_to_save.append([current_label] + landmark_features)
                    print(f"'{current_label}' 데이터 수집 중... 총 {len(data_to_save)}개")

        # 7. 화면에 현재 상태 표시
        cv2.putText(frame, f"Label: {current_label} ({len(data_to_save)} samples)", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow('Sign Language Data Collection', frame)

        # 8. 키보드 입력 처리
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('`'):
            break
        elif key in [ord('a'), ord('b'), ord('c'), ord('d'), ord('e'), ord('f'), ord('g'), ord('h'), ord('i'), ord('j'),
                    ord('k'), ord('l'), ord('m'), ord('n'), ord('o'), ord('p'), ord('q'), ord('r'), ord('s'), ord('t'),
                    ord('u'), ord('v'), ord('w'), ord('x'), ord('y'), ord('z'), ord('1'), ord('2')]: # 1 : space , 2 : clear
            current_label = chr(key).upper()
            is_collecting = True
            print(f"'{current_label}' 데이터 수집 시작. 's'를 눌러 저장하세요.")
        elif key == ord('/') and is_collecting:
            is_collecting = False
            print(f"'{current_label}' 데이터 수집 중단.")

    # 9. CSV 파일로 저장
    if data_to_save:
        # 컬럼 헤더 생성
        headers = ['label'] + [f'feat_{i}' for i in range(len(data_to_save[0]) - 1)]
        
        df = pd.DataFrame(data_to_save, columns=headers)
        filename = f"ws/dataset/sign_language_dataset"+title+".csv"
        df.to_csv(filename, index=False)
        print(f"\nCSV 파일이 성공적으로 생성되었습니다: {filename}")
    else:
        print("\n수집된 데이터가 없습니다. 프로그램을 종료합니다.")

    # 10. 자원 해제
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    makingDataSetCSV("ganada1st")
