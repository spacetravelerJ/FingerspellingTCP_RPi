from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
import pandas as pd
import joblib

def model(dataTitle):
    # 1단계에서 생성된 정규화된 데이터프레임을 사용합니다.
    normalized_data = pd.read_csv('ws/dataset/normalized_'+dataTitle+'.csv')

    # 특징(X)과 라벨(y) 분리
    X = normalized_data.iloc[:, :-1]
    y = normalized_data.iloc[:, -1]

    print("특징(x)과 라벨(y) 분리 완료")

    # 학습용 데이터와 테스트용 데이터 분리 (80% 학습, 20% 테스트)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print("학습용 데이터와 테스트용 데이터 분리 완료")
    # KNN 모델 생성 및 학습
    # n_neighbors=3: 가장 가까운 3개의 데이터를 보고 판단
    knn = KNeighborsClassifier(n_neighbors=3)
    knn.fit(X_train, y_train)
    print("KNN 모델 학습 완료")
    # 모델 성능 평가
    y_pred = knn.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"모델 정확도: {accuracy * 100:.2f}%")

    # 학습된 모델 저장
    joblib.dump(knn, 'model/sign_language_knn'+dataTitle+'.pkl')
    print("학습된 모델을 'sign_language_knn"+dataTitle+".pkl' 파일로 저장했습니다.")