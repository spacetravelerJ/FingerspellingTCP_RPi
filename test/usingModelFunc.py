import cv2
import mediapipe as mp
import numpy as np
import joblib
import os  # 파일 경로를 확인하기 위해 import
import time

def normalize_live_landmarks(landmarks_list):
    """
    실시간으로 감지된 랜드마크 데이터를 정규화합니다.
    이 함수는 모델 학습에 사용된 정규화 방식과 100% 동일해야 합니다.
    """
    if len(landmarks_list) != 21:
        return np.zeros(63)

    landmarks = np.array([[lm.x, lm.y, lm.z] for lm in landmarks_list])
    base = landmarks[0].copy()
    relative_landmarks = landmarks - base
    
    wrist_to_mcp_distance = np.linalg.norm(relative_landmarks[9])
    if wrist_to_mcp_distance == 0:
        return np.zeros(63)

    scaled_landmarks = relative_landmarks / wrist_to_mcp_distance
    return scaled_landmarks.flatten()

def detect_hands(addr):    # --- 1. [필수] 경로 설정 ---
    
    # !!! 여기에 예측할 모델 파일(.pkl)의 전체 경로를 입력하세요. !!!
    # 예: MODEL_PATH = r"ws/model/sign_language_knn_abcdata1st.pkl"
    # (Windows에서는 경로 앞에 r을 붙이면 \ 문자를 편하게 쓸 수 있습니다)
    MODEL_PATH = "ws\model\sign_language_knnabcdata1st.pkl" 
    
    # !!! 여기에 예측할 이미지 파일의 전체 경로를 입력하세요. !!!
    # 예: IMAGE_PATH = r"C:\Users\j0105\Pictures\test_A.jpg"
    IMAGE_PATH = addr
    # --- 2. 경로 유효성 검사 ---
    while True:
    
        if not os.path.exists(MODEL_PATH):
            print(f"모델 파일을 찾는 중... 경로: {MODEL_PATH}")
        elif not os.path.exists(IMAGE_PATH):
            print(f"이미지 파일을 찾는 중... 경로: {IMAGE_PATH}")
        else:
            break
        
        time.sleep(1)
    
    try:
        # --- 3. 모델 및 MediaPipe 로드 ---
        print(f"모델 로드 중...: {MODEL_PATH}")
        knn_model = joblib.load(MODEL_PATH)
        
        mp_hands = mp.solutions.hands
        # static_image_mode=True: 단일 이미지 처리에 최적화
        hands = mp_hands.Hands(static_image_mode=True, max_num_hands=1, min_detection_confidence=0.5)

        # --- 4. 이미지 로드 및 처리 ---
        print(f"이미지 로드 중...: {IMAGE_PATH}")
        frame = cv2.imread(IMAGE_PATH)
        
        if frame is None:
            print(f"오류: 이미지를 불러올 수 없습니다. 경로를 다시 확인해주세요.")
        else:
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = hands.process(image_rgb)

            # --- 5. 예측 수행 ---
            if results.multi_hand_landmarks:
                # 이미지에서 첫 번째로 감지된 손 사용
                hand_landmarks = results.multi_hand_landmarks[0]
                
                # 랜드마크 정규화
                normalized_data = normalize_live_landmarks(hand_landmarks.landmark)
                
                # 모델 입력 형태로 변환
                input_data = [normalized_data]
                
                # 예측
                prediction = knn_model.predict(input_data)
                probability = knn_model.predict_proba(input_data)
                confidence = np.max(probability)
                label = prediction[0]
                
                # --- 6. 결과 출력 ---
                print("\n" + "="*50)
                print("                --- 예측 결과 ---")
                print(f"  > 예측 라벨: {label}")
                print(f"  > 신뢰도: {confidence * 100:.2f}%")
                print("="*50)
            else:
                print(f"오류: 이미지 '{IMAGE_PATH}'에서 손을 감지할 수 없습니다.")
        
        hands.close() # MediaPipe 리소스 해제
        return label


    except Exception as e:
        print(f"처리 중 예기치 않은 오류가 발생했습니다: {e}")
        return ''


