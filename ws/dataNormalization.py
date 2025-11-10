import pandas as pd
import numpy as np

def normalize_landmarks(csv_path):
    """
    CSV 파일의 랜드마크 데이터를 읽고, 각 라벨의 데이터 수를 동일하게 맞춘 뒤,
    위치와 크기에 불변하도록 정규화합니다.
    """
    df = pd.read_csv(csv_path, header=0)
    
    # ==========================================================
    # 여기에 모든 라벨의 데이터 개수를 맞춰주는 코드를 추가합니다.
    
    # 1. 각 라벨별 데이터 개수를 셉니다. (첫 번째 열이 라벨)
    label_counts = df.iloc[:, 0].value_counts()
    
    # 2. 가장 적은 데이터 개수를 가진 라벨의 데이터 수를 기준으로 정합니다.
    min_count = label_counts.min()
    
    print("--- 데이터 균형 맞추기 (Undersampling) ---")
    print("각 라벨별 원본 데이터 개수:\n", label_counts)
    print(f"\n가장 적은 데이터 개수는 '{label_counts.idxmin()}' 라벨의 {min_count}개 입니다.")
    print(f"모든 라벨의 데이터 개수를 {min_count}개로 맞춥니다.\n")
    
    # 3. 각 라벨 그룹에서 min_count 만큼 무작위로 데이터를 추출하여 새로운 데이터프레임을 만듭니다.
    # groupby().apply()를 사용하여 각 그룹에 sample 함수를 적용합니다.
    # random_state=42는 매번 실행할 때마다 동일한 결과를 얻기 위한 옵션입니다.
    balanced_df = df.groupby(df.iloc[:, 0]).apply(
        lambda x: x.sample(n=min_count, random_state=42)
    ).reset_index(drop=True)

    print("데이터 균형 맞추기 완료 후 데이터 샘플:")
    print(balanced_df.head())
    print("-------------------------------------------\n")

    # 원본 df 대신 균형이 맞춰진 balanced_df를 사용합니다.
    df = balanced_df
    # ==========================================================
    
    # 랜드마크 좌표 데이터만 추출 (label 열 제외)
    landmarks_df = df.iloc[:, 1:] # 두 번째 열부터 끝까지가 랜드마크 데이터
    labels = df.iloc[:, 0]    # 첫 번째 열이 라벨
    
    normalized_features = []
    
    for index, row in landmarks_df.iterrows():
        landmarks = np.array(row, dtype=float).reshape(21, 3)
        
        base = landmarks[0].copy()
        relative_landmarks = landmarks - base
        
        wrist_to_mcp_distance = np.linalg.norm(relative_landmarks[9])
        if wrist_to_mcp_distance == 0:
            wrist_to_mcp_distance = 1

        scaled_landmarks = relative_landmarks / wrist_to_mcp_distance
        
        normalized_features.append(scaled_landmarks.flatten())

    normalized_df = pd.DataFrame(normalized_features)
    normalized_df['label'] = labels
    
    return normalized_df

def makingNormalizedCSV(dataTitle):
    # --- 사용 예시 ---
    normalized_data = normalize_landmarks("ws/dataset/sign_language_dataset" + dataTitle + ".csv")
    print("\n정규화 완료 후 데이터 샘플:")
    print(normalized_data.head())

    # 정규화된 데이터를 새로운 CSV 파일로 저장
    normalized_data.to_csv('ws/dataset/normalized_' + dataTitle + '.csv', index=False)
    
if __name__ == "__main__":
    makingNormalizedCSV('fatherData')
