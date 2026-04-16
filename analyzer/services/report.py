def generate_report(features: dict) -> str:
    """
    Audio Features 평균값을 받아 심리 리포트 텍스트 반환.
    조건은 우선순위 순서대로 평가됨.
    """
    valence = features['valence']
    energy = features['energy']
    danceability = features['danceability']
    tempo = features['tempo']
    acousticness = features['acousticness']

    # 1순위: 번아웃
    if valence < 0.3 and energy < 0.4:
        return "당신은 요즘 번아웃 직전입니다. 조용히 혼자 있고 싶은 날들이죠. 잠깐 멈추는 것도 용기입니다."

    # 2순위: 인생 최전성기
    if valence > 0.7 and energy > 0.7:
        return "에너지 넘치는 당신, 요즘 인생 최전성기 아닌가요? 이 기세 그대로 달려가세요."

    # 3순위: 화나서 운동하는 타입
    if valence < 0.4 and energy > 0.6:
        return "감정은 복잡한데 몸은 움직이고 싶은 상태. 화나서 운동하는 타입이죠. 그 에너지, 잘 쓰고 있어요."

    # 4순위: 여유로운 평화
    if valence > 0.6 and energy < 0.4:
        return "여유롭고 평화로운 마음. 햇살 좋은 오후를 즐기는 중. 이런 순간이 쌓여 행복이 됩니다."

    # 5순위: 댄스 중독
    if danceability > 0.7:
        return "몸이 먼저 반응하는 타입. 스트레스는 춤으로 푸는 스타일. 플로어가 당신을 기다립니다."

    # 6순위: 빠른 비트 중독자
    if tempo > 140:
        return "빠른 비트 중독자. 멈추면 불안한 사람. 그 속도로 달려가되, 가끔은 쉬어가도 됩니다."

    # 7순위: 감성 카페
    if acousticness > 0.6:
        return "감성 충만. 카페 창가 자리를 좋아할 것 같아요. 음악이 곧 당신의 언어입니다."

    # 8순위: 느리고 감성적
    if tempo < 80 and acousticness > 0.4:
        return "느리고 감성적인 것들에 끌리는 중. 요즘 감정 정리가 필요한 시기. 천천히 가도 괜찮아요."

    # 9순위: 혼자만의 에너지 분출
    if energy > 0.7 and danceability < 0.4:
        return "에너지는 넘치지만 혼자만의 방식으로 분출하는 타입. 독립적이고 자기만의 세계가 뚜렷한 사람."

    # 10순위: 기본 (복잡한 내면)
    return "당신의 플레이리스트는 다양한 감정이 공존하는 복잡한 내면을 보여줘요. 그 다양함이 당신의 매력입니다."
