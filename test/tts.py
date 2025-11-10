import pygame
import time
from gtts import gTTS

def ttsText(ttsText):



    tts = gTTS(text=ttsText, lang='en')
    tts.save("tts_text.mp3")





    # 1. pygame 모듈 초기화
    pygame.init()
    pygame.mixer.init()

    try:
        # 2. MP3 파일 경로 지정 (실제 파일 경로로 변경하세요)
        mp3_file = "tts_text.mp3"

        # 3. MP3 파일 불러오기
        pygame.mixer.music.load(mp3_file)

        # 4. MP3 파일 재생
        pygame.mixer.music.play()

        # 5. 재생이 끝날 때까지 대기 (음악 파일이 재생되는 동안 프로그램이 종료되지 않도록 합니다)
        while pygame.mixer.music.get_busy():
            time.sleep(1)

    except pygame.error as e:
        print(f"오류 발생: {e}")
    except FileNotFoundError:
        print(f"'{mp3_file}' 파일을 찾을 수 없습니다.")
    finally:
        # 6. pygame 모듈 종료
        pygame.quit()